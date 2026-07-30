"""
A small popup window that asks for an Address and a Contact name,
then hands them off to whatever should actually create the invoice.
"""

import tkinter as tk
from tkinter import ttk, messagebox


class InvoiceDialog(tk.Toplevel):
    """
    Args:
        parent: the window this dialog belongs to.
        on_submit: callback(address, contact, description, open_after) -
            called once the user clicks "Create" or "Create and Open"
            with a non-empty address. Contact and description may be
            empty strings if left blank. open_after is True if the
            user clicked "Create and Open".
    """
    def __init__(self, parent, on_submit):
        super().__init__(parent)
        self.on_submit = on_submit

        self.title("New Invoice")
        self.resizable(False, False)
        self.transient(parent)              # Makes window stay on top and with the parent

        frame = ttk.Frame(self, padding=16)
        frame.pack(fill="both", expand=True)

        # Address Box
        ttk.Label(frame, text="Address:").grid(row=0, column=0, sticky="w", pady=(0, 8))
        self.address_var = tk.StringVar()
        address_entry = ttk.Entry(frame, textvariable=self.address_var, width=40)
        address_entry.grid(row=0, column=1, pady=(0, 8), padx=(8, 0))

        # Contact Box
        ttk.Label(frame, text="Contact Name:").grid(row=1, column=0, sticky="w", pady=(0, 8))
        self.contact_var = tk.StringVar()
        contact_entry = ttk.Entry(frame, textvariable=self.contact_var, width=40)
        contact_entry.grid(row=1, column=1, pady=(0, 8), padx=(8, 0))

        # Work Box
        ttk.Label(frame, text="Work Type:").grid(row=2, column=0, sticky="w")
        self.description_var = tk.StringVar()
        description_entry = ttk.Entry(frame, textvariable=self.description_var, width=40)
        description_entry.grid(row=2, column=1, padx=(8, 0))

        # Label Signifying N-A Clause
        ttk.Label(frame, text="(leave a field blank to save it as \"N-A\")",
                  foreground="#666666").grid(row=3, column=0, columnspan=2, sticky="w", pady=(4, 14))

        # Bottom Button Row
        button_row = ttk.Frame(frame)
        button_row.grid(row=4, column=0, columnspan=2, sticky="e")
        ttk.Button(button_row, text="Cancel", command=self.destroy).pack(side="right", padx=(6, 0))
        ttk.Button(button_row, text="Create and Open", command=self._submit_and_open).pack(side="right", padx=(6, 0))
        ttk.Button(button_row, text="Create", command=self._submit).pack(side="right")

        self.bind("<Return>", lambda e: self._submit_and_open())
        self.bind("<Escape>", lambda e: self.destroy())

        address_entry.focus_set()           # Immediately places the cursor in the address box
        self.grab_set()                     # Make it modal / You must interact with dialog

    # Used if "Create" was clicked
    def _submit(self):
        self._finish(open_after=False)

    # Used if "Create and Open" was clicked
    def _submit_and_open(self):
        self._finish(open_after=True)

    # Final Invoice Creation Processes
    def _finish(self, open_after):
        # Grab all Info
        address = self.address_var.get().strip()
        contact = self.contact_var.get().strip()
        description = self.description_var.get().strip()

        # Check if Address was input, if not go back
        if not address:
            messagebox.showwarning("Address required", "Please enter an address.", parent=self)
            return

        # Destroy window and pass important information
        self.destroy()
        self.on_submit(address, contact, description, open_after)