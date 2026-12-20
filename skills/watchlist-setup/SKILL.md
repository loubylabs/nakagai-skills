---
name: watchlist-setup
description: Set up a new Nakag.ai account so the other skills have something to read. Use when the user says "set me up", "get me started", "add these stocks", "what am I watching", or when another Nakag.ai skill finds an empty watchlist.
---

# Watchlist setup

Nakag.ai sends signals only for the stocks the account watches. A new account watches
SPY and QQQ. This skill puts the user's own stocks on the list.

Read `references/house-rules.md` first. Its rules come before these steps.

## Steps

1. Call `get_account_watchlist`. It returns `symbols` and `cap` (10 on Free, 25 on Pro).
2. Tell the user what is on the list and how many places are left.
3. Ask which stocks they care about, if they have not said. Take tickers or company
   names. Do not suggest stocks.
4. Call `edit_account_watchlist` with `add` and a short `reason` in the user's words.
   - If it refuses for the `edit_watchlist` permission, tell the user to switch it on at
     https://app.nakag.ai/agent/mandate, or to add the stocks at
     https://app.nakag.ai/watchlist themselves. Then stop.
   - If the list is full, say so and ask which stock to drop. Do not drop one yourself.
5. If the answer has a `warm_job_id`, call `get_job` once after a short wait. A stock
   that is new to Nakag.ai needs its price history first.
6. Call `get_roster` and tell the user which strategies are scanning their stocks, by
   `label`.

## Report

Give the final list, the number of free places, and the active strategies. Say that
signals for a new stock start at the next scan, and that `get_signals` reads them.

Close with one line on what to ask next: "what fired on my watchlist today?"

## Do not

- Do not add a stock the user did not name.
- Do not call `scan_symbol` here. It costs a credit and the scanner reads the list anyway.
