"""Tiny persistent settings file, so the app remembers the last root
folder you picked between launches."""

import os
import json

# Store the config file in the same folder as the app itself (not the
# user's home folder). Using this file's own directory, rather than the
# current working directory, means it works the same whether you launch
# the app by double-clicking it or by running it from a terminal
# somewhere else.
APP_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(APP_DIR, "address_browser_config.json")


def load_config():
    try:
        with open(CONFIG_PATH, "r") as f:
            return json.load(f)
    except Exception:
        return {}


def save_config(cfg):
    try:
        with open(CONFIG_PATH, "w") as f:
            json.dump(cfg, f)
    except Exception:
        pass  # non-fatal; app still works without saved settings


def update_config(**kwargs):
    """Update one or more keys in the config file while preserving
    whatever else is already saved there (e.g. setting the invoice
    template shouldn't erase the saved root folder, and vice versa)."""
    cfg = load_config()
    cfg.update(kwargs)
    save_config(cfg)