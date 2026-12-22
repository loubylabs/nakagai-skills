# The broker connection

The user connects their own broker to their agent. Nakag.ai is not part of that
connection. Brokers name their tools differently, so find each tool by what it does.

## The four things

Before the first order with a broker, read the broker's tool list and find all four.

1. **A quote:** the current price of one stock.
2. **A resting stop order:** a sell order that waits at the broker and triggers at a stop
   price, good-till-cancelled. A stop that only your own agent watches does not count.
3. **A cancel:** end one open order by its id.
4. **Reads of orders and positions:** open orders, today's orders with their status and
   fill, and open positions. Cash or buying power too.

Also find the order tool's words for: a limit buy, a day order, a market sell, and a
whole-share quantity.

If one of the four is missing, send no order with this broker. Tell the user which one is
missing and why the skill needs it:

- No quote: there is no price from the broker for the limit.
- No resting stop: a position has no guard between runs.
- No cancel: an order that does not fill stays open after the run.
- No reads: you cannot confirm what the broker did.

Write the tool names you found at the top of `trade-journal.md`, under "Broker tools", so
the next run does not search again. Check them again if a call fails as unknown.

If the broker shows one account, use it, and tell the user on the first run which
account that is, by the name or number the broker gives, if it gives one. If
the user has more than one account at the broker, use only the plan's `broker account`.
If there is more than one and you cannot tell which account a tool acts on, stop and ask.

## Rules for every broker call

- **Read back.** After every order and every cancel, read the order from the broker and
  report from that read. Never report from your own request.
- **Which orders are yours.** A buy at the broker is yours only when a journal entry's
  `buy` line matches its stock, share count and limit. A stop or a sale is yours when its
  order id is in a journal entry, or when it matches an open entry's stock, share count
  and stop price. Any other order is the user's. Never adopt it, change it or cancel it.
- **One buy for each stock in a day.** Write the `sending` line in the journal first.
  Before you send a buy, read today's orders. If a buy of yours for the same stock exists
  today, in any status, do not send. This rule is for buys only. It never blocks a stop
  or a sale that the skill tells you to place.
- **Cancel, then read.** A cancel does not tell you the final fill. After every cancel,
  read the order again and take the filled count from that read.
- **After an unclear answer or a timeout,** read the broker's orders before anything
  else. If the order is there, go on from its status. If it is not there after two reads
  a few seconds apart, tell the user and ask before you send again.
- **A yes is short.** In `ask` mode a yes covers one order and lasts two minutes. After
  that, read the quote again and ask again.
- **Prices on a cent.** Round the limit and the stop down to the cent before you send.
- **Whole shares.** Never send a dollar amount or a part of a share.
- **A refusal is a result.** If the broker refuses an order, read its reason, write it in
  the journal, and tell the user. Do not change the order to get it accepted.
- **Your agent app may ask the user to allow each broker call.** That prompt is a guard.
  Never tell the user to turn it off.

## What the skill never sends

Options, crypto, short sales, margin orders, orders outside regular hours, orders for a
stock that is not in the plan, and any order for a position the journal does not list.
