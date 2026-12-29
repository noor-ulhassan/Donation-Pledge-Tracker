# Proposal

Project ID: 075, Donation Pledge Tracker

- User: the office clerk of a small charity.
- Input: the donor name, campaign and promised amount, then the amount of each payment.
- Action: the app matches a payment to its pledge, checks it and works out the balance.
- Result: a receipt with the balance left, and a chart of promised and received amounts by campaign.

## Two rules that protect the data

1. Rule: a cancelled pledge cannot take payments.
   Test: cancel a pledge, then try to pay Rs 1,000. An error must appear and no payment may be saved.
2. Rule: a payment above the balance is flagged for review and is not counted as received.
   Test: with Rs 6,000 left, enter Rs 7,000. The balance must stay at Rs 6,000.

## Expected result

Ali Raza promises Rs 10,000 and pays Rs 4,000. The app shows a receipt and a balance of Rs 6,000.
