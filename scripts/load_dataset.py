import sys
from pathlib import Path

from sqlalchemy import text

from app.config import DATABASE_PATH, DATASET_PATH
from app.database import engine, init_db

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))


def load_dataset() -> None:
    """Recreate the books table and load the provided dataset.

    Raises:
        FileNotFoundError: If the dataset file does not exist.
    """
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset file not found: {DATASET_PATH}")

    sql_script = DATASET_PATH.read_text(encoding="utf-8")

    with engine.begin() as connection:
        connection.execute(text("DROP TABLE IF EXISTS books"))

    init_db()

    with engine.begin() as connection:
        connection.exec_driver_sql(sql_script)

    print("Database recreated successfully.")
    print(f"Loaded dataset from {DATASET_PATH}")
    print(f"Database path: {DATABASE_PATH}")


if __name__ == "__main__":
    load_dataset()
