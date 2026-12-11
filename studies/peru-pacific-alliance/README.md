---
summary: Peru's output per person climbed to 49% of Chile's in 2019 and has slipped since. Export prices above their boom peak have not restarted the climb.
topic: peru-economy
by: David
status: live
published: 2026-12-11
data: 2025-12-31
---

# Peru has stopped catching up with Chile

In 2025 the average person in Peru produced $6,891 of goods and services,
counted at 2015 prices. The average person in Chile produced $14,905, more
than twice as much. Output per person, a country's GDP divided by its
population, is the simplest yardstick of how rich a country is.

Peru has been closer. In 1990 it stood at 51% of Chile's level. It fell to
38% by 2002, climbed back to 49% by 2019, and has slipped to 46% since. Since
2019 output per person has grown more slowly in Peru than in Chile or
Colombia, two of its partners in the Pacific Alliance, a trade bloc with
Mexico.

The slip came while Peru sold its exports at prices higher than in the boom.
High prices did not restart the climb. Peru now invests a smaller share of
its output than it did when it was catching up.

## A poorer country can grow faster, and Peru did for a decade

Economists expect a poorer country to grow faster than a richer one. It can
copy machines and methods the richer country already uses, which is cheaper
than inventing them. This is called catching up, or convergence. It is not
automatic: the poorer country has to invest to put those machines to work.

The chart shows each country's output per person as a share of Chile's.
Peru's line falls through the 1990s, rises from 2002 to 2019, and dips after.
Peru passed Colombia in 2012, and since 2020 the two have been about level. Mexico went the
other way, from half again as rich as Chile in 1990 to about two thirds of it.

![Output per person as a share of Chile's](https://research.rising.sh/peru-pacific-alliance/catch-up.svg)

## Peru led the boom and has trailed since 2019

From 2002 to 2013 Peru's output per person grew 5.3% a year, faster than
Chile's 3.7%. That edge drove most of the climb in the chart above. From 2013 to
2019 Chile slowed more than Peru did, so Peru kept gaining a little.

Since 2019 Peru has grown 0.7% a year per person, against 1.5% in Chile and
1.3% in Colombia. Two years did most of the damage. In the 2020 pandemic
Peru's output fell 10.9%, against 6.1% in Chile, the deepest fall of the
four. In 2023 Peru's output shrank 0.4% while the other three grew.

![Yearly growth of output per person by period](https://research.rising.sh/peru-pacific-alliance/pace.svg)

Part of the gap is people, not output. Peru's population grew 1.1% a year
from 2019 to 2025, against 0.6% in Chile. Total output grew 1.7% a year in
Peru and 2.1% in Chile, a smaller gap than the one per person.

## Export prices are higher than in the boom

The boom years were also years of high prices for the metals Peru exports.
The terms of trade, the price of a country's exports over the price of its
imports, measure that luck. When they rise, the same exports buy more imports.

Peru's terms of trade in 2024 were 45% above their 2015 level, more than any
of the other three. They were also above their 2011 peak, the top of the
boom. Yet Peru's output per person has grown more slowly since 2019 than in
any other period in the chart above.

![Terms of trade of the four countries](https://research.rising.sh/peru-pacific-alliance/prices.svg)

Research points the same way. A
[2022 working paper by Gabriel Rodríguez and Renato Vassallo](https://econpapers.repec.org/RePEc:pcp:pucwps:wp00508)
modelled how shocks from abroad moved the four economies from 1994 to 2019.
Peru was the most exposed to China: a 1% rise in China's growth raised
Peru's growth by 0.8% in the first year, against 0.3% to 0.4% in the other
three. The effect of export prices on growth in Chile and Peru tripled from
1994 to 2009 and then moderated until 2019. Prices still matter, but they
carry growth less than they did. The
[article on the export windfall](../peru-external/) follows this year's
prices.

## Peru invests less of its output than when it caught up

Investment is spending on buildings, machinery and infrastructure. It is how
a country puts copied methods to work, so it is the engine of catching up.

Peru invested 25% of its output in 2013, the most in the data. By 2025 the
share had fallen to 21%, below Chile's 24% and Mexico's 22%. Colombia's
share fell further, to 16%.

![Investment as a share of output](https://research.rising.sh/peru-pacific-alliance/investment.svg)

The data cannot say how much of the slower growth the lower investment
explains. Both point the same way. Private investment in Peru has
[grown more than 10% a year](../peru-private-investment/) for five quarters,
so the 2026 share will likely be higher.

## What it would take to catch up again

Say Peru wanted to reach 60% of Chile's output per person by 2035. It would
have to grow about 2.6 points a year faster per person than Chile for ten
years. From 2002 to 2013, its fastest stretch in the data, the edge was 1.6
points.

If Chile kept its pace since 2019, Peru's total output would have to grow
about 5% a year. That is about twice what most estimates say the economy can
keep up, as the [article on potential growth](../peru-potential-growth/)
shows. Catching up again needs more than a good year of prices.

## Limits

- **Dollars of 2015.** Output per person is converted at 2015 exchange
  rates. Adjusted for what money buys in each country (purchasing power
  parity), the gaps are smaller, but Peru's share of Chile's level follows
  the same path.
- **Revisions.** The World Bank updates these series as each country revises
  its accounts. The 2025 values are the first estimates.
- **Terms of trade.** Each country's index is set to 100 in 2015, so the
  chart compares changes, not levels. The World Bank series ends in 2024.
- **Periods.** The breaks at 2002, 2013 and 2019 mark Peru's fastest decade
  and the year before the pandemic. Other breaks would move the averages.
- **Cause.** The charts show what moved together. They do not show that
  lower investment caused slower growth.

## Data

- [World Development Indicators](https://data.worldbank.org/), World Bank,
  updated November 2026, for Peru, Chile, Colombia and Mexico, 1990 to 2025:
  - GDP per person at constant 2015 dollars (`NY.GDP.PCAP.KD`);
  - GDP at constant 2015 dollars (`NY.GDP.MKTP.KD`);
  - population (`SP.POP.TOTL`);
  - gross fixed capital formation as a percent of GDP (`NE.GDI.FTOT.ZS`);
  - net barter terms of trade, 2015 = 100 (`TT.PRI.MRCH.XD.WD`).

## Reproduce

[`peru_pacific_alliance.py`](peru_pacific_alliance.py) reads the series from
the World Bank's indicators API and writes the charts and
[`numbers.json`](numbers.json).

```bash
mise run install
uv run studies/peru-pacific-alliance/peru_pacific_alliance.py
```
