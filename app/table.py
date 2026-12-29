"""A table used by the Pledges and Record payment screens."""

from tkinter import ttk


def make_table(parent, headings):
    table = ttk.Treeview(parent, columns=headings, show="headings")
    for heading in headings:
        table.heading(heading, text=heading, anchor="w")
        table.column(heading, width=100)
    table.pack(fill="both", expand=True, pady=10)
    return table


def fill_table(table, rows):
    """Replace all rows. The first value of each row is its ID."""
    for old_row in table.get_children():
        table.delete(old_row)
    for row in rows:
        table.insert("", "end", iid=row[0], values=row)


def get_selected_id(table):
    if not table.selection():
        raise ValueError("Click a row in the table first.")
    return int(table.selection()[0])
