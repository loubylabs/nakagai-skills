# Trading plan template

Copy the block below into `trading-plan.md` in the folder you work in. Ask the user for
each field. Do not fill a field for them, and do not offer a value as a good one. If the
user asks what a field means, explain the field.

## Read this to the user before they agree

- This skill works only when it runs. Between runs, the one guard on a position is the
  stop order at your broker.
- A stop order is not a promise of a price. In a fast move or over a gap, the sale can
  happen below the stop.
- The session count, the target and the day-loss limit are checked at the next run. They
  are not watched in between.
- The limits in this plan are instructions to your agent. They are not a lock at your
  broker. Your agent app's own permission prompt and your broker's own settings are
  separate guards. Keep them on.
- Past records are hindsight. Nothing here says a trade will make money. You can lose the
  money in this plan.

## The plan

```markdown
# Trading plan

mode: ask
# `ask` is the only mode today. The agent says each order and waits for your yes.

broker account: <the one account to trade, as your broker names it>

money: <the most dollars this plan may have in open positions>
per order: <the most dollars in one order>
max open positions: <a whole number>
max new orders a day: <a whole number>
stop trading for the day after: <a dollar loss; counted from plan positions closed today>

rules:
  - <a strategy on your signal sources, or your own custom strategy, by its label>

stocks:
  - <a stock on your Nakag.ai watchlist>

exit:
  stop: the rule's stop (always)
  sessions: <sell after this many market sessions; required>
  target: <"the rule's target" or "none">

run at:
  - <a time in regular market hours, with its time zone; one or more>

written: <date>
agreed by: <the user's name or initials, in their own words>
```

## Checks before you save it

- Every field has a value the user gave.
- `per order` is not above `money`.
- `sessions` is a whole number, 1 or more.
- Every stock is on the watchlist (`get_account_watchlist`). Add a missing one only on
  the user's word, with `edit_account_watchlist`.
- Every rule is on the user's signal sources (`get_mandate` carries the list as `roster`).
  A rule that is not there never fires for this user. Say so.
- Every `run at` time is inside regular market hours.
