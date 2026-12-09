---
summary: Presidential elections have moved Lima's stock market far more than the removals and resignations of presidents. The day after the 2011 runoff brought the largest fall since 1996.
topic: bvl
by: David
status: finished
published: 2026-11-16
data: 2026-11-13
---

# Elections move Peru's stock market more than removals of presidents

On Monday 6 June 2011, the day after Ollanta Humala won Peru's presidential
runoff, the main index of the Lima Stock Exchange (BVL) fell 12.4%. The
exchange halted trading that session. No day since 1996 has moved the index
as much. Within a week most of the fall had come back.

Peru has given its market many such tests: four presidential elections since
2011, and five presidents who left office early since 2018. Across 15 of these
events the pattern is plain. Elections moved the index far more than removals
and resignations did. Of the removals, only Congress's removal of Martín
Vizcarra in 2020 moved it by more than 2%.

## Why an election is different from a removal

An election decides who governs for five years. A removal hands office to a
successor the constitution names in advance. The first writes new policy
risk; the second mostly rearranges who holds the chair. If investors price
that difference, election days should move the index far more than removal
days do.

## Separating politics from copper

Copper is Peru's largest export, and on any day part of the index's move is
copper's. So each event is measured net of it. Over the year before the
event, we fit how the index moved with copper. The part of the event's move
that copper does not explain is the abnormal return. The first session that
could react to the news is day 0: a Sunday vote has day 0 on Monday.

The index is the Peru General, under three names: the IGBVL to April 2015, the
S&P/BVL Peru General to August 2025 and the MSCI NUAM Peru General after it.

| #   | Reaction day | Event                         | Day 0  | Days 0 to +5 | Sol  |
| --: | ------------ | ----------------------------- | -----: | -----------: | ---: |
|   1 | 2011-04-11   | 2011 first round              |  −3.1% |       −11.3% |      |
|   2 | 2011-06-06   | 2011 runoff                   | −13.6% |        −3.4% |      |
|   3 | 2016-04-11   | 2016 first round              |  +8.4% |       +10.2% | −3.2%|
|   4 | 2016-06-06   | 2016 runoff                   |  −0.2% |        −1.8% |      |
|   5 | 2017-12-22   | Kuczynski survives vacancy vote |  +2.0% |        +3.5% |      |
|   6 | 2018-03-21   | Kuczynski resigns             |  +0.4% |        −0.7% |      |
|   7 | 2019-10-01   | Vizcarra dissolves Congress   |  −1.7% |        −2.3% |      |
|   8 | 2020-11-10   | Congress removes Vizcarra     |  −5.0% |        −3.5% | +1.2%|
|   9 | 2020-11-16   | Merino resigns                |  −0.1% |        +0.6% |      |
|  10 | 2021-04-12   | 2021 first round              |  −1.6% |        −8.3% |      |
|  11 | 2021-06-07   | 2021 runoff                   |  −8.3% |       −13.0% | +2.7%|
|  12 | 2022-12-07   | Castillo's self-coup, removal |  +0.7% |        −1.9% |      |
|  13 | 2025-10-10   | Congress removes Boluarte     |  −1.6% |        −1.0% |      |
|  14 | 2026-04-13   | 2026 first round              |  +0.2% |        −5.5% |      |
|  15 | 2026-06-08   | 2026 runoff                   |  +2.8% |        +8.5% |      |

The index columns are abnormal log returns, net of copper. The sol column is
the one-day change in soles per dollar; positive is a weaker sol, shown where
the move was large enough to matter.

## Elections move the market most

The three largest day-0 moves came after elections: the 2011 runoff, the 2016
first round and the 2021 runoff.

![Each event's one-day move net of copper, with whiskers, the longest bars at elections](https://research.rising.sh/bvl-politics/day0-abnormal.svg)

The 2011 runoff was −13.6% net of copper, and most of it came back within the
week. The 2016 first round went the other way: +8.4%, when the left's
candidate, Verónika Mendoza, did not reach the runoff. The 2021 runoff fell
8.3% on the day and kept falling, to 13.0% over the week, a verdict that
sank in rather than rebounding.

Whether the verdict lands on the day or over the week varies event by event.
The 2011 runoff reverted (−13.6% to −3.4%), the 2021 runoff deepened
(−8.3% to −13.0%) and the 2026 runoff kept gaining (+2.8% to +8.5%). First
rounds moved mostly in the week in 2011 and 2021, but mostly on the day in
2016.

## Removals and resignations mostly do not

Congress's removal of Vizcarra (10 November 2020) is the exception: −5.0% net
of copper, and the sol weakened 1.2% that day. His successor, Merino, resigned
five days later, and that day barely moved the index. Vizcarra's dissolution
of Congress (−1.7%) and Boluarte's removal (−1.6%) are the next largest.

Castillo's self-coup and removal on 7 December 2022 left the index +0.7%. The
day closed after Congress had removed him, so the close prices both the
attempt and its failure. Pedro Pablo Kuczynski's resignation (+0.4%) came the
day after videos surfaced appearing to show his allies offering public works
for votes. Peru's Congress removes a president on a "permanent moral
incapacity" vote, and he resigned ahead of the second one. Surviving the
first such vote three months earlier was worth +2.0%.

## What the market is pricing

The mechanism holds across fifteen events and two decades of Peruvian
politics: markets pay for uncertainty about policy, not for drama. Elections
price a five-year mandate. Removals, however dramatic, price a handover that
was already written into the constitution. The one removal that broke the
pattern, Vizcarra's, was the one whose aftermath was genuinely uncertain.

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
