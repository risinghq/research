---
summary: Elections moved the Peru General index far more than removals and resignations did. The 2011 runoff is the largest daily fall since 1996, and the 2021 runoff kept falling for a week.
topic: bvl
status: finished
published: 2026-11-16
data: 2026-11-13
---

# Elections move Peru's stock market more than removals of presidents

On Monday 6 June 2011, the day after Ollanta Humala won Peru's presidential
runoff, the main index of the Lima Stock Exchange (BVL) fell 13.3%. The
exchange halted trading that session. No day since 1996 has moved the index
as much. Within a week most of the fall had come back.

Peru has given its market many such tests: four presidential elections since
2011, and five presidents who left office early since 2018. Across 15 of these
events the pattern is plain. Elections moved the index far more than removals
and resignations did. Of the removals, only Congress's removal of Martín
Vizcarra in 2020 moved it by more than 2%.

## Separating politics from copper

Copper is Peru's largest export, and on any day part of the index's move is
copper's. So each event is measured net of it. Over the year before the
event, we fit how the index moved with copper. The part of the event's move
that copper does not explain is the abnormal return. The first session that
could react to the news is day 0: a Sunday vote has day 0 on Monday.

The index is the Peru General, under three names: the IGBVL to April 2015, the
S&P/BVL Peru General to August 2025 and the MSCI NUAM Peru General after it.
The chart marks each event with its number in the table.

