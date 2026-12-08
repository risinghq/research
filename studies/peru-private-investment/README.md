---
summary: Peru's private investment grew more than 10% a year for five straight quarters to September 2026, from a low base; firms' outlook for the economy peaked in July and fell back by October, and construction's three-month plans turned negative.
topic: peru-economy
status: live
published: 2026-11-21
data: 2026-10-31
---

# Peru's private investment is growing fast, from a low base

In the third quarter of 2026, Peru's firms and households spent 13.6% more on
buildings, machinery and equipment than a year before, after inflation. In the
second quarter they spent 17.8% more. Since 2010 only the quarters of 2010
and the 2021 rebound from the pandemic grew faster than that. Private
investment has now grown 10% or more for five straight quarters.

That sounds like a boom, but growth compares each quarter with a weak year
before it. Measured against the size of the economy, private investment is
still small: 16.9% of GDP over the last four quarters, under the 17.6% of
2019 and far under the 20.9% of 2013. And firms have grown less sure that the
run will last.

## Five quarters of fast growth

The central bank (BCRP) measures private investment each quarter in the
national accounts. Each bar is its real change on the same quarter a year
before.

![Private investment growth in Peru](https://research.rising.sh/peru-private-investment/growth.svg)

The state is not doing the same. Public investment fell 0.2% in the first
quarter of 2026 and 2.5% in the second, and grew 4.2% in the third.

## Still under its 2013 share of the economy

To see the level, divide investment by GDP. That share fell from 20.9% in the
year to September 2013 to 16.9% in 2017, rebounded to 20.1% in 2021 and fell
back to 16.6% in 2025. Five quarters of fast growth have lifted it only to
16.9%.

![Private investment as a share of GDP](https://research.rising.sh/peru-private-investment/share.svg)

## Firms' optimism peaked in July

Each month the BCRP asks firms whether they expect the economy to be better,
the same or worse. An index above 50 means more firms expect it to improve
than to worsen.

![What Peru's firms expect of the economy](https://research.rising.sh/peru-private-investment/confidence.svg)

| Month | Next three months | Next twelve months |
| ----- | ----------------- | ------------------ |
| October 2019 | 47.0 | 57.4 |
| October 2025 | 55.9 | 61.0 |
| April 2026 | 44.6 | 51.2 |
| July 2026 | 62.3 | 72.1 |
| October 2026 | 49.5 | 63.1 |

Both indices peaked in July 2026, at their highest since November 2017. By
October the three-month index was 49.5, under 50 for the third time in 2026,
after April and May. The twelve-month index stayed above 50 in every month
since November 2025. Firms doubt the next quarter more than the next year.

## Construction plans to invest less

The same survey asks firms whether they expect to invest more, the same or
less, again on a scale where 50 is balance. The chart shows the plans for the
next three months by sector.

![Firms' investment plans for the next three months](https://research.rising.sh/peru-private-investment/expectations.svg)

| Sector | 3 months, July 2026 | 3 months, October 2026 | 12 months, July 2026 | 12 months, October 2026 |
| ------ | ------------------- | ---------------------- | -------------------- | ----------------------- |
| Mining and hydrocarbons | 50.0 | 58.7 | 63.9 | 67.4 |
| Manufacturing | 57.1 | 54.1 | 61.9 | 59.1 |
| Construction | 53.6 | 47.4 | 53.8 | 69.4 |
| Commerce | 62.1 | 56.3 | 71.4 | 66.9 |
| Services | 62.7 | 55.7 | 72.0 | 67.3 |

Over three months, four sectors fell from July to October and mining rose.
Construction is the only sector below 50. Over twelve months every sector is
above 50, and construction rose most, from 53.8 to 69.4.

So firms still mean to invest, but later. The fast growth of 2025 and 2026
made up ground lost since 2013, and the plans point to more of it in the
coming year, not the coming quarter.

## Method

All series come from BCRPData:

- **Private investment:** gross fixed private investment, real change on a
  year before, `PN02522AQ`. Public investment, `PN02523AQ`.
- **Share of GDP:** private investment over nominal GDP, `PN02556AQ`.
- **Expectations of the economy:** next three months `PD38045AM`, next twelve
  `PD37981AM`.
- **Investment plans by sector:** next three months `PD41404AM`, `PD41412AM`,
  `PD41420AM`, `PD41428AM` and `PD41436AM`; next twelve `PD41405AM`,
  `PD41413AM`, `PD41421AM`, `PD41429AM` and `PD41437AM`.

## Limits

- **Revisions.** BCRP revises the national accounts with each release, so a
  quarter's growth can change after it is first published.
- **Survey.** The expectations index counts firms, not money: a large miner
  and a small shop weigh the same. It covers the firms BCRP surveys, not all
  firms.
- **No investment total.** BCRPData publishes the investment index by sector
  only. A mean of the five sectors would weigh a small sector as much as a
  large one, so this article does not chart a total.
- **Share of GDP.** The chart averages four quarterly shares, which differs
  slightly from the share of yearly totals.

## Reproduce

Every series comes from [BCRPData](https://estadisticas.bcrp.gob.pe), whose
API needs no key. [`peru_private_investment.py`](peru_private_investment.py)
fetches them, writes every chart and [`numbers.json`](numbers.json), and sets
the `data` date. The rerun workflow runs it each weekday.

```bash
mise run install
uv run studies/peru-private-investment/peru_private_investment.py
```
