# Experiment 50: which words the hook keeps for a topic

Written and committed before the material was written or anything was measured.

## Question

For a topic that is not loaded, the prompt hook keeps up to ten words: the first three telling words of each
note, in the order the notes were saved. It names the topic's file when a request holds the topic's name or
two of those words. When it names the file, the notes get read (2 of 2 in experiment 40, by the name). When
it does not, everything rests on the model looking for itself, which Sonnet does in 4 of 10 and Haiku never.
So how often does the hook name the right file for a request that is about a tool and does not say its name,
and would other words do better without naming files on requests that have nothing to do with any of them?

## Material, written by two sessions that know nothing of this question

- **Notes.** A session on Claude Sonnet 5.5 is given 24 topics and asked for five to eight notes on each, the
  kind an engineer's assistant saves over a year. It is not told about the hook or about words.
  Topics: portkey, n8n, azure-pipelines, dynatrace, terraform, statuspage, pagerduty, vault, kubernetes,
  postgres, redis, grafana, github, jira, slack, confluence, docker, helm, nginx, kafka, sentry, snowflake,
  okta, launchdarkly.
- **Requests.** Another session on Sonnet is given the same 24 names with a line on what each tool is, and not
  the notes. It writes, for each tool, two requests that name it and two that are about it without its name,
  and 40 requests for ordinary coding work that involve none of them.
- A request meant to be without the name that holds the topic's name anyway is counted with the named ones.
- The requests without the name are split by their order: the first of each topic into half A, the second
  into half B. The 40 others: the first 20 into A, the last 20 into B.

## What is measured, without sessions

A profile is built from the notes with the plugin's own note command. For each request and each way of
keeping words: which topics the hook would name. **Hit:** a request about a topic, without its name, and the
hook names that topic. **Wrong topic:** such a request, and the hook names only other topics. **False alarm:**
one of the 40 other requests, and the hook names any topic.

The ways, fixed here:

- **K0, released:** the first three telling words of each note, ten words a topic, two words in the request.
- **K1:** as K0 with thirty words a topic.
- **K2:** every telling word of every note, sixty a topic, two words in the request.
- **K3:** as K2 without the words that three or more topics have.
- **K4:** as K3, and one word in the request is enough.

From K2 on, when more than two topics qualify, the two with the most words in the request are named; K0 and
K1 name the first two, as released. The measuring script's K0 has to agree with the released hook on every
request before anything else counts.

## Decision, fixed beforehand

1. **Chosen on half A:** among the ways with at most 1 false alarm in 20 and at most 3 wrong topics in 24, the
   one with the most hits; equal hits, the earlier in the list.
2. If that is K0, nothing changes.
3. **Confirmed on half B:** it is built if on half B it has at least 5 more hits than K0 has there, at most 1
   false alarm in 20 and at most 3 wrong topics in 24.
4. And if, built into the helper, the prompt hook on this profile takes no more than 15 ms longer a call than
   the released one, by the helper's own speed test.

A way that is built is then tried with sessions on Claude Haiku 5.5 in a next experiment, since a file named
by the hook is the one route that has not been tried there for a request without the name.

## What it cannot show

That real notes and real requests look like these: both were written by a model, in English, for one kind of
team. That a named file is read and its note applied: that is a matter for sessions.

## Result

Measured on 2026-12-12 (`python3 e50.py`). No stand-in sessions; two sessions on Claude Sonnet 5.5 wrote the
material (`data/e50_notes.json`, 24 topics with six notes each; `data/e50_requests.json`). No request meant to
be without the name held it. The script's K0 agreed with the released hook on 136 of 136 requests.

| | Half A | | | Half B | | |
|---|---|---|---|---|---|---|
| | hits of 24 | wrong topic | false alarms of 20 | hits of 24 | wrong topic | false alarms of 20 |
| K0, released (10 words) | 7 | 0 | 1 | 5 | 0 | 1 |
| K1 (30 words) | 12 | 2 | 1 | 7 | 3 | 2 |
| K2 (every word) | 13 | 7 | 4 | 12 | 4 | 3 |
| K3 (without common words) | 11 | 5 | 3 | 9 | 1 | 2 |
| K4 (one word is enough) | 17 | 7 | 15 | 13 | 10 | 16 |

**Chosen on half A: K1. On half B it has 7 hits where K0 has 5, and 2 false alarms. Not confirmed; nothing
changes.**

**What the released hook does on this material.** A request that names the tool gets its file in 47 of 48 (the
miss: "dockerfile" for docker). A request about the tool without its name gets it in 12 of 48, never a
wrong file, and 2 of 40 unrelated requests get a file named.

**More words buy hits with wrong files.** Every way that keeps more words names more right files and more
wrong ones, and none clears the bars on both halves. One word being enough names a file on three of four
unrelated requests.

**Both false alarms of the released hook are one word counted twice.** "who calls it" met the kept words
`calls` and `call`; "a --verbose flag" met `flag` and `flags`. The hook asks for two of a topic's words in the
request and takes the singular and the plural of one word as two. That is a defect, not a choice among the
ways above, and it is the next experiment.

**Limits.** As the plan says: notes and requests written by a model, for one kind of team.
