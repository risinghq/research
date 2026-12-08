---
summary: BVL prices and traded amounts move on a material-event filing, not in the week before it. Since 2015 at least 91% of filings come on the day of the decision.
topic: bvl
status: finished
published: 2026-11-14
data: 2026-11-13
---

# Do BVL prices move before a material event is filed?

This article tests whether news leaks before a Peruvian issuer files a material
event. If it did, the stock would move before the filing, in the direction it
moves on the filing.

An issuer must file each material event (hecho de importancia) with the SMV.
The data are the BVL daily quotes and the SMV's register of these filings:
125,068 filings from 2010-01-04 to 2026-11-13, of which 13,906 events of 147
issuers can be measured.

- A filing moves its stock: the mean absolute abnormal return on days 0 to 1 is
  2.03%, against 1.76% on placebo days of the same stocks.
- Prices do not move toward the news before the filing. The move in the week
  before runs slightly against the reaction, and no topic shows a run-up.
- Traded amounts rise on the filing and not in the week before it.
- Since 2015 at least 91% of filings are made on the day of the decision. From
  2010 to 2013 the share was 35% to 39%.

## Prices and amounts

The abnormal move peaks on day 1. Many filings arrive after the session, and a
thin stock may trade a day late.

![A filing's abnormal move peaks on day 1, at 1.35% against 1.13% on placebo days](https://research.rising.sh/bvl-disclosure/abs-return-profile.svg)

The traded amount stays at its placebo level until day 0. Over days −5 to −1 the
excess is −0.005 in log(1 + ratio), with an interval that includes zero. On days
0 to 1 it is +0.051 [+0.032, +0.069].

![Traded amounts rise on the filing, not in the week before it](https://research.rising.sh/bvl-disclosure/amount-profile.svg)

Stocks with a filing trade on more days than on placebo days, but the gap is
already there at day −10. Weeks around a filing are busier than the quiet weeks
the placebos come from, so the gap is not a build-up before the news.

![Already on day -10, 45% of stocks with a filing trade, against 39% on placebo days](https://research.rising.sh/bvl-disclosure/traded-profile.svg)

## No run-up before the news

The signed return is the move on days −5 to −1 times the sign of the reaction. A
leak makes it positive. Before a filing it is 0.20 points below the placebo
level [−0.37, −0.04]. No topic has a signed return whose interval lies above
zero. Results (4,958 events) and dividends (1,006) move prices most on the
filing, and both have negative signed returns.

![No topic's price moved toward the news before the filing](https://research.rising.sh/bvl-disclosure/pre-run-up-by-topic.svg)

The reaction grew over time: +0.20 points in 2010-14, +0.29 in 2015-19 and +0.36
in 2020-26.

## Filed on the day of the decision

Each filing records the date of the decision behind it. From 2010 to 2013, 35%
to 39% of events were filed that day and 41% to 45% the next day. The SMV's
material-event rules of 2014 (Resolución SMV 005-2014-SMV/01, in force from
1 July 2014) set the day the event occurs or becomes known as the latest
filing date. In 2014, 64% were filed the same day, and since 2015 91% to 95%.

![Since 2015 at least 91% of filings are made on the day of the decision](https://research.rising.sh/bvl-disclosure/filing-gap.svg)

Same-day filings carry the whole effect: a reaction of +0.34 points over 10,782
events. Next-day filings (1,869 events) show a reaction of +0.07 [−0.12, +0.25]
and a signed return of +0.13 [−0.27, +0.47]; neither separates from zero.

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
- **Traded amount** is a window's mean daily amount over the stock's own mean on
  days −250 to −30, averaged as log(1 + ratio). Comparing a stock only with
  itself removes the currency, which the quotes do not report.
- **Placebo days** are 20 days of the same stock for each event, each at least
  15 market days from any filing of the issuer. Every result is the event value
  less the placebo value.
- **Intervals** are 95% bootstrap intervals that resample event days, since many
  issuers file on the same deadline. A group needs 30 events.

## Limits

- **Daily data cannot see a leak within the day.** A filing made at 15:00 that
  traders knew of at 10:00 looks like a clean day-0 reaction.
- **The placebo signed return is not zero.** Thin stocks trade on stale prices,
  so a five-day move tends to continue. The signed return is compared with the
  same stock's placebo days for that reason.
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
