import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import datetime
from naming import next_export, recording_day
from uploader import select_video


class Naming(unittest.TestCase):
    def test_multiple_exports(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            old = root / 'vid-00008.mp4'
            old.touch()
            source = root / 'bubblegum-2026-12-16-164630-session.webm'
            day = datetime.fromisoformat('2026-12-16T16:46:30+00:00').astimezone().date()
            new = next_export(root, source)
            self.assertEqual(new.name, f'vid-00009-{day}.mp4')
            new.touch()
            self.assertEqual(next_export(root, source).name, f'vid-00010-{day}.mp4')
            self.assertEqual(select_video([old, new], '8'), old)
            self.assertEqual(select_video([old, new], '9'), new)
            with self.assertRaises(ValueError):
                select_video([new, root/'vid-00009.mp4'], '9')

    def test_session_and_fallback(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            screen = root / 'screen.webm'
            screen.touch()
            os.utime(screen, (1234567890, 1234567890))
            self.assertEqual(recording_day(root), datetime.fromtimestamp(1234567890).date())
            session = root / 'bubblegum-2026-07-01-233000-uuid'
            session.mkdir()
            expected = datetime.fromisoformat('2026-07-01T23:30:00+00:00').astimezone().date()
            self.assertEqual(recording_day(session), expected)
