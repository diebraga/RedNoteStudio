import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from uploader import inventory, change, populate, URL, TITLE, BODY


class History(unittest.TestCase):
    def test_identity_and_interruption(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = sqlite3.connect(":memory:")
            file = root / "vid-00001.mp4"
            file.write_bytes(b"one")
            item, = inventory(db, root)
            self.assertEqual(item[2], "unverified")
            change(db, item, "pending")
            with self.assertRaises(ValueError):
                change(db, item, "pending")
            file.rename(root / "renamed.mp4")
            renamed, = inventory(db, root)
            self.assertEqual(renamed[2], "pending")
            change(db, renamed, "published")
            file.write_bytes(b"one")
            self.assertEqual([i[2] for i in inventory(db, root)], ["published"] * 2)
            file.write_bytes(b"two")
            self.assertEqual(inventory(db, root)[1][2], "ready")
            db.close()


class Browser(unittest.TestCase):
    def test_offline(self):
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            self.skipTest("Install Playwright to run the Chrome fixture")
        with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
            browser = pw.chromium.launch(channel=os.environ.get("TEST_BROWSER", "chrome") or None, headless=True)
            page = browser.new_page()
            page.route("**/*", lambda route: route.fulfill(content_type="text/html", body="""
            <input type=file accept="video/mp4"><input placeholder="标题">
            <div class="ProseMirror" contenteditable=true></div>
            <button onclick="document.title='published'">Publish</button>"""))
            page.goto(URL)
            video = Path(tmp) / "fake.mp4"
            video.write_bytes(b"test")
            calls = []
            populate(page, video, TITLE, BODY, lambda: calls.append(1))
            self.assertEqual(calls, [1])
            self.assertEqual(page.locator("input[placeholder]").input_value(), TITLE)
            self.assertIn("中文", page.locator("div").inner_text())
            self.assertEqual(page.title(), "")
            browser.close()


class Form(unittest.TestCase):
    def test_fill_only_after_reservation(self):
        from unittest.mock import MagicMock
        page = MagicMock(url=URL)
        file_input, title, editor = MagicMock(), MagicMock(), MagicMock()
        page.locator.side_effect = [file_input, title, editor]
        file_input.count.return_value = 1
        title.input_value.return_value = ""
        editor.evaluate.return_value = ""
        events = []
        file_input.set_input_files.side_effect = lambda name: events.append(name)
        populate(page, Path("sample.mp4"), TITLE, BODY, lambda: events.append("pending"))
        self.assertEqual(events, ["pending", "sample.mp4"])
        title.fill.assert_called_once_with(TITLE)
        editor.fill.assert_called_once_with(BODY)
        page.click.assert_not_called()

    def test_other_origin_rejected(self):
        from unittest.mock import MagicMock
        page = MagicMock(url="https://example.org/")
        page.locator.return_value.count.return_value = 1
        with self.assertRaises(ValueError):
            populate(page, Path("sample.mp4"), TITLE, BODY, self.fail)
        page.locator.return_value.set_input_files.assert_not_called()

    def test_existing_chrome_no_auto_send(self):
        from unittest.mock import patch
        from uploader import current_chrome
        path = Path("/tmp/lesson 1.mp4")
        with patch("uploader.subprocess.run") as run, patch("builtins.input", return_value=""), patch("builtins.print"):
            current_chrome(None, (path, "key", "ready"))
            self.assertEqual(run.call_count, 2)
            run.assert_any_call(["/usr/bin/open", "-a", "Google Chrome", URL], check=True)
            run.assert_any_call(["/usr/bin/open", "-R", str(path)], check=True)


class ExplicitUpload(unittest.TestCase):
    def test_local_only_and_duplicate_guard(self):
        import uploader as u
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp, patch.object(u, "HOME", Path(tmp)/"data"), \
                patch.object(u, "VIDEOS", Path(tmp)), patch.object(u, "current_chrome") as regular, \
                patch.object(u, "upload") as automated, patch("builtins.print"):
            file = Path(tmp)/"vid-00009.mp4"
            file.write_bytes(b"test")
            self.assertEqual(u.main(["inspect", "latest"]), 0)
            self.assertFalse(u.HOME.exists())
            for action in ("list", "status", "history"):
                u.main([action])
            regular.assert_not_called()
            automated.assert_not_called()
            u.main(["upload", "latest", "--day", "6"])
            regular.assert_called_once()
            automated.assert_not_called()
            u.main(["mark", "9", "uploaded", "--sha256", u.digest(file)])
            file.rename(Path(tmp)/"renamed.mp4")
            self.assertEqual(u.main(["inspect", "latest"]), 2)
            self.assertEqual(u.main(["upload", "latest", "--day", "6"]), 1)
            regular.assert_called_once()
