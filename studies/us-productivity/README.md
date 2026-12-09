---
summary: Output per hour grew at more than twice its average pace in the third quarter, but one quarter swings widely.
topic: us-economy
by: David
status: live
published: 2026-11-20
data: 2026-09-30
replicates: https://www.axios.com/2026/11/05/labor-output-productivity-ai
original: Strong Q3 labor output shows a productivity surge
author: Neil Irwin
outlet: Axios
posted: 2026-11-05
---

# US output per hour of work grew at a 4.9% yearly pace in the third quarter

From July to September 2026, US businesses outside farming got more done in each
hour of work than in the spring. The Bureau of Labor Statistics (BLS) puts the
gain at a 4.9% yearly pace. Its first estimate, in early November, was 3.6%.

Output per hour is what workers produce divided by the hours they work.
Economists call it labor productivity. A yearly pace takes one quarter's growth
and scales it as if it repeated four times. The quarter itself grew about 1.2%.

That yearly pace is more than twice the average since 2000, which is 2.1%. But a
single quarter swings widely, so the better guide is the last four quarters.

## The third quarter was revised up from 3.6% to 4.9%

The first estimate looked strong. The estimate BLS has now published is
stronger. The chart draws the figures of the first post beside the latest ones.
The third quarter is the only one of the nine that differs.

![Output per hour of work grew at a 4.9% yearly pace in the third quarter of 2026](https://research.rising.sh/us-productivity/productivity.svg)

## One quarter swings, so read four together

The dashed line is the average since 2000. The 4.9% is the fastest since the
third quarter of 2020, when the economy was rebounding from the pandemic
shutdowns. It is only just above 4.8% in the third quarter of 2023, and well
below 6.4% in 2020.

Quarters are noisy: output per hour fell at a 4.9% pace in the first quarter
of 2022. The last four quarters averaged 2.4%, against 1.2% in the 2010s.

## What it means

Productivity growth above 2% for a full year would be a clear break from the
2010s. One strong quarter is not that yet. The number to watch is the average of
the last four quarters, not the 4.9%.

## What differs from the original

[Axios](https://www.axios.com/2026/11/05/labor-output-productivity-ai) charted
the series on 5 November 2026, the day BLS released its third-quarter estimate.

- **Quarters.** The original shows the third quarter of 2024 to the third
  quarter of 2026. This chart opens on the same quarters and reaches back
  to 2000.
- **Revisions.** The original keeps the numbers of 5 November. This chart shows
  the latest estimate and draws the original's beside it. On 9 December 2026 the
  third quarter was the only one of nine that differed, 3.6% then and 4.9% now.

## Method and limits

The data is BLS series `PRS85006092`: output per hour in the nonfarm business
sector, percent change from the quarter before at an annual rate. It is public
domain and comes from the BLS Public Data API. The averages are plain means of
the published yearly paces. The chart gains each new quarter and every revision
the day BLS publishes it.

## Reproduce

[`us_productivity.py`](us_productivity.py) fetches the series from 2000 and
writes the chart file [`productivity.json`](productivity.json) and
[`numbers.json`](numbers.json). Its `revised_since_post` lists every quarter
that changed since the post. The rerun workflow runs the script every weekday.

```bash
mise run install
uv run studies/us-productivity/us_productivity.py
```

The script needs no key. Set `BLS_API_KEY` to a BLS registration key to raise
the daily request limit.
