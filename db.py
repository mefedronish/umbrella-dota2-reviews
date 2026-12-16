from pathlib import Path
import sqlite3

DB_FILE = Path(__file__).resolve().parent / "reviews.db"


def init_db(db_path=DB_FILE):
    conn = sqlite3.connect(db_path)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS reviews ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "author TEXT NOT NULL, "
        "date TEXT NOT NULL, "
        "category TEXT NOT NULL, "
        "rating INTEGER NOT NULL, "
        "comment TEXT NOT NULL"
        ")"
    )
    conn.commit()
    conn.close()


def get_reviews(db_path=DB_FILE):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT id, author, date, category, rating, comment FROM reviews ORDER BY id"
    ).fetchall()
    conn.close()

    result = []
    for row in rows:
        result.append(dict(row))
    return result


def add_review(review, db_path=DB_FILE):
    conn = sqlite3.connect(db_path)
    cursor = conn.execute(
        "INSERT INTO reviews (author, date, category, rating, comment) VALUES (?, ?, ?, ?, ?)",
        (
            review["author"],
            review["date"],
            review["category"],
            review["rating"],
            review["comment"],
        ),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return {
        "id": new_id,
        "author": review["author"],
        "date": review["date"],
        "category": review["category"],
        "rating": review["rating"],
        "comment": review["comment"],
    }
