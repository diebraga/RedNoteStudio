import tempfile
import unittest
from pathlib import Path
from posting_history import ensure_histories, TEMPLATES


class HistoryTests(unittest.TestCase):
    def test_only_missing_files_are_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ensure_histories(root)
            folder = root / "Suivi"
            self.assertEqual(set(p.name for p in folder.iterdir()), set(TEMPLATES))
            for name in TEMPLATES:
                existing = folder / name
                existing.write_bytes(b"private\n")
                other = next(p for p in folder.iterdir() if p != existing)
                other.unlink()
                before = existing.stat().st_mtime_ns
                ensure_histories(root)
                self.assertEqual(existing.read_bytes(), b"private\n")
                self.assertEqual(existing.stat().st_mtime_ns, before)
                self.assertEqual(other.read_text(), TEMPLATES[other.name])
                existing.write_bytes(b"")
                ensure_histories(root)
                self.assertEqual(existing.read_bytes(), b"")
            self.assertFalse((root / "Videos").exists())
