# Aurora PostgreSQL connection check

A small Python script that connects to Aurora PostgreSQL over verified TLS and runs a health check. It works with any PostgreSQL server.

## Why

When a database connection fails, it helps to know which part is wrong. This script checks the settings first, then the connection, and gives a different exit code for each. TLS with certificate checks is on by default.

## Run it

You need Python 3.10 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # then fill in your values
```

For Aurora or RDS, download the AWS certificate bundle:

```bash
curl -o global-bundle.pem https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem
```

Then run the check:

```bash
python connect_and_query.py
```

## Settings

| Variable | Required | Default |
|---|---|---|
| `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` | yes | |
| `DB_PORT` | no | `5432` |
| `DB_SSLMODE` | no | `verify-full` |
| `DB_SSLROOTCERT` | no | the libpq default location |

For a local database without TLS, set `DB_SSLMODE=disable` and leave `DB_SSLROOTCERT` empty.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Connected |
| 1 | A setting is missing or not valid |
| 2 | The connection or the query failed |

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests do not need a database.

## Limitations

It opens one connection and runs one query. It has no pooling, retries or IAM authentication.

## Stack

Python, psycopg2, python-dotenv, pytest
