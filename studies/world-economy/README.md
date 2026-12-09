---
summary: Lending to the US government for thirty years earned 5.37% a year in early December, half a point more than at the end of 2025. The dollar rose 4% but has not regained what it lost in 2025.
topic: world-economy
by: David
status: live
published: 2026-12-07
data: 2026-11-01
---

# Borrowing in dollars got dearer in 2026

On 4 December 2026, lending money to the US government for thirty years
earned 5.37% a year in the bond market, against 4.84% at the end of 2025 and
a 2026 peak of 5.67% in October.

That rate matters far from Washington. Governments and companies around the
world borrow in dollars, and much of world trade is priced in them. The cause
of the rise sits at home: US consumer prices rose faster in 2026, and when
lenders expect their money back in cheaper dollars, they ask for more.

## Prices rose faster on both sides of the Atlantic

![Inflation in the United States and the euro area](https://research.rising.sh/world-economy/inflation.svg)

Both central banks, the Federal Reserve in the United States and the
European Central Bank in the euro area, aim for inflation of 2% a year. US
inflation stayed above it all year and peaked at 4.2% in May. Euro area
inflation crossed it in March, peaked at 4.0% in October and eased to 3.7% in
November.

Core inflation, which leaves out food and energy, moved far less: between
2.4% and 2.9% in the United States and a little lower in the euro area. Most
of the rise was in food and energy.

## The US pays more to borrow for thirty years

A government bond's yield is what a buyer earns a year by holding it, so it
is what the government pays to borrow. It is set in the market, not by the
government.

![Thirty-year US government bond yield](https://research.rising.sh/world-economy/yields.svg)

The US yield rose 0.53 points in the year to 5.37% on 4 December. It peaked
at 5.67% on 7 October and eased from there. The comparable euro area rate,
the yield on the bonds of the euro governments rated safest, rose only 0.10
points, to 3.58%.

## The dollar gained 4%, still short of where 2025 began

The Federal Reserve's broad dollar index weighs 26 currencies by their trade
with the United States. When it rises, a dollar buys more of them. It does
not measure the sol or any one currency.

![The dollar against 26 currencies](https://research.rising.sh/world-economy/dollar.svg)

The index rose 4.0% in 2026, to 124.59 on 4 December, which is above its
level a year before. It is still below the 129.46 where 2025 began: the
index fell about 8% through 2025, so this year's rise is a climb back, not a
new high.

So a borrower in dollars faced dearer money in 2026 on two counts: higher
long rates, and a dollar that costs more in other currencies, though less
than it did at the start of 2025.

## Limits

- **October 2025.** The US statistics bureau collected no prices in October
  2025, during the lapse in federal appropriations. Its index has no value
  for that month, so US inflation has no value for October 2025 or October
  2026.
- **Target measure.** The Federal Reserve's 2% target is for the price index
  of personal consumption expenditures, not the consumer price index charted
  here. The ECB's target is for the euro area consumer price index charted
  here.
- **Market rates.** Bond yields are the prices investors ask, not the rates
  the governments pay on debt already issued.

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
