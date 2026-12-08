---
summary: More than half of the articles Peru's universities published from 2021 to 2024 appeared in journals no major list grades. Cayetano Heredia placed half its articles in the top half of their field and César Vallejo one in fourteen, and the works that cite them differ the same way.
topic: peru-universities
status: finished
published: 2026-12-08
data: 2026-11-21
---

# More than half of Peru's university research appears in ungraded journals

Revista de Climatología is a Spanish journal about climate. It published one
article in 2020 and none in the next two years. In 2023 it published 460, and
418 of them had an author at a Peruvian institution. Those articles were
[about public management, law and education](https://api.openalex.org/works?filter=primary_location.source.id:S2737847956,publication_year:2023,authorships.institutions.country_code:PE),
not climate.

A count of articles cannot see any of this. When a university says how many
articles its staff published, an article in this journal counts the same as
one in *The Lancet*. To know what the count is worth, you have to ask where the
articles appeared, and who cited them.

The answer splits Peru's universities in two. Of the 57,931 journal articles
they published from 2021 to 2024, 55% appeared in journals that SCImago's
ranking does not list, and one in four in journals in the top half of their
field. Cayetano Heredia placed half its articles in the top half. César
Vallejo, which published more than twice as many articles, placed one in
fourteen.

## A grade belongs to the journal

Two public lists grade journals. SCImago Journal Rank (SJR) takes the
journals in the Scopus database and ranks them within each field by the
citations they receive. It splits each field into quarters: Q1 is the top
quarter, Q4 the bottom. The Norwegian Register for Scientific Journals marks
a journal level 1 when it meets basic academic standards, and level 2 when it
is among the leading fifth of its field.

Both grade the journal, not the article. A good article can appear in a Q4
journal, and a journal on neither list is ungraded, not bad. A grade says where
an article sits, not what it is worth.

## Three foreign journals took much of the growth

The three journals with most Peruvian articles from 2021 to 2024 are all
foreign, and none is on either list. Together they published 3,001 Peruvian
articles. Two of them grew from almost nothing within three years.

![Articles a year with a Peruvian author in the three journals with most, 2015 to 2025](https://research.rising.sh/peru-universities-journals/journals.svg)

Ciencia Latina, based in Paraguay, is large: Peruvian authors wrote 1,788 of
its 10,143 articles. The other two are filled almost entirely by Peruvians.
Revista de Climatología published 628 Peruvian articles out of 682, and
OpenAlex records none of its articles for 2025. Horizontes, an education
journal based in Bolivia and indexed in the SciELO library of Latin American
journals, published 585 out of 697. It went from one Peruvian article in 2020
to 188 in 2023.

None of the three was on the Retraction Watch Hijacked Journal Checker on
21 November 2026, which lists journals whose name or website impostors have
taken over. These figures do not judge the journals. They show where the
volume went.

Some universities lean on a few journals more than others. César Vallejo
placed 30% of its articles in its five most-used journals. PUCP placed 6%.

## The gap between universities is wide

Among the twenty universities with most articles, the share in the top half
of their field runs from 51% at Cayetano Heredia to 7% at César Vallejo.

![Share of articles in journals SJR ranks Q1 or Q2, 2021 to 2024, at the 20 universities with most articles](https://research.rising.sh/peru-universities-journals/top-quartiles.svg)

Being private or public explains little of it. Licensed private universities
placed 27% of their articles in Q1 or Q2 journals and public ones 20%. The
spread inside each group is far wider than that gap.

The same two universities sit at opposite ends of the next chart, the share
in journals SJR does not list: 78% at César Vallejo, 25% at Cayetano Heredia.

![Share of articles in journals SJR does not list, 2021 to 2024, at the 20 universities with most articles](https://research.rising.sh/peru-universities-journals/not-in-sjr.svg)

Most of these articles have no grade anywhere. Of Peru's articles outside SJR,
13% are in SciELO journals and 2% in journals the Norwegian register grades.
The share outside SJR is falling, from 60% in 2021 to 50% in 2024.

At the top, the share is shrinking. Peru's articles nearly tripled from 2015
to 2024, and the leading journals, the Norwegian level 2, took a smaller part
of the growth.

![The share of Peruvian articles in leading journals fell from 5.5% in 2015 to 3.1% in 2024](https://research.rising.sh/peru-universities-journals/graded-years.svg)

The share in journals graded at either level held between 26% and 33% over the
whole period.

## Who cites the articles

Citations are the usual test of whether research is read. But a count of
citations depends on which citations you count.

OpenAlex, an open catalogue of scholarly works, marks an article as among the
world's 10% most cited for its field and year, counting every work that cites
it. By that count César Vallejo leads Peru: 23.4% of its articles are in the
world's top 10%, more than twice the world rate. The Leiden Ranking builds the
same measure from the same catalogue but counts only citations from core
journals, the international journals that cite and are cited by one another.
By that count César Vallejo has 4.5%, and San Ignacio de Loyola (8.3%) and
Cayetano Heredia (7.7%) lead.

![Share of articles among the world's 10% most cited, 2021 to 2024, by OpenAlex's count and by the Leiden Ranking's, at eight universities](https://research.rising.sh/peru-universities-journals/top10.svg)

So who cites César Vallejo's articles? We drew samples of each university's
articles and looked up the works that cite them. 69% of the works citing
Cayetano Heredia's articles are in core journals. For César Vallejo it is 9%.

![Share of the works citing samples of each university's articles that are in core journals, at ten universities](https://research.rising.sh/peru-universities-journals/citing.svg)

Much of the rest are theses. Peruvian universities deposit their students'
theses in open repositories, and OpenAlex counts a thesis as a citing work.
Theses are 27% of the works citing César Vallejo's articles and 4% of those
citing Cayetano Heredia's. A quarter of the works citing César Vallejo carry
its own affiliation; at the other nine universities it is 4% to 9%.

A total of articles or of citations rewards volume wherever it appears. Ask
where the articles were published and who cites them, and Peru's universities
line up very differently. How many articles each one publishes, and how that
sets its place in the global rankings, is the subject of
[How much Peru's universities publish](../peru-universities-rankings/README.md).

## Method

- **Articles** are the journal articles OpenAlex records for each university
  in SUNEDU's register, from 2021 to 2024. Universities were matched to
  OpenAlex institutions by name and checked by hand.
- **Grades.** Each article takes its journal's SJR quartile in the year it was
  published, matched by ISSN. A journal's quartile is its best field's.
  Norwegian levels and core status are the ones OpenAlex lists.
- **Top 10%.** The OpenAlex share uses its own flag. The Leiden share is the
  Leiden Ranking's value, which uses core publications, citations from core
  journals and fractional counting.
- **Citing works.** For each of ten universities we drew three random samples
  of 100 articles and looked up the works that cite them. The whiskers span
  the three samples.

## Limits

- **Matching.** Articles in journals with poor metadata are missed, more often
  in small Peruvian journals. An article in a journal without an ISSN in
  OpenAlex counts as outside SJR.
- **Grades.** A journal's quartile in its other fields may be lower. The
  Norwegian levels are today's, so a journal downgraded since counts at its
  current level in every year.
- **Top 10%.** OpenAlex and Leiden also differ in field classification and
  publication set, so the gap has more than one cause.
- **Samples.** A few highly cited articles move a sample of 100 a lot.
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
