# Contributing

Contributions that improve inventory correctness, usability, reliability, and test coverage are welcome.

## Development checks

1. Create and activate a Python virtual environment.
2. Install dependencies: `python -m pip install -r requirements.txt`.
3. Run tests: `python -m unittest discover -s tests -v`.

## Pull requests

- Keep changes focused and explain the expected behaviour.
- Add tests for stock updates, validation, persistence, and database constraints where relevant.
- Preserve SQLite foreign-key enforcement.
- Do not commit local database files, credentials, or user data.
- Update the README when workflows, schema, or setup instructions change.

The current application is documented as a local single-user app. Do not claim authentication, cloud synchronisation, or multi-user support unless implemented and tested.
