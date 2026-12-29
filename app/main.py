"""Starts the app: a menu at the top and one screen below it."""

import os
import tkinter as tk
from tkinter import messagebox, ttk

import database
import sample
from payment_screen import PaymentScreen
from pledges_screen import PledgesScreen
from reports_screen import ReportsScreen


def show(Screen):
    """Remove the old screen and open the new one."""
    for old_screen in content.winfo_children():
        old_screen.destroy()
    Screen(content).pack(fill="both", expand=True)


def open_pledges():
    show(PledgesScreen)


def open_payment():
    show(PaymentScreen)


def open_reports():
    show(ReportsScreen)


def load_sample():
    try:
        sample.load()
        open_pledges()
    except ValueError as error:
        messagebox.showerror("Not loaded", error)


database.create_tables()

window = tk.Tk()
window.title("Donation Pledge Tracker")
window.geometry("900x620+50+20")
window.iconbitmap(os.path.join(sample.PROJECT_FOLDER, "assets", "icon.ico"))

menu = ttk.Frame(window, padding=10)
menu.pack(fill="x")
content = ttk.Frame(window, padding=10)
content.pack(fill="both", expand=True)

ttk.Button(menu, text="Pledges", command=open_pledges).pack(side="left")
ttk.Button(menu, text="Record payment", command=open_payment).pack(side="left")
ttk.Button(menu, text="Reports", command=open_reports).pack(side="left")
ttk.Button(menu, text="Load sample data", command=load_sample).pack(side="right")

open_pledges()
window.mainloop()
