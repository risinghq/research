---
summary: Prices on Lima's stock exchange move on the day a company files news with the regulator, not in the week before. Since 2015 almost every filing comes on the day of the decision.
topic: bvl
by: David
status: finished
published: 2026-11-14
data: 2026-11-13
---

# Peruvian stock prices move when news is filed, not before

On Friday 10 April 2020, with the Lima Stock Exchange closed, the electricity
distributor Luz del Sur filed a notice with the market regulator: a
"communication of the sale process". At the next session, on Monday, its
shares closed at 26.50, up 24% from their last close. In the week before the
notice they had done nothing unusual: they fell 3% against the market.

Luz del Sur is the rule, not the exception. Peruvian issuers must report each
material event, such as results, a dividend or a sale, to the regulator, the SMV, and
the price moves once the filing is public. If insiders traded on the news
first, the price would start moving in the days before, in the direction the
filing then takes. Across 13,906 events since 2010, grouping 17,653 filings,
it does not.

## A filing moves the stock

The test compares each stock with itself. For every event, twenty of the same
stock's ordinary days, those at least two weeks from any of its filings,
stand in for "nothing happened". On an ordinary day a stock moves 1.76% on
average over two days, up or down, net of the market. Around a filing it
moves 2.03%. The gap is small on average because most filings move their
stock little; a case like Luz del Sur is rare.

The move peaks the day after the filing. Many filings come after the session
closes, and a thin stock, one that trades on few days, may not trade again
until a day later, so its price can sit stale.

![Average size of a stock's move on each day around a filing against ordinary days, peaking the day after](https://research.rising.sh/bvl-disclosure/abs-return-profile.svg)

## Nothing moves toward the news in the week before

A leak has a direction. If insiders knew good news was coming, they would buy
and push the price up before the filing. So the test asks: in the five days
before, did the price move the way the filing then moved it? On average it
did not, and it did not move the other way either: event stocks drifted by
−0.04%, next to nothing.

Why compare with ordinary days at all? Because an ordinary day is not still:
a thin stock trades on stale prices, so a move that started tends to
continue. Ordinary days drift toward the coming direction by 0.16% on
average. Pre-filing days show none of that drift, so the measured "move
against the news" of 0.20 points is momentum the event stock lacks, not
trading against the news.

Split by topic, no kind of filing shows a run-up. Results, dividends and
governance filings lean the other way. These are the kinds with scheduled dates,
whose timing is no secret to begin with.

![Move in the five days before a filing in the direction the filing took, by topic, all below or next to zero](https://research.rising.sh/bvl-disclosure/pre-run-up-by-topic.svg)

One pattern looks like a leak and is not. Stocks trade on more days around a
filing than on ordinary days: about 45% of days against 39%. But the gap is
already there ten days before the filing and does not grow toward it. Weeks
with a filing are busier weeks, not weeks in which news builds up.

![Share of stocks that trade on each day around a filing against ordinary days, higher even ten days before](https://research.rising.sh/bvl-disclosure/traded-profile.svg)

## Since 2015, filings land on the day of the decision

A rule keeps the window for a leak short. Each filing records the date of the
decision behind it. From 2010 to 2013 only 35% to 39% of events were filed
that day. The SMV's material-event rules of 2014 (Resolución SMV
005-2014-SMV/01, in force from 1 July) made the day the event occurs or
becomes known the latest filing date. The year 2014, half under the old
rules, reached 64%; every year since 2015 is at 91% or more.

![Yearly share of filings made on the day of the decision, near the top since 2015](https://research.rising.sh/bvl-disclosure/filing-gap.svg)

Same-day filings carry the whole price effect. Filings made a day late show
no reaction that separates from zero, and no run-up either.

These are daily prices, and they cannot rule out a leak inside a day: news
traders heard at 10:00 and the issuer filed at 15:00 looks like a clean
reaction. What they rule out is the slow leak of days before an
announcement. On the BVL, the price waits for the filing.

## Method

- **Events.** Quotes name a ticker's company and filings carry the issuer's
  RUC. The two are matched by name, with overrides for renamed issuers. An
  issuer with several share classes is measured on its most-traded ticker.
  Filings that share a day 0 are one event, with each of their topics. An event
  is kept only when its issuer filed nothing in the 10 market days before it.
- **Day 0** is the first market day on or after the filing. A filing made during
  a session counts its own day as day 0.
- **Abnormal return** is the stock's log price change less the change in an
  equal-weighted index of local shares.
- **Ordinary days** are 20 days of the same stock for each event, each at least
  15 market days from any filing of the issuer. Every result is the event value
  less the ordinary-day value.
- **Traded amount** is a window's mean daily amount over the stock's own mean on
  days −250 to −30, averaged as log(1 + ratio). Comparing a stock only with
  itself removes the currency, which the quotes do not report.
- **Intervals** are 95% bootstrap intervals that resample event days, since many
  issuers file on the same deadline. A group needs 30 events.

## Limits

- **Daily data cannot see a leak within the day.** A filing made at 15:00 that
  traders knew of at 10:00 looks like a clean day-0 reaction.
- **The ordinary day's signed return is not zero.** Thin stocks trade on stale
  prices, so a five-day move tends to continue. The signed return is compared
  with the same stock's ordinary days for that reason.
- **Ticker matching is by name.** Renamed issuers without an override are lost.
- **Many tests.** The topic results hold 24 intervals, so about one may exclude
  zero by chance.
- **Only isolated filings.** An issuer that files often, such as a bank, loses
  many events to the 10-day rule.

## Reproduce

Every number above is in [`numbers.json`](numbers.json), which
[`bvl_disclosure.py`](bvl_disclosure.py) rewrites.

```bash
uv run bvl fetch quotes
uv run bvl fetch events
uv run studies/bvl-disclosure/bvl_disclosure.py
```

[The bvl manual](../../docs/bvl.md) describes the data and the commands.
