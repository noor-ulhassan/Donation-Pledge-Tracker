"""Saving and reading pledges in a SQLite file (T2)."""

import os
import sqlite3
from pathlib import Path

# The user's own folder, because an installed app may not write to its program folder.
DATABASE_FILE = Path(os.environ["LOCALAPPDATA"]) / "DonationPledgeTracker" / "pledges.db"


def connect():
    """Open the database file. SQLite creates the file if it does not exist."""
    DATABASE_FILE.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row  # lets us write pledge["donor"] instead of pledge[1]
    return connection


def change_data(sql, values=()):
    """Run a command that changes data, save it, and return the ID of a newly added row."""
    connection = connect()
    try:
        cursor = connection.execute(sql, values)
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def read_data(sql, values=()):
    """Run a SELECT command and return all matching rows."""
    connection = connect()
    try:
        return connection.execute(sql, values).fetchall()
    finally:
        connection.close()


def create_table():
    change_data(
        """
        CREATE TABLE IF NOT EXISTS pledges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            donor TEXT NOT NULL,
            campaign TEXT NOT NULL,
            amount INTEGER NOT NULL,
            pledge_date TEXT NOT NULL,
            status TEXT NOT NULL
        )
        """
    )


def add_pledge(donor, campaign, amount, pledge_date):
    """Save a new active pledge and return its ID."""
    return change_data(
        "INSERT INTO pledges (donor, campaign, amount, pledge_date, status) VALUES (?, ?, ?, ?, ?)",
        (donor, campaign, amount, pledge_date, "Active"),
    )


def get_all_pledges():
    return read_data("SELECT * FROM pledges ORDER BY id")


def get_pledge(pledge_id):
    """Return one pledge, or None if the ID does not exist."""
    rows = read_data("SELECT * FROM pledges WHERE id = ?", (pledge_id,))
    return rows[0] if rows else None


def find_pledges(donor):
    """Return pledges whose donor name contains the given text."""
    return read_data("SELECT * FROM pledges WHERE donor LIKE ? ORDER BY id", (f"%{donor}%",))


def get_campaigns():
    """Return each campaign name once."""
    return [row["campaign"] for row in read_data("SELECT DISTINCT campaign FROM pledges ORDER BY campaign")]


def update_pledge(pledge_id, donor, campaign, amount):
    change_data(
        "UPDATE pledges SET donor = ?, campaign = ?, amount = ? WHERE id = ?",
        (donor, campaign, amount, pledge_id),
    )


def cancel_pledge(pledge_id):
    """Mark a pledge as cancelled. The record stays, so its history is not lost."""
    change_data("UPDATE pledges SET status = ? WHERE id = ?", ("Cancelled", pledge_id))
