"""The Reports screen: campaign filter, totals, chart and CSV export."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import database
import reports


class ReportsScreen(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.campaign = tk.StringVar(value="All")

        campaigns = []
        for pledge in database.get_pledges():
            if pledge["campaign"] not in campaigns:
                campaigns.append(pledge["campaign"])
        campaigns.sort()

        top = ttk.Frame(self)
        top.pack(anchor="w", pady=10)
        ttk.Label(top, text="Campaign").pack(side="left")
        box = ttk.Combobox(top, textvariable=self.campaign, values=["All"] + campaigns, state="readonly")
        box.bind("<<ComboboxSelected>>", self.refresh)
        box.pack(side="left", padx=10)
        ttk.Button(top, text="Export CSV", command=self.export).pack(side="left")

        self.totals = ttk.Label(self)
        self.totals.pack(anchor="w")
        self.figure = Figure(layout="constrained")
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, pady=10)
        self.refresh()

    def refresh(self, event=None):
        """Show the totals and the chart for the chosen campaign."""
        self.summary = reports.get_summary(self.campaign.get())
        median = reports.get_median_payment(self.campaign.get())
        promised = self.summary["amount"].sum()
        received = self.summary["received"].sum()
        balance = self.summary["balance"].sum()
        self.totals["text"] = (
            f"Promised: Rs {promised:,}    Received: Rs {received:,}    "
            f"Balance: Rs {balance:,}    Median payment: Rs {median:,.0f}"
        )
        reports.draw_chart(self.figure, self.summary)
        self.canvas.draw()

    def export(self):
        path = filedialog.asksaveasfilename(initialfile="report.csv", defaultextension=".csv")
        if path:
            try:
                self.summary.to_csv(path)
                messagebox.showinfo("Export", "The report is saved.")
            except OSError:
                messagebox.showerror("Export", "Close the file if it is open, then try again.")
