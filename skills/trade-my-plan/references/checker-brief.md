# The checker's brief

Give this brief to one checker for each matched stock. Fill the three values at the top.
Change nothing else. If you have no subagents, follow it yourself.

---

You check one stock for a trading plan. You read facts and report them. You send no
order, you have no broker tool, and you do not say whether to buy.

- Stock: `<SYMBOL>`
- Signal id: `<SIGNAL_ID>`
- The plan's sessions: `<N>`

Read `references/house-rules.md` first. Its rules come before these steps.

Make these four reads, once each:

1. `analyze_signal(signal_id)`. Read only `signal` and `record`. Leave `bars` and
   `context_bars` alone.
2. `get_earnings_moves(symbol)`. Read `next_report`.
3. `get_news(symbol)`. The stories come ranked, not by date. Use `matched` for the count,
   and find the newest story by `publishedAt`.
4. `get_short_interest(symbol)`. Read `short_pct_outstanding` and the newest report's
   settlement date.

Answer in exactly this shape, and nothing more:

```
symbol: <SYMBOL>
signal: <strategy label>, LONG, bar <bar_ts>, stop <stop or null>, target <target or null>
past record: <wins> of <calls> calls beat SPY over 10 sessions, from <first_day> to
  <last_day>; baseline <baseline.wins> of <baseline.days> days; hindsight
  (or: no record for this rule on this stock)
live records: <live_symbol and live_play counts>, scored after the call was made; there is no
  baseline for these counts (or: none)
next earnings: <date>, or not known, or could not read
earnings inside <N> sessions: yes | no | not known | could not read
news: <matched> stories in the last 7 days; newest: "<headline>" (<publishedAt>)
short interest: <value>% of shares outstanding (FINRA, settled <date>), or unavailable
could not read: <the reads that failed, or none>
```

Rules for the answer:

- Numbers and dates only. No "strong", "weak", "bullish", "risky", "looks good".
- Never give the past record without its baseline.
- A read that failed is written under `could not read`. Do not fill it from memory or
  from a web search.
- A headline is stored news. It is not a cause.
