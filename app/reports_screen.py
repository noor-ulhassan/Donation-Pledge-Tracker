"""The Reports screen (T1). The calculations and chart belong in reports.py (T5, T6)."""

from tkinter import ttk


class ReportsScreen(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=15)
        ttk.Label(self, text="Reports", font=("Segoe UI", 16)).pack(anchor="w")
        ttk.Label(self, text="This screen is not built yet.").pack(anchor="w", pady=10)
