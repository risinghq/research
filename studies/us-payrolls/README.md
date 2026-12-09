---
summary: US employers added 71,000 jobs a month so far in 2026, and later revisions cut the strong October report.
topic: us-economy
by: David
status: live
published: 2026-11-20
data: 2026-11-30
replicates: https://www.axios.com/2026/11/06/october-2026-jobs-report-unemployment-165000
original: U.S. labor market zooms ahead with 165,000 jobs added in October
author: Courtenay Brown
outlet: Axios
posted: 2026-11-06
---

# US job growth this year is under half its 2019 pace

The first report said US employers added 165,000 jobs in October 2026. The next
report cut that to 144,000 and said employers lost 6,000 jobs in November.

That is the pattern of 2026. Employers added 71,000 jobs a month so far this
year, under half the 165,000 a month of 2019, the last full year before the
pandemic.

The count is called payrolls. Each month the Bureau of Labor Statistics (BLS)
surveys employers and estimates how many paid jobs exist outside farming. The
headline is the change from the month before.

## Revisions took 78,000 jobs off September and October

BLS revises each month's estimate twice, and then holds it until a yearly
[benchmark](https://www.bls.gov/web/empsit/cesnaicsrev.htm). September's change
was first put at 60,000 jobs. It is now 3,000.

October's first estimate of 165,000 is now 144,000. The chart marks the two
latest months as early estimates, and draws the first reports beside them.

![US employers added 71,000 jobs a month so far in 2026, under half the 2019 pace](https://research.rising.sh/us-payrolls/payrolls.svg)

The other eight months of 2026 still match the first reports.

## Hiring beats 2025 but is far below 2023

The dashed line is the average month of 2019. Only March and August cleared it,
and February, July and November lost jobs. In 2025 employers added about 10,000
jobs a month, and in 2023 about 210,000.

One month tells little. The last three months averaged 47,000, below the 71,000
of the whole year.

## What it means

A first report is a draft. Read the average of several months, and expect each
month's number to move in the next two reports. A single strong month, like
October's, stays a draft until those reports confirm it.

## What differs from the original

[Axios](https://www.axios.com/2026/11/06/october-2026-jobs-report-unemployment-165000)
charted the series on 6 November 2026, the day BLS released the October jobs
report.

- **Months.** The original shows January to October 2026. This chart opens on
  the same months and reaches back to January 2000.
- **Revisions.** The original keeps the numbers of 6 November. This chart shows
  the latest estimate and draws the original's beside it. On 9 December 2026
  eight of its ten months matched. September and October did not.
- **Early estimates.** BLS marks the two latest months preliminary, and so does
  the chart.

## Method and limits

The data is BLS series `CES0000000001`: total nonfarm employment, seasonally
adjusted. It is public domain and comes from the BLS Public Data API. BLS
publishes the level in thousands. A month's change is its level less the month
before. The yearly benchmark, published with the January report, revises past
years again. The chart gains each new month and every revision the day BLS
publishes it.

## Reproduce

[`us_payrolls.py`](us_payrolls.py) fetches the series from 1999 and writes the
chart file [`payrolls.json`](payrolls.json) and [`numbers.json`](numbers.json).
Its `revised_since_post` lists every month that changed since the post. The
rerun workflow runs the script every weekday.

```bash
mise run install
uv run studies/us-payrolls/us_payrolls.py
```

The script needs no key. Set `BLS_API_KEY` to a BLS registration key to raise
the daily request limit.
