import os
import shutil
import pathlib
import datetime
from send2trash import send2trash

def is_safe_path(path_str):
    """
    Checks if the path is safe to operate on (not a critical system directory).
    """
    if not path_str:
        return False
        
    p = pathlib.Path(path_str).resolve()
    
    # Critical system paths to block
    unsafe_roots = [
        pathlib.Path("C:/").resolve(),
        pathlib.Path("C:/Windows").resolve(),
        pathlib.Path("C:/Program Files").resolve(),
        pathlib.Path("C:/Program Files (x86)").resolve(),
        pathlib.Path("C:/Users").resolve(), # Don't allow operating on Users root
    ]
    
    # Check exact match or parents
    for unsafe in unsafe_roots:
        if p == unsafe:
            return False
            
    # Check if inside Windows or Program Files
    try:
        if p.is_relative_to(pathlib.Path("C:/Windows").resolve()):
            return False
        if p.is_relative_to(pathlib.Path("C:/Program Files").resolve()):
            return False
        if p.is_relative_to(pathlib.Path("C:/Program Files (x86)").resolve()):
            return False
    except ValueError:
        pass # Not relative to C drives usually
        
    return True

def scan_and_move(source_dir, dest_dir, extensions, log_callback=print, conflict_mode='timestamp'):
    """
    Scans source_dir for files matching extensions and moves them to dest_dir.
    
    Args:
        source_dir (str): Path to source directory.
        dest_dir (str): Path to destination directory.
        extensions (list): List of file extensions to move.
        log_callback (func): Function to handle logging.
        conflict_mode (str): 'timestamp', 'counter', 'overwrite', 'skip'.
    """
    
    # Safety Checks
    if not is_safe_path(source_dir):
        log_callback(f"Error: unsafe source path '{source_dir}'. Operation blocked.")
        return
    if not is_safe_path(dest_dir):
        log_callback(f"Error: unsafe destination path '{dest_dir}'. Operation blocked.")
        return

    # Normalize extensions to lowercase and ensure they start with dot
    normalized_exts = set()
    for ext in extensions:
        clean_ext = ext.strip()
        if not clean_ext.startswith('.'):
            clean_ext = '.' + clean_ext
        normalized_exts.add(clean_ext.lower())

    if not os.path.exists(source_dir):
        log_callback(f"Error: Source directory '{source_dir}' does not exist.")
        return
    
    if not os.path.exists(dest_dir):
        try:
            os.makedirs(dest_dir)
            log_callback(f"Created destination directory '{dest_dir}'.")
        except OSError as e:
            log_callback(f"Error creating destination directory: {e}")
            return

    moved_count = 0
    
    for root, dirs, files in os.walk(source_dir):
        for file in files:
            file_path = pathlib.Path(root) / file
            # Check extension
            if file_path.suffix.lower() in normalized_exts:
                dest_path = pathlib.Path(dest_dir) / file
                
                # Critical Bug Fix: Check if source and dest are the same file
                try:
                    if file_path.resolve() == dest_path.resolve():
                        log_callback(f"Skipped (Same Location): {file_path}")
                        continue
                except OSError:
                    # In case file doesn't exist yet (not possible for source) or other OS error
                    pass
                
                # Handle duplicate filenames
                if dest_path.exists():
                    if conflict_mode == 'skip':
                        log_callback(f"Skipped (Duplicate): {file_path}")
                        continue
                    elif conflict_mode == 'overwrite':
                        try:
                            if dest_path.exists():
                                send2trash(os.path.normpath(str(dest_path))) # SAFE DELETE
                                log_callback(f"Recycled duplicate: {dest_path}")
                        except Exception as e:
                            log_callback(f"Error preparing overwrite {dest_path}: {e}")
                            continue
                    elif conflict_mode == 'timestamp':
                        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                        new_name = f"{dest_path.stem}_{timestamp}{dest_path.suffix}"
                        dest_path = pathlib.Path(dest_dir) / new_name
                    elif conflict_mode == 'counter':
                        counter = 1
                        while dest_path.exists():
                            new_name = f"{dest_path.stem}_{counter}{dest_path.suffix}"
                            dest_path = pathlib.Path(dest_dir) / new_name
                            counter += 1
                
                try:
                    # Move the file
                    shutil.move(str(file_path), str(dest_path))
                    log_callback(f"Moved: {file_path} -> {dest_path}")
                    moved_count += 1
                except Exception as e:
                    log_callback(f"Error moving {file_path}: {e}")

    log_callback(f"Operation complete. Moved {moved_count} files.")

def cleanup_folders(target_dir, ignore_extensions, log_callback=print):
    """
    Deletes folders in target_dir that are empty or contain only files with extensions in ignore_extensions.
    Using Recycle Bin for safety.
    
    Args:
        target_dir (str): Path to directory to clean.
        ignore_extensions (list): List of file extensions that are safe to delete (e.g., ['.torrent', '.tmp']).
        log_callback (func): Function to handle logging.
    """
    if not is_safe_path(target_dir):
        log_callback(f"Error: unsafe target path '{target_dir}'. Operation blocked.")
        return

    if not os.path.exists(target_dir):
        log_callback(f"Error: Directory '{target_dir}' does not exist.")
        return

    # Normalize ignores
    normalized_ignores = set()
    for ext in ignore_extensions:
        clean_ext = ext.strip()
        if not clean_ext.startswith('.'):
            clean_ext = '.' + clean_ext
        normalized_ignores.add(clean_ext.lower())

    deleted_count = 0
    
    # topdown=False is crucial to delete children before parents
    for root, dirs, files in os.walk(target_dir, topdown=False):
        if root == target_dir:
            continue # Don't delete the root folder itself
            
        should_delete = True
        
        # Check if contains any non-ignored files
        for file in files:
            file_path = pathlib.Path(root) / file
            if file_path.suffix.lower() not in normalized_ignores:
                should_delete = False
                break
        
        # Check if contains any remaining subdirectories (that weren't deleted)
        if should_delete:
            try:
                # Re-check for subdirs because os.walk might be stale if we didn't delete them
                if any(os.scandir(root)): 
                     if any(entry.is_dir() for entry in os.scandir(root)):
                         should_delete = False
            except OSError:
                pass

        if should_delete:
            try:
                # Delete files first if they are ignored ones

                for file in files:
                    file_p = os.path.join(root, file)
                    send2trash(os.path.normpath(file_p)) # SAFE DELETE
                
                # Delete the directory
                # send2trash on directory also works, but if it is empty, rmdir is fine too.
                # However, to be consistent and allow recovery of the whole folder:
                send2trash(os.path.normpath(root))
                
                log_callback(f"Recycled folder: {root}")
                deleted_count += 1
            except Exception as e:
                log_callback(f"Error recycling '{root}': {e}")
        # else:
            # log_callback(f"Skipped '{root}' (not empty)")

    log_callback(f"Cleanup complete. Moved {deleted_count} folders to Recycle Bin.")
