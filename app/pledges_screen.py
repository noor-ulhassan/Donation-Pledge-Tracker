"""The Pledges screen: add, find, change, cancel and reactivate pledges."""

import tkinter as tk
from tkinter import messagebox, ttk

import database
import logic
from table import fill_table, get_selected_id, make_table


class PledgesScreen(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.donor = tk.StringVar()
        self.campaign = tk.StringVar()
        self.amount = tk.StringVar()

        form = ttk.Frame(self)
        form.pack(anchor="w", pady=10)
        ttk.Label(form, text="Donor name").grid(row=0, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.donor, width=40).grid(row=0, column=1, padx=10, pady=3)
        ttk.Label(form, text="Campaign").grid(row=1, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.campaign, width=40).grid(row=1, column=1, padx=10, pady=3)
        ttk.Label(form, text="Amount promised (Rs)").grid(row=2, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.amount, width=40).grid(row=2, column=1, padx=10, pady=3)

        buttons = ttk.Frame(self)
        buttons.pack(anchor="w")
        ttk.Button(buttons, text="Add pledge", command=self.add).pack(side="left")
        ttk.Button(buttons, text="Find donor", command=self.find).pack(side="left")
        ttk.Button(buttons, text="Show all", command=self.show_all).pack(side="left")
        ttk.Button(buttons, text="Save changes", command=self.change).pack(side="left")
        ttk.Button(buttons, text="Cancel pledge", command=self.cancel).pack(side="left")
        ttk.Button(buttons, text="Reactivate", command=self.reactivate).pack(side="left")

        self.table = make_table(
            self, ["ID", "Donor", "Campaign", "Promised", "Received", "Balance", "Date", "Status"]
        )
        self.table.bind("<<TreeviewSelect>>", self.row_clicked)
        self.show_all()

    def show_pledges(self, pledges):
        fill_table(self.table, [
            (p["id"], p["donor"], p["campaign"], p["amount"], p["received"], p["balance"],
             p["pledge_date"], p["status"])
            for p in pledges
        ])

    def show_all(self):
        """Clear the boxes and show every pledge."""
        self.donor.set("")
        self.campaign.set("")
        self.amount.set("")
        self.show_pledges(database.get_pledges())

    def row_clicked(self, event):
        """Copy the clicked pledge into the boxes, ready to change."""
        if self.table.selection():
            pledge = database.get_pledge(get_selected_id(self.table))
            self.donor.set(pledge["donor"])
            self.campaign.set(pledge["campaign"])
            self.amount.set(pledge["amount"])

    def add(self):
        try:
            logic.add_pledge(self.donor.get(), self.campaign.get(), self.amount.get())
            self.show_all()
            messagebox.showinfo("Saved", "The pledge is saved.")
        except ValueError as error:
            messagebox.showerror("Not saved", error)

    def find(self):
        if self.donor.get().strip() == "":
            messagebox.showerror("Find donor", "Type a donor name first.")
        else:
            self.show_pledges(database.get_pledges(self.donor.get().strip()))

    def change(self):
        try:
            pledge_id = get_selected_id(self.table)
            logic.change_pledge(pledge_id, self.donor.get(), self.campaign.get(), self.amount.get())
            self.show_all()
            messagebox.showinfo("Saved", "The changes are saved.")
        except ValueError as error:
            messagebox.showerror("Not saved", error)

    def cancel(self):
        try:
            pledge_id = get_selected_id(self.table)
            if messagebox.askyesno("Cancel pledge", "Cancel this pledge?"):
                logic.cancel_pledge(pledge_id)
                self.show_all()
        except ValueError as error:
            messagebox.showerror("Not cancelled", error)

    def reactivate(self):
        try:
            database.set_pledge_status(get_selected_id(self.table), "Active")
            self.show_all()
        except ValueError as error:
            messagebox.showerror("Not reactivated", error)
