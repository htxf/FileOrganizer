import unittest
import os
import shutil
import tempfile
import organizer

class TestBugFix(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        
    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_same_source_dest_overwrite(self):
        # Create a file
        fname = "important.txt"
        file_path = os.path.join(self.test_dir, fname)
        with open(file_path, 'w') as f:
            f.write("content")
            
        # Target is the same directory
        source_dir = self.test_dir
        dest_dir = self.test_dir
        
        # Run organizer with overwrite mode
        logs = []
        organizer.scan_and_move(source_dir, dest_dir, ['.txt'], 
                              log_callback=lambda x: logs.append(x),
                              conflict_mode='overwrite')
        
        # Assertions
        self.assertTrue(os.path.exists(file_path), "File was deleted!")
        with open(file_path, 'r') as f:
            self.assertEqual(f.read(), "content", "File content changed!")
            
        # Check logs for skip message
        found_skip = False
        for log in logs:
            if "Skipped (Same Location)" in log:
                found_skip = True
                break
        self.assertTrue(found_skip, "Did not log skip message")

if __name__ == '__main__':
    unittest.main()
