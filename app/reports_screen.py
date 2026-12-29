"""The Reports screen (T1). The calculations and chart are in reports.py (T5, T6)."""

from tkinter import filedialog, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import database
import reports


class ReportsScreen(ttk.Frame):
    """Campaign filter, totals, chart and CSV export."""

    def __init__(self, parent):
        super().__init__(parent, padding=15)

        ttk.Label(self, text="Reports", font=("Segoe UI", 16)).pack(anchor="w")
        self.build_controls()

        self.totals = ttk.Label(self, text="", font=("Segoe UI", 11))
        self.totals.pack(anchor="w", pady=5)
        self.message = ttk.Label(self, text="", wraplength=800)
        self.message.pack(anchor="w")

        self.figure = Figure(figsize=(7, 4), layout="constrained")
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, pady=(5, 0))

        self.refresh()

    def build_controls(self):
        controls = ttk.Frame(self)
        controls.pack(anchor="w", pady=10)
        ttk.Label(controls, text="Campaign").pack(side="left")
        self.campaign_box = ttk.Combobox(controls, width=30, state="readonly")
        self.campaign_box["values"] = [reports.ALL_CAMPAIGNS] + database.get_campaigns()
        self.campaign_box.current(0)
        self.campaign_box.bind("<<ComboboxSelected>>", self.campaign_chosen)
        self.campaign_box.pack(side="left", padx=10)
        ttk.Button(controls, text="Export CSV", command=self.export_clicked).pack(side="left")

    def refresh(self):
        """Work out the report for the chosen campaign and show it."""
        campaign = self.campaign_box.get()
        self.summary = reports.get_summary(campaign)
        self.totals.config(
            text=f"Promised Rs {self.summary['promised'].sum():,}     "
            f"Received Rs {self.summary['received'].sum():,}     "
            f"Balance Rs {self.summary['balance'].sum():,}     "
            f"Median payment Rs {reports.get_median_payment(campaign):,.0f}"
        )
        reports.draw_chart(self.figure, self.summary)
        self.canvas.draw()

    def campaign_chosen(self, event):
        self.message.config(text="")
        self.refresh()

    def export_clicked(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV file", "*.csv")], initialfile="pledge_report.csv"
        )
        if file_path == "":  # the user closed the dialog
            return
        try:
            reports.export_csv(self.summary, file_path)
        except OSError:
            self.message.config(text="The file could not be saved. Close it if it is open, then try again.", foreground="red")
            return
        self.message.config(text=f"Report saved to {file_path}", foreground="black")
