from pathlib import Path
from app.services.db.sqlite.connection import create_connection

MIGRATION_PATH = Path("app/services/db/migrations")

def init_db():
    conn = create_connection()
    cursor = conn.cursor()

    for migration in sorted(MIGRATION_PATH.glob("*.sql")):
        print(f"Applying migration: {migration.name}")

        with open(migration, "r", encoding="utf-8") as file:
            sql = file.read()

        cursor.executescript(sql)

    conn.commit()
    conn.close()