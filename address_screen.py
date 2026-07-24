"""The home screen: a list of every address (subfolder) inside the root
folder, with a search box and a per-address file count."""

import os
import tkinter as tk
from tkinter import ttk, messagebox

from file_utils import get_contact_name


class AddressListScreen(ttk.Frame):
    """
    Args:
        parent: the tkinter container to place this screen in.
        root_folder: path containing all the address folders.
        on_select_address: callback(address_path) - called when the user
            opens an address (double-click, Enter, or the Open button).
        on_open_settings: callback() - called when the user wants to
            open the Settings page.
        on_new_invoice: callback() - called when the user clicks
            "New Invoice".
        on_add_documents: callback() - called when the user clicks
            "Add Documents".
    """

    def __init__(self, parent, root_folder, on_select_address, on_open_settings, on_new_invoice, on_add_documents):
        super().__init__(parent)
        self.root_folder = root_folder
        self.on_select_address = on_select_address
        self.on_open_settings = on_open_settings
        self.on_new_invoice = on_new_invoice
        self.on_add_documents = on_add_documents

        self._all_addresses = []
        self._sort_reverse = {}

        self._build_ui()
        self.reload_from_disk()

    # ---------- UI construction ----------

    def _build_ui(self):
        top = ttk.Frame(self, padding=(10, 10, 10, 0))
        top.pack(fill="x")
        ttk.Label(top, text="Addresses", font=("Segoe UI", 14, "bold")).pack(side="left")
        ttk.Label(top, text=f"   Root: {self.root_folder}", foreground="#666666").pack(side="left")
        ttk.Button(top, text="Settings", command=self.on_open_settings).pack(side="right")

        search_frame = ttk.Frame(self, padding=10)
        search_frame.pack(fill="x")
        ttk.Label(search_frame, text="Search addresses or contacts:").pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.refresh())
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        search_entry.pack(side="left", fill="x", expand=True, padx=(6, 0))
        self._search_entry = search_entry

        tree_frame = ttk.Frame(self, padding=(10, 0, 10, 10))
        tree_frame.pack(fill="both", expand=True)

        columns = ("address", "files", "contacts")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="browse")
        self.tree.heading("address", text="Address (Folder Name)", command=lambda: self._sort("address"))
        self.tree.heading("files", text="# Files", command=lambda: self._sort("files"))
        self.tree.heading("contacts", text="Contacts", command=lambda: self._sort("contacts"))
        self.tree.column("address", width=380, anchor="w")
        self.tree.column("files", width=80, anchor="center")
        self.tree.column("contacts", width=320, anchor="w")

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        self.tree.bind("<Double-1>", lambda e: self._open_selected())
        self.tree.bind("<Return>", lambda e: self._open_selected())

        bottom = ttk.Frame(self, padding=10)
        bottom.pack(fill="x")
        ttk.Button(bottom, text="Open Selected", command=self._open_selected).pack(side="left")
        ttk.Button(bottom, text="Refresh", command=self.reload_from_disk).pack(side="left", padx=5)
        ttk.Button(bottom, text="New Invoice", command=self.on_new_invoice).pack(side="left", padx=5)
        ttk.Button(bottom, text="Add Documents", command=self.on_add_documents).pack(side="left", padx=5)
        self.count_label = ttk.Label(bottom, text="")
        self.count_label.pack(side="right")

        search_entry.focus_set()

    # ---------- data ----------

    def reload_from_disk(self):
        self._all_addresses = self._scan_addresses()
        self.refresh()

    def _scan_addresses(self):
        addresses = []
        try:
            for entry in os.scandir(self.root_folder):
                if entry.is_dir():
                    contacts = set()
                    count = 0
                    try:
                        for f in os.scandir(entry.path):
                            if f.is_file():
                                count += 1
                                contact = get_contact_name(f.name)
                                if contact != "N/A":
                                    contacts.add(contact)
                    except Exception:
                        count = 0
                    contacts_str = ", ".join(sorted(contacts, key=str.lower)) if contacts else "N/A"
                    addresses.append({
                        "name": entry.name,
                        "path": entry.path,
                        "count": count,
                        "contacts": contacts_str,
                    })
        except Exception as e:
            messagebox.showerror("Error", f"Could not read folder:\n{e}")
        addresses.sort(key=lambda x: x["name"].lower())
        return addresses

    def refresh(self):
        query = self.search_var.get().strip().lower()
        for row in self.tree.get_children():
            self.tree.delete(row)
        shown = 0
        for a in self._all_addresses:
            if query and query not in a["name"].lower() and query not in a["contacts"].lower():
                continue
            self.tree.insert("", "end", iid=a["path"], values=(a["name"], a["count"], a["contacts"]))
            shown += 1
        self.count_label.config(text=f"Showing {shown} of {len(self._all_addresses)} addresses")

    def _sort(self, col):
        reverse = self._sort_reverse.get(col, False)
        if col == "address":
            self._all_addresses.sort(key=lambda x: x["name"].lower(), reverse=reverse)
        elif col == "contacts":
            self._all_addresses.sort(key=lambda x: x["contacts"].lower(), reverse=reverse)
        else:
            self._all_addresses.sort(key=lambda x: x["count"], reverse=reverse)
        self._sort_reverse[col] = not reverse
        self.refresh()

    def _open_selected(self):
        sel = self.tree.selection()
        if not sel:
            return
        self.on_select_address(sel[0])