# Finding, cancelling and selling

`SKILL.md` calls these procedures by name. Follow them exactly.

A sale goes only in regular hours. A stop for shares that are not covered may be sent at any hour,
and so may a cancel of a buy or of a surplus stop. "The last 20 minutes" in step 1 says which sales
do not start near the close. Check the lock before every order and every cancel.

## Words

- **Shares left:** the filled count in a journal entry, minus the shares in its `exit` lines.
  These are the plan's shares. Any more shares of that stock at the broker are the user's:
  never sell them, never put a stop on them.
- **Final:** an order is final when the broker says it is filled, cancelled, expired or rejected.
  Any other word (open, new, accepted, partly filled, pending, cancel requested) is not final:
  the order can still fill.
- **Covered:** the stops of yours that rest at the broker for this position have, together,
  exactly as many shares as the shares left. Usually that is one stop.

## A buy with an attached stop

Some brokers take a buy and its stop as one order (a bracket, or "one triggers the other"). After a
full fill the stop is there at once, so use it when all of these are true. If not, send a plain buy
and place the stop after the fill.

- The attached stop is a sell stop at the stop price of step 6, for the same share count.
- After the fill it rests good-till-cancelled. If the stop has its own duration, the buy stays a day
  order. Only if the broker gives both parts one duration, choose good-till-cancelled for the whole
  order. The buy still ends in this run: step 8 cancels what has not filled.
- Nothing else is attached. If the broker demands a target too, send a plain buy.

In the `sending` entry, the `buy` line says `stop attached`, and the `stop` line says `sending,
attached`, with the shares and the price. When the buy is final, read the attached stop. If it
rests, write its id and its share count in that line. If the broker shows that it ended or never
came to rest, write `attached stop did not rest` in place of `sending, attached`: later runs do not
look for it. Do not take it for granted: a buy that filled in part, or that you cancelled, often
leaves the shares with no stop. Then place a stop for the shares that are not covered, in a new
`stop` line. If the broker refuses the attached order, that is a refusal: do not send a plain buy
for that stock in its place.

## Find it

Use this when an order call gave no clear answer: an error, a timeout, or no order id. The order
may be at the broker.

1. Never send that order again, in any mode, also when the user says yes.
2. Read all of today's orders up to 5 times, about 10 seconds apart. Look for the stock, the side,
   the order type, the share count, the price if it has one, and a time at or after yours. A read
   that fails has found nothing.
3. Found: write its id in the journal and go on from its status.
4. Not found: write it in the journal. A buy keeps `status: sending` and an empty `fill`: skip the
   rest of step 8 for it, and send an `alert` that shares may exist with no stop. A sale gets `not found` in
   place of `sending`. A stop gets `not found` in its line. Send no more buys in this run.
   Step 10 looks for the order once more, and so does the next run.

## Cancel it

Use this for every cancel. A cancel is only a request.

1. Send the cancel. If the broker says the order cannot be cancelled, or gives no clear answer,
   go to point 2 all the same.
2. Read that order by its id until it is final: up to 10 reads, about 6 seconds apart. Do not take
   the filled count from a read that is not final. A read that fails counts as not final.
3. Final: take the filled count from that read. Write what it filled in the journal.
4. Not final after 10 reads: **the cancel did not settle.** Do not guess. Send no more buys in
   this run. Then:
   - **a buy:** place a stop for the shares that have filled and are not covered. Leave the entry
     at `status: sending`, with the filled count so far. If no read gave a count, leave `fill` empty. Step 10 reads it again and covers any
     more shares, and so does the next run.
   - **a stop:** it can still rest, and it can still fill. Do not sell and place no second stop.
     Go to "Alert and leave it".
   - **a sale:** it can still fill. Place no stop for its shares. Go to "Alert and leave it".

## Sell it

Use this for every sale of a plan position. The skill has already settled whether a question is
needed. Look at the time first. If regular hours are over, send no sale and cancel no stop. For the
reason `no_stop`, go to "Alert and leave it": the next run takes this position first.

1. **No second sale.** If the entry has a `sale` line from today that says `sending`, `open` or
   `not found`, do not send another one. Do "Find it", points 2 and 3, for the old one. If it is
   still not found, make sure the shares are covered, as step 2 point 1 says, and go to "Alert and
   leave it".
2. Read every stop of yours for this position. If one has filled any shares, write that exit
   first. No shares left: the position is closed. Go to point 8.
3. Write the `sale` line with the word `sending`, and its reason.
4. Do "Cancel it" for each stop of yours that still rests. If a cancel did not settle, write `not
   sent` in the `sale` line and stop here. If the stop filled shares before it ended, write that
   exit. No shares left: write `not sent` in the `sale` line and go to point 8. Never place a new
   stop on a closed position.
