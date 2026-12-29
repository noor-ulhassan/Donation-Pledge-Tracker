"""The Record payment screen."""

import tkinter as tk
from tkinter import messagebox, ttk

import database
import logic
from table import fill_table, get_selected_id, make_table


class PaymentScreen(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.pledge = tk.StringVar()
        self.amount = tk.StringVar()

        form = ttk.Frame(self)
        form.pack(anchor="w", pady=10)
        ttk.Label(form, text="Pledge").grid(row=0, column=0, sticky="w")
        self.pledge_box = ttk.Combobox(form, textvariable=self.pledge, width=60, state="readonly")
        self.pledge_box.grid(row=0, column=1, padx=10, pady=3)
        ttk.Label(form, text="Payment amount (Rs)").grid(row=1, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.amount, width=63).grid(row=1, column=1, padx=10, pady=3)

        buttons = ttk.Frame(self)
        buttons.pack(anchor="w")
        ttk.Button(buttons, text="Save payment", command=self.save).pack(side="left")
        ttk.Button(buttons, text="Cancel payment", command=self.cancel).pack(side="left")

        self.table = make_table(self, ["ID", "Donor", "Campaign", "Amount", "Date", "Status"])
        self.refresh()

    def refresh(self):
        """Clear the boxes, then show the latest pledges and payments."""
        self.pledge.set("")
        self.amount.set("")

        choices = []
        for p in database.get_pledges():
            choices.append(f"{p['id']} - {p['donor']}, {p['campaign']}, balance {p['balance']}, {p['status']}")
        self.pledge_box["values"] = choices

        rows = []
        for p in database.get_payments():
            rows.append([p["id"], p["donor"], p["campaign"], p["amount"], p["payment_date"], p["status"]])
        fill_table(self.table, rows)

    def save(self):
        try:
            if self.pledge.get() == "":
                raise ValueError("Choose a pledge first.")
            pledge_id = int(self.pledge.get().split(" - ")[0])  # "3 - Ali Raza, ..." gives 3
            message = logic.record_payment(pledge_id, self.amount.get())
            self.refresh()
            messagebox.showinfo("Payment", message)
        except ValueError as error:
            messagebox.showerror("Not saved", error)

    def cancel(self):
        try:
            payment_id = get_selected_id(self.table)
            if messagebox.askyesno("Cancel payment", "Cancel this payment?"):
                database.cancel_payment(payment_id)
                self.refresh()
        except ValueError as error:
            messagebox.showerror("Not cancelled", error)
