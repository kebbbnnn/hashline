import unittest
import sys
import os
import re

# Add the skill scripts directory to the path so we can import hashline
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.agent', 'skills', 'hashline_editing', 'scripts'))

from hashline import compute_hash, read_file_with_hashes, apply_hashline_edit

class TestHashline(unittest.TestCase):

    def test_compute_hash_consistency(self):
        """Test that hashing is deterministic and handles empty lines."""
        line = "print('hello')"
        h1 = compute_hash(line)
        h2 = compute_hash(line)
        self.assertEqual(h1, h2)
        self.assertEqual(len(h1), 4)
        
        # Test empty line
        empty_hash = compute_hash("   ")
        self.assertEqual(empty_hash, "    ")

    def test_read_file_format(self):
        """Test that read_file_with_hashes returns correct format."""
        content = "line1\nline2"
        output = read_file_with_hashes(content)
        lines = output.splitlines()
        self.assertEqual(len(lines), 2)
        self.assertTrue(re.match(r"1:[a-f0-9]{4}\|line1", lines[0]))
        self.assertTrue(re.match(r"2:[a-f0-9]{4}\|line2", lines[1]))

    def test_simple_edit(self):
        """Test a standard replace edit."""
        content = "line1\nline2\nline3"
        # Get hash for line 2
        hashed_view = read_file_with_hashes(content)
        line2_hash = hashed_view.splitlines()[1].split('|')[0].split(':')[1]
        
        anchor = f"2:{line2_hash}"
        success, result = apply_hashline_edit(content, anchor, anchor, "new2")
        self.assertTrue(success, msg=result)
        self.assertEqual(result, "line1\nnew2\nline3")

    def test_shifted_edit_proximity(self):
        """Test editing a line that has shifted position (proximity search)."""
        original = "target_line"
        original_view = read_file_with_hashes(original)
        target_hash = original_view.split('|')[0].split(':')[1]
        
        # File changes: inserted line at top
        shifted_content = "header\ntarget_line"
        
        # Agent tries to edit using OLD anchor (line 1)
        old_anchor = f"1:{target_hash}" 
        
        success, result = apply_hashline_edit(shifted_content, old_anchor, old_anchor, "edited_line")
        self.assertTrue(success, msg=f"Proximity search failed: {result}")
        self.assertEqual(result, "header\nedited_line")

    def test_ambiguous_hash_resolution(self):
        """Test that proximity logic picks the correct line when hashes collide (duplicate content)."""
        # Two identical lines
        content = "duplicate\nduplicate\nunique"
        hashed_view = read_file_with_hashes(content)
        
        hash_val = compute_hash("duplicate")
        
        # Try to edit the SECOND duplicate (line 2)
        anchor_line2 = f"2:{hash_val}"
        success, result = apply_hashline_edit(content, anchor_line2, anchor_line2, "edited_second")
        
        self.assertTrue(success)
        expected = "duplicate\nedited_second\nunique"
        self.assertEqual(result, expected)

    def test_invalid_anchor(self):
        """Test handling of non-existent anchors."""
        content = "line1"
        success, result = apply_hashline_edit(content, "1:badhash", "1:badhash", "new")
        self.assertFalse(success)
        self.assertIn("Error locating", result)

    def test_swapped_anchors(self):
        """Test fail safety when end anchor is before start anchor."""
        content = "line1\nline2\nline3"
        view = read_file_with_hashes(content)
        h1 = view.splitlines()[0].split('|')[0].split(':')[1]
        h3 = view.splitlines()[2].split('|')[0].split(':')[1]
        
        # Start at line 3, End at line 1 (Invalid)
        success, result = apply_hashline_edit(content, f"3:{h3}", f"1:{h1}", "new")
        self.assertFalse(success)
        self.assertIn("resolved end line", result.lower())

if __name__ == '__main__':
    unittest.main()
