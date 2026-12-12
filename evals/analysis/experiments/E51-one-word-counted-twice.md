# Experiment 51: one word counted twice

Written and committed before the new requests were written or the variant was measured on anything.

## Question

Experiment 50 found that both false alarms of the prompt hook were one word of the request meeting two of a
topic's kept words: `call` and `calls`, `flag` and `flags`. The hook asks for two of a topic's words and was
meant to ask for two different ones. If the singular and the plural of a word are taken as one word, when
the words are kept and when they are counted, do the false alarms go, and what does it cost in right files?

This came from reading experiment 50's false alarms, so its requests cannot decide it alone. New requests
are written by a session that knows nothing of the question.

## Design

- Experiment 50's notes and profile.
- **K0:** the hook as released (0.2.63). **K0d** (`E51-variant.patch`): a word is not kept for a topic when its
  singular or plural is already kept, and a request word counts once however many kept forms it meets.
- **New requests:** a session on Claude Sonnet 5.5 gets the instructions the request writer of experiment 50
  got and writes 48 requests that name a tool, 48 that are about one without its name, and 40 others. A
  request meant to be without the name that holds it is counted with the named ones.
- Measured without sessions, by the script of experiment 50 extended by K0d. Before anything counts, the
  script's K0 has to agree with the released hook, and its K0d with the variant hook, on every request of
  both sets.

## Decision, fixed beforehand

The variant is built, as 0.2.64, if all of these hold:

1. On the new requests: K0d names a file on no more of the 40 others than K0 does.
2. On the new requests without the name: K0d's hits are at least K0's less 2, and its wrong topics at most
   K0's plus 1.
3. On experiment 50's 40 other requests: K0d names a file on fewer than K0's 2.
4. Built into the helper, the prompt hook takes no more than 15 ms longer a call than the released one.

Otherwise nothing changes, and the double count is described in the README as it is.

## What it cannot show

As experiment 50. Other ways one word can count twice (a word and its -ing or -ed form) are not looked at.

## Result

Measured on 2026-12-12 (`python3 e51.py`). No stand-in sessions; one session on Claude Sonnet 5.5 wrote the new
requests (`data/e51_requests.json`). One request meant to be without the name held "azure" and is counted with
the named ones. The script agreed with the hook, released and variant, on every request of both sets.

| | New requests | | Experiment 50's requests | |
|---|---|---|---|---|
| | K0, released | K0d | K0, released | K0d |
| A file named on the 40 other requests | 3 | 0 | 2 | 0 |
| Right file, requests without the name | 14 of 47 | 12 of 47 | 12 of 48 | 10 of 48 |
| Wrong file only | 1 | 1 | 0 | 0 |
| Right file, requests with the name | 47 of 49 | 47 of 49 | 47 of 48 | 47 of 48 |

**All conditions hold: no more false alarms on the new requests (0 against 3), hits within two (12 against
14) and wrong files equal, fewer false alarms on experiment 50's (0 against 2), and the built hook is no
slower (22 ms against 28 ms a call). Built and released as 0.2.64.**

**The three new false alarms are the old two again.** "a --verbose flag", "function calls", "logging calls":
new sentences, the same two words.

**The price is two right files in each set.** Each was a request that held one of the topic's words once.

**A departure.** The new session was given the same instructions and wrote 11 of its 136 requests word for
word as the first had: 9 of the 40 others, and the two examples its instructions carried. None of the three
new false alarms is among them.

**Limits.** As the plan says.
