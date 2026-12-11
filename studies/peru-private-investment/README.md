---
summary: Private investment in Peru has grown more than 10% a year for five quarters, and its share of the economy is only now climbing back from a slide that began in 2022.
topic: peru-economy
by: David
status: live
published: 2026-11-21
data: 2026-10-31
---

# Peru's private investment is growing faster than the economy

In the third quarter of 2026, Peru's firms and households spent 61.6 billion
soles on buildings, machinery and equipment: 15% more in current soles than a
year before, or 13.6% more after prices. It was the fifth straight quarter of
growth above 10%, a pace only the 2010 boom and the 2021 rebound from the
pandemic have matched since 2010.

Measured against the whole economy, though, the boom looks smaller. Private
investment was 18% of gross domestic product (GDP) in the third quarter, up
from 17.3% a year earlier but still below the fifth of the economy it held in
2013 and again in 2022.

## Five quarters of growth above 10%

The central bank (BCRP) measures private investment each quarter in the
national accounts. Each bar is the change on the same quarter a year before,
at constant prices.

![Private investment growth in Peru](https://research.rising.sh/peru-private-investment/growth.svg)

The run is not a rebound from a weak year. Investment already grew between 9%
and 11% through 2025, so the quarters of 2026 build on an economy that was
growing.

## The share is recovering, still under its 2022 level

Divide investment by GDP and the picture slows down. The share peaked at
20.9% in 2013, returned briefly above 20% in 2022, and fell from there to
16.5% early in 2026. It has risen for two quarters.

Why did five quarters of fast growth move the share so little? The growth
rate is measured after prices; the share is measured in current soles, and
the economy in current soles grew 10.6% over the year to the third quarter.
Exports explain much of that: their value in soles rose 21% while their
volume grew 0.7%, so the prices of the metals Peru sells abroad swelled the
economy that investment is compared with.

![Private investment as a share of GDP](https://research.rising.sh/peru-private-investment/share.svg)

## Firms plan to invest more next year than next quarter

Each month the BCRP asks firms whether they expect the economy to be better,
the same or worse. An index above 50 means more firms expect it to improve
than to worsen. Both its indices peaked in July 2026, at their highest since
November 2017, and have slipped since: the three-month index read 49.5 in
October.

Why watch a mood index? Because in Peru the mood moves investment more than
anything else measured. Peru's Fiscal Council found that changes in firms'
expectations explain about 65% of the swings in private investment, against
20% for factors from abroad. It also found that the same
change in expectations moves investment 30% to 40% more today than it did two
decades ago
([Consejo Fiscal, 2023](https://cf.gob.pe/wp-content/uploads/2023/03/Expectativas_e_inversion_privada_Marzo-2023-VF.pdf)).

![What Peru's firms expect of the economy](https://research.rising.sh/peru-private-investment/confidence.svg)

The same survey asks firms whether they plan to invest more, the same or
less. For the next three months, construction is the only sector under 50.
For the next twelve, every sector is above 50, construction most of all:
firms mean to invest more next year than next quarter.

![Firms' investment plans by sector](https://research.rising.sh/peru-private-investment/expectations.svg)

## What the boom has still to do

Five quarters of growth at this pace have lifted investment's share of the
economy only half a point off its early-2026 low. Reaching 2013's fifth of
GDP would take years at that rate. The survey says firms intend the run to continue, since every
sector expects to invest more in the coming year, but it also says the
near-term push has cooled: plans for the next quarter fell from July to
October in four of five sectors.

## Method

All series come from BCRPData:

- **Private investment:** gross fixed private investment, real change on a
  year before, `PN02522AQ`. Public investment, `PN02523AQ`.
- **Share of GDP:** private investment over nominal GDP, `PN02556AQ`.
- **Nominal and real levels:** private investment `PN02545AQ`, GDP
  `PN02550AQ` and `PN02538AQ`, exports `PN02548AQ` and `PN02536AQ`.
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
- **Two measures.** The growth rate is real and the share is nominal, so the
  two can move differently when investment prices and GDP prices diverge, as
  they did in 2026.

## Reproduce

Every series comes from [BCRPData](https://estadisticas.bcrp.gob.pe), whose
API needs no key. [`peru_private_investment.py`](peru_private_investment.py)
fetches them, writes every chart and [`numbers.json`](numbers.json), and sets
the `data` date. The rerun workflow runs it each weekday.

```bash
mise run install
uv run studies/peru-private-investment/peru_private_investment.py
```
