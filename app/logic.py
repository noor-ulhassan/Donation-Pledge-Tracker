"""The rules of the app. Every check happens before anything is saved."""

from datetime import date

import database

MAX_AMOUNT = 100_000_000


def check_amount(amount_text):
    """Return the amount as a whole number, or raise ValueError saying what to correct."""
    amount_text = amount_text.strip().replace(",", "")
    if amount_text == "":
        raise ValueError("Enter an amount.")
    if not amount_text.isdecimal():
        raise ValueError("The amount must be a whole number, such as 5000.")
    amount = int(amount_text)
    if amount == 0:
        raise ValueError("The amount must be more than 0.")
    if amount > MAX_AMOUNT:
        raise ValueError(f"The amount cannot be more than Rs {MAX_AMOUNT:,}.")
    return amount


def check_pledge(donor, campaign, amount_text):
    """Return the cleaned pledge fields, or raise ValueError."""
    donor = " ".join(donor.split())
    campaign = " ".join(campaign.split())
    if donor == "":
        raise ValueError("Enter the donor name.")
    if campaign == "":
        raise ValueError("Enter the campaign.")

    # "winter relief" and "Winter Relief" must count as one campaign in the reports.
    for saved_name in database.get_campaigns():
        if saved_name.lower() == campaign.lower():
            campaign = saved_name

    return donor, campaign, check_amount(amount_text)


def save_pledge(donor, campaign, amount_text):
    """Check and save a new pledge. Return its ID."""
    donor, campaign, amount = check_pledge(donor, campaign, amount_text)
    return database.add_pledge(donor, campaign, amount, date.today().isoformat())


def change_pledge(pledge_id, donor, campaign, amount_text):
    """Check and save changes to a pledge."""
    pledge = database.get_pledge(pledge_id)
    if pledge["status"] == "Cancelled":
        raise ValueError("This pledge is cancelled. Reactivate it before changing it.")
    donor, campaign, amount = check_pledge(donor, campaign, amount_text)
    if amount < pledge["received"]:
        raise ValueError(f"Rs {pledge['received']:,} is already received, so the amount cannot be less.")
    database.update_pledge(pledge_id, donor, campaign, amount)


def cancel_pledge(pledge_id):
    pledge = database.get_pledge(pledge_id)
    if pledge["status"] == "Cancelled":
        raise ValueError("This pledge is already cancelled.")
    if pledge["received"] > 0:
        raise ValueError("This pledge has accepted payments. Cancel those payments first.")
    database.set_pledge_status(pledge_id, "Cancelled")


def reactivate_pledge(pledge_id):
    if database.get_pledge(pledge_id)["status"] != "Cancelled":
        raise ValueError("Only a cancelled pledge can be reactivated.")
    database.set_pledge_status(pledge_id, "Active")


def get_balance(pledge):
    return pledge["amount"] - pledge["received"]


def get_status(pledge):
    """Return the status to show. A fully paid pledge is shown as Completed."""
    if pledge["status"] == "Active" and get_balance(pledge) == 0:
        return "Completed"
    return pledge["status"]


def record_payment(pledge_id, amount_text):
    """Match a payment to a pledge, save it, and return the text to show the user."""
    if pledge_id is None:
        raise ValueError("Choose a pledge first.")
    pledge = database.get_pledge(pledge_id)

    # Rule 1: a cancelled pledge cannot take payments.
    if pledge["status"] == "Cancelled":
        raise ValueError("This pledge is cancelled, so it cannot take payments.")

    amount = check_amount(amount_text)
    balance = get_balance(pledge)
    today = date.today().isoformat()

    # Rule 2: a payment above the balance is kept for review and not counted as received.
    if amount > balance:
        database.add_payment(pledge_id, amount, today, "For review")
        return (
            f"Flagged for review: Rs {amount:,} is above the balance of Rs {balance:,}. "
            "The balance has not changed."
        )

    payment_id = database.add_payment(pledge_id, amount, today, "Accepted")
    return (
        f"Receipt {payment_id}: {pledge['donor']} paid Rs {amount:,} for {pledge['campaign']}. "
        f"Balance left: Rs {balance - amount:,}."
    )
