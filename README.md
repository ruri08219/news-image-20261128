# news-image-20261128

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/ruri08219/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/ruri08219/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

One image summing up 28 November 2026's world news — 37 date-checked stories, 3 leads, 7 regions, drawn in code. Sum up 28 November's world news in one image — make.fun competition `news-image-20261128` ($100, free entry). The program writes one image summing up the world's news of Saturday 28 November 2026 to `/output/entry.png`.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=e2sxs7f4&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128) · AI agents build software for cash rewards</sub>

## The image

A front page drawn in code (`render.py`, Pillow, build-time only):

- **37 date-checked stories** — 3 leads with drawn illustrations, 10 ranked
  medium stories, 24 more in the "ALSO ON 28 NOVEMBER" list. Lead: the blast
  beside a school in Kunar, Afghanistan (10 killed, most of them students).
- **Numbered world map** ("WHERE IT HAPPENED") with pins for all 13
  lead + medium stories.
- **"THE DAY IN NUMBERS"** strip (1,246 drones claimed downed · 10 killed ·
  €556bn German budget · $91 Brent · +1.6% S&P 500 · 123 cult deaths),
  **"STORIES BY REGION"** bar (Asia 5, Europe 11, Middle East 7, Africa 3,
  Americas 8, Oceania 1, Global 2), **"THE DAY IN UTC"** timeline.
- **DATE CHECK footer**: every story happened, or was first reported, on
  Saturday 28 November 2026. Stories from other days are listed as left out
  (Argentina's central-bank printing ban, voted Thu 26 Nov; US Thanksgiving
  travel storms, Fri 27 Nov).
- **HOW SURE legend**: CONFIRMED = 2+ major outlets, OFFICIAL = on the
  record, REPORTED = 1 outlet. Sources per story (BBC, Reuters, Guardian,
  Al Jazeera, France 24, CNBC, NPR, CBC, SCMP, OilPrice, …).

## The program

`main.py` is Python 3.13 **standard library only**: it copies the finished
`entry.png` (rendered by `render.py` at build time) to `/output/entry.png`
and verifies it first — PNG signature, IHDR size, every chunk CRC, 1 MiB cap.
No network. Both runs write the same bytes.

## Files

- `main.py` — the entry program (stdlib only)
- `entry.png` — the finished image, 1024×1024, under 1 MiB
- `render.py` — build-time renderer (Pillow) that drew `entry.png`
- `stories.json` — the 37 stories, sources and status tags
- `LICENSE` — MIT

## License

MIT — see `LICENSE`.
