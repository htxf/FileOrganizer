# File Organizer & Cleanup Tool

A powerful, user-friendly Windows application to organize your files and clean up clutter.

**Developed with the assistance of [Antigravity](https://deepmind.google/technologies/antigravity/), an advanced AI coding agent.**

## ✨ Features

- **Smart Organization**: Automatically sort files into folders based on type (Images, Videos, Documents, Audio, Archives).
- **Custom Extensions**: Support for sorting specific file extensions of your choice.
- **Folder Cleanup**: Safely remove empty folders or folders containing only temporary/junk files.
- **Duplicate Handling**: Configurable conflict resolution:
  - Add Timestamp (Default)
  - Add Counter
  - Overwrite
  - Skip
- **Safety First**: Deletions and cleanup operations move files to the **Recycle Bin** by default — no accidental data loss.
- **Modern UI**: Native Windows "Vista-style" interface using `ttk` widgets for a seamless look and feel.
- **Multilingual**: Full support for English and Chinese (Simplified).

## 🚀 How to Use

### Running the Executable
1. Locate `FileOrganizer.exe` in the `dist` folder.
2. Double-click to launch.

### Running from Source
1. Install Python 3.x.
2. Install dependencies (Tkinter is usually included with Python).
   ```bash
   pip install send2trash
   ```
3. Run the application:
   ```bash
   python main.py
   ```

## 🛠 Usage Guide

### Organize Tab
1. Select the **Source Directory** (where your messy files are).
2. Select the **Destination Directory** (where you want them organized).
3. Check the file types you want to move.
4. Click **Start Organizing**.

### Cleanup Tab
1. Select the **Target Directory**.
2. Specify files to ignore (e.g., `.tmp`, `.ini`).
3. Click **Run Cleanup**.
   *Warning: This will delete folders that contain ONLY ignored files or are empty.*

## 📄 License
[MIT License](LICENSE)
