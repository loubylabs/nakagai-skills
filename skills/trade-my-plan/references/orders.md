# Finding, cancelling and selling

`SKILL.md` calls these procedures by name. Follow them exactly. All of them send orders only in
regular hours.

## Words

- **Shares left:** the filled count in a journal entry, minus the shares in its `exit` lines.
  These are the plan's shares. Any more shares of that stock at the broker are the user's:
  never sell them, never put a stop on them.
- **Final:** an order is final when the broker says it is filled, cancelled, expired or rejected.
  Any other word (open, new, accepted, partly filled, pending, cancel requested) is not final:
  the order can still fill.
- **Covered:** the stops of yours that rest at the broker for this position have, together,
  exactly as many shares as the shares left. Usually that is one stop.

## Find it

Use this when an order call gave no clear answer: an error, a timeout, or no order id. The order
may be at the broker.

1. Never send that order again, in any mode, also when the user says yes.
2. Read all of today's orders up to 5 times, about 10 seconds apart. Look for the stock, the side,
   the order type, the share count, the price if it has one, and a time at or after yours.
3. Found: write its id in the journal and go on from its status.
4. Not found: write it in the journal. A buy keeps `status: sending`. A sale gets `not found` in
   place of `sending`. A stop gets `not found` in its line. Send no more buys in this run.
   Step 10 looks for the order once more, and so does the next run.

## Cancel it

Use this for every cancel. A cancel is only a request.

1. Send the cancel. If the broker says the order cannot be cancelled, or gives no clear answer,
   go to point 2 all the same.
2. Read that order until it is final: up to 10 reads, about 6 seconds apart. Do not take the
   filled count from a read that is not final.
3. Final: take the filled count from that read. Write what it filled in the journal.
4. Not final after 10 reads: **the cancel did not settle.** Do not guess. Send no more buys in
   this run. Then:
   - **a buy:** place a stop for the shares that have filled and are not covered. Leave the entry
     at `status: sending`, with the filled count so far. Step 10 reads it again and covers any
     more shares, and so does the next run.
   - **a stop:** it can still rest, and it can still fill. Do not sell and place no second stop.
     Go to "Alert and leave it".
   - **a sale:** it can still fill. Place no stop for its shares. Go to "Alert and leave it".

## Sell it

Use this for every sale of a plan position. The skill has already settled whether a question is
needed.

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
   than the broker's position shows. If the broker shows none, write `not sent` in the `sale` line
   and do "The user sold at the broker" in step 2.
6. Read the sale back. No clear answer: do "Find it". Not found: write `status: open, no stop`,
   send nothing more for this position, and go to "Alert and leave it".
7. Wait until the sale is final, five minutes at most.
   - Filled: write the exit.
   - Not final, and the reason is `no_stop`: write `open` in the `sale` line and `status: open, no
     stop`. Leave the sale open and go to "Alert and leave it".
   - Not final, for any other reason: do "Cancel it" for the sale. Write an exit for the shares it
     sold. Place a stop for the shares left, and read it back.
   - Refused: write `refused`. Place a stop for the shares left. If the reason of the sale was
     `no_stop`, do not try a stop again: go to "Alert and leave it".
8. **Clean up.** When no shares are left, read the open orders. If a stop of yours for this
   position is still there, do "Cancel it". A stop with no shares behind it must not stay.

## No stop

Use this when a stop you sent is refused, when "Find it" did not find a stop you sent, or when you
cannot read how many shares filled. An old stop that is gone is not this case: step 2 places it
again first.

1. Read the broker's open orders, the buy and the position again. If the shares left are covered,
   this does not apply: go on. If you cannot read the shares left, go to "Alert and leave it".
2. **Opened in `ask`:** tell the user at once, in plain words, first in your message: the
   position, the share count, and that it has no stop. Ask "Sell it now?" With no yes in two
   minutes, go to "Alert and leave it". With a yes, do point 3.
3. **Opened in `auto`, or after a yes:** do "Sell it" with the reason `no_stop`, at once.
4. Send no more buys in this run. If you are in step 2, finish step 2 for the other positions. If
   you are in step 8, do step 9 for this stock. Then go to the end of step 2 or to step 10.

**When the broker refused the stop,** read its reason. If the reason is the price (the stop is at
or above the current price), that is about this stock only. For any other reason, or no reason,
this broker takes no resting stop and fails `broker-check.md`. Write `stop orders refused: <date>,
<reason>` under "Broker tools" and say so in the report. While that line is there, send no buy in
any run. Remove it only when the user tells you in their own message that the broker takes stop
orders again.

## Alert and leave it

1. If the shares left are not covered, write `status: open, no stop`, also when a sale is open or
   not found.
2. Send no other order for this position in this run, except that step 10 looks at it once more.
3. Say it first in the report, and send an `alert` in step 10: the position, the share count, what
   you know, and what you do not know.
4. Go on with the next position. Send no more buys in this run.
