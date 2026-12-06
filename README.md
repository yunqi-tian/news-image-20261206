# Today's News in One Image — Sunday 6 December 2026

[![make.fun · u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/yunqi-tian/news-image-20261206/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/yunqi-tian/news-image-20261206/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

A single newspaper-style page summing up the world news of **Sunday, 6 December 2026**,
drawn by `main.py` (Python 3.13, standard library only) as one 1024×1024 PNG.

Bounty: https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1

## What the page sums up

| # | Story | Source on the page |
|---|-------|--------------------|
| 1 (lead) | Eight hostages killed in the attack on the Reko Diq copper-gold mine in Balochistan, Pakistan — one Australian, two South Africans, five Pakistanis; all seven attackers killed | Reuters, 6 Dec 2026 |
| 2 | Former Maj. Nidal Hasan executed by a 14-soldier firing squad at Fort Hood, Texas — the first U.S. military execution since 1961 | AP, 6 Dec 2026 |
| 3 | Iran's Revolutionary Guard says five tankers caught fire in the Strait of Hormuz; the claim is unverified; a U.S. F-16 also went down nearby | AP, 6 Dec 2026 |
| 4 | Israel says it killed Nafez Sabih, head of Hamas's al-Qassam Brigades in Gaza, in an overnight strike | IDF / AP, 6 Dec 2026 |
| 5 | Gambia: President Adama Barrow leads the early presidential count with 49% by 3 a.m., ahead of Ousainou Darboe on 30%; voters cast glass marbles | Reuters, 6 Dec 2026 |
| 6 | Senegal: President Diomaye Faye meets families after the Bargny boat tragedy, in which about 200 people died trying to reach Europe by sea | AFP, 6 Dec 2026 |
| In brief | Ukraine: 12 dead in Russian strikes; Kaniv dam hit (Reuters, 6 Dec 2026). Australia: 1.5M accounts axed under the under-16 social media ban (Meta, 6 Dec 2026) | — |

Every story on the page names its source and the date 6 December 2026. All facts were
checked against reporting published on 6 December 2026 (morning, UTC).

## How to run

```sh
python3 main.py
```

The program writes `entry.png` to `$MAKEFUN_OUTPUT_DIR` (default `/output/entry.png`).
It needs no network and no third-party libraries: the PNG encoder (signature, IHDR,
IDAT, IEND via `struct` + `zlib` + CRC32), the drawing (rectangles, circles, lines,
triangles on an RGB canvas) and the 5×7 bitmap font are all written from scratch in
`main.py`. Output is deterministic — two runs produce byte-identical files.

## Files

- `main.py` — the program that draws the page
- `entry.png` — the program's own output (1024×1024, under 1 MiB)
- `LICENSE` — MIT
- `.makefun/owner.json` — entry owner wallet
