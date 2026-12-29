"""The Record payment screen (T1). The payment action itself belongs in logic.py (T3)."""

from tkinter import ttk

import database


class PaymentScreen(ttk.Frame):
    """Form for choosing a pledge and typing a payment amount."""

    def __init__(self, parent):
        super().__init__(parent, padding=15)

        ttk.Label(self, text="Record payment", font=("Segoe UI", 16)).pack(anchor="w")
        self.build_form()
        ttk.Button(self, text="Save payment", command=self.save_clicked).pack(anchor="w")

        self.message = ttk.Label(self, text="")
        self.message.pack(anchor="w", pady=5)

        self.load_pledges()

    def build_form(self):
        form = ttk.Frame(self)
        form.pack(anchor="w", pady=10)

        ttk.Label(form, text="Pledge").grid(row=0, column=0, sticky="w", pady=3)
        self.pledge_box = ttk.Combobox(form, width=45, state="readonly")
        self.pledge_box.grid(row=0, column=1, padx=10)

        ttk.Label(form, text="Payment amount (Rs)").grid(row=1, column=0, sticky="w", pady=3)
        self.amount_entry = ttk.Entry(form, width=48)
        self.amount_entry.grid(row=1, column=1, padx=10)

    def show_message(self, text):
        self.message.config(text=text)

    def load_pledges(self):
        """Fill the dropdown, and remember the pledge ID behind each line."""
        pledges = database.get_all_pledges()
        self.pledge_ids = [pledge["id"] for pledge in pledges]
        self.pledge_box["values"] = [
            f"{pledge['id']} - {pledge['donor']} ({pledge['campaign']})" for pledge in pledges
        ]

    def selected_id(self):
        """Return the ID of the chosen pledge, or None if nothing is chosen."""
        position = self.pledge_box.current()  # -1 means nothing is chosen
        return self.pledge_ids[position] if position >= 0 else None

    def save_clicked(self):
        # TODO: send these two values to logic.py and show the result.
        pledge_id = self.selected_id()
        amount_text = self.amount_entry.get()
        self.show_message(f"Not saved yet. Pledge ID: {pledge_id}, amount typed: {amount_text}")
