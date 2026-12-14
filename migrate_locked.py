import os
import subprocess
import sys

import django
import psycopg
from django.conf import settings

MIGRATION_LOCK_ID = 847291042


def run_migrations() -> None:
    subprocess.run([sys.executable, "manage.py", "migrate", "--noinput"], check=True)


def main() -> None:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mysite.settings")
    django.setup()

    db = settings.DATABASES["default"]
    if "postgresql" not in db.get("ENGINE", ""):
        run_migrations()
        return

    print("Acquiring PostgreSQL advisory lock for migrations...", flush=True)
    with psycopg.connect(
        dbname=db.get("NAME"),
        user=db.get("USER"),
        password=db.get("PASSWORD"),
        host=db.get("HOST") or None,
        port=db.get("PORT") or None,
        autocommit=True,
    ) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_lock(%s)", (MIGRATION_LOCK_ID,))
            print("Advisory lock acquired. Running Django migrations...", flush=True)
            try:
                run_migrations()
            finally:
                cur.execute("SELECT pg_advisory_unlock(%s)", (MIGRATION_LOCK_ID,))
                print("Advisory lock released.", flush=True)


if __name__ == "__main__":
    main()
