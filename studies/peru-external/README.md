---
summary: Copper fell to $5.49 a pound on 4 December 2026, 18.5% below its August peak, as speculators cut their net long futures from 92,000 contracts to 8,000. Peru's terms of trade are 10% below their February peak, and its current account surplus shrank to 3.95% of GDP. BCRP's reserves stand near their high, at $98.3 billion.
topic: peru-economy
status: live
published: 2026-12-07
data: 2026-11-01
---

# Copper has fallen 18.5% since August, after lifting Peru's external accounts to a high

On 17 August 2026 a pound of copper cost $6.74. By 4 December it cost $5.49,
18.5% less, and 14.7% less than a month before. Copper is Peru's largest
export, so its price reaches far into the country's accounts with the rest
of the world.

Until August, copper's rise had lifted them. What Peru's exports buy abroad
reached its most since at least 2006 in February. Peru earned more from the
world than it paid out, and the central bank's reserves rose from
$81.6 billion in January 2025 to $98.4 billion in May 2026.
The fall since August is too recent to show in most of those accounts, which
run to September.

## Copper rose until August, then fell

![The price of copper](https://research.rising.sh/peru-external/copper.svg)

Copper began 2026 at $5.70 a pound and rose to $6.74 on 17 August. It fell to
$5.31 on 25 November and stood at $5.49 on 4 December, still 5.5% above a
year before.

Funds bet on copper with futures, contracts to buy or sell it later. The
CFTC, the US futures regulator, counts each week the COMEX copper futures
that non-commercial traders, mostly funds, hold.

![Speculators' bets on copper](https://research.rising.sh/peru-external/copper-positions.svg)

Their net bet on a rise peaked at 92,476 contracts on 8 September. It fell
to 48,317 on 27 October and 8,199 on 1 December. The price fell with it.

## Peru's exports buy the most since at least 2006

The terms of trade are the price of Peru's exports over the price of its
imports: how much a unit of exports buys abroad. The index is 100 in 2007.

![Peru's terms of trade](https://research.rising.sh/peru-external/terms-of-trade.svg)

| Year | 2019 | 2021 | 2023 | 2024 | 2025 | 2026 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mean index | 103.2 | 125.3 | 121.3 | 136.1 | 163.2 | 190.0 |

Mean of each year's months, 2007 = 100; 2026 covers January to September.

The index rose 42% from January 2025 to 206.0 in February 2026, the highest
since at least 2006. It fell to 179.0 in June and rose to 185.4 in September.
The September figure predates copper's fall.

## Peru earns more from the world than it pays

The current account adds the trade balance, services, income paid to and from
abroad and remittances. A surplus means Peru earns more from the world than
it pays out.

![Peru's current account](https://research.rising.sh/peru-external/current-account.svg)

Over four quarters it moved from a deficit of 4.07% of GDP in September 2022
to a surplus of 4.32% in March 2026. The surplus was 4.30% in June and 3.95%
in September.

## Reserves have held near $98 billion

The central bank (BCRP) holds reserves in foreign currency, which it can
sell to steady the sol.

![BCRP's net international reserves](https://research.rising.sh/peru-external/reserves.svg)

After their rise to $98.4 billion in May 2026, reserves fell to $92.2 billion in September and rose back to $98.3 billion in
November.

## Peru's net debts abroad shrank against its economy

Peru's external position sets everything residents own abroad against
everything they owe abroad. Its liabilities exceed its assets by 23.1% of
GDP, down from 35.0% at the end of 2019.

![Peru's external assets and liabilities](https://research.rising.sh/peru-external/external-position.svg)

| | Q4 2019 | Q4 2024 | Q4 2025 | Q1 2026 | Q2 2026 | Q3 2026 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Reserves | 28.9 | 26.8 | 26.4 | 26.3 | 25.5 | 23.7 |
| Assets | 58.0 | 60.0 | 59.8 | 58.7 | 58.9 | 57.1 |
| Liabilities | 93.0 | 92.3 | 86.5 | 83.3 | 81.9 | 80.1 |
| Net position | −35.0 | −32.3 | −26.7 | −24.5 | −23.1 | −23.1 |

Percent of GDP over the last four quarters. Reserves are part of assets.

The net position improved because liabilities shrank as a share of GDP, from
93.0% to 80.1%. Assets held near 58%. Reserves fell as a share of GDP while
they grew in dollars, because GDP in dollars grew faster.

So Peru met copper's fall with a surplus, high reserves and net debts abroad
smaller, against its economy, than in 2019. How far the fall cuts into the surplus will show in the
accounts for the last quarter of 2026.

## Limits

- **Current account.** BCRPData gives each quarter's balance as a share of
  that quarter's GDP. The four-quarter share here divides the sum of four
  quarters' balances by the sum of four quarters' GDP. GDP in dollars is goods
  exports divided by their share of GDP.
- **Lags.** Copper and futures are daily and weekly. The terms of trade end in
  September and the quarterly accounts in the third quarter, so they do not
  yet show copper's fall.

## Data

- [BCRPData](https://estadisticas.bcrp.gob.pe/estadisticas/series/): copper
  (`PD04701XD`, US cents per pound), daily; terms of trade (`PN38923BM`,
  2007 = 100) and net international reserves (`PN01051MM`), monthly; the
  current account (`PN38975BQ`) and goods exports (`PN38977BQ`, `PN39004BQ` as
  a share of GDP), quarterly; reserves (`PN39331BQ`), external assets
  (`PN39330BQ`), liabilities (`PN39334BQ`) and the net position (`PN39350BQ`)
  as a percent of GDP.
- [CFTC Commitments of Traders](https://publicreporting.cftc.gov/Commitment-of-Traders/Legacy-Futures-Only/6dca-aqww):
  legacy futures-only report, COMEX copper (market `085692`), non-commercial
  long and short positions.

## Reproduce

[`peru_external.py`](peru_external.py) fetches the BCRP and CFTC series and
writes the charts and [`numbers.json`](numbers.json). The rerun workflow runs
it each weekday.

```bash
mise run install
uv run studies/peru-external/peru_external.py
```
