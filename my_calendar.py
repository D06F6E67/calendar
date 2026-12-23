"""Generate the two public calendar subscriptions."""
import argparse
import json
import re
from collections import defaultdict
from datetime import UTC, date, datetime, timedelta, timezone
from pathlib import Path
from urllib.request import urlopen

from icalendar import Calendar, Event

CHINA = timezone(timedelta(hours=8))
DAY = timedelta(days=1)
ALMANAC = "https://raw.githubusercontent.com/zqzess/openApiData/main/calendar_new/{year}/{year}.json"
YANG = "https://yangh9.github.io/ChinaCalendar/calendar.ics"
NINE = re.compile(r"冬[一二三四五六七八九]九")
TERMS = set("小寒 大寒 立春 雨水 惊蛰 春分 清明 谷雨 立夏 小满 芒种 夏至 小暑 大暑 "
            "立秋 处暑 白露 秋分 寒露 霜降 立冬 小雪 大雪 冬至".split())


def fetch(url):
    with urlopen(url, timeout=60) as response:
        return response.read()


def new_calendar(name):
    cal = Calendar()
    cal.add("prodid", "-//D06F6E67//Calendar//CN")
    cal.add("version", "2.0")
    cal.add("X-WR-CALNAME", name)
    cal.add("X-WR-TIMEZONE", "Asia/Shanghai")
    return cal


def make_event(kind, day, title, description, stamp):
    event = Event()
    event.add("uid", f"{kind}-{day:%Y%m%d}@d06f6e67.github.io")
    event.add("dtstamp", stamp)
    event.add("dtstart", day)
    event.add("dtend", day + DAY)
    event.add("summary", title)
    event.add("description", description)
    event.add("transp", "TRANSPARENT")
    return event


def almanac(year, load=fetch):
    cal = new_calendar("黄历宜忌")
    stamp = datetime.now(UTC)
    for y in (year, year + 1):
        months = json.loads(load(ALMANAC.format(year=y)))
        days = {}
        for month in months:
            for row in month["almanac"]:
                day = date(int(row["year"]), int(row["month"]), int(row["day"]))
                if day.year != y or day.month != int(month["month"]):
                    continue
                suit, avoid = row["suit"].strip(), row["avoid"].strip()
                if not suit or not avoid or day in days:
                    raise ValueError(f"{day} 宜忌缺失或重复")
                days[day] = f"✅宜：{suit}\n❌️忌：{avoid}"
        if len(days) != (date(y + 1, 1, 1) - date(y, 1, 1)).days:
            raise ValueError(f"{y} 年黄历数据不完整，只有 {len(days)} 天")
        for day, notes in sorted(days.items()):
            cal.add_component(make_event("almanac", day, "黄历", notes, stamp))
    return cal


def priority(event):
    kind = str(event["UID"]).split("_")[1:2]
    if kind and kind[0] in ("holiday", "compensateday", "CitizenHoliday", "PartialCitizenHoliday"):
        return 0
    return 1 if str(event["SUMMARY"]).strip("『』") in TERMS else 2


def merged_calendar(data):
    source = Calendar.from_ical(data)
    groups = defaultdict(list)
    for event in source.walk("VEVENT"):
        start, end = event.decoded("DTSTART"), event.decoded("DTEND")
        if end <= start:
            raise ValueError(f"无效日程 {event['UID']}")
        if isinstance(start, datetime):
            groups[start.date()].append(event)
            continue
        # 数九只显示首日。三伏等其他跨日事件按日参与合并。
        if NINE.search(str(event["SUMMARY"])):
            end = start + DAY
        while start < end:
            groups[start].append(event)
            start += DAY
    if not groups:
        raise ValueError("上游没有日程")

    cal = new_calendar("节假日、节气和纪念日")
    stamp = datetime.now(UTC)
    for day, events in sorted(groups.items()):
        events.sort(key=priority)
        titles = dict.fromkeys(str(e["SUMMARY"]) for e in events)
        notes = dict.fromkeys(str(e["DESCRIPTION"]) for e in events if e.get("DESCRIPTION"))
        result = make_event("calendar", day, " · ".join(titles), "\n\n".join(notes), stamp)
        # 保留补班时间和提醒，也适用于补班与节日重叠的日期。
        for event in events:
            if isinstance(event.decoded("DTSTART"), datetime):
                for key in ("DTSTART", "DTEND", "TRANSP", "STATUS"):
                    if key in event:
                        result[key] = event[key]
                for alarm in event.walk("VALARM"):
                    if "DESCRIPTION" not in alarm:
                        alarm.add("description", str(result["SUMMARY"]))
                    result.add_component(alarm)
                break
        cal.add_component(result)
    return cal


def save(path, cal):
    # 上游内容没变化时保留原有时间戳，避免每次同步都产生提交。
    data = cal.to_ical()
    path = Path(path)
    if path.exists():
        previous = path.read_bytes()
        if re.sub(rb"DTSTAMP:.*", b"", previous) == re.sub(rb"DTSTAMP:.*", b"", data):
            return
    temp = path.with_suffix(".ics.tmp")
    temp.write_bytes(data)
    temp.replace(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("target", choices=["all", "almanac", "calendar"], nargs="?", default="all")
    target = parser.parse_args().target
    if target in ("all", "almanac"):
        save("almanac.ics", almanac(datetime.now(CHINA).year))
    if target in ("all", "calendar"):
        save("calendar.ics", merged_calendar(fetch(YANG)))
