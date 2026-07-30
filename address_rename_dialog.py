"""Popup for renaming an address folder."""

import tkinter as tk
from tkinter import ttk, messagebox


class AddressRenameDialog(tk.Toplevel):
    """
    Args:
        parent: the window this dialog belongs to.
        current_name: the address's current folder name (shown, and
            used to prefill the field).
        on_submit: callback(new_name) - called once the user clicks
            "Rename" with a non-empty name.
    """

    def __init__(self, parent, current_name, on_submit):
        super().__init__(parent)
        self.on_submit = on_submit

        self.title("Rename Address")
        self.resizable(False, False)
        self.transient(parent)

        frame = ttk.Frame(self, padding=16)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Current address:").grid(row=0, column=0, sticky="w")
        ttk.Label(frame, text=current_name, foreground="#666666").grid(
            row=1, column=0, sticky="w", pady=(0, 14))

        ttk.Label(frame, text="New Address:").grid(row=2, column=0, sticky="w", pady=(0, 8))
        self.name_var = tk.StringVar(value=current_name)
        name_entry = ttk.Entry(frame, textvariable=self.name_var, width=40)
        name_entry.grid(row=2, column=1, pady=(0, 8), padx=(8, 0))

        ttk.Label(
            frame,
            text="All files inside will be renamed to match - their\nContact and Work Type stay the same.",
            foreground="#666666", justify="left",
        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(4, 14))

        button_row = ttk.Frame(frame)
        button_row.grid(row=4, column=0, columnspan=2, sticky="e")
        ttk.Button(button_row, text="Cancel", command=self.destroy).pack(side="right", padx=(6, 0))
        ttk.Button(button_row, text="Rename", command=self._submit).pack(side="right")

        self.bind("<Return>", lambda e: self._submit())
        self.bind("<Escape>", lambda e: self.destroy())

        name_entry.focus_set()
        name_entry.select_range(0, tk.END)
        self.grab_set()  # make it modal

    def _submit(self):
        new_name = self.name_var.get().strip()
        if not new_name:
            messagebox.showwarning("Address required", "Please enter an address name.", parent=self)
            return
        self.destroy()
        self.on_submit(new_name)