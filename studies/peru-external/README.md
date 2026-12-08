---
summary: Copper fell to $5.49 a pound on 4 December 2026, 18.5% below its August peak, as speculators cut their net long futures from 92,000 contracts to 8,000. Peru's terms of trade are 10% below their February peak, and its current account surplus shrank to 3.95% of GDP. BCRP's reserves stand near their high, at $98.3 billion.
topic: peru-economy
status: live
published: 2026-12-07
data: 2026-11-01
---

# Peru's external accounts and the price of copper in 2026

Copper is Peru's largest export. Its price moves the terms of trade, the
amount of imports a unit of Peru's exports buys. The terms of trade move the
current account, and the current account feeds the central bank's reserves.
This article tracks each link in 2026, starting with copper's fall since
August.

- Copper traded at $5.49 a pound on 4 December 2026. That is 18.5% below its
  peak of $6.74 on 17 August and 14.7% below a month before. It is still 5.5%
  above a year before.
- Speculators held a net 8,199 long copper futures on 1 December, down from
  92,476 on 8 September.
- Peru's terms of trade peaked at 206.0 (2007 = 100) in February 2026, the
  highest since at least 2006. In September they stood at 185.4.
- The current account showed a surplus of 3.95% of GDP over the four quarters
  to September, down from 4.32% in March.
- BCRP's net international reserves were $98.3 billion at the end of November,
  after a high of $98.4 billion in May.
- Peru's external liabilities exceed its assets by 23.1% of GDP, down from
  35.0% at the end of 2019.

## Copper

![The price of copper](https://research.rising.sh/peru-external/copper.svg)

Copper began 2026 at $5.70 a pound and rose to $6.74 on 17 August. It fell to
$5.31 on 25 November and stood at $5.49 on 4 December.

![Speculators' bets on copper](https://research.rising.sh/peru-external/copper-positions.svg)

The CFTC counts the COMEX copper futures that non-commercial traders, mostly
funds, hold each week. Their net long position peaked at 92,476 contracts on 8
September. It fell to 48,317 on 27 October and 8,199 on 1 December. The price
fell with it.

## Terms of trade

![Peru's terms of trade](https://research.rising.sh/peru-external/terms-of-trade.svg)

| Year | 2019 | 2021 | 2023 | 2024 | 2025 | 2026 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mean index | 103.2 | 125.3 | 121.3 | 136.1 | 163.2 | 190.0 |

Mean of each year's months, 2007 = 100; 2026 covers January to September.

The index rose 42% from January 2025 to February 2026. It fell to 179.0 in June
and rose to 185.4 in September. The September figure predates copper's fall in
the autumn.

## Current account

![Peru's current account](https://research.rising.sh/peru-external/current-account.svg)

The current account adds the trade balance, services, income paid to and from
abroad and remittances. Over four quarters it moved from a deficit of 4.07% of
GDP in September 2022 to a surplus of 4.32% in March 2026. The surplus was
4.30% in June and 3.95% in September.

## Reserves and the external position

![BCRP's net international reserves](https://research.rising.sh/peru-external/reserves.svg)

Reserves rose from $81.6 billion in January 2025 to $98.4 billion in May 2026.
They fell to $92.2 billion in September and rose back to $98.3 billion in
November.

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
