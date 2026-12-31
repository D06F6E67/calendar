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

    def test_itab_solar_festivals(self):
        days = read("festivals.ics")
        first = min(days).year
        for year in (first, first + 1):
            expected = {(12, 24): "平安夜", (12, 25): "圣诞节", (10, 31): "万圣夜",
                        (11, 1): "万圣节", (9, 10): "教师节", (1, 1): "元旦"}
            for (month, day), name in expected.items():
                self.assertIn(name, days[date(year, month, day)]["summary"].split(" · "))
            for month, start, name in ((5, 8, "母亲节"), (6, 15, "父亲节")):
                matches = [d for d, e in days.items() if d.year == year and name in e["summary"]]
                self.assertEqual(len(matches), 1)
                d = matches[0]
                self.assertEqual((d.month, d.weekday()), (month, 6))
                self.assertTrue(start <= d.day < start + 7)

    def test_festivals(self):
        days = read("festivals.ics")
        first = min(days).year
        years = (first, first + 1)
        for year in years:
            labels = [label for d, e in days.items() if d.year == year
                      for label in e["summary"].split(" · ")]
            self.assertCountEqual([x for x in labels if x in TERMS], TERMS)
            for name in ("春节 元宵节 龙头节 上巳节 清明节 端午节 七夕节 中元节 中秋节 "
                         "重阳节 冬至节 腊八节 除夕 北小年 南小年 元旦 妇女节 植树节 "
                         "劳动节 青年节 儿童节 建党节 建军节 教师节 国庆节").split():
                self.assertIn(name, labels)
        for day, (label, _) in schedule(Path("calendar.ics"), years).items():
            self.assertIn(label, days[day]["summary"])
