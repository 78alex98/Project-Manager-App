# Address File Browser

A simple desktop app (Windows + Mac) for browsing a folder of "address" folders and the files inside each one.

## Files
The app is split into a few small files so each piece is easy to follow:
- **`main.py`** - the file you run. Just starts the app.
- **`app.py`** - the main window; remembers the root folder and switches between the two screens.
- **`address_screen.py`** - the home screen (list of addresses, search box, file counts).
- **`file_screen.py`** - the detail screen (files inside one address, search + type filter).
- **`file_utils.py`** - helpers for opening files/folders and formatting file type/size.
- **`config.py`** - saves your last-used root folder so you don't have to re-pick it every launch (as `address_browser_config.json`, right next to these files).

All six files need to stay together in the same folder for the app to run.

## What it does
- **Home screen:** lists every address (subfolder) inside a root folder you choose, with a live search box and a "# Files" column.
- **Detail screen:** click (or double-click) an address to see its files — name, type, size, last modified — with a search box and a type dropdown filter.
- **Open files:** double-click a file, or select it and click "Open Selected File," to open it in whatever program your computer normally uses for that file type (Word, Excel, Preview/Photos, etc.).
- Remembers the last root folder you picked, so you don't have to re-select it every time you launch the app.

## Requirements
- Python 3.8 or newer. Tkinter (the GUI toolkit this uses) ships with the standard Python installer on both Windows and Mac — no extra packages needed.
  - On Mac, if you installed Python via Homebrew and get a tkinter error, run: `brew install python-tk`

## How to run
1. Save the whole `address_file_browser` folder (all six `.py` files) anywhere on your computer.
2. Open a terminal (Mac) or Command Prompt/PowerShell (Windows) inside that folder.
3. Run:
   ```
   python3 main.py
   ```
   (On Windows this may just be `python main.py`.)
4. The first time it runs, it'll ask you to pick the root folder that contains all your address folders. After that, it remembers your choice (stored in a small config file in your home folder) and opens straight to your address list next time.
5. To point it at a different root folder later, use **File > Change Root Folder...** in the menu bar, or the "Change Folder..." button on the address list screen.

## Turning it into a double-clickable app (optional)
If you'd like a single `.exe` (Windows) or `.app` (Mac) so you don't need to open a terminal:
```
pip install pyinstaller
pyinstaller --onefile --windowed main.py
```
This creates the app in a `dist` folder. Run this command separately on each OS (a Mac build only works on Mac, a Windows build only works on Windows).