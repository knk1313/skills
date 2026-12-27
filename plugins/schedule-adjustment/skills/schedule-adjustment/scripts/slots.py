#!/usr/bin/env python3
"""予定のJSONから空き時間を出す（free）。文章の日付と曜日が合うか調べる（check）。"""
import argparse
import json
import re
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

WEEK = "月火水木金土日"


def moment(text, zone):
    value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    return value.replace(tzinfo=zone) if value.tzinfo is None else value.astimezone(zone)


def declined(event):
    return any(a.get("self") and a.get("responseStatus") == "declined" for a in event.get("attendees", []))


def load_events(path, zone):
    """1つのカレンダーの予定を、時間のある予定と終日の予定に分ける。"""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    owner = data.get("summary") if isinstance(data, dict) else None
    timed, whole = [], []
    for event in data["events"] if isinstance(data, dict) else data:
        mine = [a for a in event.get("attendees", []) if owner and a.get("email") == owner]
        if event.get("status") == "cancelled" or declined(event):
            continue
        if any(a.get("responseStatus") == "declined" for a in mine):
            continue
        title = event.get("summary", "（無題）").strip()
        start, end = event["start"], event["end"]
        if isinstance(start, dict) and "dateTime" not in start:
            whole.append((date.fromisoformat(start["date"]), date.fromisoformat(end["date"]), title))
            continue
        # 終日の予定は、旅行でも「予定なし」になることがあるので、上で注記に回してから見る
        if event.get("transparency") == "transparent":
            continue
        if isinstance(start, dict):
            start, end = start["dateTime"], end["dateTime"]
        timed.append((moment(start, zone), moment(end, zone), title))
    return timed, whole


def subtract(ranges, blocks):
    for left, right, *_ in blocks:
        rest = []
        for start, end in ranges:
            if right <= start or end <= left:
                rest.append((start, end))
                continue
            if start < left:
                rest.append((start, left))
            if right < end:
                rest.append((right, end))
        ranges = rest
    return ranges


def intersect(first, second):
    pairs = [(max(a, c), min(b, d)) for a, b in first for c, d in second]
    return sorted((s, e) for s, e in pairs if s < e)


def merge(ranges):
    result = []
    for start, end in sorted(ranges):
        if result and start <= result[-1][1]:
            result[-1] = (result[-1][0], max(end, result[-1][1]))
        else:
            result.append((start, end))
    return result


def day_label(day):
    return f"{day.month}月{day.day}日（{WEEK[day.weekday()]}）"


def label(start, end):
    last = "24:00" if end.date() > start.date() else f"{end.hour}:{end.minute:02}"
    return f"{day_label(start)}{start.hour}:{start.minute:02}〜{last}"


def clock(text, day, zone):
    if text == "24:00":
        return datetime.combine(day + timedelta(days=1), time(), zone)
    return datetime.combine(day, time(*map(int, text.split(":"))), zone)


def free(args):
    zone = ZoneInfo(args.tz)
    first, last = date.fromisoformat(args.first), date.fromisoformat(args.last)
    opening, closing = args.hours.split("-")
    fixed, movable, whole = [], [], []
    for path in args.busy + args.movable:
        timed, days = load_events(path, zone)
        whole += days
        for event in timed:
            soft = path in args.movable or (args.movable_title and re.search(args.movable_title, event[2]))
            (movable if soft else fixed).append(event)
    gap = timedelta(minutes=args.buffer)
    fixed = [(s - gap, e + gap, t) for s, e, t in fixed]
    ranges = []
    for n in range((last - first).days + 1):
        day = first + timedelta(days=n)
        if args.weekend or day.weekday() < 5:
            ranges.append((clock(opening, day, zone), clock(closing, day, zone)))
    for path in args.also:
        timed, _ = load_events(path, zone)
        ranges = intersect(ranges, merge([(s, e) for s, e, _ in timed]))
    least = timedelta(minutes=args.minutes)
    possible = [r for r in subtract(ranges, fixed) if r[1] - r[0] >= least]
    clear = [r for r in subtract(possible, movable) if r[1] - r[0] >= least]
    print("## 空き")
    print("\n".join(label(*r) for r in clear) or "なし")
    if movable:
        print("\n## 動かせる予定をずらせば空く")
        lines = []
        for start, end in possible:
            hits = [f"{t} {s:%H:%M}〜{e:%H:%M}" for s, e, t in sorted(movable) if s < end and start < e]
            if hits:
                lines.append(f"{label(start, end)}（{'、'.join(hits)}）")
        print("\n".join(lines) or "なし")
    notes = [(s, e, t) for s, e, t in sorted(whole) if s <= last and e > first]
    if notes:
        print("\n## 終日の予定（空きの計算には入れていない）")
        for start, end, title in notes:
            finish = end - timedelta(days=1)
            print(day_label(start) + (f"〜{day_label(finish)}" if finish > start else "") + f" {title}")


