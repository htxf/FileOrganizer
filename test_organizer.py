import unittest
import os
import shutil
import tempfile
import pathlib
import organizer

class TestFileOrganizer(unittest.TestCase):
    def setUp(self):
        # Create a temporary directory
        self.test_dir = tempfile.mkdtemp()
        self.source_dir = os.path.join(self.test_dir, 'source')
        self.dest_dir = os.path.join(self.test_dir, 'dest')
        
        os.makedirs(self.source_dir)
        # Create some dummy files in source
        self.files_to_move = ['text1.txt', 'text2.TXT', 'image1.jpg']
        self.files_to_stay = ['script.py', 'data.json']
        
        for f in self.files_to_move + self.files_to_stay:
            with open(os.path.join(self.source_dir, f), 'w') as fh:
                fh.write('dummy content')
                
        # Create a subdirectory with files
        self.sub_dir = os.path.join(self.source_dir, 'subdir')
        os.makedirs(self.sub_dir)
        with open(os.path.join(self.sub_dir, 'sub_text.txt'), 'w') as fh:
            fh.write('subdir content')
            
        self.files_to_move.append('sub_text.txt') # logic flattens the structure to dest
        
        # We want to move .txt and .jpg
        self.extensions = ['.txt', 'jpg']

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_scan_and_move(self):
        # Mock log function
        logs = []
        def mock_log(msg):
            logs.append(msg)
            
        organizer.scan_and_move(self.source_dir, self.dest_dir, self.extensions, log_callback=mock_log)
        
        # Check destination
        for f in self.files_to_move:
            # Note: file names might be changed if duplicates, but here they are unique
            self.assertTrue(os.path.exists(os.path.join(self.dest_dir, f)), f"File {f} not found in dest")
            
        # Check source (moved files should be gone)
        self.assertFalse(os.path.exists(os.path.join(self.source_dir, 'text1.txt')))
        self.assertFalse(os.path.exists(os.path.join(self.sub_dir, 'sub_text.txt')))
        
        # Check source (other files should remain)
        self.assertTrue(os.path.exists(os.path.join(self.source_dir, 'script.py')))

    def test_cleanup_folders(self):
        # Create folder structure for cleanup
        cleanup_root = os.path.join(self.test_dir, 'cleanup_test')
        os.makedirs(cleanup_root)

        # 1. Empty folder
        empty_dir = os.path.join(cleanup_root, 'empty')
        os.makedirs(empty_dir)

        # 2. Folder with ignored files only
        ignored_dir = os.path.join(cleanup_root, 'ignored')
        os.makedirs(ignored_dir)
        with open(os.path.join(ignored_dir, 'file.torrent'), 'w') as f: f.write('x')
        with open(os.path.join(ignored_dir, 'temp.tmp'), 'w') as f: f.write('x')

        # 3. Folder with mixed files (should keep)
        mixed_dir = os.path.join(cleanup_root, 'mixed')
        os.makedirs(mixed_dir)
        with open(os.path.join(mixed_dir, 'file.torrent'), 'w') as f: f.write('x')
        with open(os.path.join(mixed_dir, 'important.txt'), 'w') as f: f.write('x')

        # 4. Folder with subfolder that will be deleted (should act recursively)
        parent_dir = os.path.join(cleanup_root, 'parent')
        child_dir = os.path.join(parent_dir, 'child_ignored')
        os.makedirs(child_dir)
        with open(os.path.join(child_dir, 'file.torrent'), 'w') as f: f.write('x')
        
        # Run cleanup
        logs = []
        organizer.cleanup_folders(cleanup_root, ['.torrent', '.tmp'], log_callback=lambda x: logs.append(x))

        # Asserts
        self.assertFalse(os.path.exists(empty_dir), "Empty directory was not deleted")
        self.assertFalse(os.path.exists(ignored_dir), "Ignored directory was not deleted")
        self.assertTrue(os.path.exists(mixed_dir), "Mixed directory was deleted")
        self.assertTrue(os.path.exists(os.path.join(mixed_dir, 'important.txt')), "Important file deleted")
        self.assertFalse(os.path.exists(child_dir), "Child ignored directory not deleted")
        self.assertFalse(os.path.exists(parent_dir), "Parent directory (now empty) was not deleted")

    def test_conflict_modes(self):
        # Create file in source and dest
        fname = "conflict.txt"
        src_file = os.path.join(self.source_dir, fname)
        dest_file = os.path.join(self.dest_dir, fname)
        
        with open(src_file, 'w') as f: f.write("source content")
        with open(dest_file, 'w') as f: f.write("dest content")
        
        # NOTE: scan_and_move moves file, so we need to recreate for each mode or handle sequentially
        
        # 1. Skip Mode
        src_mtime_before = os.path.getmtime(src_file)
        dest_mtime_before = os.path.getmtime(dest_file)
        
        organizer.scan_and_move(self.source_dir, self.dest_dir, ['.txt'], conflict_mode='skip')
        
        self.assertTrue(os.path.exists(src_file), "Source file should exist (skipped)")
        self.assertTrue(os.path.exists(dest_file), "Dest file should exist")
        self.assertEqual(os.path.getmtime(dest_file), dest_mtime_before, "Dest file was modified in skip mode")
        
        # 2. Overwrite Mode
        organizer.scan_and_move(self.source_dir, self.dest_dir, ['.txt'], conflict_mode='overwrite')
        
        self.assertFalse(os.path.exists(src_file), "Source file should be gone (moved)")
        with open(dest_file, 'r') as f: content = f.read()
        self.assertEqual(content, "source content", "Content should be from source")

        # 3. Counter Mode (Setup again)
        with open(src_file, 'w') as f: f.write("source content 2")
        # dest_file already has "source content"
        
        organizer.scan_and_move(self.source_dir, self.dest_dir, ['.txt'], conflict_mode='counter')
        
        self.assertFalse(os.path.exists(src_file), "Source file should be gone")
        expected_name = "conflict_1.txt"
        self.assertTrue(os.path.exists(os.path.join(self.dest_dir, expected_name)), f"{expected_name} not found")

if __name__ == '__main__':
    unittest.main()
