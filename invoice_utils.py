"""Helpers for creating a new invoice file from a template, filed under
the right 'Address - Contact.xlsx' name inside the right address folder."""

import os
import re
import shutil

_INVALID_CHARS = re.compile(r'[<>:"/\\|?*]')


def sanitize_name_part(text):
    """Strip characters that aren't safe in file/folder names on
    Windows or Mac, and collapse extra whitespace."""
    cleaned = _INVALID_CHARS.sub("", text).strip()
    return re.sub(r"\s+", " ", cleaned)


def unique_path(path):
    """If `path` already exists, append ' (2)', ' (3)', etc. until a
    free filename is found, so a new invoice never overwrites one."""
    if not os.path.exists(path):
        return path
    base, ext = os.path.splitext(path)
    n = 2
    while True:
        candidate = f"{base} ({n}){ext}"
        if not os.path.exists(candidate):
            return candidate
        n += 1


def create_invoice(root_folder, template_path, address, contact, description):
    """
    Creates the address folder inside root_folder if it doesn't already
    exist, copies template_path into it as
    'Address - Contact - Description.xlsx' (blank Contact/Description
    are saved as the literal text 'N-A' so every invoice keeps the same
    three-part shape, and so the name never contains a '/' - which
    would otherwise be read as a folder separator), and returns the new
    file's full path. Raises ValueError/FileNotFoundError on bad input.
    """
    address_clean = sanitize_name_part(address)
    if not address_clean:
        raise ValueError("Address cannot be empty.")
    if not os.path.isfile(template_path):
        raise FileNotFoundError(f"Invoice template not found:\n{template_path}")

    contact_clean = sanitize_name_part(contact) or "N-A"
    description_clean = sanitize_name_part(description) or "N-A"
    ext = os.path.splitext(template_path)[1] or ".xlsx"

    filename = f"{address_clean} - {contact_clean} - {description_clean}{ext}"

    folder_path = os.path.join(root_folder, address_clean)
    os.makedirs(folder_path, exist_ok=True)

    target_path = unique_path(os.path.join(folder_path, filename))
    shutil.copy2(template_path, target_path)
    return target_path