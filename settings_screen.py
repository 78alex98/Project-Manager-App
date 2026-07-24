"""The settings screen: lets you choose the root folder that contains
your address folders, and the sample invoice template used by
New Invoice."""

from tkinter import ttk


class SettingsScreen(ttk.Frame):
    """
    Args:
        parent: the tkinter container to place this screen in.
        root_folder: current root folder path, or None if not set yet.
        invoice_template: current invoice template path, or None.
        on_back: callback() - called to return to the address list.
        on_change_root: callback() - called when the user wants to pick
            a new root (addresses) folder.
        on_change_template: callback() - called when the user wants to
            pick a new invoice template.
    """

    def __init__(self, parent, root_folder, invoice_template, on_back, on_change_root, on_change_template):
        super().__init__(parent)
        self.on_back = on_back
        self.on_change_root = on_change_root
        self.on_change_template = on_change_template

        top = ttk.Frame(self, padding=10)
        top.pack(fill="x")
        ttk.Button(top, text="< Back", command=self.on_back).pack(side="left")
        ttk.Label(top, text="Settings", font=("Segoe UI", 14, "bold")).pack(side="left", padx=15)

        body = ttk.Frame(self, padding=(20, 10, 20, 20))
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)

        # ---- Addresses folder ----
        ttk.Label(body, text="Addresses Folder", font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, sticky="w", pady=(0, 2))
        ttk.Label(body, text="The folder that contains all of your address folders.",
                  foreground="#666666").grid(row=1, column=0, sticky="w", pady=(0, 6))
        ttk.Label(body, text=root_folder or "(not set)", wraplength=520, justify="left").grid(
            row=2, column=0, sticky="w")
        ttk.Button(body, text="Change...", command=self.on_change_root).grid(
            row=2, column=1, sticky="e", padx=(20, 0))

        ttk.Separator(body, orient="horizontal").grid(row=3, column=0, columnspan=2, sticky="ew", pady=20)

        # ---- Invoice template ----
        ttk.Label(body, text="Sample Invoice Template", font=("Segoe UI", 11, "bold")).grid(
            row=4, column=0, sticky="w", pady=(0, 2))
        ttk.Label(body, text="The .xlsx file that gets duplicated whenever you click New Invoice.",
                  foreground="#666666").grid(row=5, column=0, sticky="w", pady=(0, 6))
        ttk.Label(body, text=invoice_template or "(not set)", wraplength=520, justify="left").grid(
            row=6, column=0, sticky="w")
        ttk.Button(body, text="Change...", command=self.on_change_template).grid(
            row=6, column=1, sticky="e", padx=(20, 0))