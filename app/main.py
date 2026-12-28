"""Starts the Donation Pledge Tracker."""

import tkinter as tk


def main():
    window = tk.Tk()
    window.title("Donation Pledge Tracker")
    window.geometry("800x500")

    welcome = tk.Label(window, text="Welcome to Donation Pledge Tracker", font=("Segoe UI", 16))
    welcome.pack(pady=40)

    window.mainloop()


if __name__ == "__main__":
    main()
