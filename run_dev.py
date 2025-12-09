import sys
import subprocess
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import os
import signal

class RestartHandler(FileSystemEventHandler):
    def __init__(self, command):
        self.command = command
        self.process = None
        self.start_process()

    def start_process(self):
        if self.process:
            self.stop_process()

        print(f"Starting process: {' '.join(self.command)}")
        self.process = subprocess.Popen(self.command)

    def stop_process(self):
        if self.process:
            print("Stopping process...")
            # On Windows, terminate might not be enough for some GUI apps, but let's try
            self.process.terminate()
            try:
                self.process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.process.kill() # Force kill if it doesn't exit
            self.process = None

    def on_modified(self, event):
        if event.src_path.endswith(".py"):
            print(f"File changed: {event.src_path}")
            # Debounce a bit to avoid multiple restarts for a single save
            # (simple way is just to restart, a more complex way involves timers)
            # For simplicity here, we just restart.
            self.start_process()

if __name__ == "__main__":
    # The command to run your main application
    # We use 'uv run' here to ensure it uses the correct environment,
    # but 'python main.py' might also work if we are already inside 'uv run run_dev.py'
    # Let's stick to using the python executable executing this script to run the module,
    # or just 'python main.py' assuming the venv is active or we are in 'uv run'.
    # Actually, subprocess should inherit the environment, so 'python main.py' is cleaner if running via uv.

    command = [sys.executable, "main.py"]

    path = "."
    event_handler = RestartHandler(command)
    observer = Observer()
    observer.schedule(event_handler, path, recursive=True) # Recursive true to watch subdirectories
    observer.start()

    print(f"Watching for changes in {os.path.abspath(path)}...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        event_handler.stop_process()

    observer.join()
