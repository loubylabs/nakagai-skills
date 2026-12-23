# The trade journal

The journal is the file `trade-journal.md` in the folder you work in. It is your own state
between runs, and the only record of which positions are the plan's. A position that is not
in the journal is not the plan's: never touch it and never count it. When the journal and
the broker differ, the broker is right.

Add to the journal. Do not rewrite old entries, except to fill the fields of an entry
that are still empty (the fill, the stop order's id, the sale, the exit), to add the notes that
the rules below name, and to change `status`, the `sale` result, `reported`, and the mark on a report line in the Log. When a stop is
placed again, or a second stop covers more shares, add a new `stop` line under the old one.

The file has three parts, in this order:

```markdown
# Trade journal

running: 2026-12-22T10:30:12.482113, 2026-12-22 10:36:40 ET
(only while a run works: see "The lock")

## Broker tools
(the tool names found by the broker check, the account name or number and whether the broker
shows it is practice or real, `introduced: <date>`,
and `stop orders refused: <date>, <reason>` while that holds; empty before the first check)

## Orders
(one order entry for each buy, oldest first)

## Log
(skip lines, "no order" lines, and reports that Nakag.ai did not take, oldest first)
```

## The lock

The `running:` line says which run is at work: `running: <run id>, <date and time now> ET`.

**Take it:**

1. Read the journal. If it does not exist, make it with its three empty parts.
2. A `running:` line of another run, less than 20 minutes old: that run holds the lock. Stop.
   Leave its line.
3. No line, or a line 20 minutes old or more: that run is dead. Read the file once more right
   before you write. If it changed since point 1, start again at point 1. If not, put your own
   line in place of the old one.
4. Wait about 15 seconds and read the file again. Two runs can write at the same moment. You hold
   the lock only when there is exactly one `running:` line and it is yours. In every other case
   you do not hold it: remove your own line if it is there, never the other one, and stop.

**Refresh it:** read the line first. If it is yours, write the time now in it. For the time now,
call `get_mandate` again; in an outage of Nakag.ai, read only the broker's clock. If the line is
not yours, or is gone, another run took over: stop at once and send nothing more.

**Check it:** read the line. The same rule holds if it is not yours.

**Remove it:** delete your own line, never one of another run. It is the last change of the run.
After it you send no order and write nothing in the journal. Only the message to the user comes
later.

## An order entry

Write it **before** you send the order, with `status: sending` and the lines from `run id` to
`buy`. Fill the rest when you read the result from the broker. An entry that still says
`sending` at the start of a run means a run stopped in the middle: the skill's step 1
settles it.

```markdown
### 2026-12-22 NVDA

- status: sending | open | open, no stop | closed | not filled | not sent | refused
- run id: 2026-12-22T10:30:12.482113
- opened in: auto (or: ask)
- rule: MACD signal cross (play id macd_cross)
- signal id: 3f9a1c2b4d5e6f70
- signal bar: 2026-12-22T15:00:00Z
- facts read: past record 95 wins of 177 calls, baseline 404 of 741 days (hindsight);
  next earnings 2027-02-24; 2 stories this week; short interest 1.1% of shares
  outstanding (FINRA, settled 2026-12-15)
- rule's levels: stop $176.10, target $195.00 (or: target none)
- exit plan: 5 sessions, no target (or: 5 sessions, target $195.00)
- buy: 4 shares, day limit $182.40, sent 2026-12-22 10:31 ET, broker order id ord-118
- fill: 4 shares at $182.35, 2026-12-22 10:31 ET
- stop: 4 shares, $176.10, good-till-cancelled, broker order id ord-119, read back 10:32 ET
- exit by: 2026-12-29 (session 5; the fill date is session 1, 2026-12-25 is a holiday)
- sale: sending, day market sell, 4 shares, 2026-12-29 10:31 ET, reason sessions
  (only for a sale; written before it is sent. Then put the result in place of `sending`:
  `filled`, `cancelled, 1 share filled`, `refused`, `open` (it can still fill), `not found` (it
  may be at the broker), or `not sent` (you know that you did not send it); and add the broker
  order id at the end)
- exit: (empty until shares are sold) shares, price, date, order id, reason (stop | sessions |
  target | no_stop | owner)
- result: (empty until closed) dollars won or lost
- reported: order yes, fill yes, exit not yet
```

Rules:

- `facts read` holds what the checks returned, by the house rules. A past record is
  always written with its baseline and the word hindsight.
- In a `sending` entry, the `buy` line has no broker order id yet. Add it when the broker
  gives it.
- `rule's levels` are the signal's own `stop` and `target`, each rounded down to the cent. A
  missing stop is placed from this line.
- `opened in` is `plan.mode` at the buy. It decides, for as long as the position is open,
  whether a sale needs a question. Never change it.
- `exit plan` holds `plan.sessions` and `plan.target` as they are at the buy. When
  `plan.target` is `rule`, write the rule's target as a price. When it is `none`, or the signal
  has no target, write "no target". Every later run takes the exits from this line, not from
  the plan. Never change it.
- `exit by` is the date of the last session in `exit plan`, counted from the fill.
- Every price and id comes from the broker's own answer, read back. Never write a fill
  from your request.
- To write an exit means three things: fill the `exit` line, fill `result`, and, when no share
  of the position is left, set `status: closed`. The reason in `exit` is the one in the `sale`
  line, `stop` when the stop order filled, or `owner` when the user sold at the broker or told
  you to sell.
- When two orders sold the shares of one position, write one `exit` line for each. Write it only
  when that order is final.
- `status: not sent` on a buy means that the broker showed no such order. It can still appear
  late: the skill's step 1 looks for it again. When it filled, set the status to `open`.
- `result` is the exit dollars minus the entry dollars for the shares sold. Do not
  estimate it for an open position.
- For a buy that did not fill at all, write "none" in `fill`, `stop`, `exit by`, `exit` and
  `result`, and `fill none, exit none` in `reported`.
- When a buy fills in part, `fill` has the shares that filled. When a stop fills shares while you
  cancel it for a sale, change the share count in the `sale` line to what you really sent.
- `result` is one total for all `exit` lines. The `exit` mark in `reported` is `yes` when all
  exits of the entry are taken.
- When a stop ends without filling, add `cancelled <date>` at the end of its line.
- When the user holds more shares of the stock than the plan, add `user holds more: <count>, since
  <date>` to the entry. That needs an `alert` only in the run that adds the line.
- The journal's own fill date counts the sessions, not the date on a broker order.
- When the broker refuses a stop, write the `stop` line with the price, the order id if there
  is one, and `refused: <the broker's reason>`.
- In a `sending` entry, the `sent` time is `clock.now` in New York time. Replace it with the
  broker's own time when the broker gives one.
- An exit whose fill time the broker does not give is dated the day you found it. It counts as
  closed that day.
- `reported` has one mark for each of the order, the fill and the exit: `yes` (Nakag.ai took
  it), `not reported` (it did not), `not yet` (no report was sent yet), or `none` (there will be
  nothing to report). Write `not yet` first, and change it when `report_trade` has answered.

## The Log

One skip line for each matched stock that was not bought (a block, a limit, a position or
an open order in the stock, no yes, a refusal, no fill), and one "no order" line for each
run that sent no buy, with the reason. One "no sale" line for each "Sell it?" with no yes. A
signal that is not from the plan's rules or stocks needs no line. These lines carry no mark
for the report.

```markdown
- 2026-12-22 10:30 ET skip KO: earnings 2026-12-29 is inside 5 sessions
- 2026-12-22 13:00 ET no order: max_new_orders_a_day (2) reached
- 2026-12-22 13:00 ET skip AMD: no yes in two minutes
- 2026-12-22 13:00 ET no sale PEP: 5 sessions reached, no yes in two minutes
```

## A report that Nakag.ai did not take

This holds for every kind of report. Write the whole call on its own line in the Log, so that
the next run can send the same words:

```markdown
- not reported: {"kind": "skip", "run_id": "2026-12-22T13:00:04.105532", "idempotency_key": "2026-12-22T13:00:04.105532:AMD:skip", "symbol": "AMD", "details": {"cause": "other"}, "reason": "No yes came in two minutes."}
```

When a later run has sent it, change `not reported:` to `reported:` on that line, and change
the mark in the order entry to `yes` if it has one.

## Counting from the journal

- **Open plan positions:** entries with `status: open`, `status: open, no stop` or `status:
  sending`.
- **New orders today:** entries dated today, whatever their status, `not sent` left out.
- **Money in open positions:** the shares left times the fill price, for each open entry. For an
  entry that says `sending`, the shares in the `buy` line times its limit.
- **Loss today:** add the `result` of each entry closed today that lost money. Leave out
  the entries that won. A $60 loss and a $50 gain are a loss today of $60. If a `result` today is
  `not known`, count `day_loss_stop` as reached.
- **Closed:** an entry is closed when no shares are left: its stop, its sale, or the user's own
  sale filled at the broker. Read the orders. Do not decide it from the share count alone.
- **Sessions open:** market sessions from the fill date to today. The fill date counts as
  session 1.
- **Today** is the date in New York.
