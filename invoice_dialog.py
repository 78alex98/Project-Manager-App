"""A small popup window that asks for an Address and a Contact name,
then hands them off to whatever should actually create the invoice."""

import tkinter as tk
from tkinter import ttk, messagebox


class InvoiceDialog(tk.Toplevel):
    """
    Args:
        parent: the window this dialog belongs to.
        on_submit: callback(address, contact, description) - called
            once the user clicks "Create Invoice" with a non-empty
            address. Contact and description may be empty strings if
            left blank.
    """

    def __init__(self, parent, on_submit):
        super().__init__(parent)
        self.on_submit = on_submit

        self.title("New Invoice")
        self.resizable(False, False)
        self.transient(parent)

        frame = ttk.Frame(self, padding=16)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Address:").grid(row=0, column=0, sticky="w", pady=(0, 8))
        self.address_var = tk.StringVar()
        address_entry = ttk.Entry(frame, textvariable=self.address_var, width=40)
        address_entry.grid(row=0, column=1, pady=(0, 8), padx=(8, 0))

        ttk.Label(frame, text="Contact Name:").grid(row=1, column=0, sticky="w", pady=(0, 8))
        self.contact_var = tk.StringVar()
        contact_entry = ttk.Entry(frame, textvariable=self.contact_var, width=40)
        contact_entry.grid(row=1, column=1, pady=(0, 8), padx=(8, 0))

        ttk.Label(frame, text="Work Type:").grid(row=2, column=0, sticky="w")
        self.description_var = tk.StringVar()
        description_entry = ttk.Entry(frame, textvariable=self.description_var, width=40)
        description_entry.grid(row=2, column=1, padx=(8, 0))

        ttk.Label(frame, text="(leave a field blank to save it as \"N-A\")",
                  foreground="#666666").grid(row=3, column=0, columnspan=2, sticky="w", pady=(4, 14))

        button_row = ttk.Frame(frame)
        button_row.grid(row=4, column=0, columnspan=2, sticky="e")
        ttk.Button(button_row, text="Cancel", command=self.destroy).pack(side="right", padx=(6, 0))
        ttk.Button(button_row, text="Create Invoice", command=self._submit).pack(side="right")

        self.bind("<Return>", lambda e: self._submit())
        self.bind("<Escape>", lambda e: self.destroy())

        address_entry.focus_set()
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