"""The Pledges screen: add, find, edit and cancel pledges (T1, T2)."""

from tkinter import messagebox, ttk

import database
import logic


class PledgesScreen(ttk.Frame):
    """Form, buttons and table for pledges."""

    def __init__(self, parent):
        super().__init__(parent, padding=15)

        ttk.Label(self, text="Pledges", font=("Segoe UI", 16)).pack(anchor="w")
        self.build_form()
        self.build_buttons()

        self.message = ttk.Label(self, text="")
        self.message.pack(anchor="w", pady=5)

        self.build_table()
        self.refresh()

    def build_form(self):
        form = ttk.Frame(self)
        form.pack(anchor="w", pady=10)

        ttk.Label(form, text="Donor name").grid(row=0, column=0, sticky="w", pady=3)
        self.donor_entry = ttk.Entry(form, width=35)
        self.donor_entry.grid(row=0, column=1, padx=10)

        ttk.Label(form, text="Campaign").grid(row=1, column=0, sticky="w", pady=3)
        self.campaign_box = ttk.Combobox(form, width=32)  # choose a saved campaign or type a new one
        self.campaign_box.grid(row=1, column=1, padx=10)

        ttk.Label(form, text="Amount promised (Rs)").grid(row=2, column=0, sticky="w", pady=3)
        self.amount_entry = ttk.Entry(form, width=35)
        self.amount_entry.grid(row=2, column=1, padx=10)

    def build_buttons(self):
        buttons = ttk.Frame(self)
        buttons.pack(anchor="w")
        ttk.Button(buttons, text="Add pledge", command=self.add_clicked).pack(side="left", padx=(0, 5))
        ttk.Button(buttons, text="Find donor", command=self.find_clicked).pack(side="left", padx=5)
        ttk.Button(buttons, text="Show all", command=self.show_all_clicked).pack(side="left", padx=5)
        ttk.Button(buttons, text="Save changes", command=self.edit_clicked).pack(side="left", padx=5)
        ttk.Button(buttons, text="Cancel pledge", command=self.cancel_clicked).pack(side="left", padx=5)
        ttk.Button(buttons, text="Reactivate", command=self.reactivate_clicked).pack(side="left", padx=5)

    def build_table(self):
        headings = {
            "id": "ID",
            "donor": "Donor",
            "campaign": "Campaign",
            "amount": "Promised (Rs)",
            "received": "Received (Rs)",
            "balance": "Balance (Rs)",
            "date": "Date",
            "status": "Status",
        }
        self.table = ttk.Treeview(self, columns=list(headings), show="headings", selectmode="browse")
        for column, heading in headings.items():
            self.table.heading(column, text=heading, anchor="w")
            self.table.column(column, width=105)
        self.table.column("id", width=50, stretch=False)
        self.table.bind("<<TreeviewSelect>>", self.row_selected)
        self.table.pack(fill="both", expand=True, pady=(5, 0))

    def show_message(self, text):
        self.message.config(text=text, foreground="black")

    def show_error(self, text):
        self.message.config(text=text, foreground="red")

    def show_rows(self, pledges):
        """Empty the table and fill it with the given pledges."""
        self.table.delete(*self.table.get_children())
        for pledge in pledges:
            self.table.insert(
                "",
                "end",
                iid=pledge["id"],
                values=(
                    pledge["id"],
                    pledge["donor"],
                    pledge["campaign"],
                    f"{pledge['amount']:,}",
                    f"{pledge['received']:,}",
                    f"{logic.get_balance(pledge):,}",
                    pledge["pledge_date"],
                    logic.get_status(pledge),
                ),
            )

    def fill_form(self, donor="", campaign="", amount=""):
        """Put values in the three boxes. With no values, this clears them."""
        boxes = (self.donor_entry, self.campaign_box, self.amount_entry)
        for box, value in zip(boxes, (donor, campaign, amount)):
            box.delete(0, "end")
            box.insert(0, value)

    def read_form(self):
        return self.donor_entry.get(), self.campaign_box.get(), self.amount_entry.get()

    def selected_id(self):
        """Return the ID of the selected row, or None if no row is selected."""
        selection = self.table.selection()
        return int(selection[0]) if selection else None

    def refresh(self):
        self.fill_form()
        self.campaign_box["values"] = database.get_campaigns()
        self.show_rows(database.get_all_pledges())

    # Each method below runs when the user clicks a button or a table row.

    def row_selected(self, event):
        pledge_id = self.selected_id()
        if pledge_id is not None:
            pledge = database.get_pledge(pledge_id)
            self.fill_form(pledge["donor"], pledge["campaign"], pledge["amount"])

    def add_clicked(self):
        try:
            pledge_id = logic.save_pledge(*self.read_form())
        except ValueError as error:
            self.show_error(error)
            return
        self.refresh()
        self.show_message(f"Pledge {pledge_id} saved.")

    def find_clicked(self):
        donor = self.donor_entry.get().strip()
        if donor == "":
            self.show_error("Type a donor name first. To see every pledge, click Show all.")
            return
        pledges = database.find_pledges(donor)
        self.show_rows(pledges)
        self.show_message(f"Pledges found for '{donor}': {len(pledges)}")

    def show_all_clicked(self):
        self.refresh()
        self.show_message("")

    def edit_clicked(self):
        pledge_id = self.selected_id()
        if pledge_id is None:
            self.show_error("Select a pledge in the table first.")
            return
        try:
            logic.change_pledge(pledge_id, *self.read_form())
        except ValueError as error:
            self.show_error(error)
            return
        self.refresh()
        self.show_message(f"Pledge {pledge_id} updated.")

    def cancel_clicked(self):
        pledge_id = self.selected_id()
        if pledge_id is None:
            self.show_error("Select a pledge in the table first.")
            return
        if messagebox.askyesno("Cancel pledge", f"Cancel pledge {pledge_id}?"):
            try:
                logic.cancel_pledge(pledge_id)
            except ValueError as error:
                self.show_error(error)
                return
            self.refresh()
            self.show_message(f"Pledge {pledge_id} cancelled.")

    def reactivate_clicked(self):
        pledge_id = self.selected_id()
        if pledge_id is None:
            self.show_error("Select a pledge in the table first.")
            return
        try:
            logic.reactivate_pledge(pledge_id)
        except ValueError as error:
            self.show_error(error)
            return
        self.refresh()
        self.show_message(f"Pledge {pledge_id} is active again.")
