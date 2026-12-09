---
summary: In most share classes on Lima's stock exchange, less than a tenth of the shares sit outside the large holders. A bigger free float does not make a stock trade more on its own. Among companies of a similar size, it does.
topic: bvl
by: David
status: finished
published: 2026-11-18
data: 2026-12-09
---

# A widely held stock trades no more than a closely held one

Scotiabank Peru's shares are listed on the Lima Stock Exchange (BVL), but one
company owns 99.31% of them. In the twelve months to 13 November 2026 they
traded on 55 of 233 market days. Ferreycorp has no dominant holder: its
largest, a pension fund, holds 9.2%, and its shares traded on every one of
those days.

The pairing suggests that spreading shares across more holders makes a stock
trade. It does not, on its own. The regulator, the SMV, lists the large
holders of each issuer it supervises: every holder with a stake of about 4%
or more. Across the 57 share classes that traded in the last year and whose
issuer filed its assets, the rank correlation
between the shares outside those holders and the share of days a class
traded is 0.08, which cannot be told from zero. What predicts trading is the
issuer's size: 0.57.

Only once size is held fixed does the expected link appear: among companies
of a similar size, more widely held shares do trade more (0.37).

## Most classes have almost nothing in public hands

Free float is the part of a class the listed large holders do not own: 100%
less their stakes. The median class has 2.86% of it, and 23 classes have
none.

![Share classes by band of free float, with the tallest bar under 10%](https://research.rising.sh/bvl-ownership/free-float.svg)

In 71.5% of classes one holder owns more than half, and that holder is
usually a company: a company is the largest holder in 164 classes, the state
in 18, a person in 10 and a pension fund in one, Ferreycorp's. In a third
of classes the controlling holder is foreign.

## Float alone does not predict trading

If the shares outside the large holders are the ones that trade, more float
should mean more trading. Test it on the 57 classes that traded in the last
twelve months and whose issuer filed its total assets: rank the classes by
float and by the share of days they traded, and compare the rankings. The
rank correlation runs from −1 to 1, with 0 for no relation. For float it is
0.08. For the issuer's assets it is 0.57.

Size hides the effect of float. Larger issuers trade more and have *more*
concentrated registers: banks, utilities and mines held by a parent. Size
and free float correlate at −0.35. So the float effect never shows on the
raw numbers: the widely held classes are mostly small companies whose shares
seldom trade anyway.

## Among companies of a similar size, float helps

Hold size fixed and the link appears. Across all 57 classes the partial rank
correlation of float and trading given size is 0.37, and the scatter splits
them into the smaller and larger halves by assets: inside each half, more
float goes with more trading.

![Each share class's trading days against its free float, split into the smaller and larger halves by company assets, both halves rising](https://research.rising.sh/bvl-ownership/float-trading.svg)

In the 36 classes that trade often enough to measure price impact, more
float also goes with smaller price moves per amount traded (−0.50 given
size). The largest names are missing from this study. Credicorp and
Southern Copper file under no Peruvian RUC, and both are large and trade
often, which only strengthens the size result.

So spreading the shares does not make a liquid stock. Banco de Crédito del
Perú, with 2.26% float, traded on 232 of 233 days. A small company with all
its shares in public hands may not trade for weeks.

## Method

- **Holdings.** Eight foreign issuers, among them Credicorp and Southern
  Copper, are filed under RUC 0 and left out. Sixteen holdings that name several
  classes at once are left out, since their stake cannot be split by class.
- **Classes.** A blank class, "comunes" or the common ticker all mean the
  common shares; A to D name a lettered class.
- **Kinds** come from the holder's name: a person is a name in the form
  surnames, names with no legal form; the state includes municipalities,
  FONAFE and the FCR reserve fund; a pension fund is an AFP or one of its
  funds; everything else is a company.
- **Trading** is measured on the class's ticker. Coverage is the share of market
  days it traded. Amihud illiquidity is the mean daily |log return| over the
  traded amount in each month, then the median over months with enough trading
  days.
- **Size** is the issuer's total assets in its latest individual statement,
  with dollar statements converted at the BCRP rate.
- **Tests** are Spearman rank correlations with 95% bootstrap intervals that
  resample classes. "Given size" is the partial correlation on ranks.

## Limits

- **One snapshot.** The register has no history, so the article cannot say
  whether a change in float moved trading.
- **Free float is an upper bound.** Holders under the listing cut-off may act
  together, and a listed holder may be a vehicle of another.
- **The largest names are missing.** The foreign issuers left out include the
  largest BVL names by market value.
- **Kinds from names.** A holding company owned by the state or a person counts
  as a company.
- **Selection and size.** Classes that never trade are left out, and with 57
  and 36 classes the intervals are wide. The direction of the effect given size
  is clear; its size is not.

## Reproduce

Every number above is in [`numbers.json`](numbers.json), which
[`bvl_ownership.py`](bvl_ownership.py) rewrites. The script reads the latest
holders snapshot, so a new `fetch holders` moves it to that day's register.

```bash
uv run bvl fetch quotes
uv run bvl fetch statements
uv run bvl fetch bcrp
uv run bvl fetch holders
uv run studies/bvl-ownership/bvl_ownership.py
```

[The bvl manual](../../docs/bvl.md) describes the data and the commands.
