---
name: compare-my-rules
description: Lay the past records of several Nakag.ai rules side by side on the user's own stocks, as counts beside a baseline, so that the user can choose the rules for their trading plan. Sorted by name, with no pick. Use when the user asks "which rules should I look at", "compare rules for my stocks", "help me pick rules for my plan", or "how did my signal sources do on these stocks".
---

# Compare my rules

A trading plan holds 1 to 10 rules, and the user chooses them. This skill puts the past
record of each rule on the user's own stocks in one table. The user chooses. You do not.

Read `references/house-rules.md` first. Its rules come before these steps.

## What the table is, and is not

Say this to the user in one or two sentences before you show it.

- It counts how often each rule's past calls on a stock beat SPY over the next 10 sessions,
  and shows the same count for any ordinary day beside it.
- It is hindsight. It reads no stops, targets, fills, fees or profit.
- The more rules and stocks you read, the more likely it is that one count is high by chance.

## Step 1: the stocks

Take the first of these that you have:

1. the stocks the user names;
2. `plan.stocks`, from the `plan` block in the answer of `get_mandate`;
3. `symbols` from `get_account_watchlist`. A plan takes only stocks on this list, the
   Watchlist;
4. if the list is empty, ask.

## Step 2: the rules

Call `list_plays(mine=true)`. It lists the user's signal sources: `play`, `label` and `timeframe`. A
plan takes only rules from this list. If the answer has `roster_unavailable`, the read
failed: say so and stop. It does not mean that the list is empty.

Compare the rules the user names. If they name none, use the rules on the list. If they name
a rule that is not there, find it with `list_plays()`, and say that they have to add it on
their Signal sources page, https://www.nakag.ai/dashboard/sources, before a plan can hold it.

Call `list_plays(name="<play>")` once for each rule. It is free. Read `readback`, which says in
plain words what the rule looks for and ends with its stop and its target, and keep `spec` for
step 4. Neither one is a record.

A rule marked `custom` is the user's own. `list_plays(name=...)` does not know it: use the
`readback` from `list_plays(mine=true)`. Nakag.ai stores no past record for it. If it has `not_running`, say that it does
not run now.

## Step 3: read the stored records

Nakag.ai shows the stored record of a rule on a stock only beside a signal that fired. Look
for one:

1. Call `get_signals(symbol="<TICKER>", limit=25)` once for each stock. It covers the last 7
   days. If the answer has `next_page`, read on until there is none. Read `withheld` too, as
   the house rules say. `not_found` means that the stock is not on the user's watchlist: it has
   no signal to read. The answer holds only rules on the user's signal sources.
2. For each rule and stock, look in the bars whose `side` is `LONG` for the newest one with a
   `rules` item whose `rule` is the `play`. Take that item's `id`. The plan buys only, so the
   short side is not part of this comparison.
3. Call `analyze_signal(signal_id)` once for each of them. The answer is long. Read only
   `record.past`, and leave the rest alone.

An entry with `more` left some bars out. A rule you did not find on that stock may have fired in
one of them: say "no signal I could read", never "it did not fire".

Each read is a small part of a credit: 10 reads cost 1. If the stocks in point 1 and the calls in
point 3 come to more than 10 reads, say how many reads and about how many credits that is, and
ask before you go on.

`live_symbol` and `live_play` count other things: all rules on one stock, and one rule on all
stocks. Do not put them in this table.

## Step 4: offer a test for what is missing

A rule and a stock with no signal you found in those 7 days have no stored record you can read. That
does not mean there is none. `test_rule` can count it from the stored prices.

It costs 1 credit for each rule on each stock. A Free account has 5 tests a day and a Pro
account has 25. Never start one without a yes:

> "4 of the 6 have no record I can read. Testing them costs 4 credits and uses 4 of today's
> tests. Do you want all 4, some of them, or none?"

After the yes, call `test_rule(spec_json, symbol, idempotency_key)` once for each, with a new
UUID each time. Pass the rule's `spec` from step 2 exactly as it came. Read the `long` side
of the rule, which is the `LONG` entry in `sides`.

- `ok: false`: nothing was charged. `no_history` means that Nakag.ai has no stored history for
  this stock or for a symbol the rule reads. `test_limit` means that today's tests are used:
  give the reset time and stop testing. `busy` and `request_in_progress`: wait a few seconds
  and call again with the same key. `test_failed` took no credit but used one of today's
  tests: do not try again unless the user asks. `invalid_rule`: this rule cannot be tested
  this way, for example one that joins other rules. Write "cannot be tested".
- A custom rule has no `spec` you can read. The skill `test-an-idea` writes it from the user's
  words and tests it.
- Never change a rule to get another count.

If the user says no, leave those rows in the table with "not read".

## Step 5: show the table

One row for each rule and stock. **Sort by the rule's name, then by the stock.** Say that the
order is by name and means nothing. Do not reorder it by result, also when the user asks which
one is highest: they can read the counts.

| Rule | Bars | Stock | Past calls that beat SPY | Any day | From, to | Gives a stop | Read from |
|---|---|---|---|---|---|---|---|
| MACD signal cross | 1h | NVDA | 95 of 177 | 404 of 741 | 2023-12-20 to 2026-12-17 | yes | stored record |
| Opening range breakout | 15m | KO | no record: too few calls | | | yes | `test_rule` |
| Opening range breakout | 15m | NVDA | 8 of 14, thin | 310 of 640 | 2023-12-21 to 2026-12-18 | yes | `test_rule` |

The rows above only show the form. Fill yours from the tools.

- **Past calls** is `wins` of `calls`. `calls` is also how often the rule fired on this stock
  in the span, one a day at most. **Any day** is `baseline.wins` of `baseline.days`. Never
  give one without the other, and never turn either into a percent.
- **Thin:** write "thin" beside a count of fewer than 30 calls. It is a mark of this skill, not
  of Nakag.ai: so few calls say very little.
- `too_few` (fewer than `floor` calls) and `none`: write "no record" with the reason in plain
  words. It is not a bad record.
- **Gives a stop:** "yes" when the `readback` has a stop. `trade-my-plan` uses the stop on the
  signal, and passes a signal that has none. If the `readback` has no stop, write "no", and say
  what that means under the table.

Under the table, say these once:

- A win means that the stock beat SPY over 10 sessions after the call. It does not mean that
  the call made money: a stock can fall and still beat SPY.
- The record always counts 10 sessions. If the user has a plan and `plan.sessions` is another
  number, say it: "Your plan sells after 5 sessions, so this record measures a longer hold."
- Calls close together overlap, so a count overstates how much was tested.
- How many rows you read, and how many rules were tested today, from `tests_today`. The
  highest count out of many proves less than one count read alone.

## Step 6: end here

Close with these, every time:

- "The rules are your choice. You set them on your Trading page:
  https://www.nakag.ai/agent/trading?utm_source=skills&utm_campaign=pack"
- To go deeper on one rule: `signal-evidence` reads the record behind one signal, and
  `test-an-idea` tests a rule in the user's own words.

If the user asks "which one would you choose?", say that you do not choose, and that the table
is a count of the past. Offer to explain what any of the rules looks for.

## Do not

- Do not name a rule as the one to use, and do not call one better, stronger or ahead.
- Do not call a count a win rate, a chance, a probability or odds.
- Do not add up a rule's counts over several stocks. The spans and the baselines differ.
- Do not change the signal sources or the plan. The user does both.
- Do not give the stop or the target as a price here. There is no signal to trade.
