# Practice broker

A broker with no real money, for dry runs of `trade-my-plan`. It is a test tool. It is
not part of any skill, and `npx skills add` does not install it.

```
python3 -m tests.fake_broker --state /tmp/practice.json init --cash 1000 --quote NVDA=182.40
python3 -m tests.fake_broker --help
```

Every answer is JSON. An error is `{"error": "..."}` with exit code 1.

The account read gives `account_number` and `practice`. `init --account-number` sets the
number that `plan.account` must equal, and `init --real` makes the account say that it is
not a practice account. `init --attached-stops` lets a limit buy carry its stop.

To rehearse the skill, give a fresh agent the skill folder, this command line as "the
broker's tools", and prepared answers for the Nakag.ai tools: `get_mandate` with
`clock.phase` `rth` and a `plan` block, `get_signals`, the checker's reads, and
`report_trade`.

Faults, to meet the cases a real broker produces:

| Command | What happens |
|---|---|
| `fault fill none` | a limit buy stays open |
| `fault fill partial` | a limit buy fills half its shares |
| `fault no_stop true` | a stop order is rejected |
| `fault reads_fail true` | every read fails |
| `fault sell_fill none` | a market sell stays open |
| `fault lose_answer true` | the next order is accepted, but its answer is an error |
| `fault late_order 7` | the next order's answer is an error, and the order appears after 7 reads of the orders |
| `fault late_stop 7` | the same, for the next stop order only; it rests even with no shares behind it |
| `fault reads_fail_after_order true` | the next order's answer is an error, and every read fails after it |
| `fault slow_cancel 3` | a cancelled order stays `pending_cancel` for 3 reads of the orders |
| `fault cancel_fill 2` | 2 more shares fill before a slow cancel settles |
| `fault market_closed true` | the market clock says closed |
| `user-trade sell NVDA 4` | the account's owner sells by hand, past a resting stop |
| `set-clock 2026-12-23T15:36:05+00:00` | fixes the clock and the time on new orders |
| `set-quote NVDA 93` | moves a price; a resting stop or limit buy it reaches fills |

Run its tests with `python3 -m unittest discover -s tests -t .`.
