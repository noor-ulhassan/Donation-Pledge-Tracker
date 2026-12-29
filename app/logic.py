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
    donor, campaign, amount = check_pledge(donor, campaign, amount_text)
    database.update_pledge(pledge_id, donor, campaign, amount)
