---
summary: Peru's government spent 0.7% of GDP more than it collected over the year to October, the smallest gap since 2015, because revenue grew twice as fast as spending. Debt already meets the rule's 2035 goal, though borrowing in soles has grown dearer.
topic: peru-economy
by: David
status: live
published: 2026-12-07
data: 2026-10-01
---

# Peru's deficit is the smallest since 2015

In 2024 Peru's government broke its own rule: the deficit reached 3.4% of
GDP, over the 2.8% the law allowed. Two years on, the twelve months to
October 2026 show a deficit of 0.7%, the smallest since April 2015 and well
inside the 1.8% cap for 2026.

The gap closed because the state collected much more, not because it spent
less: revenue grew twice as fast as spending over the last year. Public debt
has fallen to 28% of GDP, already under the 30% the rule asks for by 2035.
Yet the price of borrowing in soles has risen to its highest in two years.

## How the deficit closed

Peru's government, regional governments and public firms make up the
non-financial public sector. Its revenue less its spending and interest is
the fiscal result, and the deficits it runs add to public debt.
[Decreto Legislativo 1621](https://lpderecho.pe/decreto-legislativo-1621-retorno-gradual-reglas-macrofiscales-sector-publico-financiero/)
of July 2024 caps the deficit at 2.8% of GDP in 2024 and tightens the cap
each year to 1.0% from 2028.

![Peru's fiscal result](https://research.rising.sh/peru-public-finances/fiscal-result.svg)

The 2024 breach shows on the left: the deficit reached 3.4%, over that
year's cap. It has narrowed every month since December 2025.

## Revenue grew twice as fast as spending

Over the twelve months to October, the government's revenue was 16% higher
than in the twelve months before, while its non-financial spending rose 7%.

![Peru's public revenue and spending](https://research.rising.sh/peru-public-finances/revenue-spending.svg)

Revenue had fallen behind spending in 2024, the year of the breach. It has
climbed through 2026 while spending grew slowly, and it passed spending in
the middle of the year.

## Debt already meets the 2035 goal

The same law caps gross public debt at 38% of GDP until it falls to 30% by
2035. Peru's debt reached 28.1% in September 2026.

![Peru's public debt](https://research.rising.sh/peru-public-finances/public-debt.svg)

Gross debt rose to 35.3% in 2021 and has fallen since. Net debt, which
subtracts the public sector's financial assets, is 20.6%.

Peru also owes less than its neighbours. The IMF measures the general
government, a narrower sector than the Peruvian figures above but one it
measures the same way in every country, so its figures compare across
borders.

![Public debt in five Latin American countries](https://research.rising.sh/peru-public-finances/regional-debt.svg)

On that yardstick Peru ran the smallest deficit of the five in 2025, 2.4% of
GDP, and carried the least debt, 30.1%.

## Borrowing in soles grew dearer while Peru's dollar premium fell

Investors lend to Peru in two currencies, and they price them apart. A
ten-year dollar bond costs the US Treasury's ten-year yield plus a spread
that measures Peru's extra risk; a sol bond costs its yield outright.

![Peru's borrowing costs in soles and dollars](https://research.rising.sh/peru-public-finances/borrowing-costs.svg)

The two moved in opposite directions this year: the sol yield climbed to
7.16% on 2 December, its highest since mid-2024, as
[Peru's inflation climbed to 6.3%](https://research.rising.sh/peru-inflation/)
and the central bank raised its rate in November, while the dollar spread
fell to about 1.3 points, near a record low. Even so, a dollar bond costs
Peru about 6.4%, only 0.8 points under the sol yield, because US Treasury
yields are high too. Foreign investors are not fleeing: they hold 45% of
Peru's sovereign bonds, up from a third in mid-2024.

So by its own rule Peru's accounts are in good order, but the margin may not
last: in November the Executive sent Congress a bill that would raise the
2027 deficit cap to 2.4% of GDP and reach 1.0% only in 2031, which the
[Fiscal Council](https://www.gob.pe/institucion/cf/noticias/1473265-el-consejo-fiscal-se-pronuncia-sobre-la-propuesta-del-poder-ejecutivo-para-modificar-las-reglas-macrofiscales)
warned would weaken fiscal discipline. What Congress does with it decides
whether the 0.7% was a floor or a turning point.

## Limits

- **Sector.** BCRP measures the non-financial public sector; the IMF
  measures the general government. For Peru the IMF's 2025 deficit is 2.4%
  of GDP and BCRP's 2.2%. The monthly revenue and spending series cover the
  general government only, not public firms.
- **IMF years.** The IMF's latest years may be its estimates. Its
  projections past 2025 are left out.
- **Left out.** Forecasts, credit ratings and credit default swaps, which
  need models or private data, and the ministry's monthly bond issues.

## Data

- [BCRPData](https://estadisticas.bcrp.gob.pe/estadisticas/series/): the
  fiscal result over twelve months (`PN39524FM`) and the general
  government's current revenue (`PN02204FM`) and non-financial spending
  (`PN02207FM`), monthly; revenue (`PM05769FA`), non-financial spending
  (`PM05772FA`) and interest (`PM05777FA`) as a percent of GDP, yearly;
  gross (`PN03432FQ`) and net (`PN03481FQ`) public debt as a percent of GDP,
  and sovereign bonds outstanding (`PN03424FQ`) and held by non-residents
  (`PN03426FQ`), sol millions, quarterly; the EMBIG Peru spread
  (`PD43663XD`) and the ten-year sol bond yield (`PD31893DD`), daily.
- [IMF DataMapper](https://www.imf.org/external/datamapper/): general
  government net lending (`GGXCNL_NGDP`) and gross debt (`GGXWDG_NGDP`) as a
  percent of GDP, World Economic Outlook.

## Reproduce

[`peru_public_finances.py`](peru_public_finances.py) fetches the BCRP and IMF
series and writes the charts and [`numbers.json`](numbers.json). The rerun
workflow runs it each weekday.

```bash
mise run install
uv run studies/peru-public-finances/peru_public_finances.py
```
