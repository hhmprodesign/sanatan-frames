# sanatan-frames

Live content for the **Mantras: Aarti, Kundli & Jaap** app ([erhrs/mantras](https://github.com/erhrs/mantras), on Google Play as `com.hhm.mantras`).

Everything in this repo is served as plain static files by Cloudflare at:

**https://sanatan-frames.hhmprodesign.workers.dev**

Edit a file here, commit to `main`, and Cloudflare publishes it in 1 to 2 minutes. Phones pick it up the next time the app opens (within about 10 minutes). No app update is needed.

---

## Contents

1. [What's in here](#whats-in-here)
2. [How it reaches the app](#how-it-reaches-the-app)
3. [Editing content by hand](#editing-content-by-hand)
4. [File formats](#file-formats)
5. [Automatic jobs (GitHub Actions)](#automatic-jobs-github-actions)
6. [Tools](#tools)
7. [Hosting (Cloudflare)](#hosting-cloudflare)
8. [Rules and cautions](#rules-and-cautions)

---

## What's in here

| Path | What it is | Who updates it |
|---|---|---|
| `frames.json` | The list of Status categories and images shown in the app | Daily status job (every night) |
| `status/<category>/*.jpg` | Status images, 1080×1920 | Daily status job |
| `config.json` | App settings: forced update, announcement, home switches, rashifal switch | By hand |
| `content/library.json` | All aartis, chalisas and stotras, per deity, Hindi + English | By hand |
| `content/quotes.json` | Thoughts of the day (Hindi + English) | By hand |
| `calendar/<year>.json` | Hindu calendar for one year: festivals per day (EN + HI) and tithi at sunrise | By hand, once a year |
| `rashifal/<YYYY-MM-DD>.json` | One day's rashifal (12 rashis) and numerology (1-9), EN + HI | Monthly rashifal job |
| `privacy.html` | Privacy policy, served at [/privacy](https://sanatan-frames.hhmprodesign.workers.dev/privacy) (the URL in the Play listing) | By hand |
| `web-youtube-links.json` | Live darshan links. Only old app versions (before 1.2.0) read it; the feature was removed. **Keep it.** | Nobody |
| `_headers` | Cache times for Cloudflare | Rarely |
| `wrangler.jsonc`, `.assetsignore` | Cloudflare config, and the files Cloudflare must not publish | Rarely |
| `tools/` | Generators for status images and rashifal files (not published) | Code changes |
| `.github/workflows/` | The two scheduled jobs (not published) | Code changes |

---

## How it reaches the app

```
 this repo (main) ──push──▶ Cloudflare Workers static assets ──HTTPS──▶ Mantras app
                             sanatan-frames.hhmprodesign.workers.dev     (keeps the last good copy;
                                                                          bundled copy if none)
```

- App **1.2.0 and newer** read only from Cloudflare (`ContentSource` in the app). They never read GitHub.
- App versions **before 1.2.0** read `frames.json` and `web-youtube-links.json` straight from `raw.githubusercontent.com`. That is why image links in `frames.json` are still raw GitHub URLs: the new app rewrites them to Cloudflare, and the old app uses them as they are.
- So this repo must stay **public** until almost nobody is on a version older than 1.2.0. After that it can be made private with no app change (Cloudflare deploys don't need it public).

What the app does when something goes wrong:

| File | App behaviour if it is missing, broken or offline |
|---|---|
| `config.json`, `content/*.json` | Ignores a broken file and keeps the last good copy on the phone, else the copy built into the app |
| `calendar/<year>.json` | Last good copy on the phone, else the calendar bundled in the app (current and next year only) |
| `rashifal/<date>.json` | Built-in offline text. A file is also ignored if its `facts.moonRashi` disagrees with the app's own Moon calculation |
| `frames.json` | Status tab shows an offline message; already-seen images stay cached for a day |

---

## Editing content by hand

Edit on GitHub (pencil icon), then **Commit changes** to `main`. If unsure whether your JSON is valid, paste it into https://jsonlint.com first. A broken file is ignored by the app, so a mistake never crashes it, but your change won't show either.

### `config.json`

| Setting | What it does |
|---|---|
| `minAppVersion` | Phones below this version get an update screen they can't skip. Example `"1.2.0"`. Leave `""` for none. **Only set it after that version is live on Play.** |
| `announcement` | A message card at the top of home. `null` = none. |
| `home` | Set `"status"`, `"jaap"`, `"jyotish"` or `"aarti"` to `false` to hide that section on home. |
| `liveRashifal` | Optional. `false` makes the app use its built-in offline rashifal text instead of `rashifal/` files. Missing or `true` = use the files. |

Announcement example:

```json
"announcement": {
  "id": "navratri-2027",
  "hi": "नवरात्रि के नए स्टेटस आ गए हैं",
  "en": "New Navratri statuses are here",
  "until": "2027-04-15"
}
```

Use a new `id` for every new message: anyone who closed a message won't see that `id` again. `until` is optional.

### `content/library.json` (aarti, chalisa, stotra)

- **Fix a typo:** find the item and edit `"text"` → `"hi"` or `"en"`.
- **Change the order:** move items, or whole deities, up or down.
- **Add an item** to a deity's `items`:

  ```json
  {
    "id": "ganesh_vandana_title",
    "title": {"hi": "गणेश वंदना", "en": "Ganesh Vandana"},
    "textId": "ganesh_vandana",
    "text": {"hi": "...", "en": "..."}
  }
  ```

  `id` and `textId` must be new, unique words (lowercase, underscores). **Never change the `id`/`textId` of an existing item**, or people lose it from their favourites.
- **Add a deity:** add a block to `deities` with `id`, `name` (hi/en), `image` and `items`. `image` must be a picture already in the app: `ganesh_ji`, `radha_krishna_ji`, `shiva_ji`, `durga_mata_ji`, `ram_ji`, `hanuman_ji`, `vishnuji`, `jaggnath_ji`, `khatu_shyam_ji`, `shani_dev_ji`, `saraswati_ji`, `laxmi_ji`, `maa_kali`, `gangaji`. A new picture needs an app update.

### `content/quotes.json`

Two lists of thoughts, `"hi"` and `"en"`. Add, remove or edit lines. The app picks one at random for home, and the daily status job also uses them for सुविचार statuses.

### `calendar/<year>.json`

Add next year's file **well before 1 January**. The rashifal job also reads it for festival lines, and the status job for festival tabs. See the format below.

---

## File formats

### `frames.json`

```json
{
  "categories": [
    {
      "id": "somvar",
      "titleEnglish": "Monday",
      "titleHindi": "सोमवार",
      "festivals": ["Maha Shivaratri", "महाशिवरात्रि"],
      "frames": [
        {
          "id": "somvar_ab12cd34",
          "imageUrl": "https://raw.githubusercontent.com/hhmprodesign/sanatan-frames/main/status/somvar/somvar_ab12cd34.jpg",
          "tags": ["shiv", "शिव"],
          "weekday": 1,
          "photo": {"x": 0.5, "y": 0.80, "size": 0.31, "shape": "circle"}
        }
      ]
    }
  ]
}
```

- `festivals` (optional): festival names that make this tab show up on that day.
- `weekday` (optional, per image): 1 = Monday … 7 = Sunday, the day a design is meant for.
- `photo` (optional): where the user's photo goes, as fractions of the image width/height. Old app versions ignore it.
- Keep the shape the same: every app version, old and new, reads this file.

### `calendar/<year>.json`

```json
{
  "metadata": {"year": 2027, "verified": false, "source": "How the dates were made and checked"},
  "english": {"January 2027": {"03": ["Saphala Ekadashi"], "05": ["Bhauma Pradosh Vrat"]}},
  "hindi":   {"जनवरी 2027": {"03": ["सफला एकादशी"]}},
  "tithi": {
    "source": "…",
    "english": {"2027-01-01": "Pausha Krishna Navami"},
    "hindi":   {"2027-01-01": "…"}
  }
}
```

`"verified": false` makes the app show a note that the dates are approximate. Set it to `true` once every entry has been checked against a panchang. 2027 has its main festivals checked against Drik Panchang (New Delhi); minor days outside May and August are still unchecked.

### `rashifal/<YYYY-MM-DD>.json`

```json
{
  "version": 1,
  "date": "2026-12-11",
  "facts": {"readAt": "06:00 IST", "moonRashi": 8, "moonNakshatra": 19, "tithi": 2, "planets": {"sun": 7}, "…": "…"},
  "rashi":   [{"house": 9, "tone": "mixed", "en": "…", "hi": "…", "upayEn": "…", "upayHi": "…"}],
  "numbers": [{"en": "…", "hi": "…"}]
}
```

`rashi` has 12 entries (Mesh first) and `numbers` has 9 (number 1 first). Generated, don't edit by hand. See [`tools/rashifal/README.md`](tools/rashifal/README.md).

---

## Automatic jobs (GitHub Actions)

Both jobs run only in this repo and commit straight to `main`, which redeploys Cloudflare. Public repos use no paid Actions minutes. Each can be run by hand from **Actions → (job) → Run workflow**.

### Daily status — [`daily-status.yml`](.github/workflows/daily-status.yml)

- **When:** every day at 00:05 India time (`35 18 * * *` UTC).
- **What:** runs `tools/daily_status.py`, then commits `frames.json` and `status/` as "Daily status YYYY-MM-DD".
- Festival tabs (from `calendar/<year>.json`) appear 10 days ahead and go away the day after, with 2 Hindi and 2 English designs each. Weekday tabs stay. Good Morning, सुविचार, Gita and Good Night tabs move forward a few designs every day. The list is kept at about 100 statuses.
- Image names come from their content, so an image never changes under the same name, and images no longer listed are deleted.
- Details: [`tools/README-daily-status.md`](tools/README-daily-status.md).

### Rashifal files — [`rashifal.yml`](.github/workflows/rashifal.yml)

- **When:** the 1st of every month, 7:00 AM India time.
- **What:** writes rashifal files for the next 400 days and removes files older than 30 days. Touches only `rashifal/`.
- Planet positions are computed twice (NASA JPL DE421 via Skyfield, and PyEphem); the run stops if they disagree. All wording is our own (`tools/rashifal/texts.py`); public panchang sites are used only to check facts, never for text.

After a job runs, check its result under the **Actions** tab. A red run changes nothing on the live site.

---

## Tools

Not published to Cloudflare (`tools/` is in `.assetsignore`).

| Tool | Use |
|---|---|
| `tools/daily_status.py` | Builds the day's status set. Try a date without writing: `python3 tools/daily_status.py --date 2027-03-20 --dry-run` |
| `tools/make_status.py` | Draws status designs (used by `daily_status.py`; can also be run on its own: `python3 tools/make_status.py <mantras repo> <out dir> [ids…]`) |
| `tools/backgrounds/*.webp` | 9:16 backgrounds (AI-made, no text, no deity) |
| `tools/assets/deities`, `tools/assets/fonts` | Deity art (the app owner's own images) and Devanagari fonts, so the job needs only this repo |
| `tools/rashifal/` | `sky.py` (planet positions), `texts.py` (all wording), `generate.py` (writes the day files) |

Local setup:

```bash
# Status images: Pillow built with raqm, for correct Hindi shaping
sudo apt-get install -y libraqm0 libfribidi0 libharfbuzz0b   # Linux
pip install pillow
python3 tools/daily_status.py --dry-run

# Rashifal files
pip install skyfield skyfield-data ephem
python3 tools/rashifal/generate.py 2028-01-01 2028-12-31
```

**Add a festival to status:** add it to `FESTIVALS` (or `MONTHLY`) in `tools/daily_status.py`, with the same name as in `calendar/<year>.json`.

---

## Hosting (Cloudflare)

- Cloudflare **Workers static assets**, free plan, no bandwidth limit. Config: [`wrangler.jsonc`](wrangler.jsonc) (`assets.directory` is the repo root; no Worker code runs).
- Connected to this GitHub repo: every push to `main` redeploys automatically.
- `.assetsignore` keeps `.git`, `.github`, `tools`, `wrangler.jsonc` and `README.md` off the site.
- [`_headers`](_headers) sets cache times: JSON lists and `content/` 10 minutes, calendar and rashifal 1 hour, status images 1 day.
- The Cloudflare account is shared with another project. Don't change account-level settings from here.

---

## Rules and cautions

- **Keep the repo public** until old app versions (before 1.2.0) are gone.
- **Keep `web-youtube-links.json`** for those old versions.
- **Don't rename or move** `frames.json`, `config.json`, `content/`, `calendar/` or `rashifal/`: their paths are built into the app.
- **Keep `frames.json` image links as raw GitHub URLs** while old versions are around.
- Set `minAppVersion` only after that version is live on Play.
- Status designs use our own deity art and backgrounds only, never images from the internet.
- Keep status simple: users are mostly elderly, and the app only asks them to add a photo and share.
