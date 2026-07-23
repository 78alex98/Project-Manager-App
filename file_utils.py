"""
Helper used for working with Files and the OS
- Open File
- Open Folder
- Get File Type
- Human Size
"""

import os
import sys
import subprocess
from pathlib import Path
from tkinter import messagebox

"""
Opens a file based on the OS's default application
(Windows or Mac)
"""
def open_file(path):
    try:
        if sys.platform.startswith("win"):
            os.startfile(path)                          # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.call(["open", path])
        else:
            subprocess.call(["xdg-open", path])         # Linux, just in case
    except Exception as e:
        messagebox.showerror("Couldn't open file", str(e))


"""
Open a folder in Finder/Explorer.
"""
def open_folder(path):
    try:
        if sys.platform.startswith("win"):
            os.startfile(path)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.call(["open", path])
        else:
            subprocess.call(["xdg-open", path])
    except Exception as e:
        messagebox.showerror("Couldn't open folder", str(e))

"""
Returns the File Type in a More Readable Form
EX: invoice.pdf --> PDF File
"""
def get_file_type(filename):
    ext = Path(filename).suffix.lower().lstrip(".")
    return (ext.upper() + " File") if ext else "File"

"""
Files are named 'Address - Contact.ext'. 
Pulls out the Contact part. 
If there's no ' - ' separator (address-only filename), or the
part after it is blank, returns 'N/A'.
"""
def get_contact_name(filename):
    stem = Path(filename).stem  # filename without its extension
    if " - " in stem:
        contact = stem.split(" - ", 1)[1].strip()
        return contact if contact else "N/A"
    return "N/A"

"""
Makes the Bit Size in a more Readable Form
e.g. 205312 -> '200.5 KB
'"""
def bit_conversion(num_bytes):
    size = float(num_bytes)
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024:
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} PB"
