---
summary: The Treasury's part of the opening budget of Peru's public universities fell S/ 298 million in 2026, the second fall after it nearly tripled from 2012 to 2024. The universities spent 90.1% of their 2025 budgets, the most since 2012, but 75.1% of their investment budgets. San Marcos' budget rose S/ 6.5 million, as more pay outweighed cuts to goods, services and investment.
topic: peru-universities
status: live
published: 2026-11-21
data: 2026-11-20
---

# The Treasury gave Peru's public universities S/ 298 million less for 2026

San Marcos, Peru's oldest university, has more money for 2026 than for 2025:
its opening budget rose S/ 6.5 million, to S/ 678 million. Yet it has
S/ 13.5 million less for goods and services and S/ 3.8 million less for
investment. Pay rose S/ 19.4 million and took the whole increase and more.

San Marcos' total still rose. Across Peru's public universities, the money the
Treasury puts in their opening budget fell S/ 298 million in 2026, to
S/ 4,699 million. It had nearly tripled from 2012 to a peak of
S/ 5,096 million in 2024, and 2026 is the second fall in a row.

The cut comes as the universities spend more of what they get. In 2025 they
spent 90% of their budgets, the most since the data begin in 2012. Investment
is the exception: they spent three quarters of their investment budgets.

## Where the money comes from

Each year Congress passes the budget law by 30 November for the year after:
[Law 32185](https://mef.gob.pe/contenidos/presu_publ/anexos/ppto2025/Ley_N_32185-LeydePpto2025.pdf)
for 2025 and
[Law 32513](https://www.mef.gob.pe/contenidos/presu_publ/anexos/ppto2026/Ley_N_32513-LeydePpto2026.pdf)
for 2026. The amount the law gives each public university is its opening
budget. During the year, transfers and credits change it.

The Treasury's money, called ordinary resources, made up 70% of the public
universities' opening budget for 2026. Fees and other revenue the
universities collect themselves made up 16%, and mining canon and royalties
13%.

## The Treasury's part fell two years running

![Public universities' opening budget from ordinary resources fell from S/ 5,096 million in 2024 to S/ 4,699 million in 2026](https://research.rising.sh/peru-universities-budget/ordinary.svg)

The 2026 figure is still above any year before 2024. The fall of the last two
years undid a third of the 2024 jump.

## They spend more of what they get, except on investment

Public universities spent 70% of their budget after changes in 2012 and 90%
in 2025. Most large universities spent nine tenths or more. San Marcos spent
95%.

![The 20 largest public universities spent from 76.7% to 99.9% of their 2025 budgets](https://research.rising.sh/peru-universities-budget/execution.svg)

Investment is where money goes unspent, and the spread is wider. Toribio
Rodríguez de Mendoza, in Amazonas, spent all of its S/ 97 million. San
Antonio Abad, in Cusco, had the largest investment budget, S/ 140 million,
and spent 56%.

![The 20 largest public universities spent from 32.7% to 100% of their 2025 investment budgets](https://research.rising.sh/peru-universities-budget/investment.svg)

## At San Marcos, pay took the increase

San Marcos' opening budget grew in most years since 2012. Its largest step
was 2024, when it rose 23%.

![San Marcos' opening budget grew from S/ 361 million in 2012 to S/ 678 million in 2026](https://research.rising.sh/peru-universities-budget/unmsm.svg)

In 2026 pay and pensions grew, while goods, services and investment fell.

| Spending group | 2025 | 2026 | Change |
| -------------- | ---: | ---: | -----: |
| Personnel and social obligations | 355.8 | 375.2 | +19.4 |
| Pensions and social benefits | 42.2 | 46.2 | +4.0 |
| Goods and services | 193.6 | 180.1 | −13.5 |
| Other spending | 25.9 | 26.3 | +0.4 |
| Non-financial assets (investment) | 53.9 | 50.1 | −3.8 |
| Total | 671.3 | 677.7 | +6.5 |

Opening budget, million soles.

The Treasury funds most of San Marcos' budget, so the cut to ordinary
resources reaches it directly. Revenue it collects itself is the second
source.

![The Treasury's ordinary resources fund 63.4% of San Marcos' 2026 budget](https://research.rising.sh/peru-universities-budget/funding.svg)

So far San Marcos spends its 2026 budget at the same pace as its 2025 one.

![By the end of October, San Marcos had spent 72.6% of its 2026 budget, against 72.7% in 2025](https://research.rising.sh/peru-universities-budget/pace.svg)

A budget can grow and still shrink where a university works. At San Marcos
pay grew faster than the total, so goods, services and investment fell. Across
the public universities the total itself fell: the Treasury's part is 6% lower
in 2026 than in 2025.

## Method

- **Source.** MEF's open data portal publishes the
  [comparison of budget and spending](https://datosabiertos.mef.gob.pe) as
  three zips of five years each, 2012 to 2026, refreshed monthly, and one
  daily file per year from 2025. The 2022 to 2026 zip of 2026-10-22 repeats
  each row's 2025 figures in its 2026 columns, so 2026 comes from the daily
  file. Both files hold 2025: their spending for all public universities
  agrees within S/ 816 of S/ 6,967 million.
- **Opening budget** is the PIA. **Budget after changes** is the PIM, which
  adds the year's transfers and credits. The share spent is spending accrued
  (devengado) over the PIM: goods received and work done, not money only
  committed.
- **Spending groups** are MEF's genéricas, 2.1 to 2.6.
- **Pace** counts spending accrued since January against the year's PIM.
  MEF adds each day's spending as it comes, so the current month is partial.
- **Universities** are every pliego from 510 to 583 in the education sector,
  except 540, the Asamblea Nacional de Rectores that SUNEDU replaced in 2014.
  Universities created since 2012 appear from their first budget.

## Limits

- **Current soles.** Amounts are not adjusted for inflation.
- **Budget, not results.** The data says how much a university spent on each
  spending group, not what it bought or how well.
- **Transfers.** The PIM counts a transfer only once it is made. A transfer a
  university expected but never got leaves no trace.
- **2026.** The PIM and spending of 2026 change until the year closes.

## Reproduce

[`peru_universities_budget.py`](peru_universities_budget.py) charts the
committed tables, [`budget.csv`](budget.csv) by year, university, funding,
spending group and project type, and [`monthly.csv`](monthly.csv), spending
by month for 2025 and 2026. `--fetch` rebuilds the tables from MEF; it
streams about 5 GB and takes ten minutes. The rerun workflow fetches each
Monday. [`numbers.json`](numbers.json) lists every university's figures.

```bash
mise run install
uv run studies/peru-universities-budget/peru_universities_budget.py --fetch
```
