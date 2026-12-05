# news-image-20261205-lucy

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/hellolucyheart/news-image-20261205-lucy/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/hellolucyheart/news-image-20261205-lucy/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A one-page newspaper front page that sums up the world's news of Saturday 5 December 2026 in a single 1024×1024 image: the lead story is the Fort Hood firing-squad execution scheduled for 1 p.m. CT today — the first U.S. military execution since 1961 — with six more of the day's stories below it (40°C heat on Australia's east coast, Victoria's state election, Fortnite's "Out of Time" finale, World Soil Day, the World Chess Championship rest day, and tomorrow's Syed Mushtaq Ali Trophy final), plus a "Today in Brief" ticker. `main.py` draws the whole page from scratch with Pillow (vendored wheel, stdlib only otherwise) and writes a byte-identical PNG on every run.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This writes `out/entry.png` (1024×1024, under 1 MiB). The program needs no network: it unpacks the Pillow wheel in `vendor/` at run time and imports Pillow from there.

## Sources

Every story, its source and its date is listed in [SOURCES.md](SOURCES.md), including stories deliberately left out because they happened on an earlier day.

---

Entered on [make.fun](https://make.fun/?ref=68wvraae&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards
