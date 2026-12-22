# The trade journal

The journal is the file `trade-journal.md`, beside `trading-plan.md`. It is the only
record of which positions are the plan's. A position that is not in the journal is not
the plan's: never touch it and never count it.

Add to the journal. Do not rewrite old entries, except to fill the fields of an entry
that are still empty (the fill, the stop order's id, the exit).

## An order entry

Write it when you send the order, with what you know. Fill the rest when you read the
result from the broker.

```markdown
## 2026-12-22 NVDA

- status: open | closed | not filled | refused
- rule: MACD signal cross
- signal id: 3f9a1c2b4d5e6f70
- signal bar: 2026-12-22T15:00:00Z
- facts read: past record 95 wins of 177 calls, baseline 404 of 741 days (hindsight);
  next earnings 2027-02-24; 2 stories this week; short interest 1.1% of float (FINRA,
  settled 2026-12-15)
- buy: 4 shares, day limit $182.40, sent 2026-12-22 10:31 ET, broker order id ord-118
- fill: 4 shares at $182.35, 10:31 ET
- stop: $176.10, good-till-cancelled, broker order id ord-119, read back 10:32 ET
- exit by: 5 sessions (2026-12-30), target none
- exit: (empty until closed) shares, price, date, reason (stop | sessions | target | user)
- result: (empty until closed) dollars won or lost
```

Rules:

- `facts read` holds what the checks returned, by the house rules. A past record is
  always written with its baseline and the word hindsight.
- Every price and id comes from the broker's own answer, read back. Never write a fill
  from your request.
- `result` is the exit dollars minus the entry dollars for the shares sold. Do not
  estimate it for an open position.

## A skip line

One line for each match you did not trade, and for each run that sent nothing:

```markdown
- 2026-12-22 10:30 ET skip KO: earnings 2026-12-29 is inside 5 sessions
- 2026-12-22 13:00 ET no order: max new orders a day (2) reached
- 2026-12-22 13:00 ET skip AMD: no yes in two minutes
```

## Counting from the journal

- **Open plan positions:** entries with `status: open` and a fill.
- **New orders today:** entries dated today, whatever their status.
- **Money in open positions:** shares times fill price, for open entries.
- **Loss today:** the sum of `result` for entries closed today, when it is below zero.
- **Sessions open:** market sessions from the fill date to today. The fill date counts as
  session 1.
