"""Finds the files that ship with the app, and loads the sample data."""

import csv
import sys
from pathlib import Path

import database

# PyInstaller unpacks shipped files into sys._MEIPASS. In the source code they are beside "app".
SHIPPED_FILES = Path(getattr(sys, "_MEIPASS", Path(__file__).parent.parent))
ICON_FILE = SHIPPED_FILES / "assets" / "icon.ico"
SAMPLE_FOLDER = SHIPPED_FILES / "sample_data"


def read_csv(name):
    with open(SAMPLE_FOLDER / name, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def load_sample_data():
    """Add the fictional records. Refuse if the user already has records."""
    if database.get_all_pledges():
        raise ValueError("Sample data can only be loaded when there are no pledges.")

    new_ids = {}  # the ID in the sample file -> the ID in the database
    for row in read_csv("pledges.csv"):
        new_ids[row["id"]] = database.add_pledge(
            row["donor"], row["campaign"], int(row["amount"]), row["pledge_date"]
        )
    for row in read_csv("payments.csv"):
        database.add_payment(new_ids[row["pledge_id"]], int(row["amount"]), row["payment_date"], "Accepted")
