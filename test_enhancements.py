import unittest
import os
import shutil
import tempfile
import organizer
import time

class TestEnhancements(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.source_dir = os.path.join(self.test_dir, 'source')
        self.dest_dir = os.path.join(self.test_dir, 'dest')
        os.makedirs(self.source_dir)
        os.makedirs(self.dest_dir)

    def tearDown(self):
        # Retry cleanup to avoid Windows file lock issues
        for i in range(3):
            try:
                shutil.rmtree(self.test_dir)
                break
            except OSError:
                time.sleep(0.1)

    def test_conflict_modes(self):
        fname = "conflict.txt"
        src_file = os.path.join(self.source_dir, fname)
        dest_file = os.path.join(self.dest_dir, fname)
        
        # 1. Skip Mode
        with open(src_file, 'w') as f: f.write("src")
        with open(dest_file, 'w') as f: f.write("dst")
        
        organizer.scan_and_move(self.source_dir, self.dest_dir, ['.txt'], conflict_mode='skip')
        
        self.assertTrue(os.path.exists(src_file))
        self.assertTrue(os.path.exists(dest_file))
        with open(dest_file, 'r') as f: self.assertEqual(f.read(), "dst")
        
        # 2. Overwrite Mode
        organizer.scan_and_move(self.source_dir, self.dest_dir, ['.txt'], conflict_mode='overwrite')
        
        self.assertFalse(os.path.exists(src_file))
        self.assertTrue(os.path.exists(dest_file))
        with open(dest_file, 'r') as f: self.assertEqual(f.read(), "src")
        
        # 3. Counter Mode
        with open(src_file, 'w') as f: f.write("src2")
        organizer.scan_and_move(self.source_dir, self.dest_dir, ['.txt'], conflict_mode='counter')
        
        self.assertFalse(os.path.exists(src_file))
        self.assertTrue(os.path.exists(dest_file)) # Original dest (src)
        with open(dest_file, 'r') as f: self.assertEqual(f.read(), "src")
        
        expected_new = os.path.join(self.dest_dir, "conflict_1.txt")
        self.assertTrue(os.path.exists(expected_new))
        with open(expected_new, 'r') as f: self.assertEqual(f.read(), "src2")

if __name__ == '__main__':
    unittest.main()
