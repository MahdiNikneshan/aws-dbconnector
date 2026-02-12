# aurora-postgres-connector

Minimal Python connector + health check for Aurora PostgreSQL.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env with your values
python connect_and_query.py
```
