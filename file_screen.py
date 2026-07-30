"""The detail screen: every file inside one address folder, with name,
type, size, and modified date, plus a search box and a type filter."""

import os
import datetime
import tkinter as tk
from tkinter import ttk, messagebox

from file_utils import open_file, open_folder, get_file_type, get_contact_name, get_description, human_size
from rename_dialog import RenameDialog
from rename_utils import rename_file
from ui_utils import danger_button


class FileListScreen(ttk.Frame):
    """
    Args:
        parent: the tkinter container to place this screen in.
        root_folder: the folder that contains all address folders (needed
            in case a rename moves this file into a different address).
        address_path: the folder whose files should be listed.
        on_back: callback() - called when the user wants to return to
            the address list.
    """

    def __init__(self, parent, root_folder, address_path, on_back):
        super().__init__(parent)
        self.root_folder = root_folder
        self.address_path = address_path
        self.on_back = on_back

        self._all_files = []
        self._sort_reverse = {}

        self._build_ui()
        self.reload_from_disk()

    # ---------- UI construction ----------

    def _build_ui(self):
        top = ttk.Frame(self, padding=10)
        top.pack(fill="x")
        ttk.Button(top, text="< Back to Addresses", command=self.on_back).pack(side="left")
        ttk.Label(top, text=os.path.basename(self.address_path),
                  font=("Segoe UI", 13, "bold")).pack(side="left", padx=15)

        search_frame = ttk.Frame(self, padding=(10, 0, 10, 10))
        search_frame.pack(fill="x")
        ttk.Label(search_frame, text="Search files, contacts, or work type:").pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.refresh())
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        search_entry.pack(side="left", fill="x", expand=True, padx=(6, 15))

        ttk.Label(search_frame, text="Type:").pack(side="left")
        self.type_filter_var = tk.StringVar(value="All")
        self.type_filter_combo = ttk.Combobox(search_frame, textvariable=self.type_filter_var,
                                               state="readonly", width=14)
        self.type_filter_combo.pack(side="left", padx=(6, 0))
        self.type_filter_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh())

        tree_frame = ttk.Frame(self, padding=(10, 0, 10, 10))
        tree_frame.pack(fill="both", expand=True)

        columns = ("name", "contact", "description", "type", "size", "modified")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="browse")
        self.tree.heading("name", text="File Name", command=lambda: self._sort("name"))
        self.tree.heading("contact", text="Contact", command=lambda: self._sort("contact"))
        self.tree.heading("description", text="Work Type", command=lambda: self._sort("description"))
        self.tree.heading("type", text="Type", command=lambda: self._sort("type"))
        self.tree.heading("size", text="Size", command=lambda: self._sort("size"))
        self.tree.heading("modified", text="Modified", command=lambda: self._sort("modified"))
        self.tree.column("name", width=260, anchor="w")
        self.tree.column("contact", width=150, anchor="w")
        self.tree.column("description", width=160, anchor="w")
        self.tree.column("type", width=100, anchor="center")
        self.tree.column("size", width=90, anchor="e")
        self.tree.column("modified", width=140, anchor="center")

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        self.tree.bind("<Double-1>", lambda e: self._open_selected())
        self.tree.bind("<Return>", lambda e: self._open_selected())

        bottom = ttk.Frame(self, padding=10)
        bottom.pack(fill="x")
        ttk.Button(bottom, text="Open Selected File", command=self._open_selected).pack(side="left")
        ttk.Button(bottom, text="Rename", command=self._rename_selected).pack(side="left", padx=5)
        danger_button(bottom, "Delete", self._delete_selected).pack(side="left", padx=5)
        ttk.Button(bottom, text="Open Containing Folder", command=self._open_this_folder).pack(side="left", padx=5)
        ttk.Button(bottom, text="Refresh", command=self.reload_from_disk).pack(side="left", padx=5)
        self.count_label = ttk.Label(bottom, text="")
        self.count_label.pack(side="right")

        search_entry.focus_set()

    # ---------- data ----------

    def reload_from_disk(self):
        files = []
        try:
            for entry in os.scandir(self.address_path):
                if entry.is_file():
                    stat = entry.stat()
                    files.append({
                        "name": entry.name,
                        "path": entry.path,
                        "contact": get_contact_name(entry.name),
                        "description": get_description(entry.name),
                        "type": get_file_type(entry.name),
                        "size": stat.st_size,
                        "modified": stat.st_mtime,
                    })
        except Exception as e:
            messagebox.showerror("Error", f"Could not read folder:\n{e}")
        files.sort(key=lambda x: x["name"].lower())
        self._all_files = files

        types = sorted(set(f["type"] for f in files))
        self.type_filter_combo["values"] = ["All"] + types
        self.type_filter_var.set("All")

        self.refresh()

    def refresh(self):
        query = self.search_var.get().strip().lower()
        type_filter = self.type_filter_var.get()
        for row in self.tree.get_children():
            self.tree.delete(row)
        shown = 0
        for f in self._all_files:
            if query and query not in f["name"].lower() and query not in f["contact"].lower() \
                    and query not in f["description"].lower():
                continue
            if type_filter != "All" and f["type"] != type_filter:
                continue
            mod_str = datetime.datetime.fromtimestamp(f["modified"]).strftime("%Y-%m-%d %H:%M")
            self.tree.insert("", "end", iid=f["path"],
                              values=(f["name"], f["contact"], f["description"], f["type"],
                                      human_size(f["size"]), mod_str))
            shown += 1
        self.count_label.config(text=f"Showing {shown} of {len(self._all_files)} files")

    def _sort(self, col):
        reverse = self._sort_reverse.get(col, False)
        key_map = {
            "name": lambda x: x["name"].lower(),
            "contact": lambda x: x["contact"].lower(),
            "description": lambda x: x["description"].lower(),
            "type": lambda x: x["type"],
            "size": lambda x: x["size"],
            "modified": lambda x: x["modified"],
        }
        self._all_files.sort(key=key_map[col], reverse=reverse)
        self._sort_reverse[col] = not reverse
        self.refresh()

    def _open_selected(self):
        sel = self.tree.selection()
        if not sel:
            return
        open_file(sel[0])

    def _open_this_folder(self):
        open_folder(self.address_path)

    def _rename_selected(self):
        sel = self.tree.selection()
        if not sel:
            return
        old_path = sel[0]
        filename = os.path.basename(old_path)

        current_address = os.path.basename(self.address_path)
        current_contact = get_contact_name(filename)
        current_description = get_description(filename)

        RenameDialog(
            self,
            current_path=old_path,
            current_address=current_address,
            current_contact=current_contact,
            current_description=current_description,
            on_submit=lambda address, contact, description: self._perform_rename(
                old_path, address, contact, description
            ),
        )

    def _perform_rename(self, old_path, address, contact, description):
        try:
            new_path = rename_file(self.root_folder, old_path, address, contact, description)
        except Exception as e:
            messagebox.showerror("Couldn't rename file", str(e))
            return

        if os.path.dirname(new_path) != self.address_path:
            # The file moved to a different address folder - it won't
            # show up in this list anymore, so let the user know where
            # it went.
            messagebox.showinfo(
                "File moved",
                f"Renamed and moved to:\n{new_path}",
            )

        self.reload_from_disk()

    def _delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            return
        path = sel[0]
        filename = os.path.basename(path)

        confirmed = messagebox.askyesno(
            "Delete file?",
            f"Are you sure you want to delete this file?\n\n{filename}\n\nThis cannot be undone.",
            icon="warning",
        )
        if not confirmed:
            return

        try:
            os.remove(path)
        except Exception as e:
            messagebox.showerror("Couldn't delete file", str(e))
            return

        self.reload_from_disk()