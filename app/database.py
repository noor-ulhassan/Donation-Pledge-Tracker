"""Saves and reads records in a SQLite file."""

import os
import sqlite3

FOLDER = os.path.join(os.environ["LOCALAPPDATA"], "DonationPledgeTracker")
DATABASE_FILE = os.path.join(FOLDER, "pledges.db")


def run(sql, values=[]):
    """Run one SQL command, save any change, and return the rows as dictionaries."""
    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row
    rows = connection.execute(sql, values).fetchall()
    connection.commit()
    connection.close()
    records = []
    for row in rows:
        records.append(dict(row))
    return records


def create_tables():
    os.makedirs(FOLDER, exist_ok=True)
    run("""CREATE TABLE IF NOT EXISTS pledges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        donor TEXT, campaign TEXT, amount INTEGER, pledge_date TEXT, status TEXT)""")
    run("""CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pledge_id INTEGER, amount INTEGER, payment_date TEXT, status TEXT)""")


# Pledges


def add_pledge(donor, campaign, amount, pledge_date):
    run("INSERT INTO pledges (donor, campaign, amount, pledge_date, status) VALUES (?, ?, ?, ?, 'Active')",
        [donor, campaign, amount, pledge_date])


def get_pledges(donor=""):
    """Return pledges whose donor name contains the text. With no text, return all."""
    pledges = run("SELECT * FROM pledges WHERE donor LIKE ?", ["%" + donor + "%"])
    for pledge in pledges:
        pledge["received"] = get_received(pledge["id"])
        pledge["balance"] = pledge["amount"] - pledge["received"]
    return pledges


def get_pledge(pledge_id):
    for pledge in get_pledges():
        if pledge["id"] == pledge_id:
            return pledge


def update_pledge(pledge_id, donor, campaign, amount):
    run("UPDATE pledges SET donor = ?, campaign = ?, amount = ? WHERE id = ?",
        [donor, campaign, amount, pledge_id])


def cancel_pledge(pledge_id):
    run("UPDATE pledges SET status = 'Cancelled' WHERE id = ?", [pledge_id])


# Payments


def add_payment(pledge_id, amount, payment_date, status):
    run("INSERT INTO payments (pledge_id, amount, payment_date, status) VALUES (?, ?, ?, ?)",
        [pledge_id, amount, payment_date, status])


def get_payments():
    """Return every payment with its donor and campaign, newest first."""
    return run("""SELECT payments.*, pledges.donor, pledges.campaign FROM payments
        JOIN pledges ON pledges.id = payments.pledge_id ORDER BY payments.id DESC""")


def get_received(pledge_id):
    """Add up the accepted payments of one pledge."""
    payments = run("SELECT amount FROM payments WHERE pledge_id = ? AND status = 'Accepted'", [pledge_id])
    total = 0
    for payment in payments:
        total = total + payment["amount"]
    return total


def cancel_payment(payment_id):
    run("UPDATE payments SET status = 'Cancelled' WHERE id = ?", [payment_id])
