"""
Main application window.

Keeps track of the currently selected project folder and switches
between the Address List, File List, and Settings screens.
Also handles creating invoices and importing documents.
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox

from config import load_config, save_config, update_config
from address_screen import AddressListScreen
from file_screen import FileListScreen
from settings_screen import SettingsScreen
from invoice_dialog import InvoiceDialog
from invoice_utils import create_invoice
from import_dialog import ImportDialog
from rename_utils import file_into_address
from file_utils import open_file, analyze_filename


class AddressBrowserApp(tk.Tk):
    def __init__(self):
        super().__init__()

        # Window setup
        self.title("Project Manager")
        self.geometry("950x600")
        self.minsize(750, 450)

        # Tracks the currently selected project and visible screen
        self.root_folder = None
        self.current_address_path = None
        self.current_screen = None

        # Restore the last project folder if it still exists
        cfg = load_config()
        last_root = cfg.get("last_root")
        if last_root and os.path.isdir(last_root):
            self.root_folder = last_root

        # Create the menu and main content area
        self._build_menu()
        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)

        # Open the project immediately if remembered,
        # otherwise ask the user to choose one.
        if self.root_folder:
            self.show_address_list()
        else:
            self.after(100, self.choose_root_folder)

    # -----------------------------------------
    # - Setup
    # -----------------------------------------

    """
    Creates the application's menu bar.
    """
    def _build_menu(self):
        menubar = tk.Menu(self)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Settings", command=self.show_settings)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.quit)

        menubar.add_cascade(label="File", menu=file_menu)
        self.config(menu=menubar)

    """
    Lets the user choose the main project folder.
    The selected folder is saved so it can be reopened
    automatically next time.
    """
    def choose_root_folder(self):
        
        folder = filedialog.askdirectory(
            title="Select the folder that contains your address folders"
        )

        if folder:
            self.root_folder = folder
            update_config(last_root=folder)
            self.show_address_list()

        elif not self.root_folder:
            # No folder selected yet.
            # Give the user another chance before closing.
            if messagebox.askyesno(
                "No folder selected",
                "Try selecting a folder again?"
            ):
                self.after(100, self.choose_root_folder)
            else:
                self.quit()

    # ---------- invoice template ----------

    def choose_invoice_template(self):
        """
        Lets the user choose the Excel invoice template used
        when creating new invoices.
        """
        path = filedialog.askopenfilename(
            title="Select your invoice template (.xlsx)",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
        )

        if path:
            update_config(invoice_template=path)
            messagebox.showinfo(
                "Invoice template set",
                f"New invoices will be copied from:\n{path}"
            )

    def get_invoice_template(self):
        """
        Returns the saved invoice template.

        If none is configured (or the file no longer exists),
        asks the user to select one first.
        """
        cfg = load_config()
        template = cfg.get("invoice_template")

        if template and os.path.isfile(template):
            return template

        messagebox.showinfo(
            "Select invoice template",
            "Please choose the sample invoice (.xlsx) file to use as a template for new invoices.",
        )

        path = filedialog.askopenfilename(
            title="Select your invoice template (.xlsx)",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
        )

        if path:
            update_config(invoice_template=path)
            return path

        return None

    # ---------- new invoice ----------

    def new_invoice(self):
        """
        Opens the New Invoice dialog.
        If the user submits it, creates the invoice from
        the selected template.
        """
        template = self.get_invoice_template()
        if not template:
            return

        InvoiceDialog(
            self,
            on_submit=lambda address, contact, description, open_after:
                self._make_invoice(
                    template,
                    address,
                    contact,
                    description,
                    open_after,
                ),
        )

    def _make_invoice(self, template, address, contact, description, open_after):
        """
        Creates the invoice file and optionally opens it.
        Refreshes the address list afterwards so any new
        folders appear immediately.
        """
        try:
            new_path = create_invoice(
                self.root_folder,
                template,
                address,
                contact,
                description,
            )
        except Exception as e:
            messagebox.showerror("Couldn't create invoice", str(e))
            return

        if open_after:
            open_file(new_path)

        # Refresh the address list so new folders appear immediately.
        if isinstance(self.current_screen, AddressListScreen):
            self.current_screen.reload_from_disk()

    # ---------- add documents ----------

    def add_documents(self):
        """
        Lets the user choose one or more documents to organize.

        Files with the correct naming format are filed automatically.
        Everything else is sent through the Import dialog so the
        missing information can be entered.
        """
        paths = filedialog.askopenfilenames(title="Select documents to add")

        if not paths:
            return

        self._import_queue = list(paths)
        self._import_stats = {
            "organized": 0,
            "skipped": 0,
            "errors": 0,
        }

        self._process_next_import()

    def _process_next_import(self):
        """Processes each selected document one at a time."""

        # Finished processing every selected file.
        if not self._import_queue:
            self._finish_import()
            return

        path = self._import_queue.pop(0)
        filename = os.path.basename(path)

        # Analyze the filename to see if it already follows
        # the expected naming convention.
        info = analyze_filename(filename)

        # Already named correctly.
        # File it automatically.
        if info["is_proper"]:
            self._file_document(
                path,
                info["address"],
                info["contact"],
                info["description"],
            )
            self._process_next_import()

        else:
            # Ask the user for any missing information.
            ImportDialog(
                self,
                current_path=path,
                guess_address=info["address"],
                guess_contact=info["contact"],
                guess_description=info["description"],
                on_submit=lambda address, contact, description:
                    self._handle_import_submit(
                        path,
                        address,
                        contact,
                        description,
                    ),
                on_skip=self._handle_import_skip,
            )

    def _file_document(self, path, address, contact, description):
        """
        Moves a document into its address folder using the
        standard filename format.
        """
        try:
            file_into_address(
                self.root_folder,
                path,
                address,
                contact,
                description,
            )
            self._import_stats["organized"] += 1

        except Exception as e:
            self._import_stats["errors"] += 1
            messagebox.showerror(
                "Couldn't organize file",
                f"{os.path.basename(path)}:\n{e}",
            )

    def _handle_import_submit(self, path, address, contact, description):
        """Files the current document and continues with the next one."""
        self._file_document(path, address, contact, description)
        self._process_next_import()

    def _handle_import_skip(self):
        """Skips the current document and continues with the next one."""
        self._import_stats["skipped"] += 1
        self._process_next_import()

    def _finish_import(self):
        """Refreshes the address list and shows an import summary."""

        # Refresh the address list so newly created folders appear.
        if isinstance(self.current_screen, AddressListScreen):
            self.current_screen.reload_from_disk()

        # Show a summary of the import results.
        stats = self._import_stats

        lines = [f"Organized: {stats['organized']}"]

        if stats["skipped"]:
            lines.append(f"Skipped: {stats['skipped']}")

        if stats["errors"]:
            lines.append(f"Errors: {stats['errors']}")

        messagebox.showinfo("Add Documents", "\n".join(lines))

    # ---------- screen navigation ----------

    def _set_screen(self, screen):
        """
        Replaces the currently visible screen with another one.
        Only one screen is shown at a time.
        """
        if self.current_screen is not None:
            self.current_screen.destroy()

        self.current_screen = screen
        self.current_screen.pack(fill="both", expand=True)

    def show_address_list(self):
        """Displays the list of address folders."""

        # Root folder is missing or no longer exists.
        if not self.root_folder or not os.path.isdir(self.root_folder):
            messagebox.showwarning(
                "No folder",
                "Please select a valid root folder.",
            )
            self.choose_root_folder()
            return

        screen = AddressListScreen(
            self.container,
            root_folder=self.root_folder,
            on_select_address=self.show_file_list,
            on_open_settings=self.show_settings,
            on_new_invoice=self.new_invoice,
            on_add_documents=self.add_documents,
        )

        self._set_screen(screen)

    def show_file_list(self, address_path):
        """Displays the files inside the selected address folder."""
        self.current_address_path = address_path

        screen = FileListScreen(
            self.container,
            root_folder=self.root_folder,
            address_path=address_path,
            on_back=self.show_address_list,
        )

        self._set_screen(screen)

    def show_settings(self):
        """Displays the Settings screen."""
        cfg = load_config()

        screen = SettingsScreen(
            self.container,
            root_folder=self.root_folder,
            invoice_template=cfg.get("invoice_template"),
            on_back=self.show_address_list,
            on_change_root=self.choose_root_folder,
            on_change_template=self._settings_change_template,
        )

        self._set_screen(screen)

    def _settings_change_template(self):
        """Updates the invoice template and refreshes the Settings screen."""
        self.choose_invoice_template()

        # Reload the Settings screen so the new template path
        # is shown immediately.
        self.show_settings()