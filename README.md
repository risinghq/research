<a href="https://rising.sh"><picture><source media="(prefers-color-scheme: dark)" srcset="https://rising.sh/brand/rising-sh-dark.svg"><img alt="rising.sh" src="https://rising.sh/brand/rising-sh-light.svg" height="28"></picture></a>

# research

Articles on open data by rising.sh. Each article is a folder under
[`studies/`](studies) with its text, the numbers it cites, its chart files,
which [docs/charts.md](docs/charts.md) describes, and the script that rebuilds
them. Shared data clients live under [`packages/`](packages).

## Articles

The Lima Stock Exchange (BVL), on the SMV's open data and the central bank's
series:

- [Fewer than half as many Peruvian stocks trade as in 1996](studies/bvl-liquidity/README.md)
- [Peruvian stock prices move when news is filed, not before](studies/bvl-disclosure/README.md)
- [Elections move Peru's stock market more than removals of presidents](studies/bvl-politics/README.md)
- [A few brokers carry most of Lima's trading](studies/bvl-brokers/README.md)
- [Peruvian stock prices take weeks to absorb earnings news](studies/bvl-earnings/README.md)
- [A widely held stock trades no more than a closely held one](studies/bvl-ownership/README.md)

[docs/bvl.md](docs/bvl.md) describes the data and the `bvl` command.

Peru, on the open data of MEF, the SBS, the central bank, SUNAT, SUNEDU,
OpenAlex and NOAA:

- [The government cut its funding of Peru's public universities for 2026](studies/peru-universities-budget/README.md)
- [Peru's public universities sit on four years of unspent mining and gas money](studies/peru-universities-canon/README.md)
- [Which Peruvian university leads in research depends on what you count](studies/peru-universities-rankings/README.md)
- [The unranked share of Peru's university research has fallen every year since 2021](studies/peru-universities-journals/README.md)
- [Peru's municipal savings banks nearly doubled their profits in 2026](studies/peru-microfinance-profits/README.md)
- [Peru's private investment is growing faster than the economy](studies/peru-private-investment/README.md)
- [Peru's municipalities are spending their investment budgets as fast as 2025, their fastest year](studies/peru-municipal-investment/README.md)
- [The sea off Peru is at a record, and the fishing season failed before it peaked](studies/peru-el-nino/README.md)
- [Peru is adding formal jobs, but their pay buys less](studies/peru-jobs-wages/README.md)
- [Peru's inflation has spread beyond fuel and food](studies/peru-inflation/README.md)
- [Peru's export windfall peaked before copper fell](studies/peru-external/README.md)
- [Forecasts of Peru's growth miss by 1.5 points in a normal year](studies/peru-growth-forecasts/README.md)
- [Peru's economy now grows less than half as fast as in the boom](studies/peru-potential-growth/README.md)
- [Spending in Peru is growing twice as fast as its output](studies/peru-growth-now/README.md)
- [Peru has stopped catching up with Chile](studies/peru-pacific-alliance/README.md)
- [Peru's deficit is the smallest since 2015](studies/peru-public-finances/README.md)

[docs/mef.md](docs/mef.md) and [docs/sbs.md](docs/sbs.md) describe the MEF and
SBS sources.

The world around Peru, on the open data of FRED, the ECB and Eurostat:

- [Borrowing in dollars got dearer in 2026](studies/world-economy/README.md)

Replications rebuild a published chart from its public data and rerun it as the
data updates; [docs/replications.md](docs/replications.md) describes them. All
six rebuild Axios charts, five from BLS series and one from NAHB's Housing
Market Index:

- [US job growth this year is under half its 2019 pace](studies/us-payrolls/README.md)
- [US consumer prices rose 3.5% in the first ten months of 2026](studies/us-cpi/README.md)
- [US producer prices rose 6.5% in the year to October, the most since 2022](studies/us-ppi/README.md)
- [US output per hour of work grew at a 4.9% yearly pace in the third quarter](studies/us-productivity/README.md)
- [Ground beef has risen more than 3 times as fast as prices overall since 2023](studies/us-beef-prices/README.md)
- [US homebuilder confidence is at its lowest since April 2012](studies/us-homebuilder-sentiment/README.md)

## Rebuild an article

You need [mise](https://mise.jdx.dev/), which installs the pinned Python and uv:

```bash
mise run install
uv run bvl fetch quotes
uv run studies/bvl-liquidity/bvl_liquidity.py
```

An article's script reads `data/`, which is not committed, and rewrites its
folder. Its README lists the fetches it needs. Each README opens with front
matter that the research.rising.sh site reads: a one-line `summary`, the
`topic`, the author's first name in `by`, a `status` of `live` or `finished`, the `published` date and the `data`
date the numbers run to. A replication adds the keys that name its original.

A README ends with a `## Reproduce` section that names the script, its output
files and the commands that rerun it. The text above that section is for readers
and names no files, commands or pipeline. The site shows the text above
`## Reproduce`, links the article's folder for the rest, and fails its build on
a README without the section.

`mise run check` runs the lint, type checks and tests that CI runs.
