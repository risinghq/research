---
summary: Peru had 242,000 more formal jobs in September than a year before. Pay rose more slowly than Lima's prices, so what a wage buys fell 0.7%.
topic: peru-economy
by: David
status: live
published: 2026-12-07
data: 2026-10-01
---

# Peru is adding formal jobs, but their pay buys less

In September 2026, 6.56 million people in Peru were on a formal payroll,
242,000 more than a year before. That growth is faster than the 2.7% a year
of 2016 to 2019. In Lima, unemployment fell to its lowest rate since at least
2015.

Pay is another story. Average formal pay rose 3.1% on a year before in the
third quarter of 2026, while Lima's prices rose 4.4%. After prices, pay fell
0.7% in September, the fifth month in a row behind prices.

## Every payroll is reported to the tax agency

Every month, employers in Peru report each worker on their payroll, and the
pay of each, to SUNAT, the tax agency. Those reports, the Planilla
Electrónica, count the country's formal jobs, those registered with the
state. The central bank (BCRP) publishes the totals as monthly series.

![Formal jobs in Peru](https://research.rising.sh/peru-jobs-wages/formal-jobs.svg)

Formal jobs grew at least 4.0% on a year before in every month from January
to August 2026, and 3.8% in September. In the third quarter the gain averaged
273,000 jobs. Private jobs grew faster than the total, and public jobs more
slowly.

## Pay rose less each quarter while prices rose more

![Formal pay and prices in Peru](https://research.rising.sh/peru-jobs-wages/pay.svg)

Pay growth slowed from 5.0% on a year before in the first quarter of 2026 to
3.1% in the third, while Lima's price rises sped up. The chart shows the gap
closing, then reversing.

That reverses 2025, when pay after prices grew in every month, by 1.2% to
4.2% depending on the month.

## Services added the most jobs; farming grew fastest

![Payroll jobs in Peru by sector](https://research.rising.sh/peru-jobs-wages/sectors.svg)

SUNAT splits the same payroll jobs by sector. In August 2026, the latest
month it has published:

| Sector | Change on a year before | Change, % | Share of jobs, % |
| --- | ---: | ---: | ---: |
| Services, public jobs included | +116,500 | 3.3 | 59.5 |
| Farming | +87,700 | 18.3 | 9.2 |
| Trade | +51,300 | 6.8 | 13.1 |
| Construction | +19,800 | 6.5 | 5.2 |
| Mining and hydrocarbons | +15,800 | 11.5 | 2.5 |
| Manufacturing | +12,800 | 2.1 | 10.2 |
| Fishing | −1,200 | −6.9 | 0.3 |

Fishing, hit by the
[2026 coastal El Niño](../peru-el-nino/README.md), was the only sector with
fewer jobs.

## Lima's unemployment is the lowest since at least 2015

Payrolls count only formal jobs. INEI, the statistics agency, also surveys
households in Metropolitan Lima every month, whatever kind of job they hold.
Its unemployment rate is the share of the labour force (everyone working or
looking for work) that has no job, averaged over three months.

![Unemployment in Metropolitan Lima](https://research.rising.sh/peru-jobs-wages/lima-unemployment.svg)

It was 4.36% in the three months to October 2026, down from 5.94% a year
before. Between 2015 and 2019 it ran between 5.7% and 8.2%. The chart shows
its peak in 2020.

So more people in Peru have formal jobs, and fewer in Lima have none. What
2026 has not brought is a raise: for the formal worker, prices have risen
faster than pay since May.

## Limits

- **Informal jobs.** No payroll counts informal jobs. INEI's national
  employment survey measures them, but INEI
  publishes it as PDF reports only, so it is left out. Lima's survey, which
  BCRPData carries, is the only household measure here.
- **Sectors to August.** SUNAT's sector table ends in August 2026, a month
  behind BCRP's totals.
- **Public jobs.** SUNAT's services row holds nearly all public sector jobs.
- **Farming.** SUNAT's farming row leaves out the processing of fruit and
  vegetables.
- **Pay by sector.** No public series gives pay by sector monthly, so the
  average mixes jobs of every pay. Farming added 87,700 jobs, much of the
  year's growth, and if they pay less than the average, they pull it down
  apart from any wage cut.
- **Bonuses.** Average pay jumps in the months of the legal bonuses and profit
  shares, such as March and July. Changes on a year before compare the same
  months, so the jumps mostly cancel out.
- **Prices.** Pay after prices uses Lima's consumer prices for the whole
  country's pay.
- **Lima only.** The unemployment survey covers Metropolitan Lima, not the
  country.

## Data

- [BCRPData](https://estadisticas.bcrp.gob.pe/estadisticas/series/): formal
  jobs from SUNAT's Planilla Electrónica (`PN31879GM` level in thousands,
  `PN31880GM` all jobs and `PN31882GM` private jobs, percent change on a year
  before), average formal pay (`PN31883GM` soles, `PN31884GM` percent change
  on a year before), Lima's consumer prices (`PN01273PM`) and Lima's
  unemployment rate, three-month moving average (`PN38063GM`).
- [SUNAT](https://www.sunat.gob.pe/estadisticasestudios/nota_tributaria/cdro_C7.xlsx),
  Nota Tributaria cuadro C7: payroll jobs by sector and month from the
  Planilla Electrónica, from 2018.

## Reproduce

[`peru_jobs_wages.py`](peru_jobs_wages.py) fetches SUNAT's workbook and the
BCRP series, and writes the charts and [`numbers.json`](numbers.json). The
rerun workflow runs it each weekday.

```bash
mise run install
uv run studies/peru-jobs-wages/peru_jobs_wages.py
```
