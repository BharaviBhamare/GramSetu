"""
GramSetu One-Command Cloud PostgreSQL Bootstrapper

Runs:
1. SQL migrations: database/migrations/001_*.sql .. 019_*.sql (if schemes table does not exist yet)
2. SQL seeds:      database/seed/001_*.sql .. 008_*.sql (idempotent WHERE NOT EXISTS)
3. Scheme ingest:  data/schemes/verified_schemes_catalog.json (32 verified schemes, idempotent)

Usage (PowerShell):
    $env:DATABASE_URL="postgresql://...your-neon-url..."
    python backend/scripts/init_cloud_db.py
"""

import os
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = PROJECT_ROOT / "backend"
for p in (PROJECT_ROOT, BACKEND_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

raw_url = os.getenv("DATABASE_URL")
if not raw_url:
    print("ERROR: Set DATABASE_URL environment variable first.")
    print('Example: $env:DATABASE_URL="postgresql://..."')
    sys.exit(1)

import psycopg

# Normalize for psycopg3 direct execution
pg_url = raw_url
if pg_url.startswith("postgres://"):
    pg_url = pg_url.replace("postgres://", "postgresql://", 1)
if "+pg8000" in pg_url:
    pg_url = pg_url.replace("postgresql+pg8000://", "postgresql://", 1)
if "+psycopg" in pg_url:
    pg_url = pg_url.replace("postgresql+psycopg://", "postgresql://", 1)

mig_dir = PROJECT_ROOT / "database" / "migrations"
seed_dir = PROJECT_ROOT / "database" / "seed"

print("Connecting to target PostgreSQL...")
with psycopg.connect(pg_url, autocommit=True) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT to_regclass('public.schemes')")
        has_schemes = cur.fetchone()[0] is not None

        if not has_schemes:
            print("Running migrations 001..019...")
            for sql_file in sorted(mig_dir.glob("[0-9][0-9][0-9]_*.sql")):
                print(f"  -> {sql_file.name}")
                sql_text = sql_file.read_text(encoding="utf-8")
                cur.execute(sql_text)
        else:
            print("Tables already exist — skipping migrations (safe re-run).")

        print("Running idempotent seeds 001..008...")
        for sql_file in sorted(seed_dir.glob("[0-9][0-9][0-9]_*.sql")):
            print(f"  -> {sql_file.name}")
            sql_text = sql_file.read_text(encoding="utf-8")
            cur.execute(sql_text)

print("Running 32-scheme verified catalog ingestion...")
from scripts.ingest_schemes import DEFAULT_CATALOG, ingest_catalog
summary = ingest_catalog(catalog_path=DEFAULT_CATALOG, validate_urls=False, dry_run=False)
print(
    f"DONE! discovered={summary['discovered']} imported={summary['imported']} "
    f"updated={summary['updated']} skipped={summary['skipped']} failed={summary['failed']}"
)
if summary["errors"]:
    print("Errors:", summary["errors"][:5])
