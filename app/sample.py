"""Loads the fictional records from the sample_data folder."""

import csv
import sys
from pathlib import Path

import database

# The installed app keeps its files in sys._MEIPASS. The source code keeps them beside "app".
PROJECT_FOLDER = Path(getattr(sys, "_MEIPASS", Path(__file__).parent.parent))


def read_csv(name):
    with open(PROJECT_FOLDER / "sample_data" / name) as file:
        return list(csv.DictReader(file))


def load():
    if database.get_pledges():
        raise ValueError("Sample data can only be loaded when there are no pledges.")
    for row in read_csv("pledges.csv"):
        database.add_pledge(row["donor"], row["campaign"], int(row["amount"]), row["pledge_date"])
    for row in read_csv("payments.csv"):
        database.add_payment(int(row["pledge_id"]), int(row["amount"]), row["payment_date"], "Accepted")
