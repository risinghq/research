---
summary: Forecasters miss Peru's growth for the year ahead by about 1.5 points in a normal year. For years at a time they missed in the same direction, so their miss is a better guide to a forecast than its decimals.
topic: peru-economy
by: David
status: live
published: 2026-12-11
data: 2026-11-30
---

# Forecasts of Peru's growth miss by 1.5 points in a normal year

In January 2023 Peru's banks and other financial firms expected the economy
to grow 2.45% that year. That is the middle answer, or median, of the firms
the central bank surveys each month. The economy shrank 0.4% instead. The
forecast came down almost every month, and only in December, with the year
nearly over, did it reach -0.2%.

A miss of nearly 3 points is large, but misses are normal. Since 2000 the
financial firms' January forecast has been off by 1.5 percentage points on
average in a year without a crisis. For a 3% forecast, that means growth of
anywhere from about 1.5% to 4.5% would be an ordinary outcome. The forecasts
still beat simple rules of thumb. What they do badly is notice a change in
the pace the economy can keep: they ran low through most of a boom and high
through most of the slowdown after it.

![Forecasts of growth in 2023 by survey month](https://research.rising.sh/peru-growth-forecasts/case.svg)

## A forecast barely improves until the year's own data arrive

The central bank asks the same question for more than a year and a half
before a year ends, so each year collects about two dozen forecasts. Lining
them up by the months left until December shows when forecasts learn.

Two years out, the average miss is 1.8 points. By January of the year itself
it is 1.5 points, so a year of waiting buys little. The gain comes later. Once
the first months of output are published, the miss falls fast: to 0.6 points
with four months left and 0.3 in December. Forecasters learn about a year
mostly by watching it happen.

![Average miss of the forecast by months left in the year](https://research.rising.sh/peru-growth-forecasts/horizon.svg)

The chart leaves out 2009, 2020 and 2021, and uses the 18 years whose
forecasts cover every month. The three crisis years come back below.

## The forecasts still beat rules of thumb

Is a 1.5-point miss good? One way to judge it is to compare it with a
forecast anyone could make without a survey. Say each year will grow as much
as the year before: over the same 23 normal years that rule misses by 2.2
points. Say each year will grow as much as the five before it did on
average: that misses by 1.8. The January survey, at 1.5, does better than
both.

## Forecasts ran low through the boom and high after 2013

The average miss hides a pattern in its sign. From 2004 to 2012, high metal
prices lifted Peru's economy, and growth beat the January forecast in seven
of nine years, by 1.1 points on average. Forecasters kept expecting a
slowdown that did not come.

Then it came, and they kept expecting the boom. In January 2014 the forecast
was 5.6%; the economy grew 2.4%. From 2013 to 2019 the forecast was too high
in five years of seven, and by 0.9 points on average. In the chart, a bar
below zero is a year that beat its forecast. The bars sit mostly below zero
until 2012 and mostly above it after.

![January forecast minus actual growth, 2000 to 2025](https://research.rising.sh/peru-growth-forecasts/january.svg)

A forecast that misses in the same direction for years is leaning on the
past. The data cannot say what forecasters had in mind. But the pattern fits
a simple account: each forecast starts from what growth has been lately, and
moves only as far as the new data push it. When the economy's sustainable
pace changes, that start is wrong for years. Peru's Fiscal Council dates the
slowdown in that pace to 2012, and puts it at about 2.6% a year for 2023 to
2027 ([Consejo Fiscal, 2023](https://cf.gob.pe/wp-content/uploads/2023/08/PBI_Potencial_COVID-Agosto-2023-CF-VF.pdf)).

## Every group of forecasters erred the same way

The survey asks three groups: banks and other financial firms, economic
analysts, and large non-financial firms. All three ran low in the boom and
high in the slowdown, by similar margins. Firms forecast their own sales and
investment, and analysts are paid to forecast, yet neither group saw the turn
sooner.

![Average miss of each group in each era](https://research.rising.sh/peru-growth-forecasts/eras.svg)

Since 2022 the average miss is close to zero, but not because forecasts got
better. The 2.8-point miss of 2023 offsets three years when growth beat the
forecast, by as much as 1.5 points in 2024.

## Crises swamp everything else

Three years sit outside the pattern. In January 2009 forecasters expected
5.3%, before the world financial crisis cut growth to 1.1%. In January 2020
they expected 3%; the pandemic lockdown shrank the economy 10.9%. In 2021 the
rebound beat a forecast of 9% by 4.4 points. Counting those years, the
average January miss rises from 1.5 to 2.2 points. No survey forecasts a
crisis, so a forecast's typical miss describes a year without one.

## What the miss means for 2027

In November 2026 the financial firms expected growth of 3.0% in 2027, and the
analysts agreed. With 13 months left, a forecast has missed by 1.6 points on
average, so 2027 could land anywhere from about 1.5% to 4.5% without anyone
having forecast badly.

Within that range, the direction of the last decade's misses matters. If the
economy's sustainable pace is nearer the Fiscal Council's 2.6% than 3%, the
past says forecasts drift down toward it. One model already sits lower:
Renato Vassallo's
[nowcast](https://renatovassallo.github.io/nowcast/), which reads monthly
indicators, put 2027 at 2.3% in its 8 December 2026 edition.

## Limits

- **Revised outcomes.** Actual growth is today's figure, after the national
  statistics office (INEI) revised each year. The forecasters were aiming at
  the first figure published, which can differ by a few tenths.
- **Growth.** A year's growth is the change in the sum of its four quarters
  of real GDP, from the central bank's quarterly series.
- **January forecast.** Early surveys skipped January in some years; then the
  February forecast stands in. When a month had two surveys, the later one
  counts.
- **Medians.** Each figure is a group's median answer, so it says nothing
  about how far forecasters disagreed.
- **Official forecasts.** The central bank's and the finance ministry's own
  forecasts, published in their reports, are not covered here.

## Data

- [Encuesta de Expectativas Macroeconómicas](https://www.bcrp.gob.pe/estadisticas/encuesta-de-expectativas-macroeconomicas.html):
  the central bank's monthly survey of expected GDP growth, by group and
  target year, from 1999. The workbook is
  [`expectativas-pbi.xlsx`](https://www.bcrp.gob.pe/docs/Estadisticas/Encuestas/expectativas-pbi.xlsx).
- [BCRPData](https://estadisticas.bcrp.gob.pe/estadisticas/series/): real
  GDP in 2007 soles, quarterly (`PN02538AQ`).

## Reproduce

[`peru_growth_forecasts.py`](peru_growth_forecasts.py) reads the survey from
[`survey.csv`](survey.csv) and GDP from BCRPData, and writes the charts and
[`numbers.json`](numbers.json). The central bank's site answers scripts with
a bot check, so the workbook is saved from a browser and converted with
`--workbook`.

```bash
mise run install
uv run studies/peru-growth-forecasts/peru_growth_forecasts.py --workbook expectativas-pbi.xlsx
```
