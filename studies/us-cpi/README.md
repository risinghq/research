---
summary: Prices rose faster than a 2% yearly pace in most months of 2026, and October was no break from that.
topic: us-economy
by: David
status: live
published: 2026-11-20
data: 2026-11-30
replicates: https://www.axios.com/2026/11/10/cpi-october-inflation-fed
original: Price pressures persisted in October
author: Courtenay Brown
outlet: Axios
posted: 2026-11-10
---

# US consumer prices rose 3.5% in the first ten months of 2026

In October 2026 the prices US households pay rose 0.35% from September. That is
twice the 0.17% a month that adds up to 2% in a year.

October was not an exception. Prices rose faster than that pace in eight of the
first ten months of 2026, and by 3.5% in all.

The measure is the Consumer Price Index. The Bureau of Labor Statistics (BLS)
prices a basket of what urban households buy, from rent and food to fuel and
clothes, and tracks its cost. The chart shows the change from one month to the
next. It is adjusted for the seasons, so that December shopping does not look
like inflation.

## Eight of ten months ran above a 2% yearly pace

The dashed line marks the monthly rise that adds up to 2% in a year. March was
the biggest rise at 0.87%, and June, at −0.42%, was the only fall.

![Consumer prices rose faster than a 2% yearly pace in most months of 2026](https://research.rising.sh/us-cpi/cpi.svg)

The line is a yardstick, not the official target. The Federal Reserve aims for
2% a year on a
[different gauge](https://www.federalreserve.gov/faqs/economy_14400.htm), the
price index for personal consumption expenditures.

## One month proves little, so read the run

A single bar swings. After rising 0.47% in May, prices fell 0.42% in June, then
rose 0.65% in September. Two months above the line say little; eight of ten say
more.

The index shows how much prices moved, not why.

## At this pace prices would rise about 4% in a year

A basket that cost $100 in December costs about $103.50 now. Repeated for a full
year, this year's pace would add up to about 4%, twice the 2% yardstick.

The next reports show whether this was a burst or the new pace. A run of months
at or below 0.17% would point to a burst.

## What differs from the original

[Axios](https://www.axios.com/2026/11/10/cpi-october-inflation-fed) charted the
same series on 10 November 2026, the day BLS released the October index.

- **Months.** The original shows January to October 2026. This chart opens on
  the same months and reaches back to January 2000.
- **October.** The original shows 0.4% for October, the figure BLS rounds to.
  The index gives 0.35%, which rounds to the same 0.4%. On 9 December 2026
  January to September matched the original to five decimals.
- **A gap in 2025.** BLS collected no prices in October 2025, during the lapse
  in appropriations, so the series has no index for that month. October and
  November 2025 have no monthly change, and the chart leaves them empty.
- **Revisions.** BLS revises the seasonal factors of the last five years with
  each January index, published in February. The original keeps the numbers of
  10 November. This chart shows the latest figures and draws the original's
  beside them.

## Method and limits

The data is BLS series `CUSR0000SA0`: all items, all urban consumers, US city
average, seasonally adjusted. It is public domain and comes from the BLS Public
Data API. The 3.5% compounds the ten monthly changes from January to October.
The chart gains each new month the day BLS publishes it.

## Reproduce

[`us_cpi.py`](us_cpi.py) fetches the series from 1999 and writes the chart file
[`cpi.json`](cpi.json) and [`numbers.json`](numbers.json). Its
`revised_since_post` lists every month that changed at the precision the
original published. The rerun workflow runs the script every weekday.

```bash
mise run install
uv run studies/us-cpi/us_cpi.py
```

The script needs no key. Set `BLS_API_KEY` to a BLS registration key to raise
the daily request limit.
