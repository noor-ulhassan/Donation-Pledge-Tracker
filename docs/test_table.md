# Test table

Each test starts with one pledge: Ali Raza, Winter Relief, Rs 10,000, with nothing paid.
The tests are in `tests/test_app.py`. Results are from the run on 2026-12-29.

| No. | Test | Action | Expected result | Actual result | Pass or fail |
|---|---|---|---|---|---|
| 1 | Normal payment | Pay Rs 4,000 | Receipt appears. Balance is Rs 6,000 | Receipt appeared. Balance was Rs 6,000 | Pass |
| 2 | Exact limit | Pay Rs 10,000 | Payment is accepted. Balance is 0 and status is Completed | Accepted. Balance was 0 and status was Completed | Pass |
| 3 | Invalid input | Enter a blank amount, abc, -1, 0, 10.5 and 999999999999 | Each one is refused. No payment is saved | All six were refused. No payment was saved | Pass |
| 4 | Business rule | Cancel the pledge, then pay Rs 1,000 | Payment is refused. No payment is saved | Refused. No payment was saved | Pass |
| 5 | Overpayment | Pay Rs 4,000, then Rs 7,000 | The second payment is marked For review. Balance stays Rs 6,000 | Marked For review. Balance stayed Rs 6,000 | Pass |
| 6 | Report check | Pay Rs 1,000 and Rs 3,000, then filter to Winter Relief | Received is Rs 4,000 in the report and CSV. Median payment is Rs 2,000 | Rs 4,000 in both. Median was Rs 2,000 | Pass |

Restart check: records were added, the app was closed and opened again, and the records were still there. Pass.

## One fix and its retest

- What was wrong: a pledge with a blank donor name was saved.
- What changed: `check_pledge` in `logic.py` now checks every field before saving.
- Retest result: the app shows "Enter the donor name." and saves nothing. Pass.

## Installer check on a second computer

| Step | Result |
|---|---|
| Install from the setup file | Not done yet |
| Open from the shortcut | Not done yet |
| Save a record, close, reopen | Not done yet |
