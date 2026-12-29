---
name: morning-brief
description: Tell the user what happened on their watched stocks since they last looked - which signals fired, with the news and filings behind them. Use when the user asks "what fired today", "what happened on my watchlist", "give me my morning brief", "anything new", or schedules a daily check.
---

# Morning brief

One pass over the user's watchlist: what fired, and what else is known about the stocks
that fired. Short. Only what changed.

Read `references/house-rules.md` first. Its rules come before these steps.

## Steps

1. Call `get_signals(since="today", limit=25)` when the user asks about today. Call
   `get_signals(limit=25)` for "what is new": it returns only what fired since your last read.
   - Each entry is one stock in one session, already counted. If the answer has `next_page`,
     read on until there is none.
   - Read `withheld` before you report. If `withheld.count` is above zero, signals exist and
     were held back. Say so and say why.
2. The strategies in the `rules` of one bar agree. They are one item: name them together.
3. Take at most the 3 stocks whose bars have the highest `agree`. Break a tie by the newest
   bar. For each, call `get_news(symbol, limit=3)` and `get_sec_events(symbol, days=7)`.
4. If `total` is 0, call nothing more.

That is at most 7 reads, and one more for each further page. Do not add other reads to it.

## Report

Lead with the number of stocks and the window you read: "Your strategies fired on 2 stocks
today."

Then one short block for each of the top stocks:

- How many strategies fired long and how many short. When the entry is `mixed`, say that they
  disagree.
- The top bar: its side, its timeframe, the strategies that agreed, and what they saw (the
  `plain` text of a rule).
- The newest headline and any new filing, each with its date.

Close with the other stocks that fired, as one line of tickers.

When `total` is 0, give the `say` line of `reason`, and stop. That is a full answer.

## Scheduled runs

When this runs as a scheduled task, follow the same steps. Send the brief only: no
greeting and no closing question.

## Do not

- Do not give entry, stop or target levels in the brief. They belong in a follow-up when
  the user asks about one signal.
- Do not rank the signals as better or worse.
- Do not report an empty read as "the market is quiet". Say only what the tools returned.
