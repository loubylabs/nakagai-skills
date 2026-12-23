---
name: review-my-trades
description: Report what really happened to the orders the user's agent sent under their Nakag.ai trading plan, from the broker's own record and the trade journal - runs, orders, fills, skipped stocks, exits and open positions, as counts and plain rows. Reads only, sends no order. Use when the user asks "review my trades", "how did my agent's trades go", "how did the plan do", "what happened this week", or "what did my agent buy and sell".
---

# Review my trades

`trade-my-plan` sends the orders and writes a journal. This skill reads what became of
them and reports it. It reads only: it sends no order, cancels nothing, changes no file,
and never calls `report_trade`.

Read `references/house-rules.md` first. Its rules come before these steps.

## What this is, and is not

- It is a record of what happened on the user's own account. It is not a forecast.
- It judges nothing. It does not say that a trade, a rule or the plan was good or bad.
- It gives counts, never rates. A few trades prove nothing, whichever way they went.

## Step 1: read the three sources

When two sources differ, the one higher in this list is right.

1. **The broker,** through the connection the user made to their own broker. Find its
   tools by what they do, because brokers name them differently. Use only the ones that
   read: the account, the orders with their status and fills, the open orders, and the open
   positions.
2. **`trade-journal.md`,** in the folder `trade-my-plan` works in. It says which orders are
   the plan's, which rule started each one, and why a stock was skipped.
3. **The plan,** the `plan` block in the answer of `get_mandate`. Read it for the labels of
   the rules and the limits. It is the plan as it is now. The plan may have been different
   when an order was sent, and nothing gives the old one.

Then check three things:

- **The account.** The journal names the account under "Broker tools". If the broker shows
  another one, or does not say which one it is, say so and do not match its orders to the
  journal.
- **A run at work.** If the journal has a `running:` line less than 20 minutes old, say that
  a run is still working and that the figures can change.
- **How far back the broker's history goes.** If it starts after the period does, say from
  which date the broker confirms the figures.

If a source is missing, say so in the first line of the report, and go on:

| Missing | What you can report |
|---|---|
| the broker, or its reads fail | what the journal says, with "not checked against the broker" beside it |
| the journal | the broker's orders and positions, as they are. You cannot tell which ones are the plan's, so do not name a rule or count runs and skips. Ask if the journal is in another folder |
| the plan, or the block is only `{"mode": "off"}` | everything else. Use the rule names in the journal |
| the broker and the journal | nothing. Say so and stop |

## Step 2: set the period

Use the period the user names. "This week" or "lately" is the last 5 market sessions, today
included. If they name none, start at the first entry in the journal. The plan does not say
when it was made, so call that "since the first journal entry". State the first and the last
date in the report. All dates are New York dates.

An order belongs to the period by the date it was sent. A closed trade belongs to it by the
date of its last exit. So a sale in the period can close a buy from before it: say so when it
happens.

## Step 3: match and count

An order at the broker is the plan's when its id is in the journal. Every other order and
position is the user's own. Leave those out of every count. Say only that they are there.

Count these, from the broker where it has the answer:

- **Runs:** the different `run id` values in the order entries, plus the "no order" lines in
  the Log. A run that wrote neither is not in the journal, so say "runs in the journal".
- **Orders sent:** the buy orders. A stop or a sale is not counted here. Leave out an entry
  with the status `not sent`.
- **What became of them:** filled in full, filled in part, not filled, refused by the broker,
  and not settled yet. These add up to the orders sent.
- **Stocks passed:** the "skip" lines in the Log, by cause: earnings, a limit, no stop level,
  the price, the market closed, a position or an open order in the stock, other. Leave out a
  skip that belongs to an order counted above. One stock passed in three runs is three
  lines, so say "times passed", not "stocks passed".
- **Exits:** by cause. `stop` is the stop order, `sessions` is the session count, `target` is
  the rule's target, `no_stop` is a position sold because no stop could rest, and `owner` is
  the user's own sale.
- **By rule and by stock:** the orders sent, and what became of each. Sort both by name, never
  by result.
- **The limit that applied most:** the plan limit named most often in the "no order" and
  "skip" lines, with its count. If two are equal, name both. If the lines name no limit, say
  that none is recorded.

## Step 4: compare the journal with the broker

For each order of the plan, compare the status, the shares, the prices and the exit. Compare
the shares left and the stop of each open position too. Name every difference in one plain
line, with both figures, and use the broker's in the report. Do not correct the journal. The
next run of `trade-my-plan` settles what it can.

## Step 5: report

Keep this order. Leave out a part that has nothing in it.

1. A position with no stop at the broker, if there is one. Say it first and plainly.
2. The period, the sources you read, when you read them, and any source that is missing.
   Say "practice account" or "real account" when the broker shows it.
3. The counts from step 3.
4. The closed trades, one row each, oldest first:

   | Stock | Rule | Shares | Bought at | Sold at | Why it was sold | Sessions held | Result |
   |---|---|---|---|---|---|---|---|

   - Prices and shares are the broker's. When two orders sold one position, give both.
   - The day of the fill is session 1. Weekends and market holidays are not sessions. If you
     do not know whether a day was a holiday, count it and say so.
   - `Result` is in dollars, for that trade only. Use the broker's own figure when it gives
     one. If it gives none, take the difference of the two fill prices times the shares, and
     say "from the fill prices, before fees". If a price is missing, write "not known".
   - Give a sum over all trades only when the user asks for it, with the number of trades
     beside it.
5. What is open now: the stock, the rule, the shares left, the price it was bought at, and the
   stop that rests at the broker. Give no result for a position that is still open.
6. The limit that applied most.
7. Where the journal and the broker do not agree.
8. The last lines, every time: "A few trades prove nothing. This is what happened, not what
   will happen. The plan is yours, and only you can change it:
   https://www.nakag.ai/agent/trading?utm_source=skills&utm_campaign=pack"

Example of the counts:

> "Since the first journal entry, 2026-12-14 to 2026-12-23: 9 runs in the journal. 6 orders
> sent: 4 filled, 2 not filled. 5 times passed: 3 for the limit of new orders a day, 2 for
> earnings. 3 positions closed: 1 by its stop, 2 by the session count. 1 is open."

## When the user asks for more

- **"What is my win rate?"** Give the rows, and say that this many trades is too few for a
  rate to mean anything.
- **"Which rule did best?"** Give what became of each rule's orders, by name. Say that you do
  not rank them, because a few trades cannot separate a rule from chance.
- **"What should I change?"** Say that the plan is theirs. Offer to explain what a key in the
  plan means, and give the link.
- **"Why did it buy this?"** Give what the journal wrote: the rule, the bar it fired on and
  the facts read at that time. Give the past record with its baseline, as the house rules say.

## Do not

- Do not give a win rate, a percent return, or a count of trades that were "right".
- Do not compare the result with an index.
- Do not sort trades, rules or stocks by result.
- Do not explain a price move with a headline or a guess.
- Do not place a missing stop or close a position here. Say what you found. That work belongs
  to `trade-my-plan`, or to the user at their broker.
