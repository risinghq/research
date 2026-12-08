# Charts

Every figure in an article is a chart file, `NAME.json`, beside its README. The
article's script writes it through the `figures` package. research.rising.sh
draws each file twice at build time: as the interactive chart on the article's
page, and as a static SVG at `https://research.rising.sh/SLUG/NAME.svg`.

A README shows a figure by linking that SVG:

```markdown
![Yearly and median-day HHI, 2010 to 2026](https://research.rising.sh/bvl-brokers/hhi.svg)
```

The site replaces the image with the interactive chart from `NAME.json` and
fails the build when the file is missing. GitHub shows the SVG, so the README
reads the same in both places. The repository holds no images.

## Fields

| Field      | Value                                                                    |
| ---------- | ------------------------------------------------------------------------ |
| `kind`     | `line`, `columns` (vertical), `bars` (horizontal) or `scatter`           |
| `title`    | The chart title                                                          |
| `subtitle` | What a value measures: frequency, adjustment, base, how to read marks    |
| `source`   | The source line, without a "Source:" prefix                              |
| `unit`     | `%` follows a value, `$` precedes it, a word such as `jobs` follows it; empty for a bare number such as an index |
| `decimals` | The decimals a value is shown with                                       |
| `x`        | The x axis, below                                                        |
| `series`   | `{label, points, context?}`, one or more; a line chart draws one line per series. A series with `context: true` is drawn grey behind the others, for comparison; at least one series is not context |
| `view`     | Optional. The first x the chart opens on, an x of the series             |
| `compare`  | Optional. `{label, points}` of `{x, y}`: another set of values drawn beside the first series, such as the values a replicated post published |
| `marks`    | Optional. `{x, label}`: a labelled vertical rule at an x of the series   |
| `span`     | Optional. `{from, to, label}`: a shaded band between two x of the series |
| `references` | Optional. `{y, label}`: a labelled dashed rule at a value, such as an average or a target. It is vertical on a `bars` chart |
| `zones`    | Optional. `{from, to, label}`: a labelled shaded band between two values, such as a target range. A `bars` chart takes none |

The x axis is one of:

- `{"kind": "period"}`: `x` is `YYYY`, `YYYY-Qn`, `YYYY-MM` or `YYYY-MM-DD`.
  Points are placed in order, one step each, so every series of the chart has
  the same periods.
- `{"kind": "number", "label", "unit", "decimals"}`: `x` is a number, placed by
  its value.
- `{"kind": "category"}`: `x` is a label, placed in order.

A point is `{x, y}`, oldest or first first, with these optional keys:

| Key           | Meaning                                                           |
| ------------- | ----------------------------------------------------------------- |
| `preliminary` | The source marks the value preliminary; the chart marks it too    |
| `low`, `high` | An interval, such as a 95% interval: a whisker on a `bars` chart, a shaded band around a line. A point has both or neither; a band breaks at a point without them |
| `size`        | A scatter point's area, relative to the other points              |
| `name`        | A scatter point's label in the readout                            |

A `y` is null where the source published nothing, such as the months BLS did
not collect during the October 2025 lapse in appropriations; the chart leaves
a gap there. A readout shows a sign on every value when any `y` is negative.

`figures` rounds `y` to six significant digits and snaps a mark or a span to
the first x of the series on or after its date, so a weekly line can carry a
mark for any day.

## Design techniques

Each chart technique maps to a field:

| Technique | Field |
| --- | --- |
| Target or average line | `references` |
| Target range | `zones` |
| Dated event | `marks` |
| Episode such as a recession | `span` |
| Peers in grey | `context: true` on a series |
| Interval or forecast range | `low` and `high` on points |
| Published values beside a replication | `compare` |
| Opening window | `view` |

The first series is black, so the series the finding is about goes first.

Charts have no forecast line style and no labels at the end of a line; the
legend names the series. To mark a forecast, put a `span` over its periods
and its range in `low` and `high`. To add a technique, change `figures`, the
site's `chartFile.ts` and `chartLayout.ts`, and this file in one change.
