---
name: congress-and-insider-watch
description: Report what members of Congress, company insiders and well-known funds bought or sold, from public filings. Use when the user asks "what did Congress buy", "what is Pelosi trading", "any insider buying on my watchlist", "who is buying NVIDIA", "which funds hold this", or asks to follow the money on a stock.
---

# Congress and insider watch

Three public filings answer "who bought": Congress disclosures, SEC Form 4 (company
insiders), and SEC 13F (funds). This skill reads them and reports them with their dates.

Read `references/house-rules.md` first. Its rules come before these steps.

## Pick the read from the question

| The user asks about | Call |
|---|---|
| One member of Congress | `get_politician_trades(q="<name>")` (a search reads 365 days) |
| Congress on one stock | `get_politician_trades(symbol=..., days=90)` |
| Insiders on one stock | `get_insider_trades(symbol=..., days=30)` |
| A fund | `get_fund_holdings(fund="<name>", limit=10)` |
| Who holds a stock | `get_fund_holdings(symbol=..., limit=10)` |
| "On my watchlist" | `get_account_watchlist`, then one read per stock, 10 stocks at most |
| The whole market | `run_screen` with `quick_json` `{"filters":["congress_buying"]}` or `["insider_buying"]` |

Call only the rows the question needs. For "who is buying X", call the Congress, insider
and fund reads for that one stock.

When the user asks about buying only, pass `side="buy"` to the Congress and insider reads.
When they ask what someone "traded", leave `side` out.

A `run_screen` call needs an `idempotency_key`: a new UUID for each new screen. It costs
1 credit. Say so before you run it if the user did not ask for the whole market.

## Report

Give each source its own short block: Congress, then insiders, then funds. Inside a
block, put the newest filing first.

**Congress.** For each trade: the member, whose account (`owner`: self, spouse, joint,
child), the `side`, the range `amount_low` to `amount_high`, the `trade_date`, the
`filed_on` date, and `days_to_file`.

- `side` is `buy`, `sell`, `partial_sell` or `exchange`. Say which.
- Rows that look the same are separate lots. Count them; do not drop them.
- Say it when `days_to_file` is over 45.

**Insiders.** For each filing: the person, the `role`, buy or sell, `shares`, `value`,
the trade dates (`first_trade` to `last_trade`), and the filing date (`filed_at`).

- Say when `planned` is true: that is a sale on a schedule set in advance.
- Say when `tax_sale` is true.
- An empty read with `side="buy"` is "no insider buys in the last N days". It is not "no
  insider filings".

**Funds.** Give the 13F `period` first. Then for each holder: the fund, the holding, and
its `change` against the quarter before (`added`, `new`, `trimmed` or `same`). Group the
rows of one fund together.

- The list comes largest weight first and is cut at `limit`. It is the biggest holders,
  not every buyer. For a "who is buying" question, name the holders marked `added` or
  `new`, and say that the list shows the 10 largest only.
- A row with `put_call` set is an option position, not shares. Say so.
- A row with `stale` true is from an older period. Give that row's own `period`.
- A 13F lists long US positions only.

When a read returns nothing, say what was empty and the window you used. The Congress
and insider windows count by filing date. Give each source's `updated_at` date once.

## Do not

- Do not say a trade was smart, early, or well timed.
- Do not say a filing explains a price move.
- Do not call a filing date a trade date.
- Do not say "copy" or "follow" a person's trades.
