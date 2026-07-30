"""Helpers for renaming/re-filing files and renaming address folders.

Files use the convention:
    Address - Contact - Description.ext

Address renames update both the folder name and every file name inside the
folder so the file-name address stays synchronized with the folder.
"""

import os
import shutil
import uuid

from invoice_utils import sanitize_name_part, unique_path


def build_new_path(root_folder, old_path, address, contact, description):
    """Work out where a renamed file should end up without changing disk."""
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
    """Rename/re-file one document using the standard naming convention."""
    target_path = build_new_path(root_folder, old_path, address, contact, description)

    if os.path.abspath(target_path) == os.path.abspath(old_path):
        return old_path

    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    target_path = unique_path(target_path)
    shutil.move(old_path, target_path)
    return target_path


def _address_filename(filename, old_address, new_address):
    """Return ``filename`` with its address segment changed to new_address.

    Properly formatted names have their first segment replaced. Older or
    irregular names are prefixed so they still clearly correspond to the new
    address after the folder rename.
    """
    stem, ext = os.path.splitext(filename)
    separator = " - "

    if separator in stem:
        first, remainder = stem.split(separator, 1)
        # Replace the first segment regardless of capitalization or whether an
        # older file's address text exactly matched the folder name.
        if first.strip():
            return f"{new_address}{separator}{remainder}{ext}"

    if stem.casefold() == old_address.casefold():
        return f"{new_address}{ext}"

    return f"{new_address}{separator}{stem}{ext}"


def _rename_folder_case_safe(old_path, new_path):
    """Rename a folder, including capitalization-only changes on Windows."""
    if os.path.abspath(old_path) == os.path.abspath(new_path):
        return

    if os.path.normcase(os.path.abspath(old_path)) == os.path.normcase(os.path.abspath(new_path)):
        temporary = f"{old_path}.__rename_{uuid.uuid4().hex}"
        os.rename(old_path, temporary)
        try:
            os.rename(temporary, new_path)
        except Exception:
            os.rename(temporary, old_path)
            raise
    else:
        os.rename(old_path, new_path)


def rename_address(root_folder, old_folder_path, new_address):
    """Rename an address folder and synchronize all file names inside it.

    The destination address must not already exist; folders are never merged.
    Every file is staged under a temporary name before final names are applied,
    which prevents files from overwriting one another. When two files would
    otherwise receive the same name, ``(2)``, ``(3)``, etc. is appended.

    Returns ``(new_folder_path, renamed_file_count)``.
    """
    root_abs = os.path.abspath(root_folder)
    old_abs = os.path.abspath(old_folder_path)

    if not os.path.isdir(old_abs):
        raise FileNotFoundError(f"Address folder not found:\n{old_folder_path}")

    try:
        if os.path.commonpath([root_abs, old_abs]) != root_abs:
            raise ValueError("The selected address is outside the project folder.")
    except ValueError:
        raise ValueError("The selected address is outside the project folder.")

    old_address = os.path.basename(old_abs)
    new_clean = sanitize_name_part(new_address)
    if not new_clean:
        raise ValueError("Address cannot be empty.")

    new_abs = os.path.join(root_abs, new_clean)
    same_location = os.path.normcase(old_abs) == os.path.normcase(new_abs)

    if same_location and old_address == new_clean:
        return old_abs, 0

    if not same_location and os.path.exists(new_abs):
        raise FileExistsError(
            f"An address named '{new_clean}' already exists.\n"
            "Choose a different name; address folders are not merged automatically."
        )

    # Record every file before changing anything. Relative directories remain
    # valid after the containing address folder is renamed.
    entries = []
    for directory, _, filenames in os.walk(old_abs):
        relative_dir = os.path.relpath(directory, old_abs)
        for filename in filenames:
            entries.append({
                "relative_dir": relative_dir,
                "original_name": filename,
                "desired_name": _address_filename(filename, old_address, new_clean),
                "temp_path": None,
                "final_path": None,
            })

    _rename_folder_case_safe(old_abs, new_abs)

    try:
        # Stage every file first so desired names cannot collide with source
        # names that have not yet been processed.
        for entry in entries:
            directory = new_abs if entry["relative_dir"] == "." else os.path.join(
                new_abs, entry["relative_dir"]
            )
            source = os.path.join(directory, entry["original_name"])
            temp = os.path.join(directory, f".__address_rename_{uuid.uuid4().hex}")
            os.rename(source, temp)
            entry["temp_path"] = temp

        # Assign final names. unique_path guarantees that no existing document
        # is overwritten when normalized names happen to collide.
        for entry in entries:
            directory = os.path.dirname(entry["temp_path"])
            desired = os.path.join(directory, entry["desired_name"])
            final_path = unique_path(desired)
            os.rename(entry["temp_path"], final_path)
            entry["final_path"] = final_path
            entry["temp_path"] = None

    except Exception:
        # Best-effort transactional rollback: stage any already-finished files,
        # restore every original file name, then restore the original folder.
        rollback_staged = []
        for entry in entries:
            current = entry["final_path"] or entry["temp_path"]
            if current and os.path.exists(current):
                rollback_temp = os.path.join(
                    os.path.dirname(current),
                    f".__address_rollback_{uuid.uuid4().hex}",
                )
                try:
                    os.rename(current, rollback_temp)
                    rollback_staged.append((entry, rollback_temp))
                except Exception:
                    pass

        for entry, rollback_temp in rollback_staged:
            directory = new_abs if entry["relative_dir"] == "." else os.path.join(
                new_abs, entry["relative_dir"]
            )
            original = os.path.join(directory, entry["original_name"])
            try:
                os.rename(rollback_temp, original)
            except Exception:
                pass

        try:
            _rename_folder_case_safe(new_abs, old_abs)
        except Exception:
            pass
        raise

    return new_abs, len(entries)


# Same logic as rename_file, reused under a name that reads better at the
# import call site.
file_into_address = rename_file