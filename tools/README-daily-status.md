# Daily status

`.github/workflows/daily-status.yml` runs `tools/daily_status.py` every day
at 00:05 India time and commits `frames.json` and `status/`. Every app
version reads the new list; nothing in the app needs to change.

- Festivals: `FESTIVALS` (big days) and `MONTHLY` (Ekadashi, Purnima,
  Amavasya, Pradosh, Sankashti) in `daily_status.py`, matched to the names
  in `calendar/<year>.json`. A tab appears 10 days before and goes away the
  day after. Each gets 2 Hindi and 2 English designs.
- Rotating tabs: good morning (`MORNING`), thoughts (`content/quotes.json`),
  Gita (`make_status.GITA` + `GITA_MORE`), good night (`NIGHT_LINES`).
  A few new ones come in every day. Thoughts fill the list to 100.
- Backgrounds: `tools/backgrounds/*.webp`. Placements: `LOOK`.
- Fonts and deity art: `tools/assets/`.
- Image names come from their content, so they never change under the same
  name, and an unlisted image is deleted.
- To try a date: `python3 tools/daily_status.py --date 2027-03-20 --dry-run`.
- To run now: GitHub > Actions > Daily status > Run workflow.
