# The trade journal

The journal is the file `trade-journal.md`, beside `trading-plan.md`. It is the only
record of which positions are the plan's. A position that is not in the journal is not
the plan's: never touch it and never count it.

Add to the journal. Do not rewrite old entries, except to fill the fields of an entry
that are still empty (the fill, the stop order's id, the exit), and to change `status`.
When a stop is placed again, add a new `stop` line under the old one.

The file has three parts, in this order:

```markdown
# Trade journal

## Broker tools
(the tool names found by the broker check, and the account name)

## Orders
(one order entry for each buy, oldest first)

## Log
(skip lines and "no order" lines, oldest first)
```

## An order entry

Write it **before** you send the order, with `status: sending` and the `buy` line. Fill
the rest when you read the result from the broker. An entry that still says `sending` at
the start of a run means a run stopped in the middle: the skill's step 1 settles it.

```markdown
### 2026-12-22 NVDA

- status: sending | open | open, no stop | closed | not filled | not sent | refused
- rule: MACD signal cross
- signal id: 3f9a1c2b4d5e6f70
- signal bar: 2026-12-22T15:00:00Z
- facts read: past record 95 wins of 177 calls, baseline 404 of 741 days (hindsight);
  next earnings 2027-02-24; 2 stories this week; short interest 1.1% of shares
  outstanding (FINRA, settled 2026-12-15)
- buy: 4 shares, day limit $182.40, sent 2026-12-22 10:31 ET, broker order id ord-118
- fill: 4 shares at $182.35, 10:31 ET
- stop: $176.10, good-till-cancelled, broker order id ord-119, read back 10:32 ET
- exit by: 5 sessions (2026-12-29; the fill date is session 1, 2026-12-25 is a holiday),
  target none
- sale: (only when a sale is sent) day market sell, broker order id, and its result:
  filled, or cancelled with the shares that filled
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

For a buy that did not fill at all, leave `fill`, `stop`, `exit by`, `exit` and `result`
as "none".

One line in the Log for each stock that had a signal from the plan's rules and was not
traded (a block, a limit, a stock the user holds outside the plan, no yes), and one line
for each run that sent nothing. A signal that is not from the plan's rules or stocks
needs no line.

```markdown
- 2026-12-22 10:30 ET skip KO: earnings 2026-12-29 is inside 5 sessions
- 2026-12-22 13:00 ET no order: max new orders a day (2) reached
- 2026-12-22 13:00 ET skip AMD: no yes in two minutes
```

## Counting from the journal

- **Open plan positions:** entries with `status: open` and a fill.
- **New orders today:** entries dated today, whatever their status, `not sent` left out.
- **Money in open positions:** shares times fill price, for open entries.
- **Loss today:** add the `result` of each entry closed today that lost money. Leave out
  the entries that won. A $60 loss and a $50 gain are a loss today of $60.
- **Closed:** an entry is closed when its stop order or its sale filled at the broker.
  Read the order's status. Do not decide it from the broker's share count.
- **Sessions open:** market sessions from the fill date to today. The fill date counts as
  session 1.
