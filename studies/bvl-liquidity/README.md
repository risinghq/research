---
summary: Fewer stocks trade on Lima's exchange each decade, and most of them trade on only a few days a year. In a market that thin, the same trade moves prices much more.
topic: bvl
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
those that do trade, trade on a few days a year. And in 2015 and 2016, while
the index provider MSCI weighed demoting Peru, the same trade moved prices
about twice as much as the year before.

## Fewer stocks trade at all

A stock counts here if it traded at least once in the year. That number fell
by more than half in thirty years. It reached its low, 93, in 2023.

![Local stocks that traded each year since 1996, falling over the period](https://research.rising.sh/bvl-liquidity/active-stocks.svg)

## Most of the rest trade on a few days

Among the stocks that trade, the typical one trades on a small share of days.
In every year since 2000 the median stock traded on fewer than a third of
market days. In 2020 it traded on one day in twenty. The stocks that trade
nearly every day, like Banco de Crédito, are a small group.

![Share of each year's stocks by how often they traded, with the frequent traders a thin band](https://research.rising.sh/bvl-liquidity/coverage.svg)

## How far a trade moves the price

A day without trades is the plain sign of a thin market. A subtler one is how
far a trade moves the price when it happens. In a deep market a buyer finds
many sellers near the last price. In a thin one the buyer has to pay up, and
the price jumps.

That jump, per sol or dollar traded, is the illiquidity measure. It is
compared here only within each stock, so a stock's size or currency does not
matter. The chart shows how far the same trade moved prices each year, against
the average year. Higher means a thinner market.

Trades moved prices most in 2001 to 2003 and least in 2007. A trade of a given size moved prices about six times as
much in 2002 as in 2007.

![Yearly price impact of a trade since 1996, highest in 2002 and lowest in 2007](https://research.rising.sh/bvl-liquidity/illiquidity.svg)

## The market thinned while MSCI weighed a demotion

Many funds track MSCI's indexes. If MSCI moved Peru from Emerging to Frontier
Markets, the funds that track the Emerging index would have to sell their
Peruvian shares. MSCI opened a consultation on that move on 3 August 2015. It
kept Peru as an Emerging Market in June 2016.

During those ten months the same trade moved prices about 2.2 times as much as
in the year before. In the year after the decision the measure returned to
where it had been. The timing is not clean, though. The rise began in March
2015, five months before the consultation opened, and the fall began in March
2016, three months before the decision.

![Monthly price impact of a trade around 2015 and 2016, higher during MSCI's review of Peru](https://research.rising.sh/bvl-liquidity/illiquidity-msci.svg)

An early rise fits a market that saw the demotion coming. It also fits the
end of the commodity boom and a weaker sol, which hit Peru at the same time.
These data cannot tell the two apart. What they show is that the BVL's
liquidity has two layers. Fewer stocks trade, and the stocks that remain trade
rarely. A shock, whatever its cause, then shows up as larger price moves on
the same amounts.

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
  few percent a year. That does not move a one-year comparison much. A
  thirty-year trend in the effects would be partly inflation.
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
