"""Practice only, not part of the app: save books in SQLite and read them back.

Run it twice. The list grows, because the first run's book is still in the file.
"""

import sqlite3
from pathlib import Path

DATABASE_FILE = Path(__file__).with_name("books.db")


def create_table():
    connection = sqlite3.connect(DATABASE_FILE)
    connection.execute(
        "CREATE TABLE IF NOT EXISTS books (id INTEGER PRIMARY KEY, title TEXT, pages INTEGER)"
    )
    connection.commit()
    connection.close()


def add_book(title, pages):
    connection = sqlite3.connect(DATABASE_FILE)
    connection.execute("INSERT INTO books (title, pages) VALUES (?, ?)", (title, pages))
    connection.commit()
    connection.close()


def get_all_books():
    connection = sqlite3.connect(DATABASE_FILE)
    books = connection.execute("SELECT id, title, pages FROM books").fetchall()
    connection.close()
    return books


if __name__ == "__main__":
    create_table()
    add_book("Python Basics", 250)
    for book in get_all_books():
        print(book)
