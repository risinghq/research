---
summary: A pound of ground beef costs 41% more than in January 2023, while prices overall rose 13%.
topic: us-economy
by: David
status: live
published: 2026-11-20
data: 2026-11-30
replicates: https://www.axios.com/2026/11/07/beef-inflation-politics-mississippi
original: What was voters' beef? Beef prices
author: Emily Peck
outlet: Axios
posted: 2026-11-07
---

# Ground beef has risen more than 3 times as fast as prices overall since 2023

A pound of ground beef cost $4.79 in January 2023. In October 2026 it cost
$6.76, which is 41% more.

Prices in general did not rise that much. Everything households buy cost 13%
more over the same stretch, so ground beef rose more than three times as fast.
Beef is not just caught in general inflation.

The price is the average that the Bureau of Labor Statistics (BLS) records for a
pound of 100% ground beef in US cities. It is a price in dollars, not an index.

## Beef pulled away from prices overall

The black line is the price of a pound. The grey line starts at the same price
in January 2023 and moves with the Consumer Price Index, BLS's measure of what
households pay for everything. The gap between the two lines is beef's own rise.

![Ground beef has risen more than 3 times as fast as prices overall since January 2023](https://research.rising.sh/us-beef-prices/beef.svg)

Had beef followed all prices, a pound would cost $5.41 now. It costs $1.35 more.

## The price has eased for two months, but is still near its high

Ground beef peaked at $6.92 in August 2026, the highest price since the series
starts in 1984. October's $6.76 is 2% lower. It is still 7% above September
2025, the last month before BLS's October gap. The data cannot say why prices
rose or eased.

## What it means

A household that buys a pound of ground beef a week pays about $100 a year more
than in January 2023. Prices overall explain only a part of that: beef's own
rise is most of it.

## What differs from the original

[Axios](https://www.axios.com/2026/11/07/beef-inflation-politics-mississippi)
charted the price on 7 November 2026, from January 2023 to September 2026.

- **Months.** This chart opens on the same months, reaches back to January 1984
  and adds the months BLS has published since the post.
- **Missing months.** BLS collected no prices in October 2025, during the lapse
  in appropriations, so the series has no price for that month. The original
  skips the month. This chart leaves it empty. BLS also publishes no price for
  October 2012, without a note, and the chart leaves that month empty too.
- **Name.** The original's note calls the series the CPI for ground beef. It is
  an average price, collected for the CPI but not an index, and it is not
  seasonally adjusted.
- **Prices overall.** The grey line is not in the original.
- **Values.** On 9 December 2026 the BLS series gave the same price, to the
  cent, for each of the original's 44 months.

## Method and limits

The data is BLS series `APU0000703112`: ground beef, 100% beef, US city average.
It is public domain and comes from the BLS Public Data API. The grey line uses
the Consumer Price Index for all items, not seasonally adjusted, series
`CUUR0000SA0`, to match a price that is not seasonally adjusted. A rise in the
average price does not say that every shop raised its price by that much. The
chart gains each new month the day BLS publishes it, with the Consumer Price
Index.

## Reproduce

[`us_beef_prices.py`](us_beef_prices.py) fetches the series from its start in
1984 and writes the chart file [`beef.json`](beef.json) and
[`numbers.json`](numbers.json). The rerun workflow runs it every weekday.

```bash
mise run install
uv run studies/us-beef-prices/us_beef_prices.py
```

The script needs no key. Set `BLS_API_KEY` to a BLS registration key to raise
the daily request limit.
