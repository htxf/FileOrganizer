import unittest
import os
import shutil
import tempfile
import organizer
import pathlib

class TestPathFix(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        
    def tearDown(self):
        try:
            shutil.rmtree(self.test_dir)
        except:
            pass

    def test_cleanup_mixed_slashes(self):
        # Create a folder structure using os.path.join (standard)
        # Structure: root/sub_trash/ignore.tmp
        root_dir = os.path.join(self.test_dir, 'root_clean')
        sub_trash = os.path.join(root_dir, 'sub_trash')
        os.makedirs(sub_trash)
        with open(os.path.join(sub_trash, 'ignore.tmp'), 'w') as f:
            f.write('x')
            
        # Construct path with forward slashes
        forward_slash_path = root_dir.replace(os.sep, '/')
        
        print(f"Testing cleanup on: {forward_slash_path}")
        
        logs = []
        organizer.cleanup_folders(forward_slash_path, ['.tmp'], log_callback=lambda x: logs.append(x))
        
        print("Logs from cleanup:")
        for log in logs:
            print(log)
            self.assertNotIn("Error recycling", log)
            self.assertNotIn("系统找不到指定的路径", log)

        # Verify sub_trash was deleted (Recycled)
        self.assertFalse(os.path.exists(sub_trash), "Subfolder was not recycled (mixed slash test)")
        self.assertTrue(os.path.exists(root_dir), "Root folder should be preserved")

if __name__ == '__main__':
    unittest.main()
