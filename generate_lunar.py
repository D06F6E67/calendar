"""Generate two offline iOS subscriptions from calendar.ics and Tyme."""
import argparse
import re
from datetime import UTC, date, datetime
from functools import lru_cache
from pathlib import Path

from icalendar import Calendar
from tyme4py.culture import Phase
from tyme4py.solar import SolarDay

from my_calendar import CHINA, DAY, TERMS, make_event, new_calendar, save

ROOT = Path(__file__).resolve().parent
SCHEDULE = re.compile(r"「([^」]+) (假期|补班)」")
# iTab 在 Tyme 的公历节日之外单独添加的日期。
SOLAR_EXTRA = {(10, 31): "万圣夜", (11, 1): "万圣节",
               (12, 24): "平安夜", (12, 25): "圣诞节"}
LUNAR_EXTRA = {(12, 23): "北小年", (12, 24): "南小年"}


def schedule(source, years):
    result = {}
    for event in Calendar.from_ical(source.read_bytes()).walk("VEVENT"):
        match = SCHEDULE.search(str(event["summary"]))
        if not match:
            continue
        day = event.decoded("dtstart")
        if isinstance(day, datetime):
            day = day.date()
        if day.year in years:
            name, kind = match.groups()
            label = "休" if kind == "假期" else "班"
            note = str(event.get("description", "")).split("\n\n")[0]
            result[day] = (f"【{label}】{name}{kind}", note)
    for year in years:
        if year > datetime.now(CHINA).year and not any(d.year == year for d in result):
            print(f"{year} 年放假调休数据暂缺，仅发布节气、传统节日和黄历")
            continue
        if not all(date(year, m, 1) in result for m in (1, 5, 10)):
            raise ValueError(f"{year} 年假期安排不完整，请先更新 {source.name}")
    return result


@lru_cache(maxsize=36)
def phase_starts(year, month):
    # tyme4py 1.5.3 的 get_phase() 跨月回溯异常，直接计算当月八个阶段。
    return [(p.get_solar_day(), p.get_name())
            for p in (Phase.from_index(year, month, i) for i in range(8))]


def moon(solar, lunar):
    month = lunar.get_lunar_month()
    starts = phase_starts(month.get_year(), month.get_month_with_leap())
    return next(name for start, name in reversed(starts) if not start.is_after(solar))


def activities(items):
    return "、".join(item.get_name() for item in items) or "无"


def solar_festivals(day, solar):
    festival = solar.get_festival()
    if festival:
        yield festival.get_name()
    extra = SOLAR_EXTRA.get((day.month, day.day))
    if extra:
        yield extra
    if day.weekday() == 6:
        if day.month == 5 and 8 <= day.day <= 14:
            yield "母亲节"
        if day.month == 6 and 15 <= day.day <= 21:
            yield "父亲节"


def generate(year, source=ROOT / "calendar.ics"):
    years = (year, year + 1)
    shifts = schedule(source, years)
    holidays = new_calendar("iTab节气、传统节日与放假调休")
    daily = new_calendar("iTab黄历、干支与月相")
    stamp = datetime.now(UTC)
    for y in years:
        terms = []
        day = date(y, 1, 1)
        while day.year == y:
            solar = SolarDay.from_ymd(y, day.month, day.day)
            lunar = solar.get_lunar_day()
            month = lunar.get_lunar_month()
            lunar_date = month.get_name() + lunar.get_name()
            labels = []
            notes = [f"农历{lunar_date}"]
            if day in shifts:
                label, note = shifts[day]
                labels.append(label)
                if note:
                    notes.append(note)
            term = solar.get_term_day()
            if term.get_day_index() == 0:
                name = term.get_solar_term().get_name()
                terms.append(name)
                labels.append(name)
            labels.extend(solar_festivals(day, solar))
            festival = lunar.get_festival()
            if festival and festival.get_name() not in labels:
                labels.append(festival.get_name())
            extra = LUNAR_EXTRA.get((month.get_month_with_leap(), lunar.get_day()))
            if extra and extra not in labels:
                labels.append(extra)
            if labels:
                holidays.add_component(make_event(
                    "festivals", day, " · ".join(labels), "\n".join(notes), stamp))

            # 年柱与生肖均在春节切换，月柱按节气切换。
            cycle = month.get_lunar_year().get_sixty_cycle()
            animal = cycle.get_earth_branch().get_zodiac()
            phase = moon(solar, lunar)
            details = (
                f"农历{lunar_date} · 生肖{animal}\n"
                f"干支：{cycle}年 {lunar.get_month_sixty_cycle()}月 {lunar.get_sixty_cycle()}日\n"
                f"月相：{phase}\n"
                f"✅宜：{activities(lunar.get_recommends())}\n"
                f"❌忌：{activities(lunar.get_avoids())}"
            )
            daily.add_component(make_event(
                "lunar", day, f"黄历 · {lunar_date} · {phase}", details, stamp))
            day += DAY
        if len(terms) != 24 or set(terms) != TERMS:
            raise ValueError(f"{y} 年节气校验失败：{terms}")
    return holidays, daily


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, default=datetime.now(CHINA).year,
                        help="起始年份，连续生成两个自然年")
    parser.add_argument("target", choices=["all", "calendar", "almanac"],
                        nargs="?", default="all")
    args = parser.parse_args()
    festivals, lunar = generate(args.year)
    for target, filename, cal in (("calendar", "festivals.ics", festivals),
                                  ("almanac", "lunar.ics", lunar)):
        if args.target in ("all", target):
            save(ROOT / filename, cal)
            print(filename, len(cal.walk("VEVENT")))
