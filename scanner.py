import os
import database
from PyQt6.QtCore import QThread, pyqtSignal

# File extensions mapping
MEDIA_TYPES = {
    'video': {'.mp4', '.mkv', '.avi', '.mov', '.webm', '.flv', '.wmv', '.m4v'},
    'audio': {'.mp3', '.flac', '.wav', '.m4a', '.aac', '.ogg', '.wma'},
    'image': {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff'},
    'book': {'.pdf', '.epub', '.mobi', '.cbz', '.cbr', '.djvu'}
}

def get_file_type(extension):
    ext = extension.lower()
    for mtype, extensions in MEDIA_TYPES.items():
        if ext in extensions:
            return mtype
    return None

def scan_all_libraries():
    """Scans all libraries in the database and adds found media items."""
    libs = database.get_all_libraries()
    print(f"Scanning {len(libs)} libraries...")

    for lib in libs:
        lib_id, name, path, _ = lib
        if not os.path.exists(path):
            print(f"Library path not found: {path}")
            continue

        print(f"Scanning library: {name} ({path})")
        # Optional: Clear existing items to handle deletions?
        # For now, we utilize INSERT OR IGNORE, deletions are not handled yet.
        # database.clear_library_media(lib_id)

        for root, _, files in os.walk(path):
            for filename in files:
                _, ext = os.path.splitext(filename)
                media_type = get_file_type(ext)

                if media_type:
                    full_path = os.path.join(root, filename)
                    database.scan_add_media_item(lib_id, full_path, filename, media_type)

    print("Scan complete.")

if __name__ == "__main__":
    scan_all_libraries()
