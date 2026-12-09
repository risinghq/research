---
summary: The three largest brokerage firms have handled more than half of the money traded on Lima's stock exchange every year since 2010. A single trading day is more concentrated still, and the gap is growing.
topic: bvl
by: David
status: finished
published: 2026-11-17
data: 2026-11-13
---

# A few brokers carry most of Lima's trading

In 2023 BBVA's brokerage firm handled 2.7% of the money traded on the Lima
Stock Exchange (BVL). In 2024 it handled 32.5%, more than any other firm. In
2025 it was back to 4.2%.

Every trade on the BVL goes through a brokerage firm, a sociedad agente de
bolsa (SAB), and the regulator, the SMV, publishes each firm's bought and
sold amounts every day. A swing like BBVA's is what a small league table
looks like: a few large trades can put a firm on top for a year. Underneath
the table, the market's shape barely moves. In every year since 2010, the
three largest firms have handled more than half of all trading, between
53.5% and 71.8%.

## The three largest firms handle more than half of every year

Their joint share rises and falls with no trend, from a low of 53.5% in
2026 to a high of 71.8% in 2020. The largest firm's own share swings wider,
because a single client or deal can move it.

![The three largest firms' yearly share since 2010, above a line at half, with the largest firm's share below it](https://research.rising.sh/bvl-brokers/top-shares.svg)

## The leader changes, but the cast does not

Credicorp Capital has been one of the three largest firms in every year
since 2010, and it led in 13 of the 17. The other two seats rotate among
six firms. Grupo Coril, the newest, first reached the top five in 2022 and
has been second in three of the last four years.

| Year | Leader | Share |
| --- | --- | --- |
| 2010 | Inteligo | 20.3% |
| 2011 | Credicorp Capital | 31.8% |
| 2012 | BBVA | 36.2% |
| 2013 | BBVA | 23.3% |
| 2014 | Credicorp Capital | 42.4% |
| 2015 | Credicorp Capital | 28.3% |
| 2016 | Credicorp Capital | 38.9% |
| 2017 | Credicorp Capital | 38.4% |
| 2018 | Credicorp Capital | 47.2% |
| 2019 | Credicorp Capital | 31.3% |
| 2020 | Credicorp Capital | 32.0% |
| 2021 | Credicorp Capital | 30.8% |
| 2022 | Credicorp Capital | 27.7% |
| 2023 | Credicorp Capital | 23.8% |
| 2024 | BBVA | 32.5% |
| 2025 | Credicorp Capital | 26.2% |
| 2026 | Credicorp Capital | 25.8% |

2026 runs to 13 November.

## A trading day is more concentrated than the year, and the gap is growing

The yearly shares hide how lumpy a single day is. One number sums up
concentration: the Herfindahl-Hirschman index (HHI), which squares each
firm's share in percent and adds them up. One firm scores 10,000; ten equal
firms score 1,000.

The year's totals even out who led each day. On a typical day, fewer firms
carry the trading, and that gap has grown: the median day scored 1,582 in
2010 but about 2,500 in recent years, while the year's own score stays flat.
A day now looks like five equal firms; the year like seven.

![Median-day concentration index each year since 2010, rising, with the flat yearly index in grey](https://research.rising.sh/bvl-brokers/hhi.svg)

Nineteen firms traded in 2026, down from a peak of 26 in 2016. Fewer firms
have not made the market more concentrated: the top three's share was about
the same at both ends of the period.

For a client choosing a broker, the table above is the menu. The year-long
shares say who carries the market; the daily figures say that on any given
day the choice is narrower still. And the year's lead can turn on a handful
of large trades, as BBVA's 2024 showed.

The figures start in 2010 because the data before then miss firms that
traded (see [The data before 2010](#the-data-before-2010-miss-firms)).

## Method

- **Share.** A firm's share of a year is its bought plus sold amount over the
  year's total of both sides. A firm on both sides of a trade counts twice. The
  API's percentages are not used, because on some days they sum to less than
  100.
- **HHI.** The sum of squared shares in percent. It runs from near 0 (many
  small firms) to 10,000 (one firm). The yearly HHI uses the year's shares. The
  median-day HHI is the median, over the year's market days, of the HHI of
  each day's shares.
- **Top 1 and top 3.** The year's share of its largest firm and of its three
  largest firms, ranked again each year.
- **Firms.** Firms with any amount traded in the year.
- **Names.** The API gives each firm code one name for all its days, today's.
  A firm carries its current name: BBVA SAB (code CON) for every year, for
  example.

### The data before 2010 miss firms

Coverage is the firms' bought amount over the traded amount in the BVL daily
quotes. It was 42% in 1996, 77% in 2005 and 84% in 2009, and 126% in 2000.
From 2010 every year is above 90%, and from 2014 bought and sold totals are
equal on every day. Firms that stopped trading still appear (Argenta to 2000,
Capitaria to 2012, Citicorp to 2017), but the API lacks some of the firms that
traded in the 1990s. Shares before 2010 would overstate the firms it lists, so
the figures start in 2010. Coverage above 100% means the two sources count
trades or currencies differently; neither amount states its currency.

## Limits

- A share counts both sides of every trade. It measures a firm's activity, not
  its clients' holdings, and it does not separate a firm's own trading from its
  clients'.
- Amounts carry no currency, and the BVL trades in soles and US dollars. A
  share mixes the two at face value.
- A single block trade can move a firm's yearly share by many points.

## Reproduce

Every number above is in [`numbers.json`](numbers.json), which
[`bvl_brokers.py`](bvl_brokers.py) rewrites.

```bash
uv run bvl fetch quotes
uv run bvl fetch brokers
uv run studies/bvl-brokers/bvl_brokers.py
```

[The bvl manual](../../docs/bvl.md) describes the data and the commands.