5. Read the broker's position. Send a day market sell for the shares left, and never for more
   than the broker's position shows. If the broker shows fewer shares than are left, write `not
   sent` in the `sale` line and do "The share count differs".
6. Read the sale back. No clear answer: do "Find it". Not found: write `status: open, no stop`,
   send nothing more for this position, and go to "Alert and leave it".
7. Wait until the sale is final, five minutes at most.
   - Filled: write the exit.
   - Not final, and the reason is `no_stop`: write `open` in the `sale` line and `status: open, no
     stop`. Leave the sale open and go to "Alert and leave it".
   - Not final, for any other reason: do "Cancel it" for the sale. Write an exit for the shares it
     sold. Place a stop for the shares left, and read it back.
   - Refused, also because the market closed: write `refused`. Place a stop for the shares left. If
     the reason of the sale was `no_stop`, do not try a stop again: go to "Alert and leave it".
8. **Clean up.** When no shares are left, read the open orders. If a stop of yours for this
   position is still there, do "Cancel it". A stop with no shares behind it must not stay. A stop
   that is `not found` can still appear: later runs look for it. Tell the user to look for it at the
   broker too.

## No stop

Use this when a stop you sent is refused, or when "Find it" did not find a stop you sent. An old
stop that is gone is not this case: step 2 places it again first. A buy whose filled count you
cannot read is not this case either: step 8 point 7 says what to do.

1. Read the broker's open orders, the buy and the position again. If the shares left are covered,
   this does not apply: go on. If these reads fail, go to "Alert and leave it".
2. **Opened in `ask`:** tell the user at once, in plain words, first in your message: the
   position, the share count, and that it has no stop. Ask "Sell it now?" With no yes in two
   minutes, go to "Alert and leave it". With a yes, do point 3.
3. **Opened in `auto`, or after a yes:** do "Sell it" with the reason `no_stop`, at once.
4. Send no more buys in this run. If you are in step 2, finish step 2 for the other positions. If
   you are in step 8, do step 9 for this stock. Then go to the end of step 2 or to step 10.

**When the broker refused the stop,** read its reason. If the reason is the price (the stop is at
or above the current price), that is about this stock only. If the reason is that the market is
closed, that is about the hour only. For any other reason, or no reason,
this broker takes no resting stop and fails `broker-check.md`. Write `stop orders refused: <date>,
<reason>` under "Broker tools" and say so in the report. While that line is there, send no buy in
any run. Remove it only when the user tells you in their own message that the broker takes stop
orders again.

## Alert and leave it

1. If the shares left are not covered, write `status: open, no stop`, also when a sale is open or
   not found. An entry at `sending` stays at `sending`.
2. Send no other order for this position in this run, except that step 10 looks at it once more.
3. Say it first in the report, and send an `alert` in step 10: the position, the share count, what
   you know, and what you do not know.
4. Go on with the next position. Send no more buys in this run.

## What earlier runs left

You hold the lock, so no other run is at work. Settle these in the journal, in this order. A late
order can appear long after its call.

1. **A buy with the status `sending`, or `not sent` from today or the session before.** Look for the
   order by its id, or by stock, side, share count, limit and time.
   - Found and not final: do "Cancel it".
   - Found and final: write its filled count. With filled shares the entry is `open`, also when it
     said `not sent`. With none it is `not filled`.
   - Not found: write `not sent`.
2. **A `sale` line that says `sending`, `open` or `not found`.** Do "Find it", points 2 and 3.
   - Filled: write the exit.
   - Not final: write `open`, and place no stop for its shares.
   - Final with shares left: write an exit for what it sold.
   - Not found: write `not found`.
3. **A `stop` line that says `sending` or `not found`,** in a closed entry too. Look for the stop by its stock,
   share count and stop price. Found: write its id. Then point 4 or 5 applies.
4. **A stop of yours that has filled.** Write the exit from its fill, with the reason `stop`. A stop
   that is partly filled and not final yet stays as it is.
5. **A stop of yours for a position with no shares left,** in a closed entry too. Do "Cancel it". If
   it filled after the position closed, tell the user first in the report: it may have sold shares
   that were not the plan's.
6. **An open order or a position that matches no journal line.** It is not yours. Never adopt it,
   never cancel it. Tell the user it is there. Old orders that are final need no mention.

Tell the user what you settled.

## The share count differs

Use this when the broker's share count for an open entry is not the shares left in the journal.

1. Wait about 10 seconds. Read the positions and the orders again. If an order of yours explains it,
   write what it did, or leave a sale that is still open. Go on.
2. **A split or another corporate action.** Treat the difference as this when the broker names one,
   or the share count and the broker's average price changed by the same factor (twice the shares at
   half the price), or shares are missing but not all of them, and no filled sell of the user's
   explains it. Send nothing and cancel nothing for this stock. Write `share count changed: <count>,
   <date>` in the entry, and send an `alert`: the stop, the levels and the share count may all be
   wrong now, and the user has to look. No buys in this run. This holds in every run until the
   counts agree or the user closes the position at the broker.
3. **More shares:** the extra shares are the user's. Say so and go on. The stop and the exits stay
   on the shares left.
4. **Fewer shares, or none: the user sold at the broker.** The broker is right, and the journal must
   follow it.
   - Find the user's own sell order for the missing shares: a filled sell of that stock that is not
     yours.
   - Do "Cancel it" for each stop of yours on that position. If a stop filled shares before it
     ended, that is an exit with the reason `stop`.
   - Write an exit for the shares that are still missing, from the user's sell order: its share
     count, price and id, with the reason `owner`. If no shares are left and you cannot find that
     order, write the price and the result as `not known`, and send an `alert`.
   - No shares left: the entry is `closed`. Shares left: step 2 point 1 places a stop for them.
