---
summary: Most BVL share classes have less than 10% of their shares outside the large holders, and a company holds the largest stake in most. Free float goes with more trading only once issuer size is held fixed.
topic: bvl
status: finished
published: 2026-11-18
data: 2026-11-19
---

# Who holds BVL issuers, and does a concentrated register trade less?

This article measures how concentrated the ownership of Peruvian issuers is, and
whether share classes with more shares outside the large holders trade more.

The SMV publishes a register of the large holders of each issuer it supervises:
the holder, their nationality, their stake and the share class. Its
[open data API](https://mvnet.smv.gob.pe/SMV.OData.Api/api/registro/AccionistaSMVEmisor)
serves only the current register, so the article reads one snapshot, fetched on
2026-11-19. It holds 426 holdings in 186 Peruvian issuers and 193 share
classes.

- 128 of the 193 classes have less than 10% of their shares outside the listed
  holders. The median class has 2.86%.
- In 71.5% of classes one holder owns more than half. The largest holder is a
  company in 164 classes, the state in 18 and a person in 10.
- Issuer size tracks how often a class trades far more than free float does.
- Once size is held fixed, more free float goes with trading on more days and
  with smaller price moves per amount traded.

## Concentrated registers

Free float is 100 less the class's listed stakes: what holders under the
register's cut-off own. 23 classes have none.

![128 of 193 share classes have less than 10% of their shares outside the listed holders](https://research.rising.sh/bvl-ownership/free-float.svg)

Companies hold the largest stake in most classes. The state is the largest
holder in 18, and a pension fund in one, Ferreycorp. In 34.2% of all classes
the majority holder is foreign. Of the 160 foreign holdings, the most common
nationalities are Panama (36), Chile (19) and the United States (19).

![The largest holder is a company in 164 of the 193 share classes](https://research.rising.sh/bvl-ownership/largest-holder.svg)

## Free float and trading

57 classes have a ticker that traded in the 12 months to 2026-11-13 and an
issuer with total assets on file. On its own, free float has a rank correlation
of 0.11 with the share of days a class trades, and its interval includes zero.
Size has 0.57.

![Size tracks how often a class trades (rank correlation 0.57) more than free float does (0.11)](https://research.rising.sh/bvl-ownership/float-trading.svg)

Size hides the effect of float. Larger issuers trade more and have more
concentrated registers: banks, utilities and mines held by a parent. Size and
free float correlate at −0.34. Given size, more free float goes with trading on
more days (0.39 [0.16, 0.58]) and, in the 36 classes that trade often enough,
with a lower Amihud measure (−0.56 [−0.77, −0.25]).

Classes with more than half their shares outside the register mostly trade on
under half of market days. They belong to small issuers, such as sugar
companies and regional utilities, whose shares are spread among many small
holders.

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
- **Free float is an upper bound.** Holders under the cut-off may act together,
  and a listed holder may be a vehicle of another.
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
