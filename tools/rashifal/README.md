# Daily rashifal and numerology

`rashifal/<YYYY-MM-DD>.json` holds one day's rashifal for all 12 rashis and
the numerology day text for numbers 1-9, in English and Hindi. The Mantras
app downloads today's file (and the next two) from Cloudflare.

## How it is made

1. `sky.py` reads the sky at 6:00 AM India time: the Moon's rashi, degree and
   nakshatra, when the Moon moves to the next rashi, and the rashi of Surya,
   Mangal, Budh, Guru, Shukra and Shani. Every position is computed twice,
   with NASA JPL's DE421 ephemeris (Skyfield) and with PyEphem, and the run
   stops if they differ by more than 0.05 degrees. Lahiri ayanamsa, same
   formula as the app.
2. `generate.py` builds each rashi's text from those facts: the Moon's house
   (Chandra gochar), the house of the weekday's ruling planet (Monday: the
   nakshatra's nature), a note when the Moon changes rashi before 10 PM, and
   the day's festival from `calendar/<year>.json`. The upay follows the
   festival, a weak planet, a difficult Moon, or the weekday.
3. `texts.py` holds every sentence. All of it is our own writing. Public
   panchang sites are used only to check facts (Moon rashi, nakshatra,
   change times, planet ingress dates), never for text.

## Upkeep

`.github/workflows/rashifal.yml` runs on the 1st of every month: it writes
the next 400 days and removes days older than 30, then commits. Nothing
runs daily, because the sky can be computed ahead. Festival lines need
`calendar/<year>.json`, so add each new year's calendar as before; the
next monthly run fills them in.

By hand:

    pip install skyfield skyfield-data ephem
    python3 tools/rashifal/generate.py 2028-01-01 2028-12-31

Once a year, spot-check two or three dates on a public panchang site (Moon
rashi and the time it changes).

## Safety in the app

The app uses a day's file only if its `facts.moonRashi` matches the app's
own Moon calculation. Otherwise, or when offline, it shows the built-in
offline text as before.

## Fact check, 8 Dec 2026

| Fact | Ours | Public sites |
| --- | --- | --- |
| 9 Dec 2026 Moon | Vrishchik, enters Dhanu 8:59 PM IST | 9:00 PM (shubhpanchang.com, hindu-blog.com western India) |
| 9 Dec 2026 nakshatra | Jyeshtha | Jyeshtha (all three) |
| 10 Dec 2026 nakshatra | Mula | Moola (vedicmarga.com) |
| Guru ingress 2027 | Kark 25 Jan, Simha 26 Jun, Kanya 26 Nov | same dates (vedicmarga.com) |
| Shani into Mesh | 3 Jun 2027 | 3 Jun 2027 (ajmerastro.com) |
| Amavasya 8 Dec 2026 | from calendar/2026.json | matches |
