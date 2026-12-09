---
summary: Most companies on Lima's stock exchange file their quarterly results on the last day the law allows. Prices then keep moving for weeks, as stocks with good news pull ahead of those with bad news.
topic: bvl
status: finished
published: 2026-11-18
data: 2026-11-13
---

# Peruvian stock prices take weeks to absorb earnings news

A company listed in Lima whose quarter ends on 30 June has until 31 July to
file its quarterly statements with the market regulator, the SMV. The typical
company files on 31 July. Since the SMV set that limit in July 2014
([Resolución SMV 013-2014-SMV/01](https://cdn.www.gob.pe/uploads/document/file/4191726/013-2014.pdf)),
the median issuer has filed on the last day: 30 days after a quarter, and 45
after the fourth.

Once the results are out, prices do not settle in a day. Stocks with good
earnings news beat those with bad news by 2.15% on the filing day and the
next. Over the following three months the gap widens by another 3.84%.

## Most issuers file on the due day

The SMV publishes a summary of each statement, with the day it registered it:
19,694 individual statements from 384 issuers, 2002 to 2026. Their median lag
has held at the limit since the 2014 rule.

![Median days from quarter end to filing, by quarter, sitting on the 30-day and 45-day limit lines since 2014](https://research.rising.sh/bvl-earnings/lag.svg)

Since July 2014, 31.3% of statements came on the due day and 10.6% on the
calendar day before. Only 6.7% came late: 1.2% the day after, and each later
day 0.1% to 0.2%. Issuers whose shares trade wait for the due day more often
(35.7%) than those with only bonds or other securities (26.1%).

![Share of statements by day relative to the due day, with a tall bar at the due day](https://research.rising.sh/bvl-earnings/filing-day.svg)

Before 2017 the share on the due day swings, because issuers read the 30-day
limit differently. From 2012 to 2015, 38% to 51% of second- and third-quarter
statements came on 30 July or 30 October, plain 30 calendar days, a day before
the SMV's limit. From 2017 the share on the due day stays between 23% and 50%,
apart from 2020.

The one large break is 2020, when the SMV extended the limits during the
COVID-19 emergency. Measured
against the ordinary limit, 64.8% of first-quarter and 52.8% of second-quarter
statements came late. In the other quarters since 2017, 0.5% to 11% did, apart
from 19% in 2022Q1.

![Share of each quarter's statements filed late and on the due day, with a spike in late filings in early 2020](https://research.rising.sh/bvl-earnings/due-day.svg)

## Prices take the news over weeks

Most BVL issuers have no analyst forecasts to beat or miss, so the news here
is simpler: did profit rise or fall from the same quarter a year before? The
change is scaled by the company's assets, so a large and a small company
compare. Then the filings are split into thirds, from the best news to the
worst, and each stock is measured against the market.

On the filing day and the next, the good-news third gains 0.90% and the
bad-news third loses 1.25%. In the week before the filing the two barely
differ, by +0.25%, a gap that cannot be told from zero. So the news does not
reach prices early. But it does not finish reaching them on the day either:
after day 1 the gap keeps widening.

![Average return after a filing for good, middle and bad earnings news, with the good-news line pulling away from the bad](https://research.rising.sh/bvl-earnings/drift.svg)

| Window        | Good less bad | 95% interval |
| ------------- | ------------: | ------------ |
| Days −5 to −1 |        +0.25% | −0.11, +0.66 |
| Days 0 to 1   |        +2.15% | +1.74, +2.59 |
| Days 2 to 60  |        +3.84% | +2.15, +5.38 |

The table averages each event's window sum. The chart adds up each day's mean
over the events that traded, which gives the slightly larger 6.6 points at day
60.

The reaction on days 0 and 1 was largest before 2010 (+3.32%) and has held
between 1.4% and 2.0% since. The drift after day 1 appears in every period at
3% to 4.5%, though the 2015-19 interval includes zero.

All three lines fall against the market over the 60 days. The market index
here averages stocks with equal weights, and such an index drifts up as trades
alternate between bid and ask. The gap between the lines takes that shared
drift out; the level of each line does not.

In a deep market, traders would buy good news the moment it is public, and the
drift would vanish. Many BVL stocks trade on few days, so news reaches a
price only when someone trades. Part of the slow reaction may be just that:
a market too thin to absorb its own results in a day.

## Method

- **Due day.** A 30-day limit is the last day of the month after the quarter, a
  45-day limit the 15th of the second month, and a 60-day limit 1 March, or 29
  February in a leap year. A limit on a closed day moves to the next business
  day. The rule matches the SMV's 2021 and
  [2026](https://cdn.www.gob.pe/uploads/document/file/9343985/7661017-circular-calendarios-2026.pdf)
  calendars.
- **Closed days** are weekends, national holidays and the public-sector
  non-working days that moved a limit: 2 May and 31 October 2011, 31 October
  2019 and 31 October 2022. The SMV kept 2 November 2021 open as a limit,
  though a decree closed it.
- **Since the rule** means statements filed from 1 July 2014. Earlier quarters
  are measured with the same rule.
- **Earnings news** is the change in a quarter's net income from the same
  quarter a year before, over the year-earlier total assets. Most BVL issuers
  have no analyst forecasts.
- **Events** are the individual statements of issuers with a share in the BVL
  quotes, on the issuer's most-traded ticker: 5,035 events from 120 issuers,
  2003 to 2026. Day 0 is the first market day on or after the filing. An event
  needs 10 trades in days −250 to −30.
- **Abnormal return** is the stock's daily log return less an equal-weighted
  index of local shares, summed over the window. Intervals are 95% bootstrap
  intervals that resample day 0.

## Limits

- **Filing date.** The date is the day the SMV registered the statement. For an
  amended statement it may be the amendment's date, which makes an on-time
  filing look late.
- **Expected news counts as news.** A year-on-year change is partly expected,
  which understates the reaction to the surprise.
- **IFRS.** Peru moved listed companies to IFRS in 2011 and 2012, so a change
  across the switch mixes earnings with the new standard.
- **Individual statements only.** For a group the consolidated statement, filed
  two weeks later, may carry more of the news.
- **Thin trading.** A stock that does not trade lands the news on its next
  trade, so part of the drift may be a slow reaction, not a mispricing.
- **Recent events** filed from about August 2026 have fewer than 60 days of
  drift.

## Reproduce

Every number above is in [`numbers.json`](numbers.json), which
[`bvl_earnings.py`](bvl_earnings.py) rewrites.

```bash
uv run bvl fetch quotes
uv run bvl fetch statements
uv run studies/bvl-earnings/bvl_earnings.py
```

[The bvl manual](../../docs/bvl.md) describes the data and the commands.
