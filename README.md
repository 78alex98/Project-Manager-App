# Address File Browser

A simple desktop app (Windows + Mac) for browsing a folder of "address" folders and the files inside each one.

## Files
The app is split into a few small files so each piece is easy to follow:
- **`main.py`** - the file you run. Just starts the app.
- **`app.py`** - the main window; remembers the root folder and switches between the screens.
- **`address_screen.py`** - the home screen (list of addresses, search box, file counts, contacts, New Invoice + Settings buttons).
- **`file_screen.py`** - the detail screen (files inside one address: name, contact, work type, type, size, modified - all searchable/sortable).
- **`settings_screen.py`** - the Settings page, for choosing the addresses root folder and the invoice template.
- **`file_utils.py`** - helpers for opening files/folders and parsing file name/type/contact/description/size.
- **`config.py`** - saves your last-used root folder and invoice template (as `address_browser_config.json`, right next to these files).
- **`invoice_utils.py`** - creates a new invoice file from your template, named and filed correctly.
- **`invoice_dialog.py`** - the small popup that asks for the Address, Contact, and Work Type for a new invoice.

All nine files need to stay together in the same folder for the app to run.

## What it does
- **Home screen (address list):** every address (subfolder) inside your root folder, with a live search box, a "# Files" column, and a "Contacts" column showing every contact found in that folder.
- **Detail screen (file list):** click/double-click an address to see its files - name, contact, work type, file type, size, and modified date - with a search box and a type filter dropdown.
- **Open files:** double-click a file, or select it and click "Open Selected File," to open it in whatever program your computer normally uses for that file type.
- **New Invoice:** duplicate your sample invoice into the right address folder, correctly named, and open it immediately.
- **Settings:** change your addresses root folder or invoice template anytime.

## File naming
Files are expected to be named:
```
Address - Contact - Description.Extension
```
- **Address** isn't read from the filename - it's just whichever folder the file lives in.
- **Contact** and **Description** ("Work Type") are read from the filename. Either can be missing (an older file named just `Address - Contact.ext`, or one with no dashes at all) - the app shows `N/A` for whichever part isn't there.
- The **Contact** column and search/filter show up on both the file-list screen (per file) and the address list (aggregated - every contact with a file in that folder). **Work Type** only shows up on the file-list screen.
- When you create a new invoice through the **New Invoice** button, any field you leave blank is saved into the filename as `N-A` (not `N/A` - a forward slash isn't safe in a filename, since it gets read as a folder separator).

## New Invoice button
On the home screen (address list), the **New Invoice** button:
1. The first time you use it, asks you to pick your sample invoice `.xlsx` file to use as a template (also changeable anytime from the **Settings** page).
2. Pops up a small window asking for the **Address**, **Contact Name**, and **Work Type** (any can be left blank - saved as `N-A`).
3. Creates the address folder if it doesn't already exist, copies your template into it named `Address - Contact - Description.xlsx`.
4. If a file with that exact name already exists, it adds `(2)`, `(3)`, etc. instead of overwriting anything.
5. Opens the new file right away, and refreshes the address list so the new folder/file shows up.

## Settings page
Click **Settings** on the home screen (or **File > Settings...** in the menu) to:
- Change the **Addresses Folder** (the root folder containing your address folders).
- Change the **Sample Invoice Template** used by New Invoice.

Both choices are remembered automatically for next time.

## Requirements
- Python 3.8 or newer. Tkinter (the GUI toolkit this uses) ships with the standard Python installer on both Windows and Mac - no extra packages needed.
  - On Mac, if you installed Python via Homebrew and get a tkinter error, run: `brew install python-tk`

## How to run
1. Save the whole `address_file_browser` folder (all nine `.py` files) anywhere on your computer.
2. Open a terminal (Mac) or Command Prompt/PowerShell (Windows) inside that folder.
3. Run:
   ```
   python3 main.py
   ```
   (On Windows this may just be `python main.py`.)
4. The first time it runs, it'll ask you to pick the root folder that contains all your address folders. After that, it remembers your choice and opens straight to your address list next time.
5. To point it at a different root folder (or change the invoice template) later, click **Settings** on the home screen, or use **File > Settings...** in the menu bar.

## Turning it into a double-clickable app (optional)
If you'd like a single `.exe` (Windows) or `.app` (Mac) so you don't need to open a terminal:
```
pip install pyinstaller
pyinstaller --onefile --windowed main.py
```
This creates the app in a `dist` folder. Run this command separately on each OS (a Mac build only works on Mac, a Windows build only works on Windows).