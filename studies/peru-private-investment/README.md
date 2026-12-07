---
summary: Peru's private investment grew more than 10% a year for five straight quarters to September 2026, from a low base; firms' outlook for the economy peaked in July and fell back by October, and construction's three-month plans turned negative.
topic: peru-economy
status: live
published: 2026-11-21
data: 2026-10-31
---

# Peru's private investment

Gross fixed private investment is what firms and households spend on
buildings, machinery and equipment. The Banco Central de Reserva del Perú
(BCRP) publishes it each quarter in the national accounts, and each month it
asks firms how much they plan to invest. Every series below comes from
BCRPData with its code. On 2026-11-21
[Gestión](https://gestion.pe/economia/inversion-privada-crece-por-quinto-trimestre-a-doble-digito-pero-esta-vez-a-menor-ritmo-noticia/)
reported the fifth quarter of double-digit growth.

- Private investment grew 13.6% in the third quarter of 2026 on a year
  before, after 17.8% in the second. It has grown 10% or more for five
  straight quarters.
- Since 2010 only the quarters of 2010 and the 2021 rebound from the pandemic
  grew faster than the second quarter of 2026.
- The growth starts from a low base. Over the last four quarters private
  investment was 16.9% of GDP, under the 17.6% of 2019 and the 20.9% peak of
  2013.
- In July 2026 firms were the most optimistic about the economy since
  November 2017. By October the index for the next three months had fallen to
  49.5, under 50 for the third time in 2026.
- In October, firms in mining, manufacturing, commerce and services still
  planned to invest more in the next three months. Construction firms, at
  47.4, planned to invest less. For the next twelve months every sector
  planned to invest more.

## Growth

![Private investment growth in Peru](https://research.rising.sh/peru-private-investment/growth.svg)

Each bar is the real change in private investment on the same quarter a year
before, series `PN02522AQ`. BCRP revises earlier quarters with each release,
and the chart shows its latest estimate.

Public investment, series `PN02523AQ`, fell 0.2% in the first quarter of 2026
and 2.5% in the second, and grew 4.2% in the third.

## A low base

![Private investment as a share of GDP](https://research.rising.sh/peru-private-investment/share.svg)

Growth rates compare each quarter with a year before, so they say nothing of
the level. Private investment's share of nominal GDP, series `PN02556AQ`,
fell from 20.9% in the year to September 2013 to 16.9% in 2017, rebounded to
20.1% in 2021 and fell back to 16.6% in 2025. Five quarters of fast growth
have lifted it only to 16.9%.

## What firms expect of the economy

![What Peru's firms expect of the economy](https://research.rising.sh/peru-private-investment/confidence.svg)

BCRP's monthly business survey also asks firms whether they expect the
economy to be better, the same or worse. An index above 50 means more firms
expect it to improve than to worsen. The chart shows the total for the next
three months, series `PD38045AM`, and for the next twelve, series
`PD37981AM`.

| Month | Next three months | Next twelve months |
| ----- | ----------------- | ------------------ |
| October 2019 | 47.0 | 57.4 |
| October 2025 | 55.9 | 61.0 |
| April 2026 | 44.6 | 51.2 |
| July 2026 | 62.3 | 72.1 |
| October 2026 | 49.5 | 63.1 |

Both indices peaked in July 2026, at their highest since November 2017. The
three-month index fell under 50 in April, May and October 2026. The
twelve-month index stayed above 50 in every month since November 2025.

## Plans to invest

![Firms' investment plans for the next three months](https://research.rising.sh/peru-private-investment/expectations.svg)

The same survey asks firms whether they expect to invest more, the same or
less. An index above 50 means more firms expect to invest more than less.
BCRPData publishes the index by sector, for the next three months (series
`PD41404AM`, `PD41412AM`, `PD41420AM`, `PD41428AM` and `PD41436AM`) and for
the next twelve (`PD41405AM`, `PD41413AM`, `PD41421AM`, `PD41429AM` and
`PD41437AM`). The chart shows the three-month plans.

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

## Limits

- **Revisions.** BCRP revises the national accounts with each release, so a
  quarter's growth can change after it is first published.
- **Survey.** The expectations index counts firms, not money: a large miner
  and a small shop weigh the same. It covers the firms BCRP surveys, not all
  firms.
- **No investment total.** BCRPData publishes the investment index by sector
  only. BBVA Research's
  [Situación Perú of December 2026](https://www.bbvaresearch.com/wp-content/uploads/2026/12/Situacion_Peru_Diciembre_2026.pdf)
  charts a total index of confidence to invest, at 55 for three months and 64
  for twelve in October 2026. A simple mean of the five sectors gives 54.4 and
  66.1, so this article does not chart a total. BBVA's forecasts are not
  reproduced.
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
