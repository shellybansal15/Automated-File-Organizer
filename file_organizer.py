
import os
import shutil

import time
import logging

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

home = os.path.expanduser("~")

source_dir = os.path.join(home, "Downloads")

dest_dir_ppt = os.path.join(home, "Desktop", "PPT")
dest_dir_uploads = os.path.join(home, "Desktop", "Uploads")
dest_dir_books = os.path.join(home, "Desktop", "Books")
dest_dir_images = os.path.join(home, "Desktop", "Images")

os.makedirs(dest_dir_ppt, exist_ok=True)
os.makedirs(dest_dir_uploads, exist_ok=True)
os.makedirs(dest_dir_books, exist_ok=True)
os.makedirs(dest_dir_images, exist_ok=True)

def makeUnique(dest, name):
    filename, extension = os.path.splitext(name)
    counter = 1

    while os.path.exists(os.path.join(dest, name)):
        name = f"{filename} ({counter}){extension}"
        counter += 1

    return name


def move(dest, entry, name):
    try:
        if os.path.exists(os.path.join(dest, name)):
            name = makeUnique(dest, name)

        shutil.move(entry.path, os.path.join(dest, name))

    except Exception as e:
        logging.error(f"Failed to move {name}: {e}")


class MoverHandler (FileSystemEventHandler):
    
    def on_created(self, event):
        print("Detected:", event.src_path)

        if event.is_directory:
            return
        with os.scandir(source_dir) as entries:
            for entry in entries:
                name = entry.name
                dest = source_dir

                if name.startswith("."):          # Ignore hidden files like .DS_Store
                    continue
                if not entry.is_file():
                    continue

                if name.lower().endswith('.mp4'):
                    dest = dest_dir_uploads
                    move(dest, entry, name)
                    logging.info(f"{name} moved to {os.path.basename(dest)}")

                elif name.lower().endswith('.ppt') or name.lower().endswith('.pptx'):
                    dest = dest_dir_ppt
                    move(dest, entry, name)
                    logging.info(f"{name} moved to {os.path.basename(dest)}")

                elif name.lower().endswith('.jpg') or name.lower().endswith('.jpeg') or name.lower().endswith('.png'):
                    dest = dest_dir_images
                    move(dest, entry, name)
                    logging.info(f"{name} moved to {os.path.basename(dest)}")

                elif name.lower().endswith('.epub') or name.lower().endswith('.m4b'):
                    dest = dest_dir_books
                    move(dest, entry, name)
                    logging.info(f"{name} moved to {os.path.basename(dest)}")




if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO,
                        format='%(asctime)s - %(message)s',
                        datefmt='%Y-%m-%d %H:%M:%S')
    path = source_dir                    # Name of the directory like here it is downloads 
    event_handler = MoverHandler()        #This Mover Handler is the class that we defined at the upper side
    observer = Observer()
    observer.schedule(event_handler, path, recursive=True)
    observer.start()
    try:
        while True:
            time.sleep(10)
    except KeyboardInterrupt:
        observer.stop()
    observer.join() 
