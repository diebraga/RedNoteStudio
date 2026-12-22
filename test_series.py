import unittest
from uploader import series_title


class SeriesTests(unittest.TestCase):
    def test_batch_and_retry(self):
        for topic in ("北京的冬天", "周末看电影", "洗碗"):
            title = "Day 6 | " + topic
            self.assertEqual(series_title(6, topic), title)
            self.assertEqual(series_title(6, title), title)
        self.assertEqual(series_title(7, "Day 6｜北京"), "Day 7 | 北京")

    def test_invalid(self):
        for day, topic in [(0, "北京"), (1, "Day 1 | "), (2, "English")]:
            with self.assertRaises(ValueError):
                series_title(day, topic)
