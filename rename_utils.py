"""Logic for renaming/re-filing an existing file to match the
'Address - Contact - Description.ext' convention. Reuses the same
sanitizing and name-collision helpers as invoice creation."""

import os
import shutil

from invoice_utils import sanitize_name_part, unique_path


def build_new_path(root_folder, old_path, address, contact, description):
    """Works out the full path a file should end up at (but doesn't
    touch the filesystem). Raises ValueError if address is blank."""
    address_clean = sanitize_name_part(address)
    if not address_clean:
        raise ValueError("Address cannot be empty.")

    contact_clean = sanitize_name_part(contact) or "N-A"
    description_clean = sanitize_name_part(description) or "N-A"
    ext = os.path.splitext(old_path)[1]

    filename = f"{address_clean} - {contact_clean} - {description_clean}{ext}"
    folder_path = os.path.join(root_folder, address_clean)
    return os.path.join(folder_path, filename)


def rename_file(root_folder, old_path, address, contact, description):
    """
    Renames/re-files old_path to 'Address - Contact - Description.ext'.
    If the Address given is different from the file's current folder,
    the file is moved into that address's folder (created if it
    doesn't exist yet). If the computed name is identical to the
    current one, nothing happens. If another file already has that
    exact name, '(2)', '(3)', etc. is appended rather than overwriting.

    Returns the file's final path.
    """
    target_path = build_new_path(root_folder, old_path, address, contact, description)

    if os.path.abspath(target_path) == os.path.abspath(old_path):
        return old_path

    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    target_path = unique_path(target_path)
    shutil.move(old_path, target_path)
    return target_path


# Same logic as rename_file, reused under a name that reads better at
# the call site when the file is being imported from outside the
# system (rather than renamed in place).
file_into_address = rename_file