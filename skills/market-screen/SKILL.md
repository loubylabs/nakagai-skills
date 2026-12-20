---
name: market-screen
description: Find US stocks that match conditions the user says in plain words, across the whole market. Use when the user asks "find stocks where...", "which stocks have...", "screen for...", "show me small caps with insider buying", or wants a list of stocks by facts such as price, size, short interest, insider or Congress buying, earnings date or news.
---

# Market screen

`run_screen` tests every eligible US common stock against a set of conditions and keeps
the result for 30 days. This skill turns the user's sentence into a screen and reports it.

Read `references/house-rules.md` first. Its rules come before these steps.

## Step 1: say the screen back

Say the conditions back in one line and say that the screen costs 1 credit. When the
user asked for a screen and the conditions are clear, run it in the same turn. When the
sentence is unclear ("good stocks"), ask what facts they mean and wait. Do not pick for
them.

## Step 2: build it

Use `quick_json` when the named filters cover the sentence. It needs no rule writing.

```json
{"filters": ["insider_buying", "high_short"], "sectors": ["Technology"]}
```

`filters`, up to 4. All of them must hold:

| Filter | Means |
|---|---|
| `under_5` | price under $5 |
| `cap_10b` | market value $10B or more |
| `cap_under_2b` | market value under $2B |
| `up_5` / `down_5` | up or down 5% or more today |
| `avg_vol_1m` | average volume 1M shares or more (20 sessions) |
| `below_ncav` | price below net current asset value |
| `insider_buying` | at least 1 insider bought on the open market in 30 days |
| `congress_buying` | at least 1 member of Congress filed a buy in 30 days |
| `fund_favorite` | held by 3 or more of the tracked funds |
| `earnings_week` | reports earnings within 7 days |
| `in_the_news` | 3 or more new stories in 7 days |
| `high_short` | 20% or more of shares sold short |

`sectors`: Technology, Financials, Health Care, Consumer Discretionary, Consumer
Staples, Energy, Industrials, Materials, Utilities, Real Estate, Communication Services.

Use `spec_json` (ScreenSpec v1) when the sentence needs a number the filters do not
carry. Percent facts are whole numbers: 5 means 5%.

```json
{"version": 1, "tf": "1d", "conditions": {"all": [
  {"lhs": {"fact": "short_pct_outstanding"}, "op": ">=", "rhs": 30},
  {"lhs": {"fact": "insider_buy_usd_30d"}, "op": ">=", "rhs": 1000000}
]}}
```

`conditions` takes `all`, `any` and `not` groups. The facts are: `price`, `change_pct`,
`gap_pct`, `market_cap`, `shares_outstanding`, `price_to_ncav`, `session_volume`,
`avg_volume_20d`, `short_pct_outstanding`, `days_to_cover`,
`short_interest_change_pct`, `insider_buyers_30d`, `insider_buy_usd_30d`,
`congress_buyers_30d`, `fund_holders`, `fund_holders_added`, `days_to_earnings`,
`news_new_stories`, `shelf_filings_365d`, `offering_filings_365d`,
`atm_offerings_365d`. The timeframe is `1d` only. If the validator returns errors, they
come back word for word: fix the JSON and send it again with a new key.

There is no float fact. If the user asks for float, say so. Do not use shares outstanding
in its place.

## Step 3: run and read

1. Call `run_screen` with one of the two JSON strings and an `idempotency_key`: a new
   UUID for this screen. Use the same key again only to retry the same request.
2. If the answer already has rows, the screen is finished. If its status is running, call
   `get_screen_run(run_id)` until it settles. Polling costs nothing.
3. Read more rows with `get_screen_run(run_id, offset=next_offset)` only if the user
   wants more than the first page.

## Report

Lead with the counts: `matched` stocks out of `screened`. Say how many were `skipped`
for missing data, if any.

Rows with `matched: true` come first, and rows that did not match follow them. Show only
the matched rows, as a small table: ticker, price, market cap, and the facts the screen
read. Mark a fact that is `stale` or `unavailable` (the row's `not_ok`).

Say when the screen ran (`completed_at`). The run's `url` is a path: give it as
`https://app.nakag.ai` plus that path so the user can open it.

A Congress fact counts buys filed in 30 days. A filing can come 45 days or more after
the trade: say so when the screen uses it.

On the Free plan a run with more than 5 matches returns 5 rows and a `locked` block. Give
the true count, show the 5, and pass on `locked.message` as it is written.

## Do not

- Do not call the matches picks, ideas or opportunities. They are stocks that matched.
- Do not run a second screen to get around a limit.
- Do not run the screen again when the user asks a follow-up about the same result. Read
  the stored run.
