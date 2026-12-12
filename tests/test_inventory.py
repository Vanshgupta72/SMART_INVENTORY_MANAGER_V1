import sqlite3
import tempfile
import unittest
from pathlib import Path

from database.database import create_tables, get_connection
from modules.material import add_material, view_materials
from modules.reports import view_transactions
from modules.stock import stock_in, stock_out


class InventoryStockTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.execute("PRAGMA foreign_keys = ON")
        create_tables(self.conn)
        self.assertTrue(add_material(self.conn, "Notebook", 20.0, 30.0, 10))
        self.material_id = view_materials(self.conn)[0][0]

    def tearDown(self):
        self.conn.close()

    def test_stock_in_increases_stock_and_records_transaction(self):
        self.assertTrue(stock_in(self.conn, self.material_id, 5))
        self.assertEqual(view_materials(self.conn)[0][4], 15)
        transactions = view_transactions(self.conn)
        self.assertEqual(len(transactions), 1)
        self.assertEqual(transactions[0][2], "IN")
        self.assertEqual(transactions[0][3], 5)

    def test_stock_out_decreases_stock_and_calculates_profit(self):
        self.assertTrue(stock_out(self.conn, self.material_id, 3))
        self.assertEqual(view_materials(self.conn)[0][4], 7)
        transactions = view_transactions(self.conn)
        self.assertEqual(len(transactions), 1)
        self.assertEqual(transactions[0][2], "OUT")
        self.assertAlmostEqual(transactions[0][4], 30.0)

    def test_stock_out_rejects_more_than_available(self):
        self.assertFalse(stock_out(self.conn, self.material_id, 11))
        self.assertEqual(view_materials(self.conn)[0][4], 10)
        self.assertEqual(view_transactions(self.conn), [])

    def test_non_positive_quantities_are_rejected(self):
        self.assertFalse(stock_in(self.conn, self.material_id, 0))
        self.assertFalse(stock_in(self.conn, self.material_id, -2))
        self.assertFalse(stock_out(self.conn, self.material_id, 0))
        self.assertFalse(stock_out(self.conn, self.material_id, -2))
        self.assertEqual(view_materials(self.conn)[0][4], 10)
        self.assertEqual(view_transactions(self.conn), [])

    def test_stock_in_rejects_unknown_material(self):
        self.assertFalse(stock_in(self.conn, 9999, 2))
        self.assertEqual(view_transactions(self.conn), [])

    def test_stock_out_rejects_unknown_material(self):
        self.assertFalse(stock_out(self.conn, 9999, 2))
        self.assertEqual(view_transactions(self.conn), [])

    def test_duplicate_material_name_is_rejected(self):
        self.assertFalse(add_material(self.conn, "Notebook", 20.0, 30.0, 5))
        self.assertEqual(len(view_materials(self.conn)), 1)

    def test_application_connection_enables_foreign_keys(self):
        with tempfile.TemporaryDirectory() as directory:
            db_path = Path(directory) / "inventory-test.db"
            conn = get_connection(str(db_path))
            try:
                self.assertEqual(conn.execute("PRAGMA foreign_keys").fetchone()[0], 1)
                create_tables(conn)
                with self.assertRaises(sqlite3.IntegrityError):
                    conn.execute(
                        """
                        INSERT INTO transactions
                            (material_id, transaction_type, quantity)
                        VALUES (?, ?, ?)
                        """,
                        (9999, "OUT", 1),
                    )
            finally:
                conn.close()


    def test_stock_in_rolls_back_when_transaction_insert_fails(self):
        self.conn.execute("""
            CREATE TRIGGER reject_stock_in
            BEFORE INSERT ON transactions
            BEGIN
                SELECT RAISE(ABORT, 'simulated transaction failure');
            END
        """)
        self.conn.commit()

        self.assertFalse(stock_in(self.conn, self.material_id, 4))
        self.assertEqual(view_materials(self.conn)[0][4], 10)
        self.assertEqual(view_transactions(self.conn), [])

    def test_stock_out_rolls_back_when_transaction_insert_fails(self):
        self.conn.execute("""
            CREATE TRIGGER reject_stock_out
            BEFORE INSERT ON transactions
            BEGIN
                SELECT RAISE(ABORT, 'simulated transaction failure');
            END
        """)
        self.conn.commit()

        self.assertFalse(stock_out(self.conn, self.material_id, 4))
        self.assertEqual(view_materials(self.conn)[0][4], 10)
        self.assertEqual(view_transactions(self.conn), [])

    def test_add_material_rejects_invalid_values_at_data_boundary(self):
        invalid_rows = [
            ("   ", 10.0, 15.0, 2),
            ("Notebook", -1.0, 15.0, 2),
            ("Notebook", 10.0, float("nan"), 2),
            ("Notebook", float("inf"), 15.0, 2),
            ("Notebook", True, 15.0, 2),
            ("Notebook", 10.0, 15.0, -1),
            ("Notebook", 10.0, 15.0, 1.5),
            ("Notebook", 10.0, 15.0, True),
        ]

        for row in invalid_rows:
            self.assertFalse(add_material(self.conn, *row))

        self.assertEqual(len(view_materials(self.conn)), 1)
        self.assertEqual(view_materials(self.conn)[0][1], "Notebook")

    def test_add_material_trims_name_before_persisting(self):
        conn = sqlite3.connect(":memory:")
        conn.execute("PRAGMA foreign_keys = ON")
        create_tables(conn)
        try:
            self.assertTrue(add_material(conn, "  Pen  ", 2.0, 5.0, 3))
            self.assertEqual(view_materials(conn)[0][1], "Pen")
        finally:
            conn.close()


    def test_stock_operations_reject_values_that_could_overflow_sqlite_integer(self):
        maximum = 2**63 - 1
        self.assertFalse(stock_in(self.conn, self.material_id, maximum))
        self.assertFalse(stock_in(self.conn, self.material_id, maximum + 1))
        self.assertFalse(stock_out(self.conn, self.material_id, maximum + 1))
        self.assertEqual(view_materials(self.conn)[0][4], 10)
        self.assertEqual(view_transactions(self.conn), [])


if __name__ == "__main__":
    unittest.main()
