# Reports to the Trading page

`report_trade` puts one line on the user's Trading page. It records and does nothing else.
Nakag.ai sends no order. Call it only after the broker has answered, and never while shares
wait for their stop. Report in every mode, `off` too, when `plan.yours` is true. When
`plan.yours` is not true, you have no saved plan, and Nakag.ai takes no report: make no call.
For an exit in such a run, mark it `not reported` and keep its whole call in the journal, so that
a later run with a saved plan can send it. Keep nothing for the other kinds.

```
report_trade(kind, run_id, idempotency_key, symbol, details, reason)
```

## When, which kind, which key

| When | `kind` | `idempotency_key` |
|---|---|---|
| the broker accepted a buy, and one of these is done: its stop rests, the no-stop rule has finished, or it ended with no fill | `order` | `<buy order id>:order` |
| shares of that buy filled | `fill`, right after the `order` report | `<buy order id>:fill` |
| a stop, a sale, or the user's own sale at the broker sold plan shares, and that order is final | `exit`, one for each order that sold shares | `<that sell order id>:exit` |
| a matched stock was not bought | `skip` | `<run_id>:<SYMBOL>:skip` |
| the user has to act or know: a position with no stop (also one you sold for that reason), a stop that was gone and that you placed again, a "Sell it?" with no yes, an account that does not match, a broker read that failed, a share count that differs, a position the user closed at the broker, an order you could not find, a cancel that did not settle, a stop that filled with no plan shares behind it, a filled count you could not read, a missing journal, an outage of Nakag.ai | `alert`, only in step 10, one for each event: a sale that was not found and left shares with no stop is one event | `<run_id>:<SYMBOL>:alert:<n>`, or `<run_id>:account:alert:<n>` when it is about no one stock. `<n>` counts the alerts of this run: 1, 2, 3 |
| the end of every run that held the lock | `run`, one, always last | `<run_id>:run` |

A buy the broker refused has no `order` report. It is a `skip`. A buy that ended with no
fill has an `order` report and a `skip`. A buy whose stop was refused or not
found has these in step 9, after the sale is done: `order`, `fill` with no `stop` and no `stop_order_id`, `exit`. Its `alert`
comes in step 10. A buy that is not final, or not found, has no report yet: the run that settles
it sends its `order` and `fill` at the end of step 2, with the entry's own `run_id`, and no `skip`.

`symbol` is the ticker. Every kind needs it, with two exceptions: it is `""` for `run`, and for
an alert about no one stock.

## `details`

Send only these keys. An unknown key is refused. Numbers are plain numbers, never negative.
Leave an optional key out when you have no value for it: never send null.

| `kind` | Required | Optional |
|---|---|---|
| `order` | `side`: `"buy"`; `shares`: the count you sent; `order_type`: `"limit"`; `broker_order_id`; `status`: the broker's own word at your last read | `limit`; `stop`: the stop from step 6, rounded down to the cent, also when no stop came to rest; `rule`: the `play` id; `bar_ts`: the signal's own value, unchanged, with its UTC offset; `broker`: the broker's name |
| `fill` | `side`: `"buy"`; `shares`: the count that filled; `price`: the fill price; `broker_order_id`: the buy's | `stop` and `stop_order_id`, when the stop rests |
| `exit` | `shares`: the count that order sold; `price`: its fill price; `broker_order_id`: the id of the order that sold them; `cause` | |
| `skip` | `cause` | `rule`: the `play` id |
| `alert` | `what`: what happened, in plain words, 200 characters at most | |
| `run` | `phase`: `clock.phase`, or `rth` when the broker's clock showed regular hours in an outage; `signals_read`: how many signals you read, counted as step 4 says; `matched`: how many matched stocks step 4 found, before any skip, block or limit; `sent`: how many buys the broker accepted in this run | |

When a run ended before step 4, `signals_read`, `matched` and `sent` are 0.

`cause` for an `exit`: `stop` (the stop order filled), `sessions`, `target`, `no_stop` (sold
because no stop could rest), `owner` (the user sold it at the broker, or told you to sell it). An
exit whose price is `not known` has no `exit` report: send an `alert`.

`cause` for a `skip`:

| `cause` | Use it when |
|---|---|
| `earnings` | the earnings date is inside the plan's sessions, or the earnings read failed |
| `limit` | a limit in step 3 was reached, or the share count was zero |
| `no_stop_level` | the signal's `stop` is null |
| `price` | the limit was at or below the stop, or at or above the rule's target |
| `market_closed` | regular hours ended before the order, or 20 minutes or less of them were left |
| `open_position` | the broker shows a position or an open order in the stock |
| `other` | everything else: no yes, a refused order, a buy with no fill, the plan changed in the run, an earlier position with no stop |

Example:

```json
{"kind": "fill", "run_id": "2026-12-23T10:31:05.482113", "idempotency_key": "ord-118:fill",
 "symbol": "NVDA",
 "details": {"side": "buy", "shares": 4, "price": 182.35, "broker_order_id": "ord-118",
             "stop": 176.10, "stop_order_id": "ord-119"},
 "reason": "The buy filled and the stop rests at the rule's level."}
```

## `reason`

Two or three plain sentences, 600 characters at most, of what was checked. The user reads
it. For an `order`, give:

- the rule by its label and the bar it fired on;
- the rule's stored past record as counts, with its baseline and the word hindsight, or
  that there is no record;
- the earnings date that was read;
- the limit that set the share count.

> "MACD signal cross fired on the 10:00 ET bar. Its past record on NVDA is 95 of 177 calls
> that beat SPY over 10 sessions, against 404 of 741 on any day, in hindsight. Next earnings
> 2027-02-24, outside 5 sessions; the $750 per-order limit set 4 shares."

For the other kinds, one or two sentences on what happened are enough. For a `run` with no
buy, say why there was none.

These hold for `reason` and for `what`: no forecast, no "should", no opinion of the trade, no
words about profit, no account number, no headline text, and no id that starts with `priv_`: use
the rule's label.

## The answer

A failed report never blocks an order and never undoes one. Do not wait for it.

A report that Nakag.ai took has `"ok": true`. A refusal has `"ok": false` and the reason in
`error`.

| Answer | What you do |
|---|---|
| `ok: true` | mark it as taken: `yes` in the order entry, or `reported:` on a `not reported:` line. A `skip`, an `alert` or a `run` taken at the first call needs no mark |
| `idempotency_conflict` | Nakag.ai already has a report with this key. Mark it as taken |
| `bad_report` | read `detail`, correct the call once, and send it with the same key. If it is refused again, mark it `not reported (bad_report)`, and do not send it again in a later run |
| `no_plan` or `report_limit` | mark it `not reported`. Make no more `report_trade` calls in this run: mark the rest `not reported` too |
| any other error, no answer, or the tool is missing | mark it `not reported`. Do not send it again in this run. Go on to the next report |

`references/journal.md` says how to write the mark. A report that is `not reported` keeps its
whole call in the journal. At the end of step 2 in the next run where `plan.yours` is true, send that
same call again: the same key, the same `run_id` and the same words. Then change its mark.

If the mark is still `not yet` for a buy, a fill or an exit that did happen, and the Log has no
`not reported:` line for it, a run stopped before its report. Build that report from the entry
and send it. For an `order` or a `fill`, use the entry's own `run_id`. For an `exit`, use the
`run_id` of this run.
