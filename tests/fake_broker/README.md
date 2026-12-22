# Practice broker

A broker with no real money, for dry runs of `trade-my-plan`. It is a test tool. It is
not part of any skill, and `npx skills add` does not install it.

```
python3 -m tests.fake_broker --state /tmp/practice.json init --cash 1000 --quote NVDA=182.40
python3 -m tests.fake_broker --help
```

Every answer is JSON. An error is `{"error": "..."}` with exit code 1.

Faults, to meet the cases a real broker produces:

| Command | What happens |
|---|---|
| `fault fill none` | a limit buy stays open |
| `fault fill partial` | a limit buy fills half its shares |
| `fault no_stop true` | a stop order is rejected |
| `fault reads_fail true` | every read fails |

Run its tests with `python3 -m unittest discover -s tests -t .`.
