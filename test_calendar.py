import unittest
from datetime import date, datetime
from pathlib import Path

from icalendar import Calendar, Event

from my_calendar import DAY, NINE, almanac, merged_calendar


def read(name):
    events = Calendar.from_ical(Path(name).read_bytes()).walk("VEVENT")
    days = {}
    for event in events:
        start = event.decoded("DTSTART")
        day = start.date() if isinstance(start, datetime) else start
        if day in days:
            raise AssertionError(f"{name}: duplicate {day}")
        days[day] = event
    return days


class Subscriptions(unittest.TestCase):
    def test_almanac(self):
        days = read("almanac.ics")
        year = min(days).year
        first, stop = date(year, 1, 1), date(year + 2, 1, 1)
        self.assertEqual(set(days), {first + i * DAY for i in range((stop - first).days)})
        for day, event in days.items():
            self.assertEqual(event.decoded("DTEND"), day + DAY)
            self.assertRegex(str(event["DESCRIPTION"]), r"^✅宜：.+\n❌️忌：.+$")

    def test_incomplete_source(self):
        with self.assertRaises(ValueError):
            almanac(2028, lambda url: b"[]")

    def test_calendar(self):
        days = read("calendar.ics")
        self.assertTrue(days)
        for day, event in days.items():
            if NINE.search(str(event["SUMMARY"])) and type(event.decoded("DTSTART")) is date:
                self.assertEqual(event.decoded("DTEND"), day + DAY)

    def test_cross_year_and_order(self):
        source = Calendar()
        for kind, title in [("festival", "纪念日"), ("solarTerm", "『冬二九』"),
                            ("solarTerm", "『冬至』"), ("holiday", "假期")]:
            event = Event()
            event.add("uid", f"test_{kind}_{title}")
            event.add("summary", title)
            event.add("description", title)
            event.add("dtstart", date(2026, 12, 31))
            event.add("dtend", date(2027, 1, 9 if "二九" in title else 1))
            source.add_component(event)
        events = merged_calendar(source.to_ical()).walk("VEVENT")
        self.assertEqual(len(events), 1)
        self.assertEqual(str(events[0]["SUMMARY"]), "假期 · 『冬至』 · 纪念日 · 『冬二九』")
        self.assertEqual(str(events[0]["DESCRIPTION"]), "假期\n\n『冬至』\n\n纪念日\n\n『冬二九』")
        self.assertEqual(events[0].decoded("DTEND"), date(2027, 1, 1))
