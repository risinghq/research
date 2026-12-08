---
summary: The sea off Peru's coast was 6.4°C warmer than usual in the week of 2 December 2026, the largest gap in NOAA's weekly record since 1981. Fishing output fell 72.9% on a year before in May and the primary sectors shrank, while the rest of the economy grew between 4% and 5%. Food prices in Lima rose 7.37% in the year to November.
topic: peru-economy
status: live
published: 2026-12-07
data: 2026-12-02
---

# The sea off Peru is the warmest on record, and fishing and food prices show it

In the week of 2 December 2026, the sea off Peru's coast was 6.4°C warmer
than its mean for that week. NOAA has measured it weekly since 1981, and
before 2026 the gap had never passed 4.5°C, a level reached in June 1983. In
2026 it has been above that level for 13 weeks.

A warm sea off Peru is a coastal El Niño. The anchoveta that feeds Peru's
fishing and fishmeal industry moves south and deeper, and rain falls on the
dry northern coast. In 2026 fishing output fell by almost three quarters in
May, the sectors that work the land and the sea shrank while the rest of the
economy grew, and food prices in Lima rose faster through the year.

## Two kinds of El Niño

NOAA measures the sea surface across four regions of the equatorial Pacific.
Two matter most for Peru. Niño 1+2 lies off Peru's coast; a warming there is
a coastal El Niño. Niño 3.4 lies in the central Pacific; a warming there is
the global El Niño that changes weather around the world. The two can come
together, as in 1982-83 and 1997-98, or apart, as in 2017.

![Sea surface temperature anomaly in the Pacific](https://research.rising.sh/peru-el-nino/sea.svg)

Each line is how far the region was above or below its mean for the same
week of 1991-2020. Off Peru the sea was below its mean in January 2026, then
warmed through the year: 1.8°C above it on average in May, 4.1°C in August
and 5.7°C in November. Each coastal El Niño since 1981 peaked lower: 4.5°C in
June 1983, 4.0°C in August 1997, 2.3°C in March 2017 and 3.5°C in July 2023.

This time the central Pacific warmed too. Niño 3.4 averaged 3.2°C above its
mean in November 2026 and reached 3.5°C in the week of 2 December. Its
highest gap before 2026 was 3.0°C, in November 2015. In 2017 it stayed near
its mean while the coast warmed.

## Fishing fell by almost three quarters

The central bank (BCRP) splits monthly output into primary sectors, which
are farming, fishing, mining and hydrocarbons, and the processing of their
products, and the rest: manufacturing, construction, trade and services.

![Peru's primary sectors](https://research.rising.sh/peru-el-nino/primary.svg)

Fishing output fell 72.9% on a year before in May 2026 and 51.9% in June,
the months of the first anchoveta season. In May and June of 2023, the last
coastal El Niño, it fell 73.4% and 69.8%. The processing of primary
resources, mostly fishmeal, fell 33.4% in May. Both recovered by September.

Farming fell 5.4% in June and again in September. Mining and hydrocarbons
fell 5.5% in August and 6.3% in September, but the sea does not explain
that fall.

## The rest of the economy kept growing

![Peru's GDP by kind of sector](https://research.rising.sh/peru-el-nino/gdp.svg)

The primary sectors shrank on a year before in every month from February to
September 2026: 5.8% in May, 6.9% in June and 4.3% in September. The rest of
the economy grew between 3.9% and 5.2% every month. Together, GDP growth
slowed from 3.9% in April to 2.1% in June and was 2.4% in September.

## Food prices rose faster through the year

![Consumer prices in Lima](https://research.rising.sh/peru-el-nino/prices.svg)

Consumer prices in Lima rose near 4% a year in mid-2026. Then they rose
4.55% in the year to September, 5.25% to October and 6.27% to November. Food
and drink rose faster: 3.99%, 5.28% and 7.37%. After the 2023 coastal El
Niño and the price rises of 2022, food and drink inflation peaked at 13.2% in
February 2023.

## Farm jobs fell after 2023's El Niño, not yet after this one

Employers report each worker on their payroll to the tax agency, SUNAT,
every month. Farm jobs on those payrolls rose on a year before through July
2023, then fell from August 2023 to March 2024: 75,500 fewer in November 2023
and 85,800 fewer in February 2024. In the last quarter of 2023 the fall
averaged 61,500. From September 2024 they rose again.

![Farm jobs in Peru against a year before](https://research.rising.sh/peru-el-nino/farm-jobs.svg)

In August 2026, the latest month published, farms declared 565,600 jobs,
87,700 more than a year before, out of 6.14 million jobs in all sectors.
That month comes before the sea's warmest weeks. In 2023 the fall in farm
jobs began a month after the sea's peak and lasted eight months; the months
that would show this year's are not yet published.

## Limits

- **Farm jobs to August.** SUNAT's table ends in August 2026, before the
  sea's strongest weeks, and its recent months are preliminary.
- **Farming.** SUNAT's farming row leaves out the processing of fruit and
  vegetables, so packing plants' jobs are not in the farm jobs chart.
- **Base period.** NOAA measures the anomaly against 1991-2020. A warmer base
  makes the old episodes' gaps smaller than when they were first reported.
- **Weekly and monthly.** A week's gap runs higher than a month's mean. The
  records above are weekly; the 2026 averages in the sea section are
  monthly.
- **Causes.** The charts show the sea, output, prices and jobs side by side.
  They do not measure how much of each change the sea caused. Mining's fall
  in the primary sectors has other causes.

## Data

- [NOAA Climate Prediction Center](https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for):
  weekly sea surface temperature and anomaly for the Niño regions, OISST
  v2.1, from September 1981.
- [BCRPData](https://estadisticas.bcrp.gob.pe/estadisticas/series/): monthly
  real output by sector, percent change on a year before (`PN01728AM` GDP,
  `PN01729AM` primary, `PN01730AM` non-primary, `PN01713AM` farming,
  `PN01716AM` fishing, `PN01717AM` mining and hydrocarbons, `PN01721AM`
  processing of primary resources), and Lima's consumer prices (`PN01273PM`
  all items, `PN09822PM` food and drink).
- [SUNAT](https://www.sunat.gob.pe/estadisticasestudios/nota_tributaria/cdro_C7.xlsx),
  Nota Tributaria cuadro C7: payroll jobs by sector and month from the
  Planilla Electrónica, from 2018. The title says thousands; the cells hold
  jobs.

## Reproduce

[`peru_el_nino.py`](peru_el_nino.py) fetches NOAA's weekly file, SUNAT's
workbook and the BCRP series, and writes the charts and
[`numbers.json`](numbers.json). The rerun workflow runs it each weekday.

```bash
mise run install
uv run studies/peru-el-nino/peru_el_nino.py
```

