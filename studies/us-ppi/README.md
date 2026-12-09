---
summary: The prices US producers receive rose more than twice as fast in the year to October as in the year before.
topic: us-economy
by: David
status: live
published: 2026-11-20
data: 2026-10-31
replicates: https://www.axios.com/2026/11/13/freight-inflation-supply-chain-iran
original: High transportation costs drive wholesale prices
author: Courtenay Brown
outlet: Axios
posted: 2026-11-13
---

# US producer prices rose 6.5% in the year to October, the most since 2022

In October 2026 the prices US producers received were 6.5% higher than a year
before. In January the yearly rise was 3.0%.

The Producer Price Index measures the prices businesses receive for what they
sell, rather than what shoppers pay. This chart uses the Bureau of Labor
Statistics (BLS) "final demand" index. It covers goods, services and
construction sold to final buyers, such as households, governments and firms
buying equipment.

The yearly rise has doubled this year. It is the biggest since November 2022.
Before 2020 it averaged 1.7%.

## The rise came in steps

It jumped in March and April, eased in July, and climbed again in September and
October. The dashed line is the average before 2020.

![Producer prices rose 6.5% in the year to October 2026, the most since November 2022](https://research.rising.sh/us-ppi/ppi.svg)

Before October, only the months from May 2021 to November 2022 had risen this
much in a year.

## The index shows how much, not why

Axios's headline put the rise down to high transportation costs. This index
averages everything producers sell, so it cannot show which prices drove the
rise. The latest four months are early estimates that BLS will revise.

## What it means

Producer prices can feed into what shops charge, but this series does not say
how fast or how much. Early estimates can still move, so watch whether the rise
holds in the next few reports.

## What differs from the original

[Axios](https://www.axios.com/2026/11/13/freight-inflation-supply-chain-iran)
charted the series on 13 November 2026, from November 2010 to October 2026.

- **Source.** Axios credits BLS through FRED, the St. Louis Fed's database. FRED
  holds the same seasonally adjusted index, `PPIFIS`, and Axios computed the
  change over a year from it. This chart reads the index from BLS.
- **Seasonal adjustment.** BLS headlines the change of the index that is not
  seasonally adjusted, `WPUFD4`. The original, and this chart, use the
  seasonally adjusted index. The two differ by 0.05 points at most in every
  month from June 2025 to October 2026.
- **Revisions.** BLS marks the four latest months preliminary and revises them.
  It also revises the seasonal factors of the last five years each February. The
  original keeps the numbers of 13 November. This chart shows the latest
  figures, marks the preliminary months and draws the original's line beside its
  own. On 9 December 2026 all 192 months matched.

## Method and limits

The data is BLS series `WPSFD4`: final demand, seasonally adjusted. It is public
domain and comes from the BLS Public Data API. Each point is a month's index
over the same month a year before, as a percent change. The chart gains each new
month and every revision the day BLS publishes it.

## Reproduce

[`us_ppi.py`](us_ppi.py) fetches the series from its start in November 2009 and
writes the chart file [`ppi.json`](ppi.json) and [`numbers.json`](numbers.json).
Its `revised_since_post` lists every month that changed since the post. The
rerun workflow runs the script every weekday.

```bash
mise run install
uv run studies/us-ppi/us_ppi.py
```

The script needs no key. Set `BLS_API_KEY` to a BLS registration key to raise
the daily request limit.
