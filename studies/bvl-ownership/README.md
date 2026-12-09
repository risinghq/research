---
summary: In most companies on Lima's stock exchange, less than a tenth of the shares are in public hands. Shares that are more widely held trade more, but only once company size is taken into account.
topic: bvl
status: finished
published: 2026-11-18
data: 2026-12-09
---

# In most Peruvian listed companies one holder owns more than half

Scotiabank Peru's shares are listed on the Lima Stock Exchange (BVL), but one
company owns 99.31% of them. In the twelve months to 13 November 2026 they
traded on 55 of 233 market days. Ferreycorp has no holder above 9.2%, and
60.7% of its shares sit outside its large holders. It traded on all 233 days.

Scotiabank's register is the common case. The regulator, the SMV, lists the
large holders of each issuer it supervises. In 129 of 193 share classes, less
than 10% of the shares sit outside those holders. And yet free float alone barely
predicts which stocks trade. Size does: large companies trade often, though
their registers are among the most concentrated. Only once size is held fixed
does more float go with more trading.

## A few holders own almost everything

Free float is the part of a class that the register's large holders do not
own: 100% less their listed stakes. The median class has 2.86%, and 23 classes
have none.

![Share classes by band of free float, with the tallest bar under 10%](https://research.rising.sh/bvl-ownership/free-float.svg)

In 71.5% of classes one holder owns more than half. That holder is usually
another company: a company is the largest holder in 164
classes, the state in 18, a person in 10 and a pension fund in one,
Ferreycorp. In 34.2% of all classes
the majority holder is foreign. Of the 159 foreign holdings, the most common
nationalities are Panama (36), Chile (19) and the United States (18).

![Share classes by the kind of their largest holder, with companies far ahead](https://research.rising.sh/bvl-ownership/largest-holder.svg)

## Size, not float, predicts trading

If the shares outside the large holders are the ones that trade, more float
should mean more trading. Test it on the 57 classes that traded in the twelve
months and whose issuer filed its total assets. Rank the classes by float and
by the share of days they traded, and compare the two rankings. The rank
correlation runs from −1 to 1, and 0 means no relation. For float it is 0.08,
which cannot be told from zero. For the issuer's size, measured by its
assets, it is 0.57.

![Each share class's trading days against its free float, sized by company assets, with the large points trading most](https://research.rising.sh/bvl-ownership/float-trading.svg)

Size hides the effect of float. Larger issuers trade more and have more
concentrated registers: banks, utilities and mines held by a parent. Size and
free float correlate at −0.35. Compare classes of similar size, and float
matters: more float goes with trading on more days (0.37). In the 36 classes
that trade often enough to measure it, more float also goes with smaller price
moves per amount traded (−0.50).

The high-float classes at the other end show why. Most classes with more than
half their shares outside the register trade on under half of market days.
They belong to small issuers, such as sugar companies and regional utilities,
whose shares are spread among many small holders.

So spreading the shares does not make a liquid stock. Banco de Crédito del Perú,
with 2.26% float, traded on 232 of 233 days. A small company with all its
shares in public hands may not trade for weeks.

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
