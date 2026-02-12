import os
import sys
from dotenv import load_dotenv
import psycopg2


def main() -> int:
    load_dotenv()

    host = os.getenv("DB_HOST")
    port = int(os.getenv("DB_PORT", "5432"))
    name = os.getenv("DB_NAME")
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    sslmode = os.getenv("DB_SSLMODE")
    sslrootcert = os.getenv("DB_SSLROOTCERT")

    missing = [k for k, v in {
        "DB_HOST": host,
        "DB_NAME": name,
        "DB_USER": user,
        "DB_PASSWORD": password,
    }.items() if not v]

    if missing:
        print(f"Missing required env vars: {', '.join(missing)}")
        return 1

    conn = None
    try:
        connect_kwargs = dict(
            host=host,
            port=port,
            dbname=name,
            user=user,
            password=password,
        )
        if sslmode:
            connect_kwargs["sslmode"] = sslmode
        if sslrootcert:
            connect_kwargs["sslrootcert"] = sslrootcert

        conn = psycopg2.connect(**connect_kwargs)
        with conn.cursor() as cur:
            cur.execute("select now();")
            row = cur.fetchone()
            print(f"Connected. Database time: {row[0]}")
        return 0
    except Exception as exc:
        print(f"Connection failed: {exc}")
        return 2
    finally:
        if conn is not None:
            conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
