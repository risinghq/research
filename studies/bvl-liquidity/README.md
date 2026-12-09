---
summary: Fewer stocks trade on Lima's exchange each decade, and most of them trade on only a few days a year. Yet a trade today moves prices no further than it did thirty years ago.
topic: bvl
by: David
status: finished
published: 2026-11-14
data: 2026-11-13
---

# Fewer than half as many Peruvian stocks trade as in 1996

In 2025 the Lima Stock Exchange (BVL) was open on 246 days. Shares of Banco
de Crédito del Perú changed hands on 238 of them. Shares of Interbank, another
Peruvian bank, traded on 36. On all the other days nobody bought or sold
Interbank's shares on the exchange.

Interbank is the common case, not the exception. Fewer local stocks trade on
the BVL each decade: 239 in 1996, 147 in 2010 and 100 in 2025. Most of
those that do trade, trade on a few days a year. The surprise is the other
side of it: a trade today moves prices no further than a trade of the same
size did in 1996.

## Fewer stocks trade at all

A stock counts here if it traded at least once in the year. That number fell
by more than half in thirty years. It reached its low, 93, in 2023.

![Local stocks that traded each year since 1996, falling over the period](https://research.rising.sh/bvl-liquidity/active-stocks.svg)

## Most of the rest trade on a few days

Among the stocks that trade, the typical one trades on a small share of days.
In every year since 2000 the median stock traded on fewer than a third of
market days; in 2020 it traded on one day in twenty. The share trading on
under a fifth of days has climbed from 44% in 1996 to 63% in 2025.

![Share of each year's stocks by how often they traded, with the rare traders now the majority](https://research.rising.sh/bvl-liquidity/coverage.svg)

## A trade does not move prices further than it used to

A day without trades is the plain sign of a thin market. A subtler one is how
far a trade moves the price when it happens. In a deep market a buyer finds
many sellers near the last price. In a thin one the buyer has to pay up, and
the price jumps.

That jump, per sol or dollar traded, is the illiquidity measure. It is
compared here only within each stock, so a stock's size or currency does not
matter, and it is read against the average month. The naive guess, that a
market this quiet must be easier to move, is wrong. Trades moved prices most
in 2002 and least in 2007, nearly seven times as far at the peak. Since then
the measure has fallen back: the 2025 reading sits below the 1996 one.

![Yearly price impact of a trade since 1996, peaking in 2002 and below the start today](https://research.rising.sh/bvl-liquidity/illiquidity.svg)

## The one shock the data do show

There is one episode where the measure clearly moved. In 2015 and 2016 the
index provider MSCI weighed demoting Peru from Emerging to Frontier Markets,
two of its buckets. Frontier marks smaller, thinner markets. Funds that
track the Emerging bucket would have had to sell Peruvian shares on a demotion.

During the ten-month review the same trade moved prices about 2.2 times as
much as in the year before. In the year after Peru was kept, the measure
returned to where it had been. The timing is not clean: the rise began five
months before [MSCI opened the consultation](https://www.msci.com/market-classification)
and the fall began three months before the decision. An early rise fits a
market that saw the demotion coming; it also fits the end of the commodity
boom and a weaker sol, which hit Peru at the same time.

![Monthly price impact of a trade around 2015 and 2016, higher during MSCI's review of Peru](https://research.rising.sh/bvl-liquidity/illiquidity-msci.svg)

## What thinning means here

The BVL's thinness is real but narrow. Fewer stocks trade, and the ones that
remain trade rarely; that part is a three-decade slide. What has not
followed is a market where any trade pushes prices around: the measure that
would show it is lower today than it was in 1996. When a real shock does
arrive, as in the MSCI review, it shows up as a temporary jump in price
impact, not a new level.

## Method

The quotes report a traded amount without its currency, and BVL stocks trade in
soles or US dollars. A sum across stocks would add the two. Each measure here
compares a stock only with itself, or counts stocks and days:

- **Active stocks:** local stocks with at least one trade in the year.
- **Days traded:** the market days in 2025 on which a stock has a quote.
- **Coverage:** the share of market days a stock traded, counted between its
  first and last trade, so a listing or a delisting does not count as idle days.
- **Illiquidity:** the Amihud ratio, |daily log return| / traded amount,
  averaged per stock and month over months with 5 or more traded days. A
  currency multiplies a stock's ratio by a constant, so a two-way fixed-effects
  model of the log ratio (stock + month) removes it. The month effects that
  remain trace the market, relative to the mean month.

A local share is a ticker of the BVL form (`ALICORC1`: letters, a class letter,
a series digit) whose name does not say fund or ETF. Foreign listings such as
`BAP` or `AMD` are left out.

## Limits

- **It does not isolate MSCI.** 2015 also had the end of the commodity boom, a
  falling sol and outflows from emerging markets. The timing fits a market that
  priced the downgrade risk early, and it fits those other causes as well. A
  control market (Chile, Colombia) would separate them; the SMV has no data on
  other markets.
- **Amounts are nominal.** Peruvian inflation raises the nominal amount that
  trades for the same real value, so it pulls the illiquidity effects down by a
  few percent a year. A thirty-year trend in the effects would be partly
  inflation, which is part of why the long-run comparison is read as "no
  further", not "much less".
- **No split factors.** A move larger than log 2 in one day is dropped as an
  unrecorded split or data error. A smaller stock dividend stays in the data as
  a loss on its ex date.
- **2026 is a partial year**, and a single month (July 2026) has a large
  negative effect that a few trades can produce.

## Reproduce

Every number above is in [`numbers.json`](numbers.json), which
[`bvl_liquidity.py`](bvl_liquidity.py) rewrites.

```bash
uv run bvl fetch quotes
uv run studies/bvl-liquidity/bvl_liquidity.py
```

[The bvl manual](../../docs/bvl.md) describes the data and the commands.
