# The trade journal

The journal is the file `trade-journal.md` in the folder you work in. It is your own state
between runs, and the only record of which positions are the plan's. A position that is not
in the journal is not the plan's: never touch it and never count it. When the journal and
the broker differ, the broker is right.

Add to the journal. Do not rewrite old entries, except to fill the fields of an entry
that are still empty (the fill, the stop order's id, the sale, the exit), to add the notes that
the rules below name, and to change `status`, the result in a `stop` or `sale` line, `reported`,
and the mark on a report line in the Log. When a stop is placed again, or a second stop covers more
shares, add a new `stop` line under the old one.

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

The lock is the file `trade-journal.lock` beside the journal. It holds one line: `<run id>, <date
and time now> ET`. The journal carries the same words in its `running:` line, for people to read.

A lock is **dead** when its time is 20 minutes old or more, cannot be read, or is more than 2 minutes
later than now. Any other lock of another run is **alive**.

**Take it, with a shell.** Making the file must fail when the file exists, so that only one of two
runs can win. In the journal's folder:

```
( set -C; echo "<run id>, <time> ET" > trade-journal.lock )
```

1. The command works: go to point 4.
2. It fails, and the lock in the file is alive: another run holds it. Stop, and leave the file.
3. It fails, and the lock is dead: delete the file and run the command once more. If it fails now,
   another run won: stop. If it works, wait about 15 seconds and read the file. If it is not your
   line, stop.
4. Read the journal. If it has a `running:` line that is alive and not yours, delete your file and
   stop. If not, put your own `running:` line in place of every old one. If there is no journal yet,
   write the line when step 1 makes it.

**Take it, with no shell.** If you can only read and write files, the `running:` line is the lock:

1. Read the journal. A line of another run that is alive: stop, and leave it.
2. Read the file once more right before you write. If it changed, start again. If not, put your own
   line in place of every dead one.
3. Wait about 15 seconds and read the file again. You hold the lock only when there is exactly one
   `running:` line and it is yours. If not, remove your own line, never the other one, and stop.
   With no journal yet, do these points when step 1 makes it, before any order.

**Check it:** read the lock file, or the `running:` line when there is no lock file. If it is yours,
go on. If it is not yours, or is gone, another run took over: stop at once, send nothing more and
write nothing more. Tell the user that this run lost its lock, and what it had already sent, with
the order ids.

**Refresh it:** check it first. Then write the time now in the lock file and in the `running:` line.
For the time now, call `get_mandate` again. In an outage, read only the broker's clock.

**Remove it:** delete your `running:` line, and then your lock file, never one of another run. It is
the last change of the run. After it you send no order and write nothing. Only the message to the
user comes later.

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
- exit: (empty until shares are sold) shares, price, date, order id, dollars won or lost on these
  shares, reason (stop | sessions | target | no_stop | owner)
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
- Write a `stop` line **before** you send the stop, with the word `sending`, the shares, the price
  and the time. Then put the broker's order id in place of `sending`, or `not found`. A line with no
  id is how a later run knows that a late stop is yours.
- `opened in` is `plan.mode` at the buy. It decides, for as long as the position is open,
  whether a sale needs a question. Never change it.
- `exit plan` holds `plan.sessions` and `plan.target` as they are at the buy. When
  `plan.target` is `rule`, write the rule's target as a price. When it is `none`, or the signal
  has no target, write "no target". Every later run takes the exits from this line, not from
  the plan. Never change it.
- `exit by` is the date of the last session in `exit plan`, counted from the fill.
- Every price and id comes from the broker's own answer, read back. Never write a fill
  from your request.
- To write an exit means: fill the `exit` line and, when no share of the position is left, fill
  `result` and set `status: closed`. The reason in `exit` is the one in the `sale`
  line, `stop` when the stop order filled, or `owner` when the user sold at the broker or told
  you to sell.
- When two orders sold the shares of one position, write one `exit` line for each. Write it only
  when that order is final.
- `status: not sent` on a buy means that the broker showed no such order. It can still appear
  late: the skill's step 1 looks for it again. When it filled, set the status to `open`.
- The dollars in an `exit` line are its price minus the fill price of the buy, times its shares. Do
  not estimate them for shares that are not sold.
- For a buy that did not fill at all, write "none" in `fill`, `stop`, `exit by`, `exit` and
  `result`, and `fill none, exit none` in `reported`.
- When a buy fills in part, `fill` has the shares that filled. When a stop fills shares while you
  cancel it for a sale, change the share count in the `sale` line to what you really sent.
- `result` is the sum of all `exit` lines, written when no share is left. The `exit` mark in `reported` is `yes` when all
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
- **Loss today:** add the dollars of each `exit` line dated today that lost money, also in an entry
  that still has shares left. Leave out the lines that won. A $60 loss and a $50 gain are a loss
  today of $60. If the price of an exit today is `not known`, count `day_loss_stop` as reached.
- **Closed:** an entry is closed when no shares are left: its stop, its sale, or the user's own
  sale filled at the broker. Read the orders. Do not decide it from the share count alone.
- **Sessions open:** market sessions from the fill date to today. The fill date counts as
  session 1.
- **Today** is the date in New York.
