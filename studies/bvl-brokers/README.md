---
summary: Since 2010 the three largest brokerage firms have handled more than half of the money traded on Lima's stock exchange every year. Their share shows no trend, and fewer firms trade than a decade ago.
topic: bvl
status: finished
published: 2026-11-17
data: 2026-11-13
---

# Three brokers handle most trading on Lima's stock exchange

In 2023 BBVA's brokerage firm handled 2.7% of the money traded on the Lima
Stock Exchange (BVL). In 2024 it handled 32.5%, more than any other firm. In
2025 it was back to 4.2%.

Every trade on the BVL goes through a brokerage firm, a sociedad agente de
bolsa (SAB), and the regulator, the SMV, publishes how much each one bought
and sold every day. A market where one firm's share can grow twelvefold in a
year is small. In every year since 2010, the three largest firms handled more
than half of all trading: between 53.5% and 71.8%. That share rises and falls,
but it has no trend. Credicorp Capital led in 13 of those 17 years.

## Concentration rises and falls, with no trend

One number sums up how concentrated a market is: the Herfindahl-Hirschman
index (HHI). Square each firm's share in percent and add them up. A market
with one firm scores 10,000. Ten equal firms score 1,000. Since 2010 the BVL
has scored between 1,325 (2010) and 2,628 (2018), roughly the score of four to
eight equal firms.

![BVL brokerage concentration has no trend: the yearly HHI has moved between 1,325 and 2,628 since 2010](https://research.rising.sh/bvl-brokers/hhi.svg)

A typical day is more concentrated than the year. Since 2019 the median day
scores higher: 2,733 against 1,674 for the year in 2019, and 2,063 against
1,404 in 2026. The firms that carry a day's trading change from day to day, so
over a year the shares spread wider.

The three largest firms' combined share moves less than the leader's alone.

![The three largest firms have handled between 53.5% and 71.8% of each year's amount since 2010](https://research.rising.sh/bvl-brokers/top-shares.svg)

![BVL brokerage concentration has no trend: the yearly HHI has moved between 1,325 and 2,628 since 2010](https://research.rising.sh/bvl-brokers/hhi.svg)

Since 2019 the median day is more concentrated than the year: 2,733 against
1,674 in 2019, and 2,063 against 1,404 in 2026. If every day had the same
shares, the two would match. The firms that carry a day's trading change from
day to day, so the year's shares spread wider than a typical day's.

The largest firm's share moves more than the top three's together.

![The three largest firms have handled between 53.5% and 71.8% of each year's amount since 2010](https://research.rising.sh/bvl-brokers/top-shares.svg)

## Credicorp Capital leads most years

Credicorp Capital led in 2011, from 2014 to 2023, and in 2025 and 2026. Its
share peaked at 47.2% in 2018 and has been between 22.2% and 27.7% since 2022.
BBVA led in 2012, 2013 and 2024, and Inteligo in 2010. BBVA's 2024 lead could
come from a few large trades; the data do not identify them. A newer rival is
Grupo Coril. It first entered the top five in 2022, with 7.9%, and was second
in 2023 (17.5%), 2025 (16.7%) and 2026 (15.8%).

![Credicorp Capital SAB led BVL brokerage in 13 of the 17 years since 2010](https://research.rising.sh/bvl-brokers/leaders.svg)

## Fewer firms trade than in 2016

The firms with any trading rose from 21 in 2010 to 26 in 2016, then fell to
19 in 2024 and again in 2026, which runs to 13 November.

![The firms trading on the BVL went from 26 in 2016 to 19 in 2026](https://research.rising.sh/bvl-brokers/firms.svg)

Fewer firms have not made the market more concentrated. The top three's share
was 56.4% in 2010 and 53.5% in 2026. The same few
firms carry the BVL's trading. Which of them leads in a given year can turn on
a handful of large trades.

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
