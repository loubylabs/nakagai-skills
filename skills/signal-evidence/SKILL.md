---
name: signal-evidence
description: Report the past record behind one Nakag.ai signal before the user acts on it - how often that rule's calls on that stock beat SPY, against the baseline. Use when the user asks "is this signal any good", "has this worked before", "should I trust this", "what are the odds", "which signal is strongest", or asks about one signal that fired.
---

# Signal evidence

A signal says that a rule's conditions were met. It does not say the rule works. This
skill reads the record behind one signal and reports it with its baseline, including
when there is no record.

Read `references/house-rules.md` first. Its rules come before these steps.

## Step 1: find the signal's id

Only `get_signals` returns a signal's `id`.

1. Use a signal already in this conversation if there is one.
2. If not, call `get_signals(since="1d")`. The read has no stock filter, so keep only the
   signals for the stock the user named. Read `withheld` too: if `withheld.count` is above
   zero, say that signals exist and were held back.
3. If the stock has no signal in that window, call `get_signals(since="3d")` once. This
   covers a weekend or a market holiday. Never use a wider window: a week can be
   thousands of signals.
4. If there is still no signal, say so, say that you read the last 3 days, and stop. Ask
   the user which signal they mean if they have one in mind.

This read also moves your place forward. A later `get_signals()` with no window shows
only signals newer than the ones you just read, so keep what you read.

If the user did not say which signal, take the one on the newest bar (`bar_ts`). If
several strategies fired on that bar in the same direction, they are one item: check up
to 3 of them and say which ones you took.

## Step 2: read it

Call `analyze_signal(signal_id)` once for each signal you took. The answer is long. Read
only `signal`, `record` and `derived`. Leave `bars` and `context_bars` alone.

Call `get_play(name)` only if the user asks what the rule looks for.

## The `record` block

`record` holds up to three records. Report each one that exists.

**`past`**: this rule read back over stored history for this stock and direction. It is
hindsight, and the weakest of the three. When `status` is `ok`, give four numbers
together, with the span:

> "From 2023-12-20 to 2026-12-17 this rule made 199 calls on this stock. 111 beat SPY
> over the next 10 sessions. Over the same span the stock beat SPY on 404 of 741 days."

- A win means the stock beat SPY over 10 sessions in the call's direction. A short wins
  when the stock trails SPY. Say this once in the answer.
- `too_few` (fewer than `floor` scored calls) or `none`: say "there is no record for this
  rule on this stock". It is not a bad record.
- Many calls in a short span overlap. Say that the calls are not independent.

**`live_symbol`** and **`live_play`**: calls scored after they were made, on this stock
across all strategies, and for this strategy across all stocks. They have no baseline.
Say so in the same sentence as the count.

## What the signal is doing now

From `derived.since_signal`: `shape` is `supported`, `stalling`, `unwound`, or empty.
`bars_seen` of 0 with an empty shape means it is too early to tell. Give every ratio with
its `baseline`.

Say how old the signal is. `bar_ts` is the time the signal's bar closed. A signal from
before a weekend or an overnight gap is old.

If the same bar has a signal in the opposite direction, say that the strategies disagree.

## When the user asks for odds

There are no odds. Say that plainly. The record counts what happened on past calls. A
count of past calls is not a chance of the next one.

## When the user asks which signal is strongest

You may put the records side by side. Say what the order is: a list of past counts, not a
ranking of what will do well.

## Do not

- Do not give a past win count without its baseline.
- Do not call a gap over the baseline an edge, an advantage or a probability.
- Do not give the signal's `entry`, `stop` or `target` unless the user asks for the rule's
  levels. Never pass on an option hint from `expressions`.
- Do not soften a weak or missing record. The user is deciding with money.
