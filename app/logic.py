"""The rules. If something is wrong, raise ValueError stops the action before anything is saved."""

from datetime import date
from string import capwords

import database


def check_amount(text):
    """Turn the typed text into a number, or refuse it."""
    text = text.strip().replace(",", "")
    if not text.isdecimal():
        raise ValueError("Enter the amount as a whole number, such as 5000.")
    amount = int(text)
    if amount < 1 or amount > 100000000:
        raise ValueError("The amount must be from 1 to 100,000,000.")
    return amount


def check_names(donor, campaign):
    if donor.strip() == "":
        raise ValueError("Enter the donor name.")
    if campaign.strip() == "":
        raise ValueError("Enter the campaign.")
    # capwords turns "winter relief" into "Winter Relief", so one campaign has one spelling.
    return capwords(donor), capwords(campaign)


def add_pledge(donor, campaign, amount_text):
    donor, campaign = check_names(donor, campaign)
    amount = check_amount(amount_text)
    database.add_pledge(donor, campaign, amount, str(date.today()))


def change_pledge(pledge_id, donor, campaign, amount_text):
    donor, campaign = check_names(donor, campaign)
    amount = check_amount(amount_text)
    if amount < database.get_received(pledge_id):
        raise ValueError("The amount cannot be less than what is already received.")
    database.update_pledge(pledge_id, donor, campaign, amount)


def cancel_pledge(pledge_id):
    if database.get_received(pledge_id) > 0:
        raise ValueError("This pledge has payments. Cancel its payments first.")
    database.cancel_pledge(pledge_id)


def record_payment(pledge_id, amount_text):
    """The main action: match a payment to a pledge and return the message to show."""
    pledge = database.get_pledge(pledge_id)
    amount = check_amount(amount_text)

    # Rule 1: a cancelled pledge cannot take payments.
    if pledge["status"] == "Cancelled":
        raise ValueError("This pledge is cancelled, so it cannot take payments.")

    # Rule 2: a payment above the balance is kept for review and not counted.
    if amount > pledge["balance"]:
        database.add_payment(pledge_id, amount, str(date.today()), "For review")
        return f"Flagged for review. The balance is only Rs {pledge['balance']:,} and has not changed."

    database.add_payment(pledge_id, amount, str(date.today()), "Accepted")
    balance_left = pledge["balance"] - amount
    return f"{pledge['donor']} paid Rs {amount:,}. Balance left: Rs {balance_left:,}."
