"""A small popup window for renaming/re-filing a file into the
'Address - Contact - Description' convention. Shows the file's current
name and prefills the fields with its current Address/Contact/Description
so the user only has to change what they want to change."""

import os
import tkinter as tk
from tkinter import ttk, messagebox


class RenameDialog(tk.Toplevel):
    """
    Args:
        parent: the window this dialog belongs to.
        current_path: full path of the file being renamed (shown as-is,
            and used to prefill the fields below).
        current_address: the address (folder name) the file currently
            lives in.
        current_contact: the file's current parsed Contact ('N/A' if none).
        current_description: the file's current parsed Description ('N/A' if none).
        on_submit: callback(address, contact, description) - called
            once the user clicks "Rename" with a non-empty address.
    """

    def __init__(self, parent, current_path, current_address, current_contact,
                 current_description, on_submit):
        super().__init__(parent)
        self.on_submit = on_submit

        self.title("Rename File")
        self.resizable(False, False)
        self.transient(parent)

        frame = ttk.Frame(self, padding=16)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Current file name:").grid(row=0, column=0, columnspan=2, sticky="w")
        ttk.Label(frame, text=os.path.basename(current_path), foreground="#666666",
                  wraplength=380, justify="left").grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 14))

        ttk.Label(frame, text="Address:").grid(row=2, column=0, sticky="w", pady=(0, 8))
        self.address_var = tk.StringVar(value=current_address)
        address_entry = ttk.Entry(frame, textvariable=self.address_var, width=40)
        address_entry.grid(row=2, column=1, pady=(0, 8), padx=(8, 0))

        ttk.Label(frame, text="Contact Name:").grid(row=3, column=0, sticky="w", pady=(0, 8))
        self.contact_var = tk.StringVar(value="" if current_contact == "N/A" else current_contact)
        contact_entry = ttk.Entry(frame, textvariable=self.contact_var, width=40)
        contact_entry.grid(row=3, column=1, pady=(0, 8), padx=(8, 0))

        ttk.Label(frame, text="Work Type:").grid(row=4, column=0, sticky="w")
        self.description_var = tk.StringVar(value="" if current_description == "N/A" else current_description)
        description_entry = ttk.Entry(frame, textvariable=self.description_var, width=40)
        description_entry.grid(row=4, column=1, padx=(8, 0))

        ttk.Label(frame, text="(leave a field blank to save it as \"N-A\")",
                  foreground="#666666").grid(row=5, column=0, columnspan=2, sticky="w", pady=(4, 10))

        ttk.Label(frame, text="Changing the Address moves this file into that address's folder.",
                  foreground="#666666", wraplength=380, justify="left").grid(
            row=6, column=0, columnspan=2, sticky="w", pady=(0, 14))

        button_row = ttk.Frame(frame)
        button_row.grid(row=7, column=0, columnspan=2, sticky="e")
        ttk.Button(button_row, text="Cancel", command=self.destroy).pack(side="right", padx=(6, 0))
        ttk.Button(button_row, text="Rename", command=self._submit).pack(side="right")

        self.bind("<Return>", lambda e: self._submit())
        self.bind("<Escape>", lambda e: self.destroy())

        address_entry.focus_set()
        address_entry.select_range(0, tk.END)
        self.grab_set()  # make it modal

    def _submit(self):
        address = self.address_var.get().strip()
        contact = self.contact_var.get().strip()
        description = self.description_var.get().strip()
        if not address:
            messagebox.showwarning("Address required", "Please enter an address.", parent=self)
            return
        self.destroy()
        self.on_submit(address, contact, description)