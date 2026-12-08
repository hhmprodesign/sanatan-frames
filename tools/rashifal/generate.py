"""Writes rashifal/<YYYY-MM-DD>.json: our own daily rashifal and numerology.

Each day's text is built from that day's real sky (see sky.py): the Moon's
house from each rashi, the house of the weekday's ruling planet, the Moon's
nakshatra, a Moon rashi change during the day, and festivals from
calendar/<year>.json. All wording is our own (texts.py).

The app reads today's file from Cloudflare. It uses it only when the file's
Moon rashi matches the app's own calculation, and otherwise falls back to
the offline texts built into the app.

    python3 tools/rashifal/generate.py 2026-12-01 2027-12-31

Run it again before the last date runs out (each December, with the
calendar file for the next year).
"""
from __future__ import annotations

import json
import sys
import warnings
from datetime import datetime, timedelta
from pathlib import Path

warnings.filterwarnings('ignore')  # skyfield-data's old IERS file; not used
sys.path.insert(0, str(Path(__file__).parent))

import sky  # noqa: E402
import texts as T  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'rashifal'
VERSION = 1


def tone(house: int) -> str:
    if house in (1, 3, 6, 7, 10, 11):
        return 'good'
    if house in (4, 8, 12):
        return 'careful'
    return 'mixed'


def reduce(n: int) -> int:
    while n > 9:
        n = sum(int(c) for c in str(n))
    return n


def festivals(day: datetime) -> list[tuple[str, str]]:
    """(english, hindi) festival names for the day from the calendar file."""
    f = ROOT / 'calendar' / f'{day.year}.json'
    if not f.exists():
        return []
    cal = json.loads(f.read_text())
    months = list(cal['english'])
    key = day.strftime('%B %Y')
    if key not in cal['english']:
        return []
    hi_key = list(cal['hindi'])[months.index(key)]
    dd = day.strftime('%d')
    en = cal['english'][key].get(dd, [])
    hi = cal['hindi'][hi_key].get(dd, [])
    return [(e, h) for e, h in zip(en, hi) if not any(s in e for s in T.SKIP_FESTIVALS)]


def hindi_time(t: datetime) -> str:
    """9:00 PM -> 'रात 9:00', the way people say it."""
    part = ('सुबह' if 4 <= t.hour < 12 else 'दोपहर' if t.hour < 16
            else 'शाम' if t.hour < 19 else 'रात')
    return f'{part} {t.strftime("%-I:%M")}'


def pick(options, n):
    return options[n % len(options)]


def build(day: datetime) -> dict:
    f = sky.facts(day)
    idx = (day - datetime(2000, 1, 1)).days        # same as DailyTexts.dayIndex
    wd = day.weekday()                              # Mon = 0
    lord = T.WEEKDAY_LORD[wd]
    fests = festivals(day)
    nak_en, nak_hi = T.NAKSHATRA_EN[f.nakshatra], T.NAKSHATRA_HI[f.nakshatra]
    nature = T.NATURE[T.NAKSHATRA_NATURE[f.nakshatra]]

    rashis = []
    for r in range(12):
        house = (f.moon_rashi - r) % 12 + 1
        en, hi = [], []
        # 1. The Moon's house: the base of the day.
        m = pick(T.MOON_HOUSE[house - 1], idx + r)
        en.append(m[0]); hi.append(m[1])
        # 2. Today's ruling planet in your chart (Monday: the nakshatra).
        planet_good = None
        if lord == 'moon':
            en.append(nature[0].format(nak=nak_en)); hi.append(nature[1].format(nak=nak_hi))
        else:
            ph = (f.planets[lord] - r) % 12 + 1
            planet_good = ph in T.GOOD_HOUSES[lord]
            line = pick(T.PLANET_LINE[lord][planet_good], idx // 7 + r)
            en.append(line[0].format(p=T.PLANET_EN[lord], h=T.ORD_EN[ph - 1]))
            hi.append(line[1].format(p=T.PLANET_HI[lord], h=T.ORD_HI[ph - 1]))
        # 3. The Moon moves on during the day.
        if f.moon_next_rashi_ist:
            nh = house % 12 + 1
            s = T.MOON_SHIFT[tone(nh)]
            t12 = datetime.strptime(f.moon_next_rashi_ist, '%H:%M')
            en.append(s[0].format(t=t12.strftime('%-I:%M %p'), h=T.ORD_EN[nh - 1]))
            hi.append(s[1].format(t=hindi_time(t12), h=T.ORD_HI[nh - 1]))
        # 4. Festival.
        if fests:
            en.append(T.FESTIVAL_LINE[0].format(f=fests[0][0]))
            hi.append(T.FESTIVAL_LINE[1].format(f=fests[0][1]))

        # Upay: festival first, then a weak planet, then a difficult Moon,
        # otherwise the weekday's own.
        upay = None
        for e, _h in fests:
            for word, u in T.FESTIVAL_UPAY:
                if word in e:
                    upay = u
                    break
            if upay:
                break
        if upay is None and planet_good is False:
            upay = pick(T.PLANET_UPAY[lord], idx // 7 + r)
        if upay is None and house in (4, 8, 12):
            upay = pick(T.MOON_UPAY, idx + r)
        if upay is None:
            upay = pick(T.WEEKDAY_UPAY[wd], idx // 7 + r)

        rashis.append({'house': house, 'tone': tone(house),
                       'en': ' '.join(en), 'hi': ' '.join(hi),
                       'upayEn': upay[0], 'upayHi': upay[1]})

    # Numerology: personal day number 1-9 against the date's own number.
    u = reduce(reduce(day.year) + reduce(day.month) + reduce(day.day))
    numbers = []
    for n in range(1, 10):
        a, b = T.NUMBER_PLANET[n - 1], T.NUMBER_PLANET[u - 1]
        rel = ('same' if n == u else 'friend' if b in T.FRIENDS[a]
               else 'enemy' if b in T.ENEMIES[a] else 'neutral')
        base = pick(T.NUMBER_DAY[n - 1], idx + n)
        h = pick(T.HARMONY[rel], idx)
        numbers.append({'en': f'{base[0]} {h[0].format(u=u)}',
                        'hi': f'{base[1]} {h[1].format(u=u)}'})

    return {
        'version': VERSION,
        'date': f.date,
        'facts': {
            'readAt': '06:00 IST',
            'moonRashi': f.moon_rashi,
            'moonDegree': float(f.moon_deg),
            'moonNakshatra': f.nakshatra,
            'moonNextRashiAt': f.moon_next_rashi_ist,
            'tithi': f.tithi,
            'planets': f.planets,
            'dateNumber': u,
            'checkedWith': ['NASA JPL DE421 (Skyfield)', 'PyEphem'],
            'maxDifferenceDegrees': float(f.max_gap),
        },
        'rashi': rashis,
        'numbers': numbers,
    }


def main(argv):
    start = datetime.strptime(argv[1], '%Y-%m-%d')
    end = datetime.strptime(argv[2], '%Y-%m-%d')
    OUT.mkdir(exist_ok=True)
    d, n = start, 0
    while d <= end:
        data = build(d)
        (OUT / f'{data["date"]}.json').write_text(
            json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n')
        d += timedelta(days=1)
        n += 1
    print(f'wrote {n} days to {OUT}')


if __name__ == '__main__':
    main(sys.argv)
