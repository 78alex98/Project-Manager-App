"""A small popup shown while importing documents, for any file whose
name doesn't already match the 'Address - Contact - Description'
convention. Prefilled with a best-effort guess parsed from the name."""

import os
import tkinter as tk
from tkinter import ttk, messagebox


class ImportDialog(tk.Toplevel):
    """
    Args:
        parent: the window this dialog belongs to.
        current_path: full path of the file being imported.
        guess_address / guess_contact / guess_description: best-effort
            values parsed from the file's current name, to prefill the
            fields with (may be blank).
        on_submit: callback(address, contact, description) - called if
            the user fills in a valid Address and clicks "Organize File".
        on_skip: callback() - called if the user clicks "Skip This File"
            (or closes the window), leaving that file untouched.
    """

    def __init__(self, parent, current_path, guess_address, guess_contact,
                 guess_description, on_submit, on_skip):
        super().__init__(parent)
        self.on_submit = on_submit
        self.on_skip = on_skip
        self._resolved = False

        self.title("Organize Document")
        self.resizable(False, False)
        self.transient(parent)

        frame = ttk.Frame(self, padding=16)
        frame.pack(fill="both", expand=True)

        ttk.Label(
            frame,
            text="This file's name doesn't match the Address - Contact - Description pattern:",
            wraplength=380, justify="left",
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 6))
        ttk.Label(frame, text=os.path.basename(current_path), foreground="#666666",
                  wraplength=380, justify="left").grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 14))

        ttk.Label(frame, text="Address:").grid(row=2, column=0, sticky="w", pady=(0, 8))
        self.address_var = tk.StringVar(value=guess_address)
        address_entry = ttk.Entry(frame, textvariable=self.address_var, width=40)
        address_entry.grid(row=2, column=1, pady=(0, 8), padx=(8, 0))

        ttk.Label(frame, text="Contact Name:").grid(row=3, column=0, sticky="w", pady=(0, 8))
        self.contact_var = tk.StringVar(value=guess_contact)
        contact_entry = ttk.Entry(frame, textvariable=self.contact_var, width=40)
        contact_entry.grid(row=3, column=1, pady=(0, 8), padx=(8, 0))

        ttk.Label(frame, text="Work Type:").grid(row=4, column=0, sticky="w")
        self.description_var = tk.StringVar(value=guess_description)
        description_entry = ttk.Entry(frame, textvariable=self.description_var, width=40)
        description_entry.grid(row=4, column=1, padx=(8, 0))

        ttk.Label(frame, text="(leave a field blank to save it as \"N-A\")",
                  foreground="#666666").grid(row=5, column=0, columnspan=2, sticky="w", pady=(4, 14))

        button_row = ttk.Frame(frame)
        button_row.grid(row=6, column=0, columnspan=2, sticky="e")
        ttk.Button(button_row, text="Skip This File", command=self._skip).pack(side="right", padx=(6, 0))
        ttk.Button(button_row, text="Organize File", command=self._submit).pack(side="right")

        self.protocol("WM_DELETE_WINDOW", self._skip)
        self.bind("<Return>", lambda e: self._submit())

        address_entry.focus_set()
        if guess_address:
            address_entry.select_range(0, tk.END)
        self.grab_set()  # make it modal

    def _submit(self):
        address = self.address_var.get().strip()
        contact = self.contact_var.get().strip()
        description = self.description_var.get().strip()
        if not address:
            messagebox.showwarning(
                "Address required",
                "Please enter an address, or click \"Skip This File\".",
                parent=self,
            )
            return
        self._resolved = True
        self.destroy()
        self.on_submit(address, contact, description)

    def _skip(self):
        if self._resolved:
            return
        self._resolved = True
        self.destroy()
        self.on_skip()