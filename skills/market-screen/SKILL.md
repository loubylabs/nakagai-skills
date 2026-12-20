---
name: market-screen
description: Find US stocks that match conditions the user says in plain words, across the whole market. Use when the user asks "find stocks where...", "which stocks have...", "screen for...", "show me small caps with insider buying", or wants a list of stocks by facts such as price, size, short interest, insider or Congress buying, earnings date or news.
---

# Market screen

`run_screen` tests every eligible US common stock against a set of conditions and keeps
the result for 30 days. This skill turns the user's sentence into a screen and reports it.

Read `references/house-rules.md` first. Its rules come before these steps.

## Step 1: say the screen back

Before you run it, say the conditions back in one line and say that it costs 1 credit.
If the sentence is unclear ("good stocks"), ask what facts they mean. Do not pick for them.

## Step 2: build it

Use `quick_json` when the named filters cover the sentence. It needs no rule writing.

```json
{"filters": ["insider_buying", "high_short"], "sectors": ["Technology"]}
```

- `filters`, up to 4: `under_5`, `cap_10b`, `cap_under_2b`, `up_5`, `down_5`,
  `avg_vol_1m`, `below_ncav`, `insider_buying`, `congress_buying`, `fund_favorite`,
  `earnings_week`, `in_the_news`, `high_short`.
- `sectors`: Technology, Financials, Health Care, Consumer Discretionary, Consumer
  Staples, Energy, Industrials, Materials, Utilities, Real Estate, Communication Services.

Use `spec_json` (ScreenSpec v1) when the sentence needs a number the filters do not
carry. The facts are: `price`, `change_pct`, `gap_pct`, `market_cap`,
`shares_outstanding`, `price_to_ncav`, `session_volume`, `avg_volume_20d`,
`short_pct_outstanding`, `days_to_cover`, `short_interest_change_pct`,
`insider_buyers_30d`, `insider_buy_usd_30d`, `congress_buyers_30d`, `fund_holders`,
`fund_holders_added`, `days_to_earnings`, `news_new_stories`, `shelf_filings_365d`,
`offering_filings_365d`, `atm_offerings_365d`. The timeframe is `1d` only. If the
validator returns errors, they come back word for word: fix the JSON and send it again
with the same key.

There is no float fact. If the user asks for float, say so. Do not use shares outstanding
in its place.

## Step 3: run and read

1. Call `run_screen` with one of the two JSON strings and an `idempotency_key`: a new
   UUID for this screen. Use the same key again only to retry the same request.
2. A screen of stored facts returns finished. Any other returns a `run_id`: call
   `get_screen_run(run_id)` until it settles. Polling costs nothing.
3. Read more rows with `get_screen_run(run_id, offset=next_offset)` only if the user
   wants more than the first page.

## Report

Lead with the count: "37 of 5,912 stocks matched." Then the first rows as a small table:
ticker, price, market cap, and the facts the screen read. Mark a fact that is `stale` or
`unavailable`. Give the run's `url` so the user can open it.

On the Free plan a run with more than 5 matches returns 5 rows and a `locked` block. Give
the true count, show the 5, and pass on `locked.message` as it is written.

## Do not

- Do not call the matches picks, ideas or opportunities. They are stocks that matched.
- Do not run a second screen to get around a limit.
- Do not run the screen again when the user asks a follow-up about the same result. Read
  the stored run.
