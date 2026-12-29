"""Loads the fictional records from the sample_data folder."""

import csv
import os
import sys

import database

if hasattr(sys, "_MEIPASS"):  # the installed app keeps its files here
    PROJECT_FOLDER = sys._MEIPASS
else:  # the source code: one folder above "app"
    PROJECT_FOLDER = os.path.join(os.path.dirname(__file__), "..")


def read_csv(name):
    with open(os.path.join(PROJECT_FOLDER, "sample_data", name)) as file:
        return list(csv.DictReader(file))


def load():
    if database.get_pledges():
        raise ValueError("Sample data can only be loaded when there are no pledges.")
    for row in read_csv("pledges.csv"):
        database.add_pledge(row["donor"], row["campaign"], int(row["amount"]), row["pledge_date"])
    for row in read_csv("payments.csv"):
        database.add_payment(int(row["pledge_id"]), int(row["amount"]), row["payment_date"], "Accepted")
