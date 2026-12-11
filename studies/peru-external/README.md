---
summary: Copper has fallen 18% since August, but Peru's export windfall peaked earlier, in February, when dearer oil raised the price of imports. The accounts that would show copper's full hit are not out yet.
topic: peru-economy
by: David
status: live
published: 2026-12-07
data: 2026-11-01
---

# Peru's export windfall peaked before copper fell

On 17 August 2026 a pound of copper cost $6.74. By 4 December it cost $5.49,
18% less. Copper is Peru's largest export, so its price reaches far into the
country's accounts with the rest of the world.

The windfall those accounts measure is already shrinking, but it peaked
before copper did. What Peru earns for its exports, over what it pays for its
imports, reached a record in February and then sagged as oil made imports
dearer. Peru still takes in more from the world than it pays out, and the
accounts that would show copper's fall, those of the last quarter of 2026,
are not published yet.

## Copper is down 18% from August

![The price of copper](https://research.rising.sh/peru-external/copper.svg)

Copper rose through 2026 to $6.74 a pound on 17 August, then fell. On 4
December it stood at $5.49, below where it ended 2025 but still 5.5% above a
year before.

## Dearer imports trimmed the windfall first

Peru's exports mostly sell at world prices, and copper's kept rising into
August. So why did the country's terms of trade, the price of what it sells
over the price of what it buys, peak in February? Because the other side of
the ratio moved: the prices of Peru's imports, oil among them, climbed faster
than its export prices from March on.

![Peru's export and import price indexes](https://research.rising.sh/peru-external/trade-prices.svg)

The index of import prices rose 15% between February and September, against
4% for export prices. That pulled the terms of trade down from a record 206
in February to 185 in September, a level still higher than in any month
before 2026.

## Peru still earns more than it spends abroad

The current account adds the trade balance, services, income paid to and from
abroad and remittances. A surplus means Peru earns more from the world than
it pays out.

![Peru's current account](https://research.rising.sh/peru-external/current-account.svg)

Summed over four quarters, the balance went from a deficit of 4.1% of GDP
in September 2022 to a surplus of 4.3% in March 2026, its widest in the
series.
It has narrowed since, to 3.9% in September.

## Reserves dipped in September and recovered

The central bank holds reserves in foreign currency, which it can sell to
steady the sol.

![The central bank's net international reserves](https://research.rising.sh/peru-external/reserves.svg)

Reserves rose from $81.6 billion in January 2025 to $98.4 billion in May
2026, dipped to $92.2 billion in September, and stood at $98.3 billion in
November, near the record.

## Net debts abroad keep shrinking

Peru's external position sets everything residents own abroad against
everything they owe abroad. In September the debts exceeded the assets by
23% of GDP, down from 35% at the end of 2019.

![Peru's net external position](https://research.rising.sh/peru-external/external-position.svg)

Part of the fall is the yardstick. GDP in dollars grew with the export-price
boom, so even an unchanged stock of foreign debt shrinks as a share of it:
liabilities fell from 93% to 80% of GDP while assets held near 58%.

So Peru met copper's fall with a near-record surplus, near-record reserves
and lighter net debts than in 2019. Whether the fall has eaten into those
earnings will show in the accounts for the last quarter of 2026, which the
central bank publishes in February.

How far a windfall reaches the rest of the economy depends on more than its
size. A study for Peru's Fiscal Council found that good news from abroad lifts
output more, and for longer, when firms are confident, and much less when
they are not
([Sánchez and Vassallo, 2026](https://cf.gob.pe/wp-content/uploads/2026/06/WP_Efectos_Asimetricos_Choques_Externos-VF.pdf)).
Firms' confidence peaked in July and has
[slipped since](../peru-private-investment/README.md), so the windfall that
remains may do less than the one before it.

## Limits

- **Lags.** Copper is daily. The price indexes and reserves are monthly and
  end in September and November; the quarterly accounts end in the third
  quarter, so they do not yet show copper's fall.
- **Current account.** BCRPData gives each quarter's balance as a share of
  that quarter's GDP. The four-quarter share here divides the sum of four
  quarters' balances by the sum of four quarters' GDP. GDP in dollars is
  goods exports divided by their share of GDP.
- **Terms of trade.** The index is 100 in 2007, when the series starts; "a
  record" means the highest since then.

## Data

- [BCRPData](https://estadisticas.bcrp.gob.pe/estadisticas/series/): copper
  (`PD04701XD`, US cents per pound), daily; the export (`PN38915BM`) and
  import (`PN38919BM`) price indexes and the terms of trade (`PN38923BM`,
  2007 = 100) and net international reserves (`PN01051MM`), monthly; the
  current account (`PN38975BQ`) and goods exports (`PN38977BQ`, `PN39004BQ`
  as a share of GDP), quarterly; reserves (`PN39331BQ`), external assets
  (`PN39330BQ`), liabilities (`PN39334BQ`) and the net position (`PN39350BQ`)
  as a percent of GDP.

## Reproduce

[`peru_external.py`](peru_external.py) fetches the BCRP series and writes the
charts and [`numbers.json`](numbers.json). The rerun workflow runs it each
weekday.

```bash
mise run install
uv run studies/peru-external/peru_external.py
```
