import unittest
from datetime import date
from pathlib import Path

from generate_lunar import DAY, TERMS, schedule
from test_calendar import read


class TymeSubscriptions(unittest.TestCase):
    def test_daily(self):
        days = read("lunar.ics")
        year = min(days).year
        start = date(year, 1, 1)
        count = (date(year + 2, 1, 1) - start).days
        self.assertEqual(len(days), count)
        phases = set()
        for i in range(count):
            day = start + DAY * i
            event = days[day]
            self.assertEqual(event.decoded("dtend"), day + DAY)
            for key in ("生肖", "干支：", "月相：", "宜：", "忌："):
                self.assertIn(key, event["description"])
            phases.add(event["summary"].split(" · ")[-1])
        self.assertEqual(len(phases), 8)

    def test_festivals(self):
        days = read("festivals.ics")
        first = min(days).year
        years = (first, first + 1)
        for year in years:
            labels = [label for d, e in days.items() if d.year == year
                      for label in e["summary"].split(" · ")]
            self.assertCountEqual([x for x in labels if x in TERMS], TERMS)
            for name in ("春节", "端午节", "中秋节", "除夕"):
                self.assertIn(name, labels)
        for day, (label, _) in schedule(Path("calendar.ics"), years).items():
            self.assertIn(label, days[day]["summary"])
