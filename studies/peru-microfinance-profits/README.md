---
summary: Peru's municipal savings banks, which lend mostly to small businesses, earned almost twice as much from January to September as a year before. Their return to shareholders is the highest for that point of the year since 2010.
topic: peru-microfinance
by: David
status: finished
published: 2026-11-21
data: 2026-09-30
---

# Peru's municipal savings banks nearly doubled their profits in 2026

From January to September 2026, the eleven savings banks owned by Peru's
municipalities, the cajas municipales, earned S/ 1,124.5 million, 93% more
than in the same months of 2025. In those months of 2019, their best year
before this run, they earned S/ 304.7 million.

They did not just grow. Return on equity, the profit a firm earns on its
owners' money, reached 24.1% for the system, the highest of any September
since 2010; the previous high was 16.3%, in 2012. All eleven cajas earned
more than a year before, and ten raised their return.

## The cajas municipales lead the rise

Each point is January to September of its year, in current soles. The
pandemic shows as the drop of 2020 and 2021: the cajas municipales lost
S/ 14.6 million in 2021, and the finance companies lost money in both years.

![Microfinance profits, January to September](https://research.rising.sh/peru-microfinance-profits/profits.svg)

Part of the doubling is a climb from a low base: after earning S/ 254 million
in 2022, the cajas fell to S/ 111.9 million in 2023 and recovered to
S/ 230.4 million in 2024. Even so, 2026 is nearly four times 2019.

## Returns are the highest since 2010

The supervisor computes return on equity as the last twelve months' profit
over average equity. The tick marks September 2025. Ten of the eleven cajas
had a higher return than a year before.

![Return on equity by caja](https://research.rising.sh/peru-microfinance-profits/roe.svg)

Lima leads at 30.6%, followed by Piura, Huancayo, Cusco and Arequipa.

## Fewer borrowers are in arrears

A lender's profit depends on borrowers paying. The supervisor's arrears
ratio is the share of loans past due or in court collection. It fell at
eight of the eleven cajas; it rose at Del Santa, Maynas and Paita.

![Loans in arrears by caja](https://research.rising.sh/peru-microfinance-profits/arrears.svg)

Fewer bad loans fit higher profits, since a lender that sets aside less for
losses keeps more. These data show the two moving together; they do not
measure provisions, so they cannot say how much of the profit came from it.

## The other systems earned more too

The state supervisor, the SBS, watches three other kinds of small-business
lender: the cajas rurales, savings banks for the countryside; the empresas
financieras, finance companies; and the empresas de crédito, credit
companies. All three did better than a year before. The cajas rurales earned
S/ 17.7 million after losing money in nine of the eleven Septembers from
2014 to 2024, and the empresas de crédito earned 52% more.

The financieras' total looks like a fall, 16% less, and it is not. Financiera
Efectiva, a third of the system's profit, stopped reporting this year. The
six financieras that still report earned S/ 158.5 million, 30% more than the
same firms a year before, and five of the six earned more.

## What a record September means

Small-business lending is earning real money again, not merely recovering
from the pandemic: the cajas municipales make nearly four times their best
pre-pandemic September, on the highest return since 2010, while fewer of
their loans go unpaid. Whether it lasts is a question of arrears, which fell
at most firms but rose at three.

## Limits

- **Current soles.** Profits are not adjusted for inflation.
- **Year to date.** September's figures cover nine months. A full year's
  profit is in December's workbooks, which are not read here.
- **Firms that stopped reporting.** CRAC del Centro reports zero in every
  column of September 2026, the SBS's mark for a firm that stopped reporting,
  and Financiera Efectiva is absent from 2026. Neither counts among the 26
  firms that reported in both Septembers.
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