![The Peru General index through 15 elections, removals and resignations since 2011](https://research.rising.sh/bvl-politics/index-events.svg)

| #   | Day 0      | Event                         | Day 0  | Days 0 to +5 |
| --: | ---------- | ----------------------------- | -----: | -----------: |
|   1 | 2011-04-11 | 2011 first round              |  −3.1% |       −11.3% |
|   2 | 2011-06-06 | 2011 runoff                   | −13.6% |        −3.4% |
|   3 | 2016-04-11 | 2016 first round              |  +8.4% |       +10.2% |
|   4 | 2016-06-06 | 2016 runoff                   |  −0.2% |        −1.8% |
|   5 | 2017-12-22 | PPK survives vacancy vote     |  +2.0% |        +3.5% |
|   6 | 2018-03-21 | PPK resigns                   |  +0.4% |        −0.7% |
|   7 | 2019-10-01 | Vizcarra dissolves Congress   |  −1.7% |        −2.3% |
|   8 | 2020-11-10 | Congress removes Vizcarra     |  −5.0% |        −3.5% |
|   9 | 2020-11-16 | Merino resigns                |  −0.1% |        +0.6% |
|  10 | 2021-04-12 | 2021 first round              |  −1.6% |        −8.3% |
|  11 | 2021-06-07 | 2021 runoff                   |  −8.3% |       −13.0% |
|  12 | 2022-12-07 | Castillo's self-coup, removal |  +0.7% |        −1.9% |
|  13 | 2025-10-10 | Congress removes Boluarte     |  −1.6% |        −1.0% |
|  14 | 2026-04-13 | 2026 first round              |  +0.2% |        −5.5% |
|  15 | 2026-06-08 | 2026 runoff                   |  +2.8% |        +8.5% |

Both columns are abnormal log returns, net of copper.

## Elections move the market most

The three largest day-0 moves came after elections: the 2011 runoff, the 2016
first round and the 2021 runoff.

![The largest day-0 moves net of copper followed the 2011 runoff, 2016 first round and 2021 runoff](https://research.rising.sh/bvl-politics/day0-abnormal.svg)

The 2011 runoff was −13.6% net of copper, and the week from day 0 to day +5
summed to only −3.4%. The 2016 first round went the other way: +8.4%, the 12th
largest day of 7,589, when the left's candidate, Verónika Mendoza, did not
reach the runoff. The 2021 runoff fell 8.3%, the 14th largest day.

A runoff's verdict lands on one day. A first round's seems to sink in over
the week. In 2011 and 2021 day 0 moved −3.1% and −1.6%, and the week added up
to −11.3% and −8.3%. The 2026 first round moved +0.2% on day 0 and −5.5% over
the week, and the 2026 runoff gave it back, with +8.5%.

The 2021 runoff did both. It fell 8.3% on the day and kept falling, to 13.0%
over the week.

![Over days 0 to +5 the index fell 13.0% net of copper after the 2021 runoff, the largest move of the week](https://research.rising.sh/bvl-politics/car.svg)

## Removals and resignations mostly do not

Congress's removal of Vizcarra (10 November 2020) is the exception: −5.0% net of
copper, and the sol weakened 1.2%. His successor, Merino, resigned five days
later, and that day moved −0.1%. Vizcarra's dissolution of Congress (−1.7%) and
Boluarte's removal (−1.6%) are the next largest.

Castillo's self-coup and removal on 7 December 2022 left the index +0.7%. The
day closed after Congress had removed him, so the close prices both the attempt
and its failure. PPK's resignation (+0.4%) came the day after the vote-buying
videos were released. Surviving the first vacancy vote three months earlier was
worth +2.0%.

## The sol follows the same events

The currency tells the same story as the index. The sol strengthened 3.2%
against the dollar after the 2016 first round, its largest day-0 move. It
weakened most after the 2021 runoff (2.7%) and the 2020 removal of Vizcarra
(1.2%).

![The sol's largest day-0 move followed the 2016 first round: it strengthened 3.2% against the dollar](https://research.rising.sh/bvl-politics/sol-day0.svg)

An election decides who governs for five years. A removal hands office to a
successor that the constitution names in advance. Investors priced the first
as news far more often than the second.

## Method

- **Day 0** is the first session that could react to the news. A Sunday vote
  has day 0 on Monday. A Congress vote that ended at night has day 0 on the
  next day. Castillo's self-coup came during the session of 7 December 2022,
  and Congress removed him the same afternoon, so day 0 is that session.
- **Abnormal return** is the index's daily log return less a market model on
  copper, Peru's largest export. The model is fitted by least squares on days
  −260 to −11, which is 250 sessions ending two weeks before the event.
- **Rank** is the place of the day-0 move among all 7,589 market days, by size
  in either direction.
- **Sol** is the BCRP's interbank sell rate in soles per dollar. A rise is a
  weaker sol.
- **Events** are every presidential vote since 2011 and the main removals and
  resignations since 2017, chosen as news before looking at returns.

## Limits

- **Copper is the only control.** World equity moves are not netted out, and a
  global shock on day 0 would sit in the abnormal return. The BCRP's copper
  price is a London quote, not a price at the Lima close.
- **The index changes family twice.** The IGBVL of 2011 and the MSCI NUAM index
  of 2026 are not the same basket.
- **Some events have no day 0.** The protests of 2022-23 are left out for that
  reason.
- **A reaction is not a judgment on a candidate.** It measures what investors
  expected for mining, taxes and the sol on that day.

Sources for event timing: the BVL's halt on 6 June 2011 is reported by
[Emol](https://www.emol.com/noticias/economia/2011/06/06/485774/bolsa-de-peru-registra-la-mayor-caida-de-su-historia-tras-el-triunfo-de-humala.html)
and [Conexión ESAN](https://esan.edu.pe/conexion-esan/despues-de-la-tormenta-siempre-llega-la-calma);
the 2016 first-round rally by the
[Banco de la Nación](https://www.bn.com.pe/atencion-cliente/informe-economico/2016/ReportExtr110416.pdf)
and [Peru Reports](https://perureports.com/peru-markets-rally-leftist-fails-qualify-runoff/3752/).

## Reproduce

Every number above is in [`numbers.json`](numbers.json), which
[`bvl_politics.py`](bvl_politics.py) rewrites.

```bash
uv run bvl fetch quotes
uv run bvl fetch indices
uv run bvl fetch bcrp
uv run studies/bvl-politics/bvl_politics.py
```

[The bvl manual](../../docs/bvl.md) describes the data and the commands.
