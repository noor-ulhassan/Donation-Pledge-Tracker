"""Saving and reading pledges and payments in a SQLite file (T2)."""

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


def create_tables():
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
    change_data(
        """
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pledge_id INTEGER NOT NULL REFERENCES pledges (id),
            amount INTEGER NOT NULL,
            payment_date TEXT NOT NULL,
            status TEXT NOT NULL
        )
        """
    )


# Pledges. "received" is added up from the accepted payments each time,
# so it can never disagree with the payments table.

SELECT_PLEDGES = """
    SELECT pledges.*, COALESCE(SUM(payments.amount), 0) AS received
    FROM pledges
    LEFT JOIN payments ON payments.pledge_id = pledges.id AND payments.status = 'Accepted'
"""


def add_pledge(donor, campaign, amount, pledge_date):
    """Save a new active pledge and return its ID."""
    return change_data(
        "INSERT INTO pledges (donor, campaign, amount, pledge_date, status) VALUES (?, ?, ?, ?, ?)",
        (donor, campaign, amount, pledge_date, "Active"),
    )


def get_all_pledges():
    return read_data(SELECT_PLEDGES + "GROUP BY pledges.id ORDER BY pledges.id")


def get_pledge(pledge_id):
    """Return one pledge, or None if the ID does not exist."""
    rows = read_data(SELECT_PLEDGES + "WHERE pledges.id = ? GROUP BY pledges.id", (pledge_id,))
    return rows[0] if rows else None


def find_pledges(donor):
    """Return pledges whose donor name contains the given text."""
    return read_data(
        SELECT_PLEDGES + "WHERE donor LIKE ? GROUP BY pledges.id ORDER BY pledges.id", (f"%{donor}%",)
    )


def get_campaigns():
    """Return each campaign name once."""
    return [row["campaign"] for row in read_data("SELECT DISTINCT campaign FROM pledges ORDER BY campaign")]


def update_pledge(pledge_id, donor, campaign, amount):
    change_data(
        "UPDATE pledges SET donor = ?, campaign = ?, amount = ? WHERE id = ?",
        (donor, campaign, amount, pledge_id),
    )


def set_pledge_status(pledge_id, status):
    """Set "Active" or "Cancelled". The record stays, so its history is not lost."""
    change_data("UPDATE pledges SET status = ? WHERE id = ?", (status, pledge_id))


# Payments. The status is "Accepted", "For review" or "Cancelled".


def add_payment(pledge_id, amount, payment_date, status):
    """Save a new payment and return its ID."""
    return change_data(
        "INSERT INTO payments (pledge_id, amount, payment_date, status) VALUES (?, ?, ?, ?)",
        (pledge_id, amount, payment_date, status),
    )


def get_all_payments():
    """Return every payment, newest first, with its donor and campaign."""
    return read_data(
        """
        SELECT payments.*, pledges.donor, pledges.campaign
        FROM payments JOIN pledges ON pledges.id = payments.pledge_id
        ORDER BY payments.id DESC
        """
    )


def cancel_payment(payment_id):
    change_data("UPDATE payments SET status = 'Cancelled' WHERE id = ?", (payment_id,))
