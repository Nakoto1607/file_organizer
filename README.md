# File Organizer

A simple desktop app that sorts the files in a folder (like Downloads) into tidy subfolders such as Images, Documents, Videos, and Audio. Works on Windows, macOS, and Linux. Built with Python and [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter).

## Features

- **Choose any folder** to organize: Downloads, Documents, Desktop, and so on
- **Tick the folders** you want files moved into
- **Add your own folders** and pick which file types go in them from a friendly list (for example, "PDF document (.pdf)"), so you never need to know what an extension is
- **Edit or delete** any folder, including the defaults
- **Info button** next to each folder to see which file types it holds
- **Progress bar** and a summary message when it finishes
- **Stays responsive** while moving large numbers of files, because the work runs in the background
- **Remembers your settings**: custom folders, ticked boxes, and the last folder you chose
- **Safe by default**: it asks before moving anything and never overwrites a file that already exists in the destination

## Download

Go to the [Releases page](https://github.com/<your-username>/file_organizer/releases) and download the file for your system:

| System | File |
|--------|------|
| Windows | `FileOrganizer-Windows.zip` |
| Mac with Apple Silicon (M1 or newer) | `FileOrganizer-macOS-AppleSilicon.zip` |
| Mac with an Intel chip | `FileOrganizer-macOS-Intel.zip` |
| Linux | `FileOrganizer-Linux.tar.gz` |

Not sure which Mac you have? Open the Apple menu, choose **About This Mac**, and look for "Chip" (Apple Silicon) or "Processor" (Intel).

### First launch

These apps are not code-signed (a signing certificate costs money every year), so your system will show a warning the first time. This is normal for small independent apps.

- **Windows:** right-click the zip and choose **Extract All**, then open the `FileOrganizer` folder and double-click `FileOrganizer.exe`. Keep the `_internal` folder next to the exe, because the app needs it. If you see "Windows protected your PC", click **More info**, then **Run anyway**.
- **macOS:** unzip the file, then right-click the app and choose **Open**, then **Open** again. If it is still blocked, go to **System Settings → Privacy & Security** and click **Open Anyway**.
- **Linux:** extract the archive, then run `./FileOrganizer` in a terminal. If it won't run, make it executable first with `chmod +x FileOrganizer`.

### Why can I trust it?

All of the code is in this repository. The files on the Releases page are built automatically by GitHub from that code (see [`.github/workflows/build.yml`](.github/workflows/build.yml)), not on a personal computer.

Some school and work computers block unsigned apps completely. If that happens, don't try to work around the policy. Run the app from source instead (below), if Python is allowed on that computer, or ask your IT team.

## Run from source

You need Python 3.8 or newer. Tkinter comes with Python on Windows and macOS. On Linux you may need to install it first:

```
sudo apt install python3-tk
```

Then:

```
git clone https://github.com/<your-username>/file_organizer.git
cd file_organizer
python -m venv venv
```

Activate the virtual environment:

```
# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

Install and start the app:

```
pip install -r requirements.txt
python main.py
```

## How to use

1. Click **Choose Folder** to pick the folder you want to organize (it starts on your Downloads folder).
2. Tick the folders you want files moved into.
3. Click the **i** button on a folder to see which file types it handles.
4. Use **Add Folder** to create your own, or **Edit** / **Delete** on any row to change the list.
5. Click **Organize Files**, confirm, and watch the progress bar.

> **Tip:** Files are moved, not copied, and there is no undo yet. Try the app on a test folder first.

## Default folders

| Folder    | File types               |
|-----------|--------------------------|
| Images    | .jpg, .jpeg, .png, .webp |
| Documents | .pdf, .txt               |
| Videos    | .mp4, .mov, .avi         |
| Audio     | .mp3, .wav               |

If two folders claim the same file type, the one higher in the list wins.

## How it works

- Only files directly inside the chosen folder are moved. Subfolders are left alone.
- Destination folders are created inside the chosen folder, and only when a file needs them.
- If a file with the same name already exists in the destination, it is skipped.
- Files that can't be moved (for example, ones open in another program) are counted and reported at the end.
- Your settings are saved in a small file called `.file_organizer_settings.json` in your home folder. Delete it to reset the app to its defaults.

## Build the apps yourself

Install PyInstaller and build for the system you're on:

```
pip install pyinstaller
python -m PyInstaller --noconfirm --windowed --collect-all customtkinter --name FileOrganizer main.py
```

On Windows this creates a folder at `dist/FileOrganizer` containing `FileOrganizer.exe` and an `_internal` folder. On macOS it creates `dist/FileOrganizer.app`. On Linux, add `--onefile` and leave out `--windowed` to get a single file.

PyInstaller can only build for the system it runs on, so the Releases page uses GitHub Actions to build all four versions. To publish a new release, push a version tag:

```
git tag v1.0.1
git push origin v1.0.1
```

## Project structure

```
file_organizer/
├── main.py                      # The whole app
├── requirements.txt             # Python dependencies
├── README.md
└── .github/
    └── workflows/
        └── build.yml            # Builds the Windows, macOS, and Linux apps
```

## Roadmap

- [ ] Undo the last organize
- [ ] Signed apps, so the first-launch warnings go away (needs a paid certificate)