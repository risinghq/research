# Replications

A replication rebuilds a chart that an author or a newsroom published, from the
public data it was drawn from. It links the original and does not copy its
image. The reader gets the same chart, the author's choices made visible, and
every month published since.

A replication is an article like any other: a folder under `studies/` with a
README, a script, its numbers and its figures. It differs in four places.

## Front matter

Besides the keys every article has, a replication's README names the original:

| Key          | Value                                  |
| ------------ | -------------------------------------- |
| `replicates` | The URL of the original post           |
| `original`   | Its headline                           |
| `author`     | Its byline                             |
| `outlet`     | The publication                        |
| `posted`     | The day it was published, `YYYY-MM-DD` |

The script rewrites the `data` line to the last day its numbers cover. The
README has a section "What differs from the original": the periods shown,
revisions since the post, and any choice the original made that the replication
does not.

## Original values

`original.csv` holds the values the post published, with the columns `period`
and `value`, as read from the post's chart data. A script never edits it.
`numbers.json` compares each of them with the current value under
`against_original`, and lists under `revised_since_post` those that differ at
the precision the original published: a posted 0.4 is not revised by a current
0.35028, which rounds to it. A period with no current value counts as revised.

A post that publishes a table with no periods keeps the table's own columns in
`original.csv`, one row per table row. Its script draws each column as a `bars`
chart through `figures`, with `compare` holding the posted values, and lists
each posted value beside its own under `against_original`.

The `replication` package writes the chart file, `numbers.json` and the `data`
date from a replication's points and its original, so its script only fetches
the series and computes its values.

## Chart file

The chart file follows [the chart contract](charts.md). A replication uses
`columns` for changes and `line` for levels or long spans, with one series,
"Latest estimate", of every month or quarter. Its `view` is the original's first
period, and `compare` holds the values the original published. A script may add
`references` for a yardstick and `context` series for a comparison, which the
chart draws grey behind the latest estimate; they cover the same periods.

## Rerun

[`.github/workflows/rerun.yml`](../.github/workflows/rerun.yml) runs each live
replication on weekdays after the BLS and NAHB release times and commits what
changed. master requires signed commits, so the job commits through the GraphQL
API, which signs the commit, rather than pushing from git. A rerun on unchanged
data writes identical files and commits nothing.

research.rising.sh builds this repository's master. Any push to master runs
[`publish.yml`](../.github/workflows/publish.yml), which starts the site's
deploy in risinghq/rising.sh. A commit made with the workflow token starts no
push workflow, so rerun calls publish itself when it committed. The deploy
token comes from the `rising-publish` GitHub App: the org variable
`PUBLISH_CLIENT_ID` and the org secret `PUBLISH_APP_KEY` hold its client id
and private key.

The BLS client runs without a key on a local machine. The workflow needs the
repository secret `BLS_API_KEY`, a BLS registration key: BLS counts the keyless
limit of 25 requests a day per address, and GitHub's shared runners use it up
before the rerun starts. A key raises the limit to 500 a day.
