"""Small shared UI helpers."""

import tkinter as tk


def danger_button(parent, text, command):
    """A red button for destructive actions (Delete, etc.) so it stands
    out from the normal buttons around it. Plain tk.Button is used
    instead of ttk.Button here because ttk's color options are
    unreliable across platforms (especially on Mac's native theme),
    while tk.Button's bg/fg reliably render everywhere."""
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg="#c0392b",
        fg="white",
        activebackground="#a93226",
        activeforeground="white",
        disabledforeground="#e8b3ae",
        relief="flat",
        padx=12,
        pady=4,
        borderwidth=0,
        cursor="hand2",
    )