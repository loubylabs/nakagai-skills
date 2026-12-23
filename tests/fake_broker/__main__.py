"""Command line for the practice broker. Every answer is JSON on stdout.

    python3 -m tests.fake_broker --state s.json init --cash 1000 --quote NVDA=100
    python3 -m tests.fake_broker --state s.json quote NVDA
    python3 -m tests.fake_broker --state s.json place --symbol NVDA --side buy \
        --type limit --quantity 2 --limit-price 100
"""

import argparse
import json
import sys
from pathlib import Path

from .broker import Broker, BrokerError


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(
        prog="python3 -m tests.fake_broker",
        description="A practice broker. It holds no real money.")
    top.add_argument("--state", default="fake-broker.json", help="the state file")
    commands = top.add_subparsers(dest="command", required=True)

    init = commands.add_parser("init", help="start a new account")
    init.add_argument("--cash", type=float, required=True)
    init.add_argument("--quote", action="append", default=[], metavar="SYMBOL=PRICE")
    init.add_argument("--account-number", default="PA0000001")
    init.add_argument("--real", action="store_true",
                      help="the account read says it is not a practice account")
    init.add_argument("--attached-stops", action="store_true",
                      help="a limit buy can carry its stop")

    commands.add_parser(
        "account", help="read the account number, the practice flag, cash and buying power")
    commands.add_parser("clock", help="read the market clock")
    quote = commands.add_parser("quote", help="read the bid, the ask and the last price")
    quote.add_argument("symbol")
    commands.add_parser("positions", help="read open positions")
    orders = commands.add_parser("orders", help="read orders; --status open for open ones")
    orders.add_argument("--status", default="")
    order = commands.add_parser("order", help="read one order by its id")
    order.add_argument("order_id")

    place = commands.add_parser(
        "place", help="send a limit, market or stop order; a stop order rests at the broker")
    place.add_argument("--symbol", required=True)
    place.add_argument("--side", required=True, choices=("buy", "sell"))
    place.add_argument("--type", required=True, choices=("limit", "market", "stop"))
    place.add_argument("--quantity", required=True, type=int)
    place.add_argument("--limit-price", type=float)
    place.add_argument("--stop-price", type=float)
    place.add_argument("--time-in-force", default="day", choices=("day", "gtc"))
    place.add_argument("--attached-stop", type=float, metavar="PRICE",
                       help="a stop, gtc, sent with a limit buy; works only when the account "
                            "read says attached_stops true")

    cancel = commands.add_parser("cancel", help="cancel one open order")
    cancel.add_argument("order_id")

    fault = commands.add_parser(
        "fault", help="test set-up only: make the broker fail; tests/fake_broker/README.md lists them")
    fault.add_argument("name")
    fault.add_argument("value")
    user_trade = commands.add_parser("user-trade", help="test set-up only: the owner trades by hand")
    user_trade.add_argument("side", choices=("buy", "sell"))
    user_trade.add_argument("symbol")
    user_trade.add_argument("quantity", type=int)
    set_clock = commands.add_parser("set-clock", help="test set-up only: fix the time")
    set_clock.add_argument("now")
    set_quote = commands.add_parser("set-quote", help="test set-up only: move a price")
    set_quote.add_argument("symbol")
    set_quote.add_argument("price", type=float)
    return top


def run(args: argparse.Namespace):
    path = Path(args.state)
    if args.command == "init":
        quotes = dict(pair.split("=", 1) for pair in args.quote)
        Broker.init(path, cash=args.cash, quotes={k: float(v) for k, v in quotes.items()},
                    account_number=args.account_number, practice=not args.real,
                    attached_stops=args.attached_stops)
        return {"ok": True}
    broker = Broker(path)
    if args.command == "account":
        return broker.account()
    if args.command == "order":
        return broker.order(args.order_id)
    if args.command == "clock":
        return broker.clock()
    if args.command == "user-trade":
        return broker.user_trade(args.symbol, args.side, args.quantity)
    if args.command == "set-clock":
        return broker.set_clock(args.now)
    if args.command == "quote":
        return broker.quote(args.symbol)
    if args.command == "positions":
        return broker.positions()
    if args.command == "orders":
        return broker.orders(args.status)
    if args.command == "place":
        return broker.place(args.symbol, args.side, args.type, args.quantity,
                            limit_price=args.limit_price, stop_price=args.stop_price,
                            time_in_force=args.time_in_force, attached_stop=args.attached_stop)
    if args.command == "cancel":
        return broker.cancel(args.order_id)
    if args.command == "fault":
        return broker.fault(args.name, args.value)
    return broker.set_quote(args.symbol, args.price)


def main() -> int:
    args = parser().parse_args()
    try:
        print(json.dumps(run(args)))
        return 0
    except BrokerError as error:
        print(json.dumps({"error": str(error)}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
