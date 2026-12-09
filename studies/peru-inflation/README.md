---
summary: Peru's inflation reached 6.3% in November, its highest since 2023. Oil set it off through fuels and fares, then food prices jumped, and the rise has spread past food and energy to the whole index.
topic: peru-economy
by: David
status: live
published: 2026-12-07
data: 2026-11-01
---

# Peru's inflation has spread beyond fuel and food

A bus or taxi ride in Lima cost about 18% more in November than a year
before, and it has cost that much more every month since April. The fare is
one line of the city's consumer price index, which as a whole rose 6.3% over
the year to November, the fastest since 2023.

The rise began with oil: world crude more than doubled between December and
April, and fuels, then transport fares, carried it into Lima's prices. Food
followed in October and November. And the rise has spread past food and
energy: prices without those two groups, which the bank reads as the
underlying trend, rose 4.9% over the year, well over the 1-3% range the
bank aims for.

## Oil doubled, and fares followed

![World oil prices](https://research.rising.sh/peru-inflation/oil.svg)

Brent crude stood at $61 a barrel at the end of 2025, reached $138 in April
and was $98 on 1 December. Diesel, which moves Lima's transport costs more
directly, reached $225 a barrel in September.

![Lima's consumer prices by group](https://research.rising.sh/peru-inflation/price-groups.svg)

Fuels rose 28% over the year to November and transport fares 18.5%, a level
they have held since April. The sol is not behind the rise: it traded within
a few percent of 3.5 soles per dollar all year.

## Food prices jumped in October

Food and drink cost 7.4% more in November than a year before, up from 4% in
September, the sharpest two-month rise of the year. The cause sits off the
coast: [the warmest sea on record there has cut Peru's fish catch and farm
output](https://research.rising.sh/peru-el-nino/).

## The rise has spread past food and energy

The central bank aims for inflation between 1% and 3%. Prices less food and
energy, the bank's measure of the underlying trend, rose 4.9% over the year
to November, the fastest since 2023.

![Lima's consumer prices](https://research.rising.sh/peru-inflation/inflation.svg)

Dearer diesel raises the cost of fares and freight, which feed into many
other prices. That fits the rise, but the index cannot show how much of it
fuel explains.

## The bank's answer is small

The Central Reserve Bank (BCRP) sets a reference rate for overnight lending
between banks, which steers the interest rates households and firms face. On
13 November it raised the rate a quarter of a point, to 4.5%, the first
rise since January 2023.

![The policy rate and expected inflation](https://research.rising.sh/peru-inflation/policy-rate.svg)

How tight policy is shows in the rate less the inflation firms expect over
the next twelve months. That real rate is 1.4%, lower than January's 2.2%,
because expected inflation climbed to just over 3%, barely above the bank's
range, while the rate only rose a quarter point.

So Lima's inflation began with oil, spread to food, and now runs through the
whole index. The bank has moved once and gently; whether December's prices
keep the food jump going will show how much more it has to do.

## Limits

- **Oil.** The chart quotes world prices in dollars; Lima's fuel prices are
  in soles, so a move in the exchange rate would add or subtract from what
  the chart shows.
- **Groups.** Fuels and transport fares are the two INEI divisions closest
  to oil. BCRP publishes them as monthly changes; the chart compounds each
  month's change over the last twelve.
- **Lima.** The index is Lima's, the measure the bank targets; provincial
  prices may differ.
- **Left out.** Wholesale prices, wage settlements and import prices, and
  the bank's full forecast, which its quarterly report holds.

## Data

- [BCRPData](https://estadisticas.bcrp.gob.pe/estadisticas/series/): Lima's
  consumer prices (`PN01273PM`), prices less food and energy (`PN01277PM`),
  food and beverages (`PN09822PM`), fuels (`PN01309PM`) and transport fares
  (`PN01310PM`), monthly percent changes; expected inflation over the next
  twelve months (`PD12912AM`), monthly; the reference rate (`PD12301MD`) and
  the interbank exchange rate (`PN01204PB`), daily.
- [FRED](https://fred.stlouisfed.org/): Brent crude (`DCOILBRENTEU`) and New
  York Harbor ultra-low-sulfur diesel (`DDFUELNYH`), daily.

## Reproduce

[`peru_inflation.py`](peru_inflation.py) fetches the BCRP and FRED series and
writes the charts and [`numbers.json`](numbers.json). The rerun workflow
runs it each weekday.

```bash
mise run install
uv run studies/peru-inflation/peru_inflation.py
```
