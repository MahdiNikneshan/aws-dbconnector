"""Connect to Aurora PostgreSQL (or any PostgreSQL) and run a small health check."""
import os
import sys
from collections.abc import Mapping

import psycopg2
from dotenv import load_dotenv

REQUIRED = ("DB_HOST", "DB_NAME", "DB_USER", "DB_PASSWORD")


class ConfigError(ValueError):
    """The connection settings are missing or not valid."""


def connection_settings(env: Mapping[str, str]) -> dict:
    """Build psycopg2 connection arguments from environment variables."""
    missing = [name for name in REQUIRED if not env.get(name)]
    if missing:
        raise ConfigError(f"Missing required env vars: {', '.join(missing)}")

    port = env.get("DB_PORT") or "5432"
    if not port.isdigit():
        raise ConfigError(f"DB_PORT must be a number, got {port!r}")

    settings = {
        "host": env["DB_HOST"],
        "port": int(port),
        "dbname": env["DB_NAME"],
        "user": env["DB_USER"],
        "password": env["DB_PASSWORD"],
        # Encrypt and verify the server unless told otherwise.
        "sslmode": env.get("DB_SSLMODE") or "verify-full",
        "connect_timeout": 10,
    }
    if env.get("DB_SSLROOTCERT"):
        settings["sslrootcert"] = env["DB_SSLROOTCERT"]
    return settings


def health_check(settings: dict) -> str:
    """Return the database time and server version, or raise psycopg2.Error."""
    conn = psycopg2.connect(**settings)
    try:
        with conn.cursor() as cur:
            cur.execute("select now(), current_setting('server_version')")
            now, version = cur.fetchone()
        return f"Connected. PostgreSQL {version}, database time: {now}"
    finally:
        conn.close()


def main() -> int:
    load_dotenv()
    try:
        print(health_check(connection_settings(os.environ)))
    except ConfigError as exc:
        print(exc, file=sys.stderr)
        return 1
    except psycopg2.Error as exc:
        print(f"Connection failed: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
