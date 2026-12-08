---
summary: More than half of the journal articles Peru's universities published from 2021 to 2024 are in journals SCImago does not rank, and a quarter in its top two quartiles. Cayetano Heredia placed half its articles in top-quartile journals and César Vallejo 7%, and the works that cite them differ the same way.
topic: peru-universities
status: finished
published: 2026-12-08
data: 2026-11-21
---

# Where Peru's universities publish

This article asks in which journals Peru's universities publish, how those
journals are graded, and who cites the articles.

A journal article counts the same in a total whatever the journal. Two public
lists grade journals. SCImago Journal Rank (SJR) ranks the journals Scopus
indexes within each field and splits each field into quartiles, Q1 the
highest. The Norwegian Register for Scientific Journals marks journals level
1, which meets basic academic standards, or level 2, the leading fifth of a
field. Both grade the journal, not the article: a strong article can appear
in a Q4 journal, and a journal outside both lists is ungraded, not rejected.
The figures come from OpenAlex, an open catalogue of scholarly works, which
records the lists each journal is on.

- Of Peru's 57,931 journal articles of 2021 to 2024, 24% appeared in Q1 or Q2
  journals and 55% in journals SJR does not list.
- The three journals with most Peruvian articles are foreign, outside the
  core international set, and fill largely with Peruvian authors. Together
  they published 3,001 Peruvian articles.
- Cayetano Heredia placed 51% of its articles in Q1 or Q2 journals and César
  Vallejo 7%. César Vallejo published 78% in journals SJR does not list.
- On OpenAlex's count, César Vallejo has the largest share of articles among
  the world's 10% most cited, 23.4%. Counting only citations from core
  journals, as the Leiden Ranking does, it has 4.5%.

How many articles each university publishes is the subject of
[How much Peru's universities publish](../peru-universities-rankings/README.md),
which also lists the universities' short names.

## Three foreign journals

Three foreign journals outside the core set published 3,001 Peruvian articles
from 2021 to 2024.

![Articles a year with a Peruvian author in the three journals with most, 2015 to 2025](https://research.rising.sh/peru-universities-journals/journals.svg)

| Journal | Based in | Peruvian articles | All articles | Core | In SJR or the Norwegian register |
| ------- | -------- | ----------------- | ------------ | ---- | -------------------------------- |
| Ciencia Latina Revista Científica Multidisciplinar | Paraguay | 1,788 | 10,143 | No | No |
| Revista de Climatología | Spain | 628 | 682 | No | No |
| Horizontes Revista de Investigación en Ciencias de la Educación | Bolivia | 585 | 697 | No | No; in SciELO |

Revista de Climatología published one article in 2020 and none in 2021 or
2022. In 2023 it published 460, and 418 had a Peruvian author. OpenAlex
records none for 2025. Its
[2023 Peruvian articles](https://api.openalex.org/works?filter=primary_location.source.id:S2737847956,publication_year:2023,authorships.institutions.country_code:PE)
are on public management, law and education, not climate. Horizontes went
from one Peruvian article in 2020 to 188 in 2023. The Retraction Watch
Hijacked Journal Checker listed none of the three on 2026-11-21. These
figures do not judge the journals; they show where the volume went.

Volume also gathers within universities. César Vallejo placed 30% of its
articles in its five most-used journals, more than any of the twenty
universities with most articles. At PUCP the five most-used journals hold 6%.

## Journal grades

Of the twenty universities with most articles, Cayetano Heredia placed 51% in
Q1 or Q2 journals and César Vallejo 7%.

![Share of articles in journals SJR ranks Q1 or Q2, 2021 to 2024, at the 20 universities with most articles](https://research.rising.sh/peru-universities-journals/top-quartiles.svg)

Científica follows Cayetano Heredia with 47% and San Ignacio de Loyola with
45%. The Universidad Nacional del Altiplano has 14%. Each article takes its
journal's quartile in the year it was published. Licensed private
universities placed 27% of their articles in Q1 or Q2 and public ones 20%.

César Vallejo published 78% of its articles in journals SJR does not list,
Científica 17%.

![Share of articles in journals SJR does not list, 2021 to 2024, at the 20 universities with most articles](https://research.rising.sh/peru-universities-journals/not-in-sjr.svg)

The Universidad Nacional de San Martín follows César Vallejo with 70% and the
Universidad Nacional de Trujillo with 64%. Cayetano Heredia has 25%. Of
Peru's articles outside SJR, 13% are in journals SciELO indexes, and 2% are
in journals the Norwegian register grades; the rest have neither grade. The
share outside SJR fell each year, from 60% in 2021 to 50% in 2024.

The share of Peruvian articles in leading journals fell from 5.5% in 2015 to
3.1% in 2024.

![Share of Peruvian articles in journals the Norwegian register grades level 1 or 2, and level 2, 2015 to 2025](https://research.rising.sh/peru-universities-journals/graded-years.svg)

The share in journals the Norwegian register grades at either level stayed
between 26% and 33% from 2015 to 2025 while the articles tripled. The leading
journals, level 2, took a smaller part of the growth.

## Who cites the articles

César Vallejo has the most articles among the world's 10% most cited on
OpenAlex's count, 23.4%, and 4.5% on the Leiden Ranking's.

![Share of articles among the world's 10% most cited, 2021 to 2024, by OpenAlex's count and by the Leiden Ranking's, at eight universities](https://research.rising.sh/peru-universities-journals/top10.svg)

OpenAlex marks an article among the world's 10% most cited for its field and
year, counting every work that cites it. The Leiden Ranking builds the same
indicator from OpenAlex with core publications, citations from core journals
and fractional counting. There San Ignacio de Loyola, 8.3%, and Cayetano
Heredia, 7.7%, lead the eight Peruvian universities it ranks.

69% of the works citing Cayetano Heredia's articles are in core journals,
against 9% of those citing César Vallejo's.

![Share of the works citing samples of each university's articles that are in core journals, at ten universities](https://research.rising.sh/peru-universities-journals/citing.svg)

Theses are 27% of the works citing César Vallejo's articles and 4% of those
citing Cayetano Heredia's. A quarter of the works citing César Vallejo's
articles carry César Vallejo's own affiliation; for the other nine
universities sampled it is between 4% and 9%. Peruvian universities deposit
their students' theses in open repositories, and OpenAlex counts them as
citing works.

## Limits

- **Matching.** Universities were matched to OpenAlex institutions by name
  and checked by hand. Articles in journals with poor metadata are missed,
  more often in small Peruvian journals.
- **Grades.** SJR quartiles are matched by ISSN for the article's year; an
  article in a journal without an ISSN in OpenAlex counts as outside SJR. A
  journal's quartile is its best field's; in its other fields it may rank
  lower. The Norwegian levels are the ones OpenAlex lists today, so a journal
  downgraded since counts at its current level in every year.
- **Top 10%.** OpenAlex and Leiden differ in counting, field classification
  and publication set as well as in which citations count, so the gap has
  more than one cause.
- **Citing samples.** Each university has three random samples of 100
  articles. The whiskers span the three, and a few highly cited articles move
  a sample a lot.
- **Years.** OpenAlex is still adding 2025 articles.

## Reproduce

[`peru_universities_rankings.py`](../peru-universities-rankings/peru_universities_rankings.py)
writes this article's charts from the OpenAlex, SJR and Leiden files in
[its folder](../peru-universities-rankings/README.md), where the Reproduce
section lists each file and its source. [`numbers.json`](../peru-universities-rankings/numbers.json)
holds every figure quoted here.

```bash
mise run install
uv run studies/peru-universities-rankings/peru_universities_rankings.py
```
