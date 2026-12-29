"""Analysis with Pandas and NumPy, and the Matplotlib chart."""

import numpy as np
import pandas as pd

import database


def get_summary(campaign):
    """Return promised, received and balance for each campaign."""
    columns = ["campaign", "amount", "received", "balance", "status"]
    pledges = pd.DataFrame(database.get_pledges(), columns=columns)
    pledges = pledges[pledges["status"] == "Active"]
    if campaign != "All":
        pledges = pledges[pledges["campaign"] == campaign]
    return pledges.groupby("campaign")[["amount", "received", "balance"]].sum()


def get_median_payment(campaign):
    """Return the middle accepted payment."""
    payments = pd.DataFrame(database.get_payments(), columns=["campaign", "amount", "status"])
    payments = payments[payments["status"] == "Accepted"]
    if campaign != "All":
        payments = payments[payments["campaign"] == campaign]
    if payments.empty:
        return 0
    return np.median(payments["amount"])


def draw_chart(figure, summary):
    """Draw two bars for each campaign: promised and received."""
    figure.clear()
    chart = figure.add_subplot()
    positions = np.arange(len(summary))
    chart.bar(positions - 0.2, summary["amount"], width=0.4, label="Promised", color="skyblue")
    chart.bar(positions + 0.2, summary["received"], width=0.4, label="Received", color="seagreen")
    chart.set_xticks(positions, summary.index)
    chart.set_title("Promised and received amounts by campaign")
    chart.set_xlabel("Campaign")
    chart.set_ylabel("Amount (Rs)")
    chart.legend()
