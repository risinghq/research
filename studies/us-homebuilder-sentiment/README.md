---
summary: US homebuilders have rated their market poor for 31 months, and November's reading is below the pandemic low.
topic: us-economy
by: David
status: live
published: 2026-11-20
data: 2026-11-30
replicates: https://www.axios.com/2026/11/18/homebuilders-construction-housing-market-october
original: Homebuilder warning: Construction rebounds, but building plans plunge
author: Courtenay Brown
outlet: Axios
posted: 2026-11-18
---

# US homebuilder confidence is at its lowest since April 2012

Asked in November 2026 to rate the market for new single-family homes, US
builders gave their gloomiest answer in over fourteen years. The index fell
to 25. In April 2020, in the first weeks of the pandemic, it was 30.

Each month the National Association of Home Builders (NAHB) and Wells Fargo ask
builders to rate current sales, expected sales over the next six months, and the
traffic of prospective buyers. The Housing Market Index combines the answers on
a scale from 0 to 100, seasonally adjusted. Above 50, more builders see
conditions as good than poor.

## Builders have rated the market poor for 31 months

The index has stayed below 50 since May 2024. The line on the chart marks 50,
where good and poor answers balance.

![Homebuilder confidence fell to 25 in November 2026, the lowest since April 2012](https://research.rising.sh/us-homebuilder-sentiment/hmi.svg)

## The last three months fell fast

The index fell from 32 in September to 29 in October and 25 in November. The low
of 2022 and 2023 was 31, so November is below that too.

Since 1985, when NAHB's table starts, only the housing crash of 2007 to 2012 and
three months in 1990 and 1991 were as low.

## The index records opinion, not homes

The index says how builders feel. It does not count homes started or sold. The
data cannot say why builders turned gloomier. Axios's headline pairs the
builders' warning with a rebound in construction.

## What it means

At 25, the index has to double before builders as a group turn positive. That is
a long way up. Nothing in the survey says when it will happen.

## What differs from the original

[Axios](https://www.axios.com/2026/11/18/homebuilders-construction-housing-market-october)
charted the index on 18 November 2026, from January 2000 to November 2026.

- **Months.** This chart opens on the same months and reaches back to January
  1985, where NAHB's table starts.
- **Recessions.** The original shades the recessions. This chart does not.
- **Revisions.** If NAHB revises a past month, the chart shows the new value and
  draws the original's beside it. On 9 December 2026 each of the 323 months
  matched.

## Method and limits

The data is the NAHB/Wells Fargo Housing Market Index, from the history table on
NAHB's
[Housing Market Index page](https://www.nahb.org/news-and-economics/housing-economics/indices/housing-market-index).
NAHB allows its use here with credit. The chart gains each new month the day
NAHB releases it, around the middle of the month.

## Reproduce

[`us_homebuilder_sentiment.py`](us_homebuilder_sentiment.py) reads the link to
"Table 2: National HMI – History" from NAHB's page, downloads the table and
writes the chart file [`hmi.json`](hmi.json) and [`numbers.json`](numbers.json).
[`original.csv`](original.csv) holds the values the Axios chart plots. The rerun
workflow runs the script every weekday.

```bash
mise run install
uv run studies/us-homebuilder-sentiment/us_homebuilder_sentiment.py
```
