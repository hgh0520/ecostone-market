import io
import contextlib
import tempfile
import unittest
from pathlib import Path

import collect


def item(buy_id, time, awake=True):
    options = [("에코스톤 등급", None, "7"), ("에코스톤 고유 능력", "지력", "31")]
    if awake:
        options += [("에코스톤 각성 능력", None, "스매시 대미지 5 레벨 \n(5.00 )"), ("남은 전용 해제 가능 횟수", None, "2")]
    return {"item_name": "블루 에코스톤", "item_count": 1, "auction_price_per_unit": 123456,
            "date_auction_buy": time, "auction_buy_id": buy_id,
            "item_option": [{"option_type": a, "option_sub_type": b, "option_value": c} for a, b, c in options]}


class CollectTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name) / "data"

    def save(self, *items):
        self.out = io.StringIO()
        with contextlib.redirect_stdout(self.out):
            return collect.save([collect.to_row(i) for i in items], self.dir)

    def test_overlap_and_same_second(self):
        time = "2026-12-01T01:00:00.000Z"
        self.assertEqual(self.save(item("2", time), item("1", time)), 2)
        self.assertEqual(self.save(item("2", time), item("1", time)), 0)
        self.assertEqual(self.save(item("3", time), item("2", time)), 1)
        self.assertNotIn("warning", self.out.getvalue())

    def test_kst_month_and_values(self):
        self.save(item("1", "2026-11-30T14:59:59.000Z"), item("2", "2026-11-30T15:00:00.000Z"))
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ["2026-11.csv", "2026-12.csv"])
        self.assertEqual(collect.read_rows(self.dir / "2026-12.csv")[0],
                         ("2026-12-01 00:00:00", "2", "블루 에코스톤", "123456", "1",
                          "7", "지력", "31", "스매시 대미지 5 레벨 (5.00 )", "2"))

    def test_unawakened_is_kept(self):
        self.save(item("1", "2026-12-01T01:00:00.000Z", awake=False))
        self.assertEqual(collect.read_rows(self.dir / "2026-12.csv")[0][5:10], ("7", "지력", "31", "", ""))

    def test_gap_warning(self):
        self.save(item("1", "2026-12-01T01:00:00.000Z"))
        self.save(item("2", "2026-12-01T05:00:00.000Z"))
        self.assertIn("warning", self.out.getvalue())

    def test_empty(self):
        self.assertEqual(self.save(), 0)


if __name__ == "__main__":
    unittest.main()
