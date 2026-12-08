#!/usr/bin/env python3
"""연가를 며칠 썼을 때 가장 길게 이어서 쉴 수 있는 기간을 찾는다.

쓰는 법:
    python3 leave_bridge.py data/holidays_2027.json --days 1
    python3 leave_bridge.py data/holidays_2027.json --days 2 --top 5 --avoid 2027-09-13

토요일, 일요일, 공휴일 파일에 적힌 날은 쉬는 날로 본다.
그 밖의 날은 근무일이고, 근무일에 연가를 쓰면 쉬는 날이 이어진다.
표준 라이브러리만 쓴다.
"""
import argparse
import datetime as dt
import json
import sys

WEEKDAYS = "월화수목금토일"


def load(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    names = {}
    for h in data["holidays"]:
        names[dt.date.fromisoformat(h["date"])] = h["name"]
    return data, names


def fmt(d):
    return f"{d.month}. {d.day}.({WEEKDAYS[d.weekday()]})"


def find(year, names, days, avoid):
    first, last = dt.date(year, 1, 1), dt.date(year, 12, 31)

    def is_off(d):
        return d.weekday() >= 5 or d in names

    results = {}
    d = first
    while d <= last:
        # 쉬는 기간의 첫날 후보: 전날이 근무일이거나 1월 1일인 날
        prev = d - dt.timedelta(days=1)
        if d == first or not is_off(prev):
            used, cur = [], d
            while cur <= last:
                if is_off(cur):
                    cur += dt.timedelta(days=1)
                    continue
                if len(used) < days and cur not in avoid:
                    used.append(cur)
                    cur += dt.timedelta(days=1)
                    continue
                break
            end = cur - dt.timedelta(days=1)
            if end >= d and len(used) == days:
                results[(d, end)] = used
        d += dt.timedelta(days=1)

    rows = []
    for (s, e), used in results.items():
        length = (e - s).days + 1
        inside = [f"{fmt(x)} {names[x]}" for x in sorted(names) if s <= x <= e]
        rows.append({"start": s, "end": e, "length": length, "leave": used, "holidays": inside})
    rows.sort(key=lambda r: (-r["length"], r["start"]))
    return rows


def main():
    p = argparse.ArgumentParser(description="연가로 가장 길게 쉬는 기간 찾기")
    p.add_argument("holidays", help="공휴일 JSON 파일")
    p.add_argument("--days", type=int, default=1, help="쓸 연가 일수 (기본 1)")
    p.add_argument("--top", type=int, default=5, help="보여 줄 후보 수 (기본 5)")
    p.add_argument("--avoid", nargs="*", default=[], help="연가를 쓸 수 없는 날 (YYYY-MM-DD)")
    a = p.parse_args()

    if a.days < 0:
        sys.exit("연가 일수는 0 이상이어야 합니다.")
    data, names = load(a.holidays)
    year = data["year"]
    avoid = {dt.date.fromisoformat(x) for x in a.avoid}
    rows = find(year, names, a.days, avoid)

    print(f"기준: {year}년, 연가 {a.days}일")
    print(f"공휴일 출처: {data.get('source', '적혀 있지 않음')}")
    print(f"공휴일 확인일: {data.get('checked_on', '적혀 있지 않음')}")
    print()
    print("| 순위 | 쉬는 기간 | 연속 일수 | 연가를 쓰는 날 | 기간 안의 공휴일 |")
    print("|---|---|---|---|---|")
    for i, r in enumerate(rows[: a.top], 1):
        leave = ", ".join(fmt(x) for x in r["leave"]) or "없음"
        hol = ", ".join(r["holidays"]) or "없음"
        print(f"| {i} | {fmt(r['start'])} ~ {fmt(r['end'])} | {r['length']}일 | {leave} | {hol} |")
    if not rows:
        print("| - | 조건에 맞는 기간이 없습니다 | - | - | - |")


if __name__ == "__main__":
    main()
