"""In-memory test cases: no temporary files, HID, installers, or baseline writes."""
import hashlib,json,unittest
from pathlib import Path
from unittest.mock import patch
import verify_release as v
h="a"*64
class Tests(unittest.TestCase):
    def test_parse(self): self.assertEqual(v.parse(f"{h}  a/b.txt\n"),{"a/b.txt":h})
    def test_duplicate(self):
        with self.assertRaises(ValueError): v.parse(f"{h}  One.txt\n{h}  ONE.txt")
    def test_parent(self):
        with self.assertRaises(ValueError): v.parse(f"{h}  foo/../bar")
    def test_empty(self):
        with self.assertRaises(ValueError): v.parse("")
    def test_drive(self):
        with self.assertRaises(ValueError): v.parse(f"{h}  C:/bar")
    def test_double_separator(self):
        with self.assertRaises(ValueError): v.parse(f"{h}  a//b")
    def test_trailing_dot(self):
        with self.assertRaises(ValueError): v.parse(f"{h}  foo./bar")
    def test_invalid_digest(self):
        with self.assertRaises(ValueError): v.parse(f"{h[:-1]}  ok")
    def test_duplicate_json(self):
        with self.assertRaises(ValueError): json.loads('{"x":1,"x":2}',object_pairs_hook=v.object_unique)
    def test_require_optimized_build(self):
        with self.assertRaisesRegex(ValueError,"test"): v.require(False,"test")
    def test_changed_anchor(self):
        with patch.object(v,"safe_child"), patch.object(v,"digest",return_value="0"*64):
            with self.assertRaisesRegex(ValueError,"checksum file changed"): v.inspect_folder(Path("fixture"),"1"*64)
    def test_actual_known_incomplete(self):
        r=v.check(v.ROOT); self.assertEqual(sum(r["files_including_checksum_lists"].values()),71); self.assertEqual(len(r["missing_local_references"]),3)
if __name__=="__main__": unittest.main()
