---
name: morning-brief
description: Tell the user what happened on their watched stocks since they last looked - which signals fired, with the news and filings behind them. Use when the user asks "what fired today", "what happened on my watchlist", "give me my morning brief", "anything new", or schedules a daily check.
---

# Morning brief

One pass over the user's watchlist: what fired, and what else is known about the stocks
that fired. Short. Only what changed.

Read `references/house-rules.md` first. Its rules come before these steps.

## Steps

1. Call `get_signals`.
   - On the first call in a new connection, pass `since="today"`. After that, call it
     with no arguments: it returns only what is new since the last read. Never pass a
     window wider than `"1d"`.
   - The read can be long. Count the signals for each stock first. Report from the
     counts and the newest bar of each stock. Do not list every signal.
   - Read `withheld` before you report. If `signals` is empty and `withheld.count` is
     above zero, signals exist and were held back. Say so and say why.
2. Group the signals by stock. Signals that agree (`agree` above 1) are one item: name
   the strategies in `agree_plays` together.
3. Take at most the 3 stocks with the most agreeing strategies. For each, call
   `get_news(symbol, limit=3)` and `get_sec_events(symbol, days=7)`.
4. If nothing fired, call nothing more.

This costs about 1 credit on a busy day. Do not add reads to it.

## Report

Lead with the count: "4 signals on 2 of your 10 stocks since yesterday."

Then one short block for each stock that fired:

- The direction, the timeframe, and what the rule saw (the signal's `plain` text).
- The strategies that agreed, by name.
- The newest headline and any new filing, each with its date.

Close with the stocks that fired but did not make the top 3, as one line of tickers.

When nothing fired, say "No signals on your watchlist since your last look", and stop.
That is a full answer.

## Scheduled runs

When this runs as a scheduled task, follow the same steps. Send the brief only: no
greeting and no closing question.

## Do not

- Do not give entry, stop or target levels in the brief. They belong in a follow-up when
  the user asks about one signal.
- Do not rank the signals as better or worse.
- Do not report an empty read as "the market is quiet". Say only what the tools returned.
