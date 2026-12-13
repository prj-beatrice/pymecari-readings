import unittest

from pymecari_readings import Mecari


class ReadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reader = Mecari()

    def test_readings(self):
        for text, expected in [
            ("今日は学校へ行こう。", "きょうはがっこうへいこう"),
            ("ご飯を食べる。", "ごはんをたべる"),
            ("東京", "とうきょう"),
            ("10～15％", "じゅうからじゅうごぱーせんと"),
            ("Power Off", "ぱわーおふ"),
            ("今日は\n学校へ。", "きょうはがっこうへ"),
        ]:
            with self.subTest(text=text):
                self.assertEqual(self.reader.read(text), expected)

    def test_silence_and_unknowns(self):
        self.assertEqual(self.reader.read_with_unknowns("あ、い"), ("あ い", []))
        self.assertEqual(self.reader.read_with_unknowns("あ𠀋い"), ("あ い", ["𠀋"]))
        self.assertEqual(self.reader.read("あ𠀋い"), "あい")
        self.assertEqual(
            self.reader.read_with_unknowns("𠀋と𠀋"), (" と ", ["𠀋", "𠀋"])
        )

    def test_empty_input(self):
        for text in ["", " \t\n　"]:
            self.assertEqual(self.reader.read_with_unknowns(text), ("", []))

    def test_invalid_input(self):
        for value in [None, 1, b"text"]:
            with self.assertRaises(TypeError):
                self.reader.read(value)
        with self.assertRaises(UnicodeEncodeError):
            self.reader.read("\ud800")

    def test_independent_instances(self):
        other = Mecari()
        self.assertEqual(other.read("東京"), "とうきょう")
        del other
        self.assertEqual(self.reader.read("東京"), "とうきょう")
