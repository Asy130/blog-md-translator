from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import time
import threading

def start_watcher(build_func):
    class Handler(FileSystemEventHandler):
        def on_any_event(self, event):
            if event.src_path.endswith(".md"):
                time.sleep(0.5)
                build_func()

    observer = Observer()
    observer.schedule(Handler(), "content", recursive=False)
    observer.start()

    def run():
        while True: time.sleep(1)
    threading.Thread(target=run, daemon=True).start()
