# Donation Pledge Tracker

Project 075, Advance Programming Lab final term project. A Windows desktop app that records
donation pledges, matches payments to them and reports promised and received amounts by campaign.

## Install

Run `DonationPledgeTrackerSetup.exe`, follow the steps and open the app from the shortcut.
Python is not needed. Records are saved in `%LOCALAPPDATA%\DonationPledgeTracker`.

## Run from the source code (Windows, Python 3.14)

    py -3.14 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe app\main.py

## Run the tests

    .\.venv\Scripts\python.exe -m unittest discover tests

## Rebuild the setup file

Install Inno Setup 6, then run:

    powershell -ExecutionPolicy Bypass -File installer\build.ps1

The setup file is saved in `dist`.

## Files

- `app` - the program
- `assets` - the icon
- `sample_data` - fictional pledges and payments
- `tests` - automatic tests
- `installer` - build scripts
- `docs` - proposal, report, test table and slides
- `practice` - small learning examples, not part of the app
