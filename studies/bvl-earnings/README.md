---
summary: BVL issuers file quarterly statements on the last legal day, and prices take the earnings news over weeks, not on the filing day alone.
topic: bvl
status: finished
published: 2026-11-18
data: 2026-11-13
---

# When BVL issuers file their quarterly results, and how prices take them

This article measures when issuers on the Lima Stock Exchange file their
quarterly statements against the legal limit, and how prices move with the
earnings news in them.

The SMV publishes a summary of each statement: total assets, liabilities,
equity, revenue and net income, with the day it registered the statement. The
data hold 35,939 statements from 582 filers, 2002Q1 to 2026Q2. The timing
results use the individual statements of issuers: 19,694 from 384 issuers.
Since July 2014 an issuer has had 30 days after a quarter for its individual
statements, and 45 days after the fourth quarter
([Resolución SMV 013-2014-SMV/01](https://cdn.www.gob.pe/uploads/document/file/4191726/013-2014.pdf)).

- The median issuer files on the last day: 30 days after a quarter, 45 after
  the fourth.
- Since July 2014, 31.3% of statements came on the due day and 6.7% after it.
- In 2020Q1, 64.8% came after the ordinary limit, during the COVID-19
  extensions.
- Prices do not move with the news before the filing. On days 0 and 1 the
  good-news third beats the bad-news third by 2.15%, and the gap grows by
  another 3.84% over days 2 to 60.

## Issuers file on the last day

The median lag has held at the limit since the 2014 rule.

![Since mid-2014 the median issuer has filed 30 days after a quarter ends and 45 after the fourth](https://research.rising.sh/bvl-earnings/lag.svg)

31.3% file on the due day and 10.6% the calendar day before. 1.2% file the day
after it, and each later day holds 0.1% to 0.2%. Issuers with a traded share
file on the due day more often (35.7%) than those with only bonds or other
securities (26.1%).

![Since July 2014 the most common filing day is the due day, with 31.3% of statements](https://research.rising.sh/bvl-earnings/filing-day.svg)

The share on the due day swings before 2017 because issuers read the 30-day
limit differently. From 2012 to 2015, 38% to 51% of second- and third-quarter
statements came on 30 July or 30 October, plain 30 calendar days, a day before
the SMV's limit. From 2017 the share on the due day stays between 23% and 50%,
apart from 2020.

In 2020 the SMV extended the limits during the COVID-19 emergency. Measured
against the ordinary limit, 64.8% of first-quarter and 52.8% of second-quarter
statements came late. In the other quarters since 2017, 0.5% to 11% did, apart
from 19% in 2022Q1.

![64.8% of 2020Q1 statements came after the ordinary limit, the most of any quarter](https://research.rising.sh/bvl-earnings/due-day.svg)

## Prices take the news over weeks

Events are split into thirds by their earnings news. On days 0 and 1 the top
third gains 0.90% against the market and the bottom third loses 1.25%. Before
the filing the gap is +0.25% [−0.11, +0.66], so prices do not move with the
news ahead of it. After day 1 the gap keeps widening.

![By day 60 stocks with good earnings news end 6.6 points above those with bad news](https://research.rising.sh/bvl-earnings/drift.svg)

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

All three lines fall against the market over the 60 days. The equal-weighted
index drifts up from trades alternating between bid and ask, which matters over
60 days. The gap between the lines takes that shared drift out; the level of
each line does not.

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
