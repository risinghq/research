---
summary: About a third of Lima's listed companies file quarterly results on the legal deadline day. Once the numbers are public, prices take about three months to finish absorbing the news.
topic: bvl
by: David
status: finished
published: 2026-11-18
data: 2026-11-18
---

# Peruvian stock prices take weeks to absorb earnings news

On 30 April 2026, the last day the law allows for first-quarter results,
the market regulator registered 79 individual statements from listed
companies: 45% of that quarter's filings in a single day. Across all
quarters since 2014 the due-day share is 31%, so the last day is the single
busiest day but not the typical one.

Once the results are out, prices do not settle in a day. Stocks with good
earnings news beat those with bad news by about 2% on the filing day and the
next. Over the following three months the gap widens by roughly 4 points
more, for stocks that trade often and rarely alike.

## Filing bunches at the deadline, but most companies do not wait for it

A company listed in Lima has a fixed window after each quarter to file its
individual statements with the market regulator, the SMV: until the last day
of the following month, and until mid-February for the fourth quarter.
"Individual" here means the company's own books, filed before its group's
consolidated ones two weeks later. The median company files about two days
before its deadline, and only 7% arrive late.

![Share of statements by day relative to the due day, with a tall bar at the due day](https://research.rising.sh/bvl-earnings/filing-day.svg)

That pattern predates the 2014 rule: deadline bunching at about a month
after quarter end already showed in 2002, when the limits were looser. The
one large break is 2020, when the SMV extended the limits during the COVID-19
emergency and about two-thirds of first-quarter statements came late against
the ordinary clock.

## Prices take the news over weeks

Most BVL issuers have no analyst forecasts to beat or miss, so the news here
is simpler: did profit rise or fall from the same quarter a year before? The
change is scaled by the company's assets, so a large and a small company
compare. Then the filings are split into thirds, from the best news to the
worst, and each stock is measured against the market.

On the filing day and the next, the good-news third gains about 1% and the
bad-news third loses about 1%. In the week before the filing the two barely
differ, so the news does not reach prices early. But it does not finish
reaching them on the day either: the gap keeps widening for three months.

![The good-minus-bad gap near zero before the filing and widening over the following 60 market days](https://research.rising.sh/bvl-earnings/drift.svg)

| Window        | Good less bad | 95% interval |
| ------------- | ------------: | ------------ |
| Days −5 to −1 |        +0.25% | −0.15, +0.65 |
| Days 0 to 1   |        +2.15% | +1.80, +2.55 |
| Days 2 to 60  |        +3.84% | +2.33, +5.56 |

The chart plots the running gap between the two thirds; the table averages
each event's window sum. The pre-window interval spans zero, so there is no
early move to explain. Both post-filing windows are clear of zero.

## Rarely and often traded stocks both drift

In a deep market, traders buy good news the moment it is public and the
drift vanishes. Lima is not that market. One would expect the drift to be
larger for the stocks that trade least, since their prices can move only
when a trade happens.

Both halves drift. Split the events at the median (stocks that traded on
under about half of recent market days against those that traded on more)
and the rarely traded half drifts a bit more: +4.5 points over days 2 to 60
against +3.2 for the often traded half. The intervals overlap, so the data
cannot separate the two.

![The same good-minus-bad gap, split into stocks that trade rarely and often, with both halves drifting to a similar endpoint](https://research.rising.sh/bvl-earnings/drift-by-trading.svg)

So the thinner market is a plausible reason for the slow absorption, not a
proven one. What the data establish is the drift itself, and that it is not
confined to the stocks that barely trade.

For the reader, that means a filing-day price on the BVL is not the final
verdict. The market takes about three months to finish absorbing earnings
news.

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
  quotes, on the issuer's most-traded ticker: 5,036 events from 120 issuers,
  2003 to 2026. Day 0 is the first market day on or after the filing. An event
  needs 10 trades in days −250 to −30.
- **Abnormal return** is the stock's daily log return less an equal-weighted
  index of local shares, the plain average of every local stock's daily
  return, which gives small companies the same weight as large ones.
  Intervals are 95% bootstrap intervals that resample day 0.
- **Trade share** is the fraction of baseline market days (250 to 30 days
  before the filing) on which the stock traded at all. The sample splits at
  its median, 51%.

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
- **All three groups drift down together.** Every tercile loses ground to the
  equal-weighted index over the 60 days; only the good-minus-bad gap is
  reliable, which is why the charts plot the gap.
- **Thin trading is not proven.** The drift shows for rarely and often
  traded stocks alike, and the intervals between the halves overlap.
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
