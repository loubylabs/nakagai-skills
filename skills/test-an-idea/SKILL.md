---
name: test-an-idea
description: Turn a trading idea the user says in plain words into a rule, then test that rule on one stock's stored price history and report what happened against the baseline. Use when the user says "test this idea", "would this have worked on NVDA", "what if I bought when RSI crosses 30", "check my strategy on Tesla", "backtest this", or describes a setup and asks how it did.
---

# Test an idea

The user has an idea: "buy when RSI crosses back above 30 and price is above the 200-day
average". This skill writes it as a rule, reads the rule back, and tests it on one
stock's stored history.

Read `references/house-rules.md` first. Its rules come before these steps.

## What the test is, and is not

Say this to the user in one or two sentences before you report a result.

- It counts how often the rule's past calls on this one stock beat SPY over the next 10
  sessions, and shows the stock's ordinary rate beside it.
- It is hindsight. The rule was written after the prices happened.
- It is not a backtest. It reads no stops, targets, fills, fees or profit.
- If the user asks for a backtest, do the test and say what it does not cover.

## Step 1: write the rule

A rule is version 2 JSON: a `timeframe` (`15m`, `1h`, `4h` or `1d`), and a `long`
group, a `short` group, or both. A group is `all` or `any` conditions. A condition
compares a left side with a right side.

```json
{"version": 2, "timeframe": "1d",
 "long": {"all": [
   {"lhs": {"ind": "rsi", "n": 14}, "op": "crosses_above", "rhs": 30},
   {"lhs": {"src": "close"}, "op": ">", "rhs": {"ind": "sma", "n": 200}}
 ]}}
```

To learn the shape for another indicator, call `list_plays()`, which gives one line for each
strategy, and then `list_plays(name="<id>")` with the `id` of one close to the idea. Its `spec`
is a working rule. Use it as the model.
Both calls are free.

Write only what the user said. If the idea is unclear ("when it looks strong"), ask what
they mean. Do not fill the gap with your own conditions.

## Step 2: check it and read it back

Call `test_rule(spec_json)` with no `symbol`. It tests nothing and is free.

- If `errors` is not empty, fix the JSON from the errors and call it again.
- When `errors` is empty, read `text` back to the user in one line. Ask if that is their
  idea, unless they already gave the rule exactly.

## Step 3: test it

Call `test_rule(spec_json, symbol, idempotency_key)` with one stock and a new UUID. It
costs 1 credit. A Free account has 5 tests a day and a Pro account has 25.

If the answer has `ok: false`, nothing was charged, except as said below:

| `error` | Say |
|---|---|
| `no_history` | Nakag.ai has no stored history for this stock, or for a symbol the rule reads. History exists for stocks on a watchlist. Adding the stock starts it after the next weekday's update. |
| `unsupported_timeframe` | A weekly rule cannot be tested. Offer the daily version. |
| `invalid_rule` | Fix the rule from `errors`, as in step 2. |
| `test_limit` | Today's tests are used. Give the reset time from the answer. |
| `busy` | Wait a few seconds and call again with the same key. |
| `request_in_progress` | The same test is still running. Wait and call again with the same key. |
| `test_failed` | The test failed on the server. No credit was taken, but it used one of today's tests. Try once more with a new key. |

## Step 4: report

`sides` has one entry for each direction the rule trades.

When `status` is `ok`, give the four numbers together, with the span:

> "From 2023-12-21 to 2026-12-18 this rule made 14 calls on NVDA. 8 of them beat SPY over
> the next 10 sessions. Over the same span NVDA beat SPY on 310 of 640 days."

- Say once what a win is: the stock beat SPY over 10 sessions in the call's direction.
- `too_few`: the rule made fewer than `floor` scored calls. Say there is no record. Do
  not guess at one.
- `none`: say there is no record, and give the `reason` in plain words.

Then say how many rules were tested today, from `tests_today`: "This is test 3 of 5
today." If the user has tested several versions of one idea, say that picking the version
with the highest count proves less with every version tried.

## After the test

- If the user wants the rule to run on their stocks, they save it themselves on the
  Signal sources page: https://app.nakag.ai/dashboard/sources. A Free account holds 3
  custom rules. You cannot save it for them.
- To try another stock, call `test_rule` again with the same rule and a new key.

## Do not

- Do not change the rule to get a better count unless the user asks for the change.
- Do not test the same rule on many stocks to find one where it looks good.
- Do not call the count a win rate, an edge, a probability or odds.
- Do not say the rule "works". Say what happened in the stored history.
