---
summary: Lima's consumer prices rose 6.27% in the year to November 2026, up from 1.51% in December 2025 and the most since June 2023. Fuels rose 28% and transport fares 18.5%. Firms expect 3.05% inflation, above BCRP's 3% ceiling since July, and BCRP raised its rate to 4.5% on 13 November, its first rise since 2023.
topic: peru-economy
status: live
published: 2026-12-07
data: 2026-11-01
---

# Peru's inflation, the sol and the policy rate in 2026

The BCRP, Peru's central bank, aims to keep inflation between 1% and 3% a
year. It measures inflation with INEI's consumer price index for Metropolitan
Lima, and it steers it with its policy rate, the rate at which banks lend to
each other overnight.

BBVA Research's
[Situación Perú of December 2026](https://www.bbvaresearch.com/wp-content/uploads/2026/12/Situacion_Peru_Diciembre_2026.pdf)
charts prices, expectations, the policy rate and the sol in 2026. This article
draws the same measures from BCRP's public series. It leaves out BBVA's
forecasts, which come from BBVA's own models.

- Lima's prices rose 6.27% in the year to November 2026. They rose 1.51% in
  the year to December 2025 and 4.55% in the year to September 2026. Inflation was
  last this high in June 2023. It peaked at 8.81% in June 2022.
- Prices excluding food and energy rose 4.87%, above the target since March.
- Fuels cost 28.0% more than a year before and transport fares 18.5% more.
  Food and beverages rose 7.4%, up from 4.0% in September.
- Firms expected 3.05% inflation over the next twelve months in October. They
  have expected more than 3% every month since July. In January they expected
  2.02%.
- BCRP raised its policy rate from 4.25% to 4.50% on 13 November 2026, its
  first rise since January 2023. Less the inflation firms expect, the rate is
  1.45%.
- The sol traded at 3.477 per US dollar on 4 December 2026. In 2026 it has
  moved between 3.342 and 3.530.

## Inflation

![Inflation in Peru](https://research.rising.sh/peru-inflation/inflation.svg)

Inflation stayed under 2.3% until February 2026. It rose to 3.80% in March and
held near 4% until September. It then rose to 5.25% in October and 6.27% in
November. Prices excluding food and energy followed the same path to September,
then rose more slowly, to 4.87%.

## Prices by group

![Prices in Lima by group](https://research.rising.sh/peru-inflation/price-groups.svg)

| Group | Dec 2025 | Mar 2026 | Jun 2026 | Sep 2026 | Nov 2026 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Food and beverages | 2.0 | 4.4 | 3.5 | 4.0 | 7.4 |
| Fuels | −7.6 | 11.8 | 12.4 | 20.4 | 28.0 |
| Transport fares | 3.0 | 14.4 | 18.9 | 18.0 | 18.5 |
| Excluding food and energy | 1.8 | 3.7 | 4.5 | 4.5 | 4.9 |

Change on the same month a year before, percent.

Fuels and transport fares jumped in March 2026. Fuels were cheaper than a year
before until February and 11.8% dearer in March. Fares rose from 4.0% to 14.4%
in the same month and have stayed near 18% since April. Food rose most in the
last two months: 5.3% in October and 7.4% in November.

## Expected inflation

![Inflation expected by Peru's firms](https://research.rising.sh/peru-inflation/expectations.svg)

BCRP asks firms each month what inflation they expect over the next twelve
months. The answer rose from 2.02% in January 2026 to 2.82% in April and 3.01%
in July. It has stayed between 3.01% and 3.09% since.

## The policy rate

![BCRP's policy rate](https://research.rising.sh/peru-inflation/policy-rate.svg)

BCRP cut its rate from 7.75% in 2023 to 4.25% in September 2025 and held it
there for fourteen months. On 13 November 2026 it raised it to 4.50%.

The second line subtracts the inflation firms expect. It fell from 2.23% in
January 2026 to 1.16% in September as expectations rose. With the rise and
October's expectations, it is 1.45%.

## The sol

![The sol against the US dollar](https://research.rising.sh/peru-inflation/sol.svg)

The sol began 2026 near 3.36 per dollar and reached its low of 3.342 on 28
January. It weakened to its high of 3.530 on 29 April, then strengthened to
3.37 in August. It traded at 3.477 on 4 December.

![The sol against the US dollar since 2015](https://research.rising.sh/peru-inflation/sol-monthly.svg)

On a monthly average, the sol peaked at 4.039 per dollar in December 2021. It
averaged 3.442 in November 2026.

## Limits

- **Forecasts.** BBVA's forecasts of inflation, the policy rate and the sol
  are not reproduced, and neither are its estimates of the neutral rate and
  the sol's equilibrium value.
- **Contributions.** BBVA splits inflation into the points each group adds.
  That needs INEI's group weights, which BCRPData does not carry. This article
  charts each group's own change instead.
- **Transport.** BCRP publishes fuels and transport fares as monthly changes;
  this article compounds twelve of them. BBVA's transport figures differ from
  these by up to one point, for example 17.1% against 18.0% in September. BBVA
  likely uses INEI's wider transport division.
- **Business survey.** BBVA charts firms' answers on prices and costs from a
  survey published as PDF only. They are left out.
- **Items above target.** BBVA charts the share of price items rising more than
  3%. No public series gives it, so it is left out.
- **Real rate.** The rate less expected inflation uses the latest survey,
  October's, for the rate set in November.
- **Lima.** The index covers Metropolitan Lima only. INEI's national index is
  not a BCRPData series.

## Data

- [BCRPData](https://estadisticas.bcrp.gob.pe/estadisticas/series/): Lima's
  consumer price index, change on a year before (`PN01273PM` all items,
  `PN01277PM` excluding food and energy, `PN09822PM` food and beverages);
  monthly changes of fuels (`PN01309PM`) and transport fares (`PN01310PM`);
  firms' expected inflation over twelve months (`PD12912AM`); the policy rate
  (`PD12301MD`, daily); and the interbank exchange rate, soles per dollar
  (`PD04638PD` daily, `PN01206PM` monthly average).

## Reproduce

[`peru_inflation.py`](peru_inflation.py) fetches the BCRP series and writes the
charts and [`numbers.json`](numbers.json). The rerun workflow runs it each
weekday.

```bash
mise run install
uv run studies/peru-inflation/peru_inflation.py
```
