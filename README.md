<p align="center">
  <img src="assets/banner.png" alt="Nakag.ai skills: ask your agent about any stock. The picture shows a test of a MACD rule on NVIDIA: 27 calls, 14 of 27 beat the S&P 500 over the next 10 sessions, against 380 of 717 on any day." width="100%">
</p>

# Nakag.ai skills

[![check](https://github.com/loubylabs/nakagai-skills/actions/workflows/check.yml/badge.svg)](https://github.com/loubylabs/nakagai-skills/actions/workflows/check.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-1a1a1a.svg)](LICENSE)

**Ask your AI agent about any stock, and get facts with a source and a date.**

Ten open-source skills that teach Claude, Codex, Grok and other agents to use
[Nakag.ai](https://www.nakag.ai/?utm_source=skills&utm_campaign=pack): free technical
stock signals, Congress and insider filings, news, full-market screens, and a test of
your own idea on past prices.

The skills are plain Markdown. They contain no programs. They tell the agent
which Nakag.ai tool to call, in what order, and how to report it: every fact with its
source and its date, and no advice.

```
npx skills add loubylabs/nakagai-skills
```

Claude app and Claude Code steps are under [Install](#install).

## An example

> **You:** Test this idea on NVIDIA: buy when MACD crosses above its signal line.
>
> **Your agent:** I read that as: long when the MACD line (12, 26, 9) crosses above its
> signal line, on daily bars. This is a count on past prices. It is hindsight, and it
> reads no stops, fees or profit.
>
> | NVIDIA, daily bars | Count |
> |---|---|
> | Calls the rule made | 27 |
> | Beat the S&P 500 over the next 10 sessions | 14 of 27 |
> | Any day, same stock | 380 of 717 |
>
> On this stock, the rule did not do better than an ordinary day.
> Source: Nakag.ai `test_rule`, read 2026-12-22.

That is the point of the pack. Your agent does not tell you that an idea is good. It
counts what happened and shows the count beside the baseline.

## What you can ask

| Ask your agent | Skill |
|---|---|
| "Set me up. I follow NVIDIA, Tesla and Palantir." | `watchlist-setup` |
| "What did members of Congress buy this month?" | `congress-and-insider-watch` |
| "Tell me about NVIDIA." | `stock-check` |
| "What fired on my watchlist today?" | `morning-brief` |
| "Find small caps where an insider bought and short interest is high." | `market-screen` |
| "Has this signal worked on this stock before?" | `signal-evidence` |
| "Test this idea on NVIDIA: buy when RSI crosses back above 30." | `test-an-idea` |
| "Compare the rules on my signal sources for my stocks." | `compare-my-rules` |
| "Trade my plan." | `trade-my-plan` |
| "Review my trades from this week." | `review-my-trades` |

Two of these go before and after a trading plan. Longer prompts for them:

> **Before you set the plan** (`compare-my-rules`): Compare the rules on my signal sources
> for NVIDIA, AMD and Micron. Show how often each one's past calls beat SPY, beside any
> ordinary day. Tell me the cost before you test anything. I will choose.

> **After it has run** (`review-my-trades`): Review my trades since the plan started. Show
> each closed trade with its prices and why it was sold, what is open now with its stop,
> and what was passed and why. Use my broker's record, and tell me where the journal differs.

## Before you start

You need a free Nakag.ai account. It takes about one minute and no card.
[Make one here](https://www.nakag.ai/tutorials/connect-claude?utm_source=skills&utm_campaign=pack).

A free account gives 20 credits a month. One answer from these skills uses about 0.1 to
1 credit. A test of an idea costs 1 credit, and a free account has 5 tests a day. A
comparison of many rules can use more, so your agent tells you the cost and asks first.

## Install

### Claude app (web or desktop)

1. Open **Customize**, then **Plugins**.
2. Choose **Add**, then **Add marketplace**, and enter `loubylabs/nakagai-skills`.
3. Select **Nakag.ai**, then **Add**.
4. Open the plugin. Under **Connectors**, connect Nakag.ai and press **Allow**.

The skills then work in chat on your phone too.

### Claude Code

```
/plugin install nakagai --marketplace loubylabs/nakagai-skills
```

Then run `/mcp` and sign in to `nakagai`. If you already connected Nakag.ai with a
token, the plugin uses that connection.

### Codex, Grok and other agents

```
npx skills add loubylabs/nakagai-skills
```

Then connect the Nakag.ai MCP server at `https://api.nakag.ai/mcp/`. The
[pairing page](https://app.nakag.ai/agent/pairing) gives a ready command for your agent.

## What is open, and what is hosted

- **This pack is open source (MIT).** It is plain Markdown. Read it, fork it, change it.
- **The rule engine is open source (MIT):**
  [`loubylabs/nakagai`](https://github.com/loubylabs/nakagai). It holds the rule
  language that `test-an-idea` writes.
- **The data service is hosted** at `api.nakag.ai`. It stores the prices and the
  filings, and it runs the scans. It needs the free account above.

## Trading your own plan

`trade-my-plan` is the one skill that sends orders. It works like this:

1. You choose your agent on your
   [Trading page](https://www.nakag.ai/agent/trading?utm_source=skills&utm_campaign=pack)
   and set its plan once: your broker account, your rules, your stocks, the dollars for each
   order, your limits. Each agent has its own plan.
2. Your agent reads the plan and the signals that fired today from your rules, and checks
   each one.
3. It sends the order through **your own broker connection**, then places a stop order at
   the broker. The plan's mode says how:
   - `ask`: it tells you the order in one sentence, asks "Send it?", and waits for your yes.
   - `auto`: it sends an order inside your plan with no question, and tells you after. Auto
     is open for practice accounts only for now, and your agent buys only when your broker
     itself shows that the account is a practice account.
4. It writes every order in a journal on your computer (with a small lock file beside it while a
   run works, so that two runs never trade at once), and reports each order, sale and
   skipped stock to your Trading page with what it checked.

Switching the plan off stops new buys. Open positions still get their stops and exits: with no
question if they were opened in `auto`, after your yes if they were opened in `ask`. To close
everything now, do it at your broker.

Your agent sends each order. Nakag.ai sends no order and holds no broker login. It gives
your agent the plan and the signals, and it keeps the record. The limits are instructions
to your agent, not a lock at your broker.

What you need: a broker that offers an MCP connection for agents, connected by you to your
agent, and an agent that keeps files between runs (Claude Code, Codex, or a desktop agent
with a folder). Nakag.ai is not part of the broker connection.

It works only when it runs. Between runs, the stop order at your broker is the one guard.
Nothing in it says a trade will make money, and you can lose the money in your plan.

### A real run

This is one scheduled run in `auto` mode on a broker practice account (no real money), on
2026-12-23. Nobody was at the keyboard. The plan allowed $1,000 for each order and 3 new
orders a day. The report is shortened.

> **Your agent:** Auto mode is on. Practice account. I bought 2 stocks, and both have a stop
> (an order that sells if the price falls). You do not need to do anything.
> I read 58 signals. 4 stocks matched, and you had 3 new orders left.
>
> **AMD:** Buy 2 shares at a limit (top price) of $476.69. Stop at $406.97, the rule's
> level. Turnaround Tuesday, 09:45 ET bar. It did not fill in 5 minutes, so I cancelled it.
>
> **MU:** Buy 1 share at a limit of $773.62. Stop at $650.18, the rule's level. Filled at
> $773.60. Past 21/38, any day 423/742.
>
> **MRVL:** Buy 6 shares at a limit of $161.17. Stop at $136.16, the rule's level. Filled
> at $160.89. Past 25/43, any day 398/742.
>
> "Past" counts times a stock beat SPY over 10 market days. It looks backward.
> **Skipped:** DELL, because of the 3 orders a day limit.
> **Open now:** MU, stop $650.18. MRVL, stop $136.16.
>
> The plan is yours. I pick no stock, rule, or amount. Nakag.ai keeps the record. I send
> orders to your broker. No order is sure to make money.

The Trading page showed the same run: each order, each fill with its stop, the order that
did not fill, and the stock that was skipped, each with the agent's reason. This shows what
the skill does in a run. It says nothing about whether the trades made or lost money.

## What these skills will not do

- They give no advice and no forecasts. They report stored facts.
- Nine of them place no orders. `trade-my-plan` sends orders only through your own
  broker connection, and only inside the plan you set on Nakag.ai. Nakag.ai sends no order
  and holds no broker login.
- They promise no result. A past record is a count of what happened, shown beside its
  baseline. It is not a chance of what happens next.

The rules every skill follows are in [`house-rules.md`](house-rules.md).

## What data leaves your computer

The skills send nothing by themselves. Your agent calls the Nakag.ai MCP server at
`https://api.nakag.ai/mcp/` with your account's sign-in. It sends the tickers and the
screens you ask about, and it reads and edits your Nakag.ai watchlist when you ask.
`trade-my-plan` also sends a report of each order, fill, sale and skipped stock, with the
broker's order id and what your agent checked. Only you see those reports, on your Trading
page.
See the [privacy policy](https://www.nakag.ai/legal/privacy).

## Safety

Install skills only from a source you trust. These skills have no scripts, fetch nothing
from the web, and name one server: `api.nakag.ai`. Read any `SKILL.md` before you install
it. That is the whole skill.

## For contributors

`house-rules.md` is the one source of the rules. Each skill carries a copy so that a
skill installed alone still has them.

```
python3 scripts/check.py --write   # copy the rules into each skill
python3 scripts/check.py           # what CI runs
```

Nakag.ai is not a broker or an investment adviser. Nothing here is financial advice.

MIT license.
