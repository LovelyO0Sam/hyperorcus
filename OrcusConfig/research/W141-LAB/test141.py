"""W141 synthetic offline regressions. Fixtures remain inside the dedicated lab."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import os
import stat
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import verify_release_files as v

LAB = Path(__file__).resolve().parent
LAB_EXPECTED = Path(r"D:\code\ViperV4Pro-OpenConfig\OrcusConfig\research\W141-LAB").resolve()
assert LAB == LAB_EXPECTED

def sha(blob):
    return hashlib.sha256(blob).hexdigest()

def makelines(files):
    return "".join(f"{sha(blob)}  {name}\n" for name, blob in sorted(files.items())).encode("ascii")

class ManifestTests(unittest.TestCase):
    def test_valid_case(self):
        files = {"a.bin": b"", "Panel.exe.config": b"demo"}
        expected = {name: sha(content) for name, content in files.items()}
        for payload in (makelines(files), makelines(files).replace(b"\n", b"\r\n"), makelines(files).rstrip(b"\n")):
            self.assertEqual(v.parse_manifest(payload), expected)
        self.assertEqual(v.parse_manifest((sha(b"").upper()+"  a.bin\n").encode()), {"a.bin": sha(b"")})

    def test_bad_names(self):
        names = [
            "", ".", "..", "../other.txt", "..\\other.txt", "a/b.bin", "a\\b.bin",
            "C:\\a.bin", "C:a.bin", "\\\\server\\share", "/a.bin", "\\a.bin",
            "a.bin:extra", "a.bin ", " a.bin", "a.bin.", "CON", "con.txt", "NUL.bin",
            "LPT1.bin", "com9.log", "AUX", "PRN.txt", "COM0", "a*.bin", "a?.bin",
            "a\0b", "a\tb.bin", "a\nb", "a\rb", "a b.bin", "SHA256SUMS.txt",
            "sha256sums.TXT", "x"*161, ".hidden", "-x", "café.bin",
        ]
        for name in names:
            with self.subTest(name=repr(name)), self.assertRaises(v.VerificationError):
                v.parse_manifest(f"{sha(b'')}  {name}\n".encode("utf-8"))

    def test_bad_syntax(self):
        d = sha(b"")
        for data in [b"", b"\n", b"\xef\xbb\xbf"+makelines({"a": b""}),
                     (d+" a\n").encode(), (d+" *a\n").encode(), (d+"   a\n").encode(),
                     ("z"*64+"  a\n").encode(), (d[:-1]+"  a\n").encode(),
                     (d+"0  a\n").encode(), (d+"  a\n\n").encode(),
                     (d+"  a\r").encode(), (d+"  a\nblank").encode(), b"x"*(v.MAX_MANIFEST+1),
                     makelines({f"a{i}": b"" for i in range(v.MAX_ENTRIES+1)})]:
            with self.subTest(length=len(data)), self.assertRaises(v.VerificationError):
                v.parse_manifest(data)

    def test_duplicate(self):
        for second in ["Panel.exe", "panel.exe", "PANEL.EXE"]:
            with self.subTest(second=second), self.assertRaisesRegex(v.VerificationError, "duplicate"):
                v.parse_manifest(makelines({"Panel.exe": b"1"})+makelines({second: b"2"}))

    def test_duplicate_json(self):
        with self.assertRaisesRegex(v.VerificationError, "duplicate"):
            json.loads('{"schema":"0x0134","schema":"0x0131"}', object_pairs_hook=v.unique_pairs)

class FixtureTests(unittest.TestCase):
    def setUp(self):
        # No paths from the release packages are used for writing.
        self.temp = tempfile.TemporaryDirectory(prefix="owned_fixture_", dir=LAB)
        self.root = Path(self.temp.name)
        assert self.root.resolve().is_relative_to(LAB)
        self.folder = self.root / "Synthetic-Package"
        self.folder.mkdir()
        self.files = {"only.exe": b"not an executable", "README.md": b"synthetic fixture",
                      "manifest.json": b'{"schema":"test"}'}
        self.raw = makelines(self.files)
        self.spec = v.FolderSpec(self.folder.name, len(self.files), sha(self.raw))
        for name, blob in self.files.items():
            (self.folder/name).write_bytes(blob)
        (self.folder/v.SUMS).write_bytes(self.raw)

    def tearDown(self):
        # Use only the temporary folder allocated by this test, with its
        # location checked again before cleanup.
        resolved = self.root.resolve()
        if resolved.parent != LAB or not resolved.name.startswith("owned_fixture_"):
            raise RuntimeError("refused cleanup outside independent lab")
        self.temp.cleanup()

    def check(self, spec=None):
        v.root_check(self.root)
        return v.verify_folder(self.root, spec or self.spec)

    def test_good(self):
        result = self.check()
        self.assertEqual(result.hashes, {name: sha(blob) for name, blob in self.files.items()})
        self.assertEqual(result.metadata, self.files["manifest.json"])

    def test_missing_file(self):
        (self.folder/"only.exe").unlink()
        with self.assertRaisesRegex(v.VerificationError, "missing=.*only.exe"):
            self.check()

    def test_missing_manifest(self):
        (self.folder/v.SUMS).unlink()
        with self.assertRaisesRegex(v.VerificationError, "missing SHA256SUMS"):
            self.check()

    def test_hash_mismatch(self):
        (self.folder/"only.exe").write_bytes(b"wrong same-folder file")
        with self.assertRaisesRegex(v.VerificationError, "SHA256 mismatch: only.exe"):
            self.check()

    def test_rewritten_files_and_manifest(self):
        self.files["only.exe"] = b"another release"
        (self.folder/"only.exe").write_bytes(self.files["only.exe"])
        (self.folder/v.SUMS).write_bytes(makelines(self.files))
        with self.assertRaisesRegex(v.VerificationError, "pinned release"):
            self.check()

    def test_wrong_manifest_byte_representation(self):
        (self.folder/v.SUMS).write_bytes(self.raw.replace(b"\n", b"\r\n"))
        with self.assertRaisesRegex(v.VerificationError, "pinned release"):
            self.check()

    def test_wrong_version_folder(self):
        with self.assertRaises(FileNotFoundError):
            self.check(v.FolderSpec("Different-Version", len(self.files), sha(self.raw)))

    def test_unlisted_file(self):
        extra = self.folder/"another.exe"
        extra.write_bytes(b"not read")
        real_read = v.read_file
        watched = []
        def spy(path, *args, **kwargs):
            watched.append(path.name)
            return real_read(path, *args, **kwargs)
        with patch.object(v, "read_file", side_effect=spy):
            with self.assertRaisesRegex(v.VerificationError, "unexpected=.*another.exe"):
                self.check()
        self.assertEqual(watched, [v.SUMS])  # no package content read

    def test_subdirectory(self):
        (self.folder/"another").mkdir()
        with self.assertRaisesRegex(v.VerificationError, "ordinary regular file"):
            self.check()

    def test_unsafe_manifest_never_resolves_entry(self):
        (self.folder/v.SUMS).write_bytes(f"{sha(b'')}  ../other.bin\n".encode())
        real_read = v.read_file
        watched = []
        def spy(path, *args, **kwargs):
            watched.append(path.name)
            return real_read(path, *args, **kwargs)
        with patch.object(v, "read_file", side_effect=spy):
            with self.assertRaisesRegex(v.VerificationError, "unsupported relative filename"):
                self.check()
        self.assertEqual(watched, [v.SUMS])

    def test_case_changed_actual_filename(self):
        p = self.folder/"only.exe"
        intermediate = self.folder/"temporary-name"
        p.rename(intermediate)
        intermediate.rename(self.folder/"ONLY.EXE")
        with self.assertRaisesRegex(v.VerificationError, "file inventory differs"):
            self.check()

    def test_size_bound(self):
        with (self.folder/"only.exe").open("wb") as stream:
            stream.truncate(v.MAX_FILE+1)
        with self.assertRaisesRegex(v.VerificationError, "unexpected file size"):
            self.check()

    def test_change_after_snapshot(self):
        expected = v.inventory(self.folder)["only.exe"]
        (self.folder/"only.exe").write_bytes(b"another file with different length")
        with self.assertRaisesRegex(v.VerificationError, "file changed"):
            v.read_file(self.folder/"only.exe", expected)

    def test_change_before_final_inventory(self):
        real_read = v.read_file
        def changed(path, *args, **kwargs):
            result = real_read(path,*args,**kwargs)
            if path.name == "only.exe":
                (self.folder/"README.md").write_bytes(b"changed after already read")
            return result
        with patch.object(v, "read_file", side_effect=changed):
            with self.assertRaisesRegex(v.VerificationError, "directory changed"):
                self.check()

    def test_root_not_absolute(self):
        with self.assertRaisesRegex(v.VerificationError, "absolute"):
            v.root_check(Path("relative"))

class StatTests(unittest.TestCase):
    def test_links_and_nonregular_rejected(self):
        for mode, attrs, tag, nlink in [(stat.S_IFLNK, 0, 0, 1), (stat.S_IFREG, 0x400, 0, 1),
                                        (stat.S_IFREG, 0, 0xa000000c, 1), (stat.S_IFDIR, 0, 0, 1),
                                        (stat.S_IFREG, 0, 0, 2), (stat.S_IFREG, 0, 0, 0)]:
            obj = SimpleNamespace(st_mode=mode, st_file_attributes=attrs, st_reparse_tag=tag,
                                  st_nlink=nlink, st_size=0)
            with self.subTest(mode=mode, attrs=attrs, tag=tag, nlink=nlink), self.assertRaises(v.VerificationError):
                v.check_file(obj, "fixture")

class TargetTests(unittest.TestCase):
    def good(self):
        meta = {"schema":"0x0134","receiver_changed":False, "sensorlock":False,
                "artifacts":{"mouse":{"sha256":v.W134_HEX}},
                "mouse":{"file":v.W134_EXE,"sha256":v.W134_SHA,
                         "original_sha256":v.FACTORY_SHA,"images_in_order":["mouse"],
                         "app_usb_id":"37B0:0042","bootloader_usb_id":"37B0:0043"}}
        files = {v.W134_EXE:v.W134_SHA,"W134-RELEASE.hex":v.W134_HEX}
        return meta, files

    def check(self, meta, files):
        v.check_version(v.VerifiedFolder(files,json.dumps(meta).encode(),{}),
                        "0x0134",v.W134_EXE,v.W134_SHA,"W134-RELEASE.hex",v.W134_HEX)

    def test_identity(self):
        self.check(*self.good())

    def test_wrong_target_schema_payload(self):
        for path, bad in [
            (["schema"],"0x0131"), (["receiver_changed"],True), (["sensorlock"],True),
            (["mouse","file"],"Receiver.exe"), (["mouse","sha256"],"wrong"),
            (["mouse","app_usb_id"],"37B0:0036"), (["mouse","bootloader_usb_id"],"37B0:0042"),
            (["mouse","images_in_order"],["mouse","receiver"]),
            (["mouse","original_sha256"],"wrong"),
            (["artifacts","mouse","sha256"],"wrong"), (["artifacts","receiver"],{}),
        ]:
            meta, files = self.good()
            target = meta
            for sub in path[:-1]:
                target=target[sub]
            target[path[-1]]=bad
            with self.subTest(path=path), self.assertRaises(v.VerificationError):
                self.check(meta,files)

    def test_missing_mapped_payload(self):
        meta, files = self.good()
        del files["W134-RELEASE.hex"]
        with self.assertRaisesRegex(v.VerificationError, "release file identity"):
            self.check(meta,files)

    def test_wrong_recovery_or_host(self):
        cur_m, cur_f = self.good()
        old_m, old_f = self.good()
        old_m["schema"]="0x0131"
        old_m["mouse"].update(file=v.W131_EXE,sha256=v.W131_SHA)
        old_m["artifacts"]["mouse"]["sha256"]=v.W131_HEX
        old_f={v.W131_EXE:v.W131_SHA,"W131-RELEASE.hex":v.W131_HEX,
               **{n:sha(n.encode()) for n in ("mock.bin","Read131.exe","detail.bin","samples.bin")}}
        base = [
            v.VerifiedFolder(cur_f,json.dumps(cur_m).encode(),{}),
            v.VerifiedFolder({n:old_f[n] for n in (v.W131_EXE,"mock.bin","Read131.exe","detail.bin","samples.bin")}
                             | {"STOCK-mouse.exe":v.FACTORY_SHA},None,{}),
            v.VerifiedFolder(old_f,json.dumps(old_m).encode(),{}),
            v.VerifiedFolder({"OrcusCheck137.exe":v.W137_SHA},None,{}),
            v.VerifiedFolder({"OrcusFactory140.exe":v.W140_SHA,"OrcusFactory140.exe.config":v.W140_CONFIG_SHA},None,{})]
        all_ = {spec.name: folder for spec,folder in zip(v.SPECS,base)}
        v.cross_check(all_)
        for index, name in [(1,v.W131_EXE),(1,"STOCK-mouse.exe"),(1,"Read131.exe"),(1,"mock.bin"),
                            (1,"detail.bin"),(1,"samples.bin"),(3,"OrcusCheck137.exe"),
                            (4,"OrcusFactory140.exe"),(4,"OrcusFactory140.exe.config")]:
            before=base[index].hashes.pop(name)
            try:
                with self.subTest(index=index,name=name), self.assertRaises(v.VerificationError):
                    v.cross_check(all_)
            finally:
                base[index].hashes[name]=before

if __name__ == "__main__":
    unittest.main(verbosity=2)
