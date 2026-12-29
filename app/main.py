"""Starts the app: a menu at the top and one screen below it."""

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


def load_sample():
    try:
        sample.load()
        show(PledgesScreen)
    except ValueError as error:
        messagebox.showerror("Not loaded", error)


database.create_tables()

window = tk.Tk()
window.title("Donation Pledge Tracker")
window.geometry("900x620+50+20")
window.iconbitmap(sample.PROJECT_FOLDER / "assets" / "icon.ico")

menu = ttk.Frame(window, padding=10)
menu.pack(fill="x")
content = ttk.Frame(window, padding=10)
content.pack(fill="both", expand=True)

ttk.Button(menu, text="Pledges", command=lambda: show(PledgesScreen)).pack(side="left")
ttk.Button(menu, text="Record payment", command=lambda: show(PaymentScreen)).pack(side="left")
ttk.Button(menu, text="Reports", command=lambda: show(ReportsScreen)).pack(side="left")
ttk.Button(menu, text="Load sample data", command=load_sample).pack(side="right")

show(PledgesScreen)
window.mainloop()
