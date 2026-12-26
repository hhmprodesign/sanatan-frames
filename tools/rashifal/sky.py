"""Planet positions for the daily rashifal, from two independent sources.

Every position is computed twice: with NASA JPL's DE421 ephemeris (through
Skyfield) and with PyEphem (VSOP87 / ELP theories). The two must agree, or
the generator stops. Longitudes are sidereal (Lahiri), the same formula the
app uses in lib/helper/astro.dart, so the app and this file always pick the
same rashi.

Install once:  pip install skyfield skyfield-data ephem
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import ephem
from skyfield.api import Loader
from skyfield.framelib import ecliptic_frame
from skyfield_data import get_skyfield_data_path

IST = timezone(timedelta(hours=5, minutes=30))

_load = Loader(get_skyfield_data_path(), expire=False)
_ts = _load.timescale(builtin=True)
_eph = _load('de421.bsp')
_earth = _eph['earth']
_SKY = {
    'sun': _eph['sun'], 'moon': _eph['moon'], 'mars': _eph['mars barycenter'],
    'mercury': _eph['mercury barycenter'], 'jupiter': _eph['jupiter barycenter'],
    'venus': _eph['venus barycenter'], 'saturn': _eph['saturn barycenter'],
}
_PYEPHEM = {
    'sun': ephem.Sun, 'moon': ephem.Moon, 'mars': ephem.Mars,
    'mercury': ephem.Mercury, 'jupiter': ephem.Jupiter, 'venus': ephem.Venus,
    'saturn': ephem.Saturn,
}
PLANETS = list(_SKY)

# Largest allowed gap between the two sources, in degrees. The Moon moves
# about 0.5 degrees an hour, so 0.05 is a few minutes of its motion.
TOLERANCE = 0.05


def ayanamsa(utc: datetime) -> float:
    """Lahiri ayanamsa, same formula as Astro.ayanamsa in the app."""
    days = (utc - datetime(2000, 1, 1, 12, tzinfo=timezone.utc)).total_seconds() / 86400
    return 23.85282 + (days / 365.25) * 0.0139694


def _tropical_skyfield(body: str, utc: datetime) -> float:
    t = _ts.from_datetime(utc)
    pos = _earth.at(t).observe(_SKY[body]).apparent()
    _, lon, _ = pos.frame_latlon(ecliptic_frame)
    return lon.degrees % 360


def _tropical_pyephem(body: str, utc: datetime) -> float:
    d = ephem.Date(utc.replace(tzinfo=None))
    b = _PYEPHEM[body](d)
    return math.degrees(ephem.Ecliptic(b, epoch=d).lon) % 360


def _gap(a: float, b: float) -> float:
    return abs((a - b + 180) % 360 - 180)


def sidereal(body: str, utc: datetime) -> tuple[float, float]:
    """(sidereal longitude, gap between the two sources in degrees)."""
    a = _tropical_skyfield(body, utc)
    b = _tropical_pyephem(body, utc)
    gap = _gap(a, b)
    if gap > TOLERANCE:
        raise ValueError(f'{body} at {utc}: sources differ by {gap:.3f} deg')
    return (a - ayanamsa(utc)) % 360, gap


@dataclass
class DayFacts:
    date: str                 # YYYY-MM-DD (India date)
    moon_rashi: int           # 0 Mesh … 11 Meen, at 6 AM IST
    moon_deg: float           # degrees into that rashi
    nakshatra: int            # 0 Ashwini … 26 Revati
    tithi: int                # 1-30 (16-30 = Krishna paksha), at 6 AM IST
    planets: dict             # body -> rashi
    moon_next_rashi_ist: str | None   # "HH:MM" if the Moon changes rashi before 10 PM IST
    max_gap: float            # largest source gap of the day, degrees


def facts(day: datetime) -> DayFacts:
    """Facts for an India calendar date, read at 6:00 AM IST (00:30 UTC)."""
    utc = datetime(day.year, day.month, day.day, 0, 30, tzinfo=timezone.utc)
    gaps = []
    rashis = {}
    lon = {}
    for body in PLANETS:
        l, g = sidereal(body, utc)
        lon[body] = l
        rashis[body] = int(l // 30)
        gaps.append(g)
    moon = lon['moon']
    elong = (moon - lon['sun']) % 360   # ayanamsa cancels out
    # When does the Moon enter the next rashi? It moves ~13 deg a day.
    left = 30 - moon % 30
    change = None
    hours = left / 0.55
    if hours < 17:  # maybe before 10 PM IST; refine by bisection
        lo, hi = 0.0, 17.5
        target = (int(moon // 30) + 1) % 12
        for _ in range(30):
            mid = (lo + hi) / 2
            l, _g = sidereal('moon', utc + timedelta(hours=mid))
            if int(l // 30) == target:
                hi = mid
            else:
                lo = mid
        when = (utc + timedelta(hours=hi)).astimezone(IST)
        if when.hour < 22:
            change = when.strftime('%H:%M')
    return DayFacts(
        date=day.strftime('%Y-%m-%d'),
        moon_rashi=int(moon // 30),
        moon_deg=round(moon % 30, 2),
        nakshatra=int(moon // (360 / 27)),
        tithi=int(elong // 12) + 1,
        planets={k: v for k, v in rashis.items() if k != 'moon'},
        moon_next_rashi_ist=change,
        max_gap=round(max(gaps), 4),
    )


if __name__ == '__main__':
    import sys
    d = datetime.strptime(sys.argv[1], '%Y-%m-%d') if len(sys.argv) > 1 else datetime.now(IST)
    print(facts(d))
