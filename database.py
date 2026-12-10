
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_NAME = BASE_DIR / "inventory.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    conn = get_connection()

    with open(BASE_DIR / "schema.sql", "r") as file:
        conn.executescript(file.read())

    conn.executemany("""
        INSERT OR IGNORE INTO users (name, role, card_id)
        VALUES (?, ?, ?)
    """, [
        ("Jordan Smith", "Student", "CARD001"),
        ("Taylor Brown", "Faculty", "CARD002"),
        ("Morgan Davis", "Staff", "CARD003"),
        ("Alex Wilson", "Student", "CARD004")
    ])

    conn.executemany("""
        INSERT OR IGNORE INTO equipment (name, asset_tag)
        VALUES (?, ?)
    """, [
        ("Dell Laptop", "EQ001"),
        ("HP Laptop", "EQ002"),
        ("Computer Monitor", "EQ003"),
        ("Keyboard", "EQ004"),
        ("Laptop Charger", "EQ005"),
        ("Projector", "EQ006")
    ])

    conn.executemany("""
        INSERT OR IGNORE INTO supplies (name, quantity)
        VALUES (?, ?)
    """, [
        ("Pens", 50),
        ("Printer Paper", 100),
        ("Notebooks", 25),
        ("Folders", 30),
        ("Staplers", 10)
    ])

    conn.commit()
    conn.close()


if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully!")