# 「1月8日（火）」「1月8日（火・祝日）」「1月8日（火祝）」と、括弧のない「1月8日火曜日」
DATE = re.compile(
    r"(?:(?:(\d{4})[年/／\-])?(?<!\d)(\d{1,2})[月/／\-])?(?<!\d)(\d{1,2})(日?)\s*"
    r"(?:[（(]\s*([月火水木金土日])(?:曜日?)?(?:[・･、,]?\s*祝日?)?\s*[)）]|([月火水木金土日])曜日?)"
)
JOINT = re.compile(r"[\s、,，・〜～~\-]*")


def day_of(year, month, day):
    try:
        return date(year, month, day)
    except ValueError:
        return None


def candidates(last, day):
    """月を省いた「9日（水）」が指しうる日を返す。直前の日付と同じ月か、日が戻っていれば翌月。"""
    values = [day_of(last.year, last.month, day)]
    if day < last.day:
        values.append(day_of(last.year + last.month // 12, last.month % 12 + 1, day))
    return values


def check(args):
    base = date.fromisoformat(args.base)
    text = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8")
    wrong = count = end = 0
    last, unknown = None, []
    for found in DATE.finditer(text):
        year, month, day, mark, boxed, bare = found.groups()
        weekday = boxed or bare
        if month:
            years = [int(year)] if year else [base.year + n for n in (-1, 0, 1)]
            near = [d for d in (day_of(y, int(month), int(day)) for y in years) if d]
            values = [min(near, key=lambda d: abs((d - base).days))] if near else []
        elif (bare or not mark) and (last is None or not JOINT.fullmatch(text, end, found.start())):
            continue  # 「会議室3（木）」「第3月曜」「残り2日 月曜から」のような、日付ではないもの
        elif last is None:
            unknown.append(found.group())
            continue
        else:
            values = [d for d in candidates(last, int(day)) if d]
        end = found.end()
        count += 1
        if not values:
            wrong += 1
            print(f"NG {found.group()}：ない日付")
            continue
        value = next((d for d in values if WEEK[d.weekday()] == weekday), values[0])
        last = value
        right = WEEK[value.weekday()]
        past = "、過ぎた日付" if value < base else ""
        if right != weekday or past:
            wrong += 1
            print(f"NG {found.group()}：{value.year}年{'' if month else f'{value.month}月'}は（{right}）{past}")
    print(f"曜日つきの日付 {count}件、NG {wrong}件")
    if not count and not unknown:
        print("注意：曜日つきの日付が見つからない")
    if unknown:
        print(f"注意：何月か分からず、確かめていない日付がある（{'、'.join(unknown)}）")
    return 1 if wrong else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    f = sub.add_parser("free", help="空き時間を出す")
    f.add_argument("--from", dest="first", required=True)
    f.add_argument("--to", dest="last", required=True)
    f.add_argument("--hours", default="10:00-18:00")
    f.add_argument("--minutes", type=int, default=60)
    f.add_argument("--buffer", type=int, default=0)
    f.add_argument("--tz", default="Asia/Tokyo")
    f.add_argument("--weekend", action="store_true")
    f.add_argument("--busy", action="append", default=[])
    f.add_argument("--movable", action="append", default=[])
    f.add_argument("--movable-title")
    f.add_argument("--also", action="append", default=[])
    c = sub.add_parser("check", help="日付と曜日が合うか調べる")
    c.add_argument("--base", required=True, help="今日の日付")
    c.add_argument("file")
    args = parser.parse_args()
    return free(args) if args.command == "free" else check(args)


if __name__ == "__main__":
    sys.exit(main())
