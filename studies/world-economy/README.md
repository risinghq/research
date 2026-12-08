---
summary: The US 30-year yield rose from 4.84% at the end of 2025 to 5.37% on 4 December 2026, and the dollar gained 4.0% against 26 currencies. US inflation peaked at 4.2% in May and euro area inflation at 4.0% in October.
topic: world-economy
status: live
published: 2026-12-07
data: 2026-11-01
---

# Long rates and the dollar in 2026

Peru's government and companies borrow in US and European markets, and much of
Peru's trade is priced in dollars. This article tracks inflation in the United
States and the euro area, the long rates that moved with it, and the dollar.

- US inflation peaked at 4.2% in May 2026. Euro area inflation peaked at 4.0%
  in October and was 3.7% in November.
- The US 30-year Treasury yield was 5.37% on 4 December, up from 4.84% at the
  end of 2025. It peaked at 5.67% on 7 October.
- The Fed's broad dollar index rose 4.0% in 2026, to 124.59 on 4 December.

## Inflation

![Inflation in the United States and the euro area](https://research.rising.sh/world-economy/inflation.svg)

| | Dec 2025 | Feb 2026 | Apr | May | Jul | Sep | Oct | Nov |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| United States | 2.7 | 2.4 | 3.8 | 4.2 | 3.4 | 3.7 | | |
| Euro area | 2.0 | 1.9 | 3.0 | 3.2 | 2.9 | 3.8 | 4.0 | 3.7 |

Consumer prices, percent change on the same month a year before.

US inflation stayed above the 2% target all year. Euro area inflation crossed
it in March. Core inflation, which leaves out food and energy, moved far less:
between 2.4% and 2.9% in the United States and between 2.2% and 2.6% in the
euro area.

## Long rates

![Thirty-year government bond yields](https://research.rising.sh/world-economy/yields.svg)

| | End of 2025 | 2026 peak | 4 December 2026 |
| --- | ---: | ---: | ---: |
| United States | 4.84 | 5.67 (7 October) | 5.37 |
| Euro area, AAA | 3.48 | 3.84 (28 September) | 3.58 |

Percent.

The US yield rose 0.53 points in the year and the euro area yield 0.10.

## The dollar

![The dollar against 26 currencies](https://research.rising.sh/world-economy/dollar.svg)

The broad dollar index rose from 119.75 at the end of 2025 to 124.59 on 4
December, near its 2026 high of 124.62 a day before. The index weighs 26
currencies by their trade with the United States.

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
