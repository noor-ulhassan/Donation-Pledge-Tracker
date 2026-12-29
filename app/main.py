"""Starts the Donation Pledge Tracker."""

import database
from ui import MainWindow


def main():
    database.create_tables()
    window = MainWindow()
    window.mainloop()


if __name__ == "__main__":
    main()
