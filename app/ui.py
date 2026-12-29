"""The main window: a menu that switches between the three screens (T1)."""

import tkinter as tk
from tkinter import ttk

from payment_screen import PaymentScreen
from pledges_screen import PledgesScreen
from reports_screen import ReportsScreen


class MainWindow(tk.Tk):
    """The app window: a menu at the top and one screen below it."""

    def __init__(self):
        super().__init__()
        self.title("Donation Pledge Tracker")
        self.geometry("800x500")
        self.minsize(700, 400)

        menu = ttk.Frame(self, padding=10)
        menu.pack(fill="x")
        ttk.Button(menu, text="Pledges", command=self.show_pledges).pack(side="left", padx=5)
        ttk.Button(menu, text="Record payment", command=self.show_payment).pack(side="left", padx=5)
        ttk.Button(menu, text="Reports", command=self.show_reports).pack(side="left", padx=5)

        self.screen = None
        self.show_pledges()

    def show_screen(self, new_screen):
        """Remove the old screen and show the new one."""
        if self.screen is not None:
            self.screen.destroy()
        self.screen = new_screen
        self.screen.pack(fill="both", expand=True)

    def show_pledges(self):
        self.show_screen(PledgesScreen(self))

    def show_payment(self):
        self.show_screen(PaymentScreen(self))

    def show_reports(self):
        self.show_screen(ReportsScreen(self))
