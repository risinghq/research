---
summary: The money Peru's Treasury gives its public universities fell S/ 298 million for 2026, a second fall in a row. The cut did not land on pay, which grew anyway; it landed on investment, down 16%.
topic: peru-universities
by: David
status: live
published: 2026-11-21
data: 2026-11-20
---

# The government cut its funding of Peru's public universities for 2026

La Molina, Peru's agricultural university, has S/ 35 million less for 2026
than for 2025. Its budget to build and equip fell 40%, to S/ 36 million.
Pay at La Molina barely moved.

La Molina's is the largest cut of any public university, but not the only
one. For 2026 the Treasury put S/ 298 million less into the universities'
opening budgets than for 2025, a fall of 6% to S/ 4,699 million. It is the
second fall in a row: Treasury money nearly tripled from 2012 to a peak of
S/ 5,096 million in 2024 and has shrunk since.

The cut did not land evenly. Pay, which universities must raise as salaries
and staffing grow, kept rising. So did pensions. What absorbed the cut was
investment: buildings, laboratories and equipment, down 16% across all
public universities, and goods and services, down 6%.

## The Treasury gives most of each university's money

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

## Treasury money fell for the second year running

![Treasury money in public universities' opening budgets, 2012 to 2026](https://research.rising.sh/peru-universities-budget/ordinary.svg)

The 2026 figure is still above any year before 2024. The two falls since the
peak have undone a third of the 2024 jump.

## The cut landed on investment, not pay

Across all public universities, the 2026 opening budgets moved like this:

![Change in the opening budget from 2025 to 2026 by spending group](https://research.rising.sh/peru-universities-budget/changes.svg)

Investment lost S/ 273 million and goods and services S/ 96 million, while
pay gained S/ 71 million and pensions S/ 23 million. Pay is the group a
university can least control: salaries and pensions rise with rules set
nationally, so the cut lands on what is left.

## At San Marcos the budget rose, and pay took it

San Marcos, the largest university, is the exception. The Treasury raised
its money by S/ 21 million for 2026 and its opening budget rose
S/ 6.5 million, to S/ 678 million.

![San Marcos' opening budget, 2012 to 2026](https://research.rising.sh/peru-universities-budget/san-marcos.svg)

Yet San Marcos shows the same squeeze from inside. Pay and pensions grew
S/ 23 million, more than the whole increase, so its goods, services and
investment money still fell.

| Spending group | 2025 | 2026 | Change |
| -------------- | ---: | ---: | -----: |
| Personnel and social obligations | 355.8 | 375.2 | +19.4 |
| Pensions and social benefits | 42.2 | 46.2 | +4.0 |
| Goods and services | 193.6 | 180.1 | −13.5 |
| Other spending | 25.9 | 26.3 | +0.4 |
| Non-financial assets (investment) | 53.9 | 50.1 | −3.8 |
| Total | 671.3 | 677.7 | +6.5 |

Opening budget, million soles.

## Universities spend nearly all they get, except investment money

The cut lands where universities already underspend. In 2025 they spent 90%
of their budgets, the most since the data begin in 2012. On investment they
spent three quarters.

![Share of the year's budget spent, all spending and investment, 2012 to 2025](https://research.rising.sh/peru-universities-budget/spent.svg)

So the 2026 cut falls twice on the same place: investment takes the largest
share of the reduction, and investment is the money universities were
already slowest to use.

The opening budget is not final: transfers and credits, most of them the
executive's decrees rather than acts of Congress, change it during the
year. By 20 November they had added S/ 700 million to the universities' 2026
budgets, still short of the S/ 779 million all of 2025 saw.

The cut holds anyway. The Treasury's budget after changes stands S/ 271
million below 2025's, and investment's S/ 527 million below: deeper than
the opening cut, because last year's in-year additions to investment were
larger.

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
