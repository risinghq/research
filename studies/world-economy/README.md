---
summary: The US 30-year yield rose from 4.84% at the end of 2025 to 5.37% on 4 December 2026, and the dollar gained 4.0% against 26 currencies. US inflation peaked at 4.2% in May and euro area inflation at 4.0% in October.
topic: world-economy
status: live
published: 2026-12-07
data: 2026-11-01
---

# Inflation came back in 2026, and US long rates and the dollar rose

On 4 December 2026 the US government paid 5.37% a year to borrow for thirty
years. At the end of 2025 it paid 4.84%. In October it paid 5.67%.

That rate matters far from Washington. Peru's government and companies borrow
in US and European markets, and much of Peru's trade is priced in dollars. In
2026 prices rose faster in both the United States and the euro area, the
rates they pay to borrow for long rose, and the dollar gained against the
currencies of the countries the United States trades with.

## Prices rose faster on both sides of the Atlantic

![Inflation in the United States and the euro area](https://research.rising.sh/world-economy/inflation.svg)

| | Dec 2025 | Feb 2026 | Apr | May | Jul | Sep | Oct | Nov |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| United States | 2.7 | 2.4 | 3.8 | 4.2 | 3.4 | 3.7 | | |
| Euro area | 2.0 | 1.9 | 3.0 | 3.2 | 2.9 | 3.8 | 4.0 | 3.7 |

Consumer prices, percent change on the same month a year before.

Both central banks aim for inflation of 2% a year. US inflation stayed above
it all year and peaked at 4.2% in May. Euro area inflation crossed it in
March, peaked at 4.0% in October and was 3.7% in November.

Core inflation, which leaves out food and energy, moved far less: between
2.4% and 2.9% in the United States and between 2.2% and 2.6% in the euro
area. Most of the rise was in food and energy.

## The US pays more to borrow for thirty years

A government bond's yield is what a buyer earns a year by holding it, so it
is what the government pays to borrow. The euro area figure is the yield on
its AAA-rated governments' bonds.

![Thirty-year government bond yields](https://research.rising.sh/world-economy/yields.svg)

| | End of 2025 | 2026 peak | 4 December 2026 |
| --- | ---: | ---: | ---: |
| United States | 4.84 | 5.67 (7 October) | 5.37 |
| Euro area, AAA | 3.48 | 3.84 (28 September) | 3.58 |

Percent.

The US yield rose 0.53 points in the year and the euro area yield 0.10. Both
peaked in the autumn and eased by December.

## The dollar gained 4%

The Fed's broad dollar index weighs 26 currencies by their trade with the
United States. When it rises, a dollar buys more of them.

![The dollar against 26 currencies](https://research.rising.sh/world-economy/dollar.svg)

The index rose from 119.75 at the end of 2025 to 124.59 on 4 December, 4.0%
higher and near its 2026 high of 124.62 a day before.

So a borrower in dollars faced dearer money in 2026 on two counts: higher
long rates, and a dollar that costs more in other currencies.

## Limits

- **October 2025.** BLS collected no prices in October 2025, during the lapse
  in federal appropriations. Its index has no value for that month, so US
  inflation has no value for October 2025 or October 2026.
- **Target measure.** The Fed's 2% target is for PCE prices, not the consumer
  price index charted here. The ECB's target is for the HICP charted here.

## Data

- [FRED](https://fred.stlouisfed.org/): the consumer price index, all items
  (`CPIAUCNS`) and excluding food and energy (`CPILFENS`), monthly; the
  nominal broad dollar index (`DTWEXBGS`) and the 30-year Treasury yield
  (`DGS30`), daily.
- [ECB Data Portal](https://data.ecb.europa.eu/): the euro area AAA yield
  curve at 30 years (`YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_30Y`) and the HICP, all
  items and excluding energy, food, alcohol and tobacco
  (`HICP/M.U2.N.{000000,XEF000}.4D0.ANR`).

## Reproduce

[`world_economy.py`](world_economy.py) fetches the FRED and ECB series and
writes the charts and [`numbers.json`](numbers.json). The rerun workflow runs
it each weekday.

```bash
mise run install
uv run studies/world-economy/world_economy.py
```
