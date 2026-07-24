"""Small helpers for working with files and the OS - opening things with
the default app, figuring out a file's "type", and formatting sizes."""

import os
import sys
import subprocess
from pathlib import Path
from tkinter import messagebox


def open_file(path):
    """Open a file with the OS's default application (Windows or Mac)."""
    try:
        if sys.platform.startswith("win"):
            os.startfile(path)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.call(["open", path])
        else:
            subprocess.call(["xdg-open", path])  # Linux, just in case
    except Exception as e:
        messagebox.showerror("Couldn't open file", str(e))


def open_folder(path):
    """Open a folder in Finder/Explorer."""
    try:
        if sys.platform.startswith("win"):
            os.startfile(path)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.call(["open", path])
        else:
            subprocess.call(["xdg-open", path])
    except Exception as e:
        messagebox.showerror("Couldn't open folder", str(e))


def get_file_type(filename):
    """e.g. 'invoice.pdf' -> 'PDF File'"""
    ext = Path(filename).suffix.lower().lstrip(".")
    return (ext.upper() + " File") if ext else "File"


def get_contact_name(filename):
    """Files are named 'Address - Contact - Description.ext'. Pulls out
    just the Contact part. Returns 'N/A' if there's no Contact segment
    (or it's blank)."""
    return parse_name_parts(filename)[0]


def get_description(filename):
    """Files are named 'Address - Contact - Description.ext'. Pulls out
    just the Description (a.k.a. work type) part. Returns 'N/A' if
    there's no Description segment (or it's blank) - which includes
    older files saved as just 'Address - Contact.ext'."""
    return parse_name_parts(filename)[1]


def parse_name_parts(filename):
    """Splits a filename's Contact and Description out of the
    'Address - Contact - Description.ext' pattern. Handles files that
    are missing the Contact and/or Description segment by returning
    'N/A' for whichever part isn't present or is blank."""
    stem = Path(filename).stem
    parts = [p.strip() for p in stem.split(" - ")]

    contact = parts[1] if len(parts) >= 2 and parts[1] else "N/A"

    description = " - ".join(parts[2:]).strip() if len(parts) >= 3 else ""
    description = description if description else "N/A"

    return contact, description


def analyze_filename(filename):
    """
    Checks whether `filename` already matches the full
    'Address - Contact - Description.ext' convention - used when
    importing a document that isn't filed under any address yet, so
    (unlike parse_name_parts) the Address has to be read from the name
    too.

    Returns a dict with a best-effort parse either way:
        {"is_proper": bool, "address": str, "contact": str, "description": str}
    A name only counts as 'proper' if all three segments are present
    and non-blank.
    """
    stem = Path(filename).stem
    parts = [p.strip() for p in stem.split(" - ")]

    address = parts[0] if len(parts) >= 1 else ""
    contact = parts[1] if len(parts) >= 2 else ""
    description = " - ".join(parts[2:]).strip() if len(parts) >= 3 else ""

    is_proper = len(parts) >= 3 and bool(address) and bool(contact) and bool(description)

    return {
        "is_proper": is_proper,
        "address": address,
        "contact": contact,
        "description": description,
    }


def human_size(num_bytes):
    """e.g. 205312 -> '200.5 KB'"""
    size = float(num_bytes)
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024:
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} PB"