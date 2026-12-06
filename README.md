# THE WORLD — Sunday 6 December 2026
[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/adheyusuf230801-ship-it/news-image-20261206-codex/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/adheyusuf230801-ship-it/news-image-20261206-codex/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

An original newspaper front page for make.fun's `news-image-20261206` bounty.
`main.py` draws every pixel, including its embedded bitmap type, and encodes a
1024 × 1024 indexed PNG with `struct` and `zlib`. Python 3.13 standard library
only; no downloaded assets, packages, runtime network, input files, or clock.

```sh
MAKEFUN_OUTPUT_DIR=out python3.13 main.py
```

The output is `out/entry.png`; the default directory is `/output`.
This is an **early Sunday edition**, not a claim to know the completed day's
news. It includes overnight stories entering December 6 in Asian/Pacific time
zones. Several events occurred on December 5 locally; the contest explicitly
allows any time zone. A Sunday republication alone is not proof of a new
event. Nasdaq is an agenda brief, not a claim that its launch has happened.

| Story | Reporting and December 6 relevance |
| --- | --- |
| Iran says five tankers burned in Hormuz | [AP via Local 10](https://www.local10.com/news/2026/12/05/saudi-arabia-accuses-houthis-of-port-attack-and-other-mideast-news/), published December 5 at 07:04 EST = 12:04 UTC, already December 6 at 02:04 in UTC+14. The lead explicitly says the claim is unverified; the drawing is a schematic. |
| Eight hostages killed at Reko Diq | [AP's siege-outcome report](https://apnews.com/article/4ff3de6b25722bbe7c1442e28301a68b), covered in the [December 6, 01:42 HKT edition of SCMP](https://www.scmp.com/news/asia/south-asia/article/3376991/pakistan-says-all-terrorists-killed-after-8-hostages-die-mining-camp-attack). The panel attributes the seven dead attackers to the government. |
| Albanese calls for more action on antisemitism | [AFP via NAMPA](https://www.nampa.org/text/23083324), December 6, reporting his Sunday ABC interview in Australia. |
| Paparo rebukes China's orbital weapon test | [Reuters via MarketScreener](https://ae.marketscreener.com/news/china-s-brazen-weapon-test-lifts-veil-on-space-warfare-us-admiral-says-ce7851d2d18ffe21), December 6 at 02:29 in UTC+4 (December 5 at 22:29 UTC). The news is his first public reaction, not a new test: the test occurred in October. |
| Raphinha reaches 100 Barcelona goals | [Reuters via The Star](https://www.thestar.com.my/sport/football/2026/12/06/soccer-raphinha-scores-his-100th-barca-goal-in-4-1-victory-over-celta-vigo), December 6 at 06:30 MYT. Two goals in the 4–1 Celta win; the match was Saturday night in Spain and Sunday morning in Asia. |
| Machado's convoy attacked in Guanare | [AFP's December 6 dispatch](https://www.nampa.org/text/23083347) and [01:00 GMT Sunday news advisory](https://www.nampa.org/text/23083343). Stone-throwing attack during a Venezuelan pilgrimage; the press union says nobody was hurt. Saturday locally, overnight Sunday news elsewhere. |
| Nasdaq's 23-hour session | [Nasdaq's official schedule](https://www.nasdaq.com/23-5-trading) specifies Sunday December 6 at 21:00 ET, subject to readiness and rule changes. The page labels it **AGENDA / SCHEDULED**. |

Revision after the first render: compacted the lower panels, added the required
second footer brief, and moved Nasdaq into the agenda strip. A trial CR450
train panel was then removed after checking its earlier first-report date;
Paparo's newly reported reaction provides the US–China technology story.
The final footer also replaces MI6 coverage with AFP's Sunday advisory story
on Machado's convoy, adding Latin American coverage and clear attribution.

Validation uses Python 3.13 with `-I -S` (isolated mode, no site packages).
Both runs must match byte for byte; checks cover the PNG signature, IHDR,
every chunk CRC, palette indices, all scanlines, complete zlib stream and IEND.
Final two runs, using Python 3.13.18: **1024 × 1024; 12484 bytes**.
Both files are byte-identical; both pass every check above.

```text
2e8215a038bd6d6ef47a2c48a7282cc5e3ea649fb41d6766ec5b8e09687a94b4  out/entry.png
2e8215a038bd6d6ef47a2c48a7282cc5e3ea649fb41d6766ec5b8e09687a94b4  out-repeat/entry.png
```

Each run took less than one second locally. The final image was opened
for visual inspection: headlines and body text fit, the lead dominates,
all five ships and four secondary pictograms are visible, and both footer
briefs stay within their strip. Text placement assertions reject clipping
or overlapping text automatically. No submission or publishing was made.
