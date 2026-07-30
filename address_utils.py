"""Helpers for renaming or deleting an entire address folder - and,
for rename, every file inside it too, so their names stay consistent
with the folder they're in."""

import os
import shutil

from invoice_utils import sanitize_name_part
from rename_utils import rename_file
from file_utils import get_contact_name, get_description


def rename_address(root_folder, old_address_path, new_name):
    """
    Renames the address folder at old_address_path to new_name, and
    renames every file inside it so its Address portion matches too
    (each file's Contact and Description are preserved as-is).

    Returns the new folder's path. Raises ValueError if new_name is
    blank, or if a different address folder already has that name.
    """
    new_name_clean = sanitize_name_part(new_name)
    if not new_name_clean:
        raise ValueError("Address name cannot be empty.")

    new_folder_path = os.path.join(root_folder, new_name_clean)

    if os.path.abspath(new_folder_path) == os.path.abspath(old_address_path):
        return old_address_path  # nothing actually changed

    if os.path.exists(new_folder_path):
        raise ValueError(f"An address folder named \"{new_name_clean}\" already exists.")

    # Move every file into the new folder, renaming each one so its
    # Address portion matches, while keeping its Contact/Description.
    entries = [e for e in os.scandir(old_address_path) if e.is_file()]
    for entry in entries:
        contact = get_contact_name(entry.name)
        description = get_description(entry.name)
        contact = "" if contact == "N/A" else contact
        description = "" if description == "N/A" else description
        rename_file(root_folder, entry.path, new_name_clean, contact, description)

    # If the old folder is now empty, remove it. If it had subfolders
    # or anything else left over, leave it alone rather than guess.
    if os.path.isdir(old_address_path):
        try:
            os.rmdir(old_address_path)
        except OSError:
            pass

    return new_folder_path


def delete_address(address_path):
    """Permanently deletes an address folder and everything inside it."""
    shutil.rmtree(address_path)