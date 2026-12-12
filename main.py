from pathlib import Path
import shutil
from tkinter import filedialog, messagebox
import customtkinter as ctk
import threading
import queue
import json

# Friendly file types shown in the Add/Edit dialog: {category: [(extension, description), ...]}
FILE_TYPES = {
    "Images": [(".jpg", "JPEG photo"), (".jpeg", "JPEG photo"), (".png", "PNG image"), (".webp", "WebP image"), (".gif", "Animated GIF"), (".svg", "Vector image"), (".heic", "iPhone photo")],
    "Documents": [(".pdf", "PDF document"), (".txt", "Plain text"), (".docx", "Word document"), (".doc", "Word document (old)"), (".odt", "OpenDocument text"), (".rtf", "Rich text")],
    "Spreadsheets & Slides": [(".xlsx", "Excel spreadsheet"), (".csv", "CSV table"), (".pptx", "PowerPoint slideshow")],
    "Videos": [(".mp4", "MP4 video"), (".mov", "QuickTime video"), (".avi", "AVI video"), (".mkv", "MKV video")],
    "Audio": [(".mp3", "MP3 music"), (".wav", "WAV audio"), (".flac", "FLAC audio"), (".m4a", "M4A audio")],
    "Archives": [(".zip", "ZIP archive"), (".rar", "RAR archive"), (".7z", "7-Zip archive"), (".tar", "TAR archive"), (".gz", "GZ archive")],
    "Programs": [(".exe", "Windows program"), (".dmg", "Mac installer"), (".deb", "Linux package"), (".iso", "Disk image")],
}

# Where the app remembers your settings (in your home folder, works on every OS)
SETTINGS_FILE = Path.home() / ".file_organizer_settings.json"

# The folders the app starts with the first time it runs
DEFAULT_FOLDERS = {
    "Images": [".jpg", ".jpeg", ".png", ".webp"],
    "Documents": [".pdf", ".txt"],
    "Videos": [".mp4", ".mov", ".avi"],
    "Audio": [".mp3", ".wav"],
}

# Quick lookup: {".pdf": "PDF document", ...} used by the info button
EXT_NAMES = {ext: desc for items in FILE_TYPES.values() for ext, desc in items}

