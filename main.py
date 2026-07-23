"""
Address / Project File Browser - entry point.

Run with:  python3 main.py

See the other files in this folder:
  config.py         - remembers your last-used root folder
  file_utils.py      - opening files/folders, file type & size formatting
  address_screen.py  - the "list of addresses" screen (home page)
  file_screen.py      - the "files inside one address" screen
  app.py              - the main window that ties the screens together
"""

from app import AddressBrowserApp

if __name__ == "__main__":
    app = AddressBrowserApp()
    app.mainloop()
