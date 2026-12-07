---
summary: Peru had 6.56 million formal jobs in September 2026, 242,000 more than a year before. Formal pay rose 3.1% on a year before in the third quarter, less than Lima's prices, so pay after prices fell 1.2%. Lima's unemployment rate fell to 4.36%, the lowest since at least 2015.
topic: peru-economy
status: live
published: 2026-12-07
data: 2026-09-01
---

# Peru's formal jobs and pay in 2026

Every month, employers in Peru report each worker on their payroll and the
pay of each to SUNAT, the tax agency. Those reports, the Planilla
Electrónica, count the country's formal jobs. The BCRP, Peru's central bank,
publishes the totals as monthly series.

BBVA Research's
[Situación Perú of December 2026](https://www.bbvaresearch.com/wp-content/uploads/2026/12/Situacion_Peru_Diciembre_2026.pdf)
charts jobs and pay in 2026. This article draws the same measures from the
public series behind them. It leaves out BBVA's forecasts, which come from
BBVA's own models.

- Peru had 6.56 million formal jobs in September 2026, 242,000 more than in
  September 2025. In the third quarter the gain averaged 273,000.
- Formal jobs grew 3.8% on a year before in September and 4.8% in August.
  From 2016 to 2019 they grew 2.7% a year on average. Private jobs grew
  faster than all jobs, 5.2% in September.
- Average formal pay rose 3.1% on a year before in the third quarter. Lima's
  prices rose 4.4%. Pay after prices fell 1.2%, and it fell on a year before
  in every month from May to September.
- In August, farming had 87,700 more payroll jobs than a year before, 18.3%
  more. Services, which include public jobs, added 116,500. Fishing lost
  1,200.
- Lima's unemployment rate was 4.36% in the three months to October, down
  from 5.94% a year before and the lowest since at least 2015.

## Formal jobs

![Formal jobs in Peru](https://research.rising.sh/peru-jobs-wages/formal-jobs.svg)

Formal jobs grew between 4.0% and 4.8% on a year before in every month from
January to August 2026, and 3.8% in September. Private jobs grew between 5.0%
and 6.4%. The difference is the public sector, which grew more slowly.

## Pay and prices

![Formal pay and prices in Peru](https://research.rising.sh/peru-jobs-wages/pay.svg)

Average formal pay was S/ 3,232 a month in September 2026. It rose 5.0% on a
year before in the first quarter, 4.3% in the second and 3.1% in the third.
Lima's prices rose 2.6%, 4.0% and 4.4% in the same quarters. Pay after prices
rose 2.4% in the first quarter and fell 1.2% in the third.

In 2025 prices rose less than 2% in most months, and pay after prices grew
between 1% and 2.5%.

## Jobs by sector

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

Farming and mining grew fastest. Fishing, hit by the
[2026 coastal El Niño](../peru-el-nino/README.md), was the only sector with
fewer jobs.

## Unemployment in Lima

![Unemployment in Metropolitan Lima](https://research.rising.sh/peru-jobs-wages/lima-unemployment.svg)

INEI surveys households in Metropolitan Lima every month. The rate is the
share of people looking for work who have none, averaged over three months.
It was 6.84% in the three months to March 2026 and 4.36% in the three months
to October. Before the pandemic it ran near 6%. It peaked at 16.5% in the three months to September 2020.

## Limits

- **Forecasts.** BBVA's forecasts of jobs and pay are not reproduced.
- **National survey.** BBVA also charts INEI's national employment survey:
  all jobs, formal and informal, and underemployment. INEI publishes those
  figures as PDF reports only, so they are left out. Lima's survey, which
  BCRPData carries, is the only household measure here.
- **Jobs added.** BBVA reports 265,000 more formal jobs. BCRP's series gives
  242,000 for September and 273,000 on average for the third quarter.
- **Sectors to August.** SUNAT's sector table ends in August 2026. BBVA's
  sector chart reaches September.
- **Public jobs.** SUNAT's services row holds nearly all public sector jobs.
  BBVA's sector chart counts private jobs only, so its services share is
  smaller.
- **Farming.** BBVA's agro sector includes the processing of fruit and
  vegetables. SUNAT's farming row leaves processing out.
- **Pay by sector.** BBVA charts pay by sector. No public series gives it
  monthly, so it is left out.
- **Bonuses.** Average pay jumps in the months of the legal bonuses and profit
  shares, such as March and July. Changes on a year before compare the same
  months, so the jumps mostly cancel out.
- **Prices.** Pay after prices uses Lima's consumer prices for the whole
  country's pay.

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