# ---------- The app ----------
class FileOrganizer(ctk.CTk): # Make a class that IS the window 
    def __init__(self):
        super().__init__() # Initialize the window itself
        
        self.title("File Organizer :3")
        self.geometry("600x700")
        
        # Data the app remembers
        downloads = Path.home() / "Downloads"
        self.target_folder = downloads if downloads.exists() else Path.home() # Default folder to organize
        self.folders = {name: list(exts) for name, exts in DEFAULT_FOLDERS.items()}
        self.saved_ticks = {} # Which boxes were ticked last time: {"Images": True, ...}
        
        self.load_settings() # Replace the defaults with saved settings, if there are any
        
        self.build_interface() # Create all the widgets
        self.protocol("WM_DELETE_WINDOW", self.on_close)  # Run on_close when the window is closed
    
    # ===== Interface =====
    def build_interface(self):
        # Row showing which folder will be organized
        self.folder_label = ctk.CTkLabel(self, text=f"Folder: {self.target_folder}")
        self.folder_label.pack(pady=(20, 5), padx=20)
        
        self.choose_button = ctk.CTkButton(self, text="Choose Folder :p", command=self.choose_folder)
        self.choose_button.pack(pady=5)
        
        # Scrollable box that holds one checkbox per folder
        self.folders_frame = ctk.CTkScrollableFrame(self, label_text="Move files into these folders :9")
        self.folders_frame.pack(pady=15, padx=20, fill="both", expand=True)
        
        self.folder_vars = {}  # Remembers which boxes are ticked: {"Images": BooleanVar, ...}
        self.refresh_checkboxes()  
        
        self.add_button = ctk.CTkButton(self, text="Add Folder", command=self.open_folder_dialog)
        self.add_button.pack(pady=(0, 10))
        
        # Progress bar, status text, and the main action button
        self.progress = ctk.CTkProgressBar(self)
        self.progress.set(0)  # 0 = empty, 1 = full
        self.progress.pack(pady=(0, 5), padx=20, fill="x")
        
        self.status_label = ctk.CTkLabel(self, text="Ready")
        self.status_label.pack()
        
        
        self.organize_button = ctk.CTkButton(self, text="Organize Files", command=self.organize_files)
        self.organize_button.pack(pady=(10, 20))
    
    def refresh_checkboxes(self):
        # Remove old checkboxes first so we never get duplicates
        for widget in self.folders_frame.winfo_children():
            widget.destroy()
        
        old_vars = self.folder_vars
        self.folder_vars = {}
        
        for name, exts in self.folders.items():
            # Keep the previous tick if it existed, otherwise start ticked
            var = old_vars.get(name, ctk.BooleanVar(value=self.saved_ticks.get(name, True)))
            self.folder_vars[name] = var
            
            row = ctk.CTkFrame(self.folders_frame, fg_color="transparent")
            row.pack(fill="x", pady=3)
            
            ctk.CTkCheckBox(row, text=name, variable=var).pack(side="left", padx=10)
            ctk.CTkButton(row, text="i", width=28, fg_color="gray40", command=lambda n=name: self.show_folder_info(n),).pack(side="left")
            
            # n=name saves THIS row's name; without it every button would use the last name
            ctk.CTkButton(row, text="Delete :9", width=60, fg_color="firebrick", command=lambda n=name: self.delete_folder(n),).pack(side="right", padx=5)
            ctk.CTkButton(row, text="Edit :p", width=60, command=lambda n=name: self.open_folder_dialog(n),).pack(side="right")    
    
    # ===== Actions =====
    def choose_folder(self):
        # Opens the system folder picker, starting in the current target
        chosen = filedialog.askdirectory(initialdir=self.target_folder)
        if chosen:  # Empty string means the user cancelled
            self.target_folder = Path(chosen)
            self.folder_label.configure(text=f"Folder: {self.target_folder}")
            self.save_settings()
    
    def load_settings(self):
        try:
            data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return # No file yet (first run) or it's damaged: keep the defaults
        if not isinstance(data, dict):
            return
        
        folders = data.get("folders")
        if isinstance(folders, dict) and all(isinstance(v, list) for v in folders.values()):
            self.folders = {name: list(exts) for name, exts in folders.items()}
        
        target = data.get("target_folder")
        if target and Path(target).is_dir():  # Ignore it if the folder was deleted or moved
            self.target_folder = Path(target)
        
        ticks = data.get("ticked")
        if isinstance(ticks, dict):
            self.saved_ticks = ticks
    
    def save_settings(self):
        data ={
            "target_folder": str(self.target_folder),
            "folders": self.folders,
            "ticked": {name: var.get() for name, var in self.folder_vars.items()},
        }
        try:
            SETTINGS_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
        except OSError:
            pass  # Failing to save shouldn't crash the app
    
    def on_close(self):
        self.save_settings()  # Also captures which boxes are ticked
        self.destroy()
    
    def show_folder_info(self, name):
        # Turns [".pdf", ".txt"] into a readable list for the popup
        lines = [f"• {EXT_NAMES.get(e, 'Other file type')}  ({e})" for e in self.folders[name]]
        messagebox.showinfo(f"{name} folder", "Files moved into this folder:\n\n" + "\n".join(lines))
    
    def open_folder_dialog(self, old_name=None):
        # old_name is None when adding, and the folder's name when editing
        dialog = ctk.CTkToplevel(self)
        dialog.title("Edit Folder :3" if old_name else "Add Folder :p")
        dialog.geometry("420x620")
        dialog.after(100, dialog.grab_set)  # Blocks the main window until this one closes
        
        ctk.CTkLabel(dialog, text="Folder name :)").pack(pady=(15, 0))
        name_entry = ctk.CTkEntry(dialog, width=250)
        name_entry.pack(pady=5)
        
        ctk.CTkLabel(dialog, text="Which files should go in this folder?").pack(pady=(10, 0))
        types_frame = ctk.CTkScrollableFrame(dialog, height=300)
        types_frame.pack(fill="both", expand=True, padx=20, pady=5)
        
        current = self.folders[old_name] if old_name else []  # Types already in this folder
        type_vars = {}  # {".pdf": BooleanVar, ...}
        for category, items in FILE_TYPES.items():
            ctk.CTkLabel(types_frame, text=category, font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(10, 2))
            for ext, desc in items:
                var = ctk.BooleanVar(value=ext in current)  # Pre-tick when editing
                type_vars[ext] = var
                ctk.CTkCheckBox(types_frame, text=f"{desc}  ({ext})", variable=var).pack(anchor="w", padx=10, pady=2)
        
        ctk.CTkLabel(dialog, text="Other file types (advanced, optional)").pack(pady=(10, 0))
        other_entry = ctk.CTkEntry(dialog, width=250, placeholder_text=".epub, .apk")
        other_entry.pack(pady=5)
        
        if old_name:  # Fill in the current values when editing
            name_entry.insert(0, old_name)
            extras = [e for e in current if e not in type_vars]  # Types not in our list
            other_entry.insert(0, ", ".join(extras))
    
        def on_save():
            # Collect ticked boxes, then add anything typed in the "Other" box
            exts = [e for e, v in type_vars.items() if v.get()]
            for e in other_entry.get().split(","):
                e = e.strip().lower()
                if not e:
                    continue
                if not e.startswith("."):
                    e = "." + e
                if e not in exts:
                    exts.append(e)
            self.save_folder(dialog, old_name, name_entry.get(), exts)
        ctk.CTkButton(dialog, text="Save", command=on_save).pack(pady=15)
    
    def save_folder(self, dialog, old_name, name, exts):
        name = name.strip()
        
        # Checks before saving
        if not name or not exts:
            messagebox.showwarning("Missing info", "Enter a folder name and pick at least one file type.", parent=dialog)
            return
        if any(c in name for c in '\\/:*?"<>|'):
            messagebox.showwarning("Invalid name", 'A folder name cannot contain \\ / : * ? " < > |', parent=dialog)
            return
        if name != old_name and name in self.folders:
            messagebox.showwarning("Already exists", f"A folder named '{name}' already exists.", parent=dialog)
            return
        
        if old_name and old_name != name:
            # Renamed: swap the key but keep the same position and tick state
            self.folders = {
                (name if k == old_name else k): (exts if k == old_name else v)
                for k, v in self.folders.items()
                }
            self.folder_vars[name] = self.folder_vars.pop(old_name)
        else:
            self.folders[name] = exts  # New folder, or same name with new file types
        
        self.refresh_checkboxes()
        self.save_settings()
        dialog.destroy()
    
    def organize_files(self):
        # 1. Work out which folders are ticked and which file type goes where
        ext_map = {}  # {".pdf": "Documents", ...}
        for name, exts in self.folders.items():
            if self.folder_vars[name].get():
                for e in exts:
                    ext_map.setdefault(e, name)  # If two folders share a type, the higher one wins
        
        if not ext_map:
            messagebox.showwarning("Nothing selected", "Tick at least one folder first.")
            return
        
        # 2. Find the files to move (list() takes a snapshot before we start moving)
        try:
            files = [
                f for f in self.target_folder.iterdir()
                if f.is_file() and f.suffix.lower() in ext_map
            ]
        except OSError:
            messagebox.showerror("Can't open folder", f"Couldn't read:\n{self.target_folder}")
            return
        
        if not files:
            messagebox.showinfo("Nothing to organize", "No matching files were found in this folder.")
            return
        
        if not messagebox.askyesno(
            "Organize files",
            f"Move {len(files)} file(s) in:\n{self.target_folder}\n\nContinue?",
        ):
            return
        
        # 3. Start the background worker and begin watching its messages
        self.organize_button.configure(state="disabled")  # Stops double-clicks while working
        self.progress.set(0)
        self.work_queue = queue.Queue()
        threading.Thread(target=self.move_files, args=(files, ext_map), daemon=True).start()
        self.check_queue()
    
    def move_files(self, files, ext_map):
        # Runs in the background thread. It must NEVER touch widgets,
        # so it only sends messages through the queue.
        moved = skipped = failed = 0
        total = len(files)

        try:
            for i, file in enumerate(files, start=1):
                dest_folder = file.parent / ext_map[file.suffix.lower()]
                target = dest_folder / file.name
                try:
                    dest_folder.mkdir(exist_ok=True)  # Only created when a file needs it
                    if target.exists():
                        skipped += 1  # Don't overwrite a file that's already there
                    else:
                        shutil.move(str(file), str(target))
                        moved += 1
                except OSError:
                    failed += 1  # File in use, no permission, etc.

                self.work_queue.put(("progress", i, total))
        finally:
            # Always tell the window we're finished, even if something unexpected went wrong
            self.work_queue.put(("done", moved, skipped, failed))
    
    def check_queue(self):
        # Runs in the main thread: reads the worker's messages and updates the window
        try:
            while True:
                message = self.work_queue.get_nowait()
                if message[0] == "progress":
                    _, i, total = message
                    self.progress.set(i / total)
                    self.status_label.configure(text=f"Moving {i} of {total}...")
                else:  # "done"
                    _, moved, skipped, failed = message
                    self.finish_organizing(moved, skipped, failed)
                    return  # Stop checking
        except queue.Empty:
            pass  # No new messages right now
        self.after(50, self.check_queue)  # Check again in 50 milliseconds
    
    def finish_organizing(self, moved, skipped, failed):
        self.status_label.configure(text="Done!")
        self.organize_button.configure(state="normal")
        
        summary = f"Moved: {moved}"
        if skipped:
            summary += f"\nSkipped (already existed): {skipped}"
        if failed:
            summary += f"\nCouldn't move: {failed}"
        messagebox.showinfo("Finished :3", summary)   
    
    def delete_folder(self, name):
        if messagebox.askyesno(
            "Delete folder",
            f"Remove '{name}' from the list?\n(Files already moved stay where they are.)",
        ):
            del self.folders[name]
            del self.folder_vars[name]
            self.refresh_checkboxes()
            self.save_settings()


# ---------- Run the app ----------
if __name__ == "__main__":
    app = FileOrganizer()
    app.mainloop() # keeps the window open and listening for clicks