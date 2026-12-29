"""Analysis with Pandas and NumPy, the chart, and the CSV export (T5, T6)."""

import numpy as np
import pandas as pd

import database

ALL_CAMPAIGNS = "All campaigns"


def load_table(rows, columns):
    """Turn database rows into a Pandas table with only the needed columns."""
    return pd.DataFrame([dict(row) for row in rows], columns=columns)


def load_pledges(campaign):
    """Return pledges that are not cancelled, for one campaign or for all."""
    pledges = load_table(database.get_all_pledges(), ["campaign", "amount", "status"])
    pledges = pledges[pledges["status"] != "Cancelled"]
    if campaign != ALL_CAMPAIGNS:
        pledges = pledges[pledges["campaign"] == campaign]
    return pledges


def load_payments(campaign):
    """Return accepted payments, for one campaign or for all."""
    payments = load_table(database.get_all_payments(), ["campaign", "amount", "status"])
    payments = payments[payments["status"] == "Accepted"]
    if campaign != ALL_CAMPAIGNS:
        payments = payments[payments["campaign"] == campaign]
    return payments


def get_summary(campaign=ALL_CAMPAIGNS):
    """Return one row per campaign: promised, received and balance."""
    summary = pd.DataFrame(
        {
            "promised": load_pledges(campaign).groupby("campaign")["amount"].sum(),
            "received": load_payments(campaign).groupby("campaign")["amount"].sum(),
        }
    )
    summary = summary.fillna(0).astype(int)  # a campaign with no payments has received 0
    summary["balance"] = summary["promised"] - summary["received"]
    return summary.rename_axis("campaign").reset_index()


def get_median_payment(campaign=ALL_CAMPAIGNS):
    """Return the middle payment, or 0 if there are no payments."""
    amounts = load_payments(campaign)["amount"].to_numpy(dtype=float)
    return float(np.median(amounts)) if len(amounts) > 0 else 0.0


def draw_chart(figure, summary):
    """Draw promised and received amounts side by side for each campaign."""
    figure.clear()
    chart = figure.add_subplot()
    if summary.empty:
        chart.text(0.5, 0.5, "No pledges to show yet", ha="center", va="center")
        chart.set_axis_off()
        return

    positions = np.arange(len(summary))
    width = 0.35
    promised_bars = chart.bar(positions - width / 2, summary["promised"], width, label="Promised", color="#85B7EB")
    received_bars = chart.bar(positions + width / 2, summary["received"], width, label="Received", color="#1D9E75")
    chart.bar_label(promised_bars, fmt="{:,.0f}")
    chart.bar_label(received_bars, fmt="{:,.0f}")

    chart.set_title("Promised and received amounts by campaign")
    chart.set_xlabel("Campaign")
    chart.set_ylabel("Amount (Rs)")
    chart.set_xticks(positions, summary["campaign"])
    chart.set_xlim(-0.75, len(summary) - 0.25)
    chart.yaxis.set_major_formatter("{x:,.0f}")
    chart.margins(y=0.15)
    chart.legend()


def export_csv(summary, file_path):
    summary.to_csv(file_path, index=False, encoding="utf-8-sig")  # this encoding opens correctly in Excel
