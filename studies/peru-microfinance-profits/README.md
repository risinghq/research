---
summary: Peru's cajas municipales earned S/ 1,124.5 million from January to September 2026, 93% more than a year before and almost four times their best year before 2025. Their return on equity, 24.1%, is the highest of any September since 2010.
topic: peru-microfinance
status: finished
published: 2026-11-21
data: 2026-09-30
---

# Peru's municipal savings banks nearly doubled their profits in 2026

From January to September 2026, the eleven savings banks owned by Peru's
municipalities, the cajas municipales, earned S/ 1,124.5 million. In the same
months of 2019, their best year before 2025, they earned S/ 304.7 million.
2025 was already a record, and 2026 is 93.1% above it.

They did not just grow. Return on equity, the profit a firm earns on its
owners' money, reached 24.1% for the system, the highest of any September
since 2010. The previous high was 16.3%, in 2012. All eleven cajas earned
more than a year before, and ten raised their return.

The SBS, which supervises banks, insurers and pension funds, oversees three
other kinds of microfinance firm: the cajas rurales, the empresas financieras
and the empresas de crédito. Most of them earned more too. Of the 26 firms
that reported in both Septembers, 24 did.

## The cajas municipales lead the rise

![Microfinance profits, January to September](https://research.rising.sh/peru-microfinance-profits/profits.svg)

Each point is January to September of its year, in current soles. The
pandemic shows as the drop of 2020 and 2021: the cajas municipales lost
S/ 14.6 million in 2021, and the financieras lost money in both years.

The other systems moved less. The cajas rurales earned S/ 17.7 million, up
from S/ 7.9 million, after losing money in nine of the eleven Septembers from
2014 to 2024. The empresas de crédito earned S/ 91.0 million, 52.4% more. The
empresas financieras are the exception: S/ 158.5 million, 16.3% less. Only two
firms earned less than a year before, InFinance XP and Vívela.

## Returns rose at 22 of 26 firms

![Return on equity by firm](https://research.rising.sh/peru-microfinance-profits/roe.svg)

The SBS computes return on equity as the last twelve months' profit over
average equity. The red tick marks September 2025. 22 of the 26 firms had a
higher return than a year before.

The five cajas municipales with the highest return are CMCP Lima (30.6%),
Piura (30.1%), Huancayo (29.2%), Cusco (25.8%) and Arequipa (23.1%). CMCP Lima
is the smallest of the five: it earned S/ 20.3 million and ranks seventh of
eleven by profit. The highest return in each other system is Financiera
Qapaq's, 36.8%, among the financieras; Santander Consumo's, 26.7%, among the
empresas de crédito; and CRAC Incasur's, 7.9%, among the cajas rurales.

The twelve-month window can mislead. InFinance XP lost S/ 3.8 million from
January to September 2026, yet shows a return of 0.93%: its profit from
October to December 2025 outweighs this year's loss.

## Fewer loans are in arrears

![Loans in arrears by firm](https://research.rising.sh/peru-microfinance-profits/arrears.svg)

A lender's profit depends on borrowers paying. The SBS's arrears ratio, its
"morosidad", is the share of loans past due or in court collection. It fell
at 23 of the 26 firms: eight cajas municipales and every caja rural,
financiera and empresa de crédito. It rose at three cajas municipales, Del
Santa, Maynas and Paita.

Fewer bad loans fit higher profits, since a lender that sets aside less for
losses keeps more. These data show the two moving together; they do not
measure provisions, so they cannot say how much of the profit came from it.

## Limits

- **Current soles.** Profits are not adjusted for inflation.
- **Year to date.** September's figures cover nine months. A full year's
  profit is in December's workbooks, which are not read here.
- **Firms that stopped reporting.** CRAC del Centro reports zero in every
  column of September 2026, the SBS's mark for a firm that stopped reporting,
  and Financiera Efectiva is absent from 2026. Neither counts among the 26.
  The EDPYME Solidaridad has no profit column after 2016 and zero indicators
  from 2017, so it is absent from those years.
- **Firms change.** The SBS approved Financiera Oh!'s new name, InFinance XP,
  in
  [Resolución SBS 00332-2026](https://busquedas.elperuano.pe/dispositivo/NL/2485493-1)
  of 2026-02-03, and the two names are joined. Firms that merged are not
  joined, and the system totals include whichever firms reported that year.
  The empresas de crédito were called EDPYMEs until 2021; the SBS kept the
  same reports.

## Data

The SBS publishes one workbook per system, report and month at
[intranet2.sbs.gob.pe/estadistica/financiera](https://intranet2.sbs.gob.pe/estadistica/financiera/).
The figures come from the balance and income statement workbook and the
indicators workbook for September of each year from 2010:

| System | Statements | Indicators |
| --- | --- | --- |
| Cajas municipales | C-1101 | C-1301 |
| Cajas rurales | C-2101 | C-2301 |
| Empresas financieras | B-3101 | B-3301 |
| Empresas de crédito | C-4103 | C-4301 |

The workbooks were read on 2026-11-21.

## Reproduce

[`entities.csv`](entities.csv) holds net profit in thousands of soles, return
on equity and arrears, one row per system, year and firm, with `Total` for the
system. [`peru_microfinance_profits.py`](peru_microfinance_profits.py) charts
it and writes [`numbers.json`](numbers.json), which lists every firm under
`by_firm` and the firms of one year only under `gone` and `new`. The SBS
answers scripts with a challenge page, so the workbooks come through a
browser; [docs/sbs.md](../../docs/sbs.md) gives the steps. `--raw DIR`
rebuilds `entities.csv` from the 136 workbooks saved in DIR.

```bash
mise run install
uv run studies/peru-microfinance-profits/peru_microfinance_profits.py
uv run studies/peru-microfinance-profits/peru_microfinance_profits.py --raw DIR
```
