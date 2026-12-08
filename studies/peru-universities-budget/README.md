---
summary: In 2025 Peru's public universities spent 90.1% of their budgets, the most since 2012, but only 75.1% of their investment budgets. Their opening budget from the Treasury fell S/ 298 million in 2026. San Marcos' rose S/ 6.5 million, as more pay outweighed cuts to goods, services and investment.
topic: peru-universities
status: live
published: 2026-11-21
data: 2026-11-20
---

# The budgets of Peru's public universities

This article measures how much money Peru's public universities get, where it
comes from and how much of it they spend. It follows the system as a whole and
San Marcos, the largest, in detail.

Each year Congress passes the budget law by 30 November for the year after:
[Law 32185](https://mef.gob.pe/contenidos/presu_publ/anexos/ppto2025/Ley_N_32185-LeydePpto2025.pdf)
for 2025 and
[Law 32513](https://www.mef.gob.pe/contenidos/presu_publ/anexos/ppto2026/Ley_N_32513-LeydePpto2026.pdf)
for 2026. The amount the law gives each public university is its opening
budget (PIA). The budget after changes (PIM) adds the transfers and credits of
the year. In 2026 ordinary resources, the Treasury's money, made up 70.1% of
the public universities' PIA. Revenue they collect themselves, such as fees,
made up 16.3%, canon and royalties 13.3%, and donations and transfers the
rest.

- Public universities spent 90.1% of their PIM in 2025, the highest share
  since the data begin in 2012, when they spent 70.1%. They spent 75.1% of
  their investment budget.
- The PIA of ordinary resources for all public universities fell
  S/ 297.9 million, from S/ 4,997 million in 2025 to S/ 4,699 million in 2026.
  It had peaked at S/ 5,096 million in 2024.
- San Marcos' 2026 PIA cut goods and services by S/ 13.5 million and capital
  spending by S/ 3.8 million. Pay rose S/ 19.4 million and pensions
  S/ 4.0 million, so its PIA rose S/ 6.5 million, to S/ 677.7 million.
- Through October 2026 San Marcos had spent 72.6% of its PIM, against 72.7%
  through October 2025.

## All public universities

The Treasury's funding of the universities' opening budget nearly tripled from
2012 to its 2024 peak, then fell two years running.

![Public universities' opening budget from ordinary resources fell from S/ 5,096 million in 2024 to S/ 4,699 million in 2026](https://research.rising.sh/peru-universities-budget/ordinary.svg)

Most large universities spent nine-tenths or more of their 2025 budget. San
Marcos spent 94.7%.

![The 20 largest public universities spent from 76.7% to 99.9% of their 2025 budgets](https://research.rising.sh/peru-universities-budget/execution.svg)

Investment is where universities leave money unspent, and the spread is wider.
The Universidad Nacional de San Antonio Abad del Cusco had the largest
investment budget, S/ 139.9 million, and spent 56.4% of it. The Universidad
Nacional Toribio Rodríguez de Mendoza de Amazonas spent all of
S/ 97.4 million. San Marcos spent 76.7%.

![The 20 largest public universities spent from 32.7% to 100% of their 2025 investment budgets](https://research.rising.sh/peru-universities-budget/investment.svg)

## San Marcos

San Marcos' PIA grew in current soles in most years since 2012. Its largest
step was 2024, when it rose 23%.

![San Marcos' opening budget grew from S/ 361 million in 2012 to S/ 678 million in 2026](https://research.rising.sh/peru-universities-budget/unmsm.svg)

In 2026 the growth went to pay and pensions, while goods, services and
investment fell.

| Spending group | PIA 2025 | PIA 2026 | Change |
| -------------- | -------: | -------: | -----: |
| 2.1 Personnel and social obligations | 355.8 | 375.2 | +19.4 |
| 2.2 Pensions and social benefits | 42.2 | 46.2 | +4.0 |
| 2.3 Goods and services | 193.6 | 180.1 | −13.5 |
| 2.5 Other spending | 25.9 | 26.3 | +0.4 |
| 2.6 Non-financial assets (investment) | 53.9 | 50.1 | −3.8 |
| Total | 671.3 | 677.7 | +6.5 |

Million soles. MEF codes each line by its spending group (genérica).

The Treasury funds most of San Marcos' budget. Revenue it collects itself is
the second source.

![The Treasury's ordinary resources fund 63.4% of San Marcos' 2026 budget](https://research.rising.sh/peru-universities-budget/funding.svg)

San Marcos spent its 2026 budget at the same pace as its 2025 one. The chart
counts spending accrued since January against the year's PIM. The last month
of 2026 is partial: MEF adds each day's spending as it comes.

![By the end of October, San Marcos had spent 72.6% of its 2026 budget, against 72.7% in 2025](https://research.rising.sh/peru-universities-budget/pace.svg)

## Limits

- **Current soles.** Amounts are not adjusted for inflation.
- **Budget, not results.** The data says how much a university spent on each
  spending group, not what it bought or how well.
- **Accrual.** Spending accrued (devengado) counts goods received and work
  done. Money committed but not yet accrued is not counted as spent.
- **Transfers.** The PIM counts a transfer only once it is made. A transfer a
  university expected but never got leaves no trace in the data.
- **Universities.** The figures count every pliego from 510 to 583 in the
  education sector, which are the public universities, except 540, the
  Asamblea Nacional de Rectores that SUNEDU replaced in 2014. Universities
  created since 2012 appear from their first budget.
- **2026.** The PIM and spending of 2026 change until the year closes.

## Data

MEF's open data portal publishes the
[comparison of budget and spending](https://datosabiertos.mef.gob.pe) as three
zips of five years each, 2012 to 2026, refreshed monthly, and one daily file
per year from 2025. The 2022 to 2026 zip of 2026-10-22 repeats each row's 2025
figures in its 2026 columns, so 2026 comes from the daily file.
Both files hold 2025: their spending for all public universities agrees
within S/ 816 of S/ 6,967 million.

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
