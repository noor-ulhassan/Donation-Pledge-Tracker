"""The Record payment screen (T1). The payment action itself is in logic.py (T3)."""

from tkinter import messagebox, ttk

import database
import logic


class PaymentScreen(ttk.Frame):
    """Form for recording a payment, and a table of payments."""

    def __init__(self, parent):
        super().__init__(parent, padding=15)

        ttk.Label(self, text="Record payment", font=("Segoe UI", 16)).pack(anchor="w")
        self.build_form()
        self.build_buttons()

        self.message = ttk.Label(self, text="", wraplength=800)
        self.message.pack(anchor="w", pady=5)

        self.build_table()
        self.load_pledges()
        self.show_payments()

    def build_form(self):
        form = ttk.Frame(self)
        form.pack(anchor="w", pady=10)

        ttk.Label(form, text="Pledge").grid(row=0, column=0, sticky="w", pady=3)
        self.pledge_box = ttk.Combobox(form, width=50, state="readonly")
        self.pledge_box.bind("<<ComboboxSelected>>", self.pledge_chosen)
        self.pledge_box.grid(row=0, column=1, padx=10)

        ttk.Label(form, text="Payment amount (Rs)").grid(row=1, column=0, sticky="w", pady=3)
        self.amount_entry = ttk.Entry(form, width=53)
        self.amount_entry.grid(row=1, column=1, padx=10)

        self.pledge_details = ttk.Label(form, text="Choose a pledge to see its balance.")
        self.pledge_details.grid(row=2, column=1, sticky="w", padx=10, pady=3)

    def build_buttons(self):
        buttons = ttk.Frame(self)
        buttons.pack(anchor="w")
        ttk.Button(buttons, text="Save payment", command=self.save_clicked).pack(side="left", padx=(0, 5))
        ttk.Button(buttons, text="Cancel payment", command=self.cancel_clicked).pack(side="left", padx=5)

    def build_table(self):
        headings = {
            "id": "ID",
            "donor": "Donor",
            "campaign": "Campaign",
            "amount": "Amount (Rs)",
            "date": "Date",
            "status": "Status",
        }
        self.table = ttk.Treeview(self, columns=list(headings), show="headings", selectmode="browse")
        for column, heading in headings.items():
            self.table.heading(column, text=heading, anchor="w")
            self.table.column(column, width=120)
        self.table.column("id", width=50, stretch=False)
        self.table.pack(fill="both", expand=True, pady=(5, 0))

    def show_message(self, text):
        self.message.config(text=text, foreground="black")

    def show_error(self, text):
        self.message.config(text=text, foreground="red")

    def load_pledges(self):
        """Fill the dropdown, and remember the pledge ID behind each line."""
        pledges = database.get_all_pledges()
        self.pledge_ids = [pledge["id"] for pledge in pledges]
        self.pledge_box["values"] = [
            f"{pledge['id']} - {pledge['donor']} ({pledge['campaign']})" for pledge in pledges
        ]

    def selected_pledge_id(self):
        """Return the ID of the chosen pledge, or None if nothing is chosen."""
        position = self.pledge_box.current()  # -1 means nothing is chosen
        return self.pledge_ids[position] if position >= 0 else None

    def show_pledge_details(self):
        pledge = database.get_pledge(self.selected_pledge_id())
        self.pledge_details.config(
            text=f"Promised Rs {pledge['amount']:,}, received Rs {pledge['received']:,}, "
            f"balance Rs {logic.get_balance(pledge):,} ({logic.get_status(pledge)})"
        )

    def show_payments(self):
        """Show the chosen pledge's payments, or every payment if none is chosen."""
        pledge_id = self.selected_pledge_id()
        self.table.delete(*self.table.get_children())
        for payment in database.get_all_payments():
            if pledge_id is None or payment["pledge_id"] == pledge_id:
                self.table.insert(
                    "",
                    "end",
                    iid=payment["id"],
                    values=(
                        payment["id"],
                        payment["donor"],
                        payment["campaign"],
                        f"{payment['amount']:,}",
                        payment["payment_date"],
                        payment["status"],
                    ),
                )

    # Each method below runs when the user chooses a pledge or clicks a button.

    def pledge_chosen(self, event):
        self.show_message("")
        self.show_pledge_details()
        self.show_payments()

    def save_clicked(self):
        try:
            result = logic.record_payment(self.selected_pledge_id(), self.amount_entry.get())
        except ValueError as error:
            self.show_error(error)
            return
        self.amount_entry.delete(0, "end")
        self.show_pledge_details()
        self.show_payments()
        self.show_message(result)

    def cancel_clicked(self):
        selection = self.table.selection()
        if not selection:
            self.show_error("Select a payment in the table first.")
            return
        payment_id = int(selection[0])
        if messagebox.askyesno("Cancel payment", f"Cancel payment {payment_id}?"):
            database.cancel_payment(payment_id)
            if self.selected_pledge_id() is not None:
                self.show_pledge_details()
            self.show_payments()
            self.show_message(f"Payment {payment_id} cancelled.")
