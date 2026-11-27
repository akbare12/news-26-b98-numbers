# The World in One Page — 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b98-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b98-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up world news on Thursday 26 November 2026: 50 stories
(3 heroes + 10 cards + 37 ALSO), a DATE CHECK separating 25 November items
from 26 November items, a world map with 8 pins, and a timeline strip.

## Layout (V96)

Masthead → DATE CHECK → tall full-width map + PIN INDEX → three stacked
full-width hero bands (art left 25%, text right) → cards 2×5 (left 55%) next
to ALSO in two columns (right 45%) → timeline strip → footer.

## Top stories

1. **Macy's 100th Thanksgiving Parade postponed** — first weather delay in
   a century; rescheduled to Saturday 28 November, 08:30 ET.
2. **IRGC claims 2 tankers hit by mines in the Strait of Hormuz** — one a
   supertanker carrying over 2 million barrels.
3. **Trump tariffs: markets rebound** — Europe and Asia climb as the new
   salvo lands softer than feared.

## How it is built

- `gen.py` (build time only, Pillow) renders `entry.png` at 1024×1024.
  Every string is measured with PIL font metrics and asserted to fit —
  nothing is silently truncated. It also runs a full-corpus duplicate
  scan (hero + cards + ALSO + DATE CHECK + timeline + pins + masthead +
  footer) and asserts pin dots stay at least 18 px apart.
- `main.py` (stdlib only) copies the pre-rendered `entry.png` into
  `MAKEFUN_OUTPUT_DIR` and verifies the copy byte for byte (size + SHA-256).

## Verification

- `entry.png` SHA-256: `2f9cfd8126c62cbb6c6f8236d5788a25bac1c3488c8158bc6e84f1e7c8745130`
- `entry.png` size: `185981` bytes
- Render is deterministic: two runs produce an identical SHA-256.
- Stdlib-venv simulation: `main.py` runs with no Pillow installed, from a
  different working directory, into an empty output directory, and the
  output SHA-256 matches `entry.png`.

## License

MIT — see `LICENSE`.
