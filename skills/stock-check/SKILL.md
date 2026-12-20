---
name: stock-check
description: Give a short, sourced read on one US stock - price, chart, signals, news, filings and insider buying. Use when the user asks "tell me about NVDA", "what is going on with Tesla", "check this stock", "why is it moving", or names one stock and asks for a look.
---

# Stock check

One stock, one short answer, each fact with its tool and its date.

Read `references/house-rules.md` first. Its rules come before these steps.

## Steps

Call these for the one stock. They do not depend on each other, so call them together.

1. `get_quote(symbols="<TICKER>")`: the last price, the day's change, the session.
2. `get_technicals(symbol, tf="1d")`: the moving averages and RSI 14 on the last daily bar.
3. `get_news(symbol, limit=5)`: stored stories of the last 7 days.
4. `get_sec_events(symbol, days=30)`: new 8-K events, offerings, large stakes.
5. `get_insider_trades(symbol, days=30)`: open-market buys and sales.
6. `get_symbol_trend(symbol, days=3)`: what the user's strategies saw on this stock in
   the last sessions.
   - If it answers `not_found`, the stock is not on the user's watchlist. Say so in one
     line, and say that adding it starts signals for it. Do not call `scan_symbol` unless
     the user asks for a scan now: it costs 1 credit.

Add `get_company_facts(symbol)` only when the user asks what the company does or earns.

## How to read each answer

- **Quote.** Give `last` and `prev_close`. `chg` is the change of `last` against
  `prev_close`, as a fraction. `at` is a UTC time: say how old the price is. If `session`
  is not the regular session, say the market was closed and which session the price is from.
- **Technicals.** `as_of` is the bar's time in epoch seconds: turn it into a US Eastern
  date. Use the `SMA 50` and `SMA 200` rows' `value`. Compare them with the price from
  `get_quote`, and say which price you used. Give RSI 14 as a number.
- **Trend.** Read `trends` first: an entry for a direction has `shape`, `sessions`,
  `cluster_count` and `confluence_latest` (the number of strategies that agreed at that
  direction's latest session). Then look through `clusters` for one thing only: whether
  the other direction also fired in those sessions. Do not list the clusters.
- **News.** Stories are ranked, not sorted by date. Take the newest one or two by
  `publishedAt` that are about this company. Skip a story that only repeats a filing you
  already report.
- **Filings.** A row's `kind` is `event`, `dilution` or `stake`. A shelf or an offering
  is `dilution`: report it as a filing.
- **Insiders.** Give the role, shares, value and `filed_at`. Say when `planned` or
  `tax_sale` is true.

## Report

Lead with one sentence: the price, the day's change, the session and its time. Then at
most five short lines:

- **Chart:** price against the 50-day and 200-day averages, and RSI 14, with the bar's date.
- **Signals:** each direction's `shape` with its counts, or "not on your watchlist".
  When both directions fired, say the strategies disagree.
- **News:** one or two headlines with their dates. A headline is not a verified cause.
- **Filings:** what was filed and when, or "none in 30 days".
- **Insiders:** buys and sales with role, value and filing date, or "none in 30 days".

Name the tool once in each line. If a read failed, say which one and give the rest.

## Do not

- Do not say why the stock moved. Say which news was stored on that day.
- Do not call the stock cheap, expensive, strong, weak, bullish or bearish. Give the numbers.
- Do not give entry, stop or target levels unless the user asks for a signal's levels.
