import unittest
import main as m


class Tests(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(
            m.evaluate(m.read("train.jsonl"), m.read("benign.jsonl"), 1)[
                "false_alarms_per_hour"
            ],
            0,
        )

    def test_change(self):
        r = m.evaluate(m.read("train.jsonl"), m.read("mixed.jsonl"))
        self.assertEqual(len(r["alerts"]), 1)
        self.assertIsNone(r["false_alarms_per_hour"])

    def test_threads(self):
        self.assertFalse(list(m.windows([[0, i, 1, 0] for i in range(5)])))
