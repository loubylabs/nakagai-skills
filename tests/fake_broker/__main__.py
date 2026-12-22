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

    commands.add_parser("account", help="read cash and buying power")
    quote = commands.add_parser("quote", help="read the current price of one stock")
    quote.add_argument("symbol")
    commands.add_parser("positions", help="read open positions")
    orders = commands.add_parser("orders", help="read orders; --status open for open ones")
    orders.add_argument("--status", default="")

    place = commands.add_parser(
        "place", help="send a limit, market or stop order; a stop order rests at the broker")
    place.add_argument("--symbol", required=True)
    place.add_argument("--side", required=True, choices=("buy", "sell"))
    place.add_argument("--type", required=True, choices=("limit", "market", "stop"))
    place.add_argument("--quantity", required=True, type=int)
    place.add_argument("--limit-price", type=float)
    place.add_argument("--stop-price", type=float)
    place.add_argument("--time-in-force", default="day", choices=("day", "gtc"))

    cancel = commands.add_parser("cancel", help="cancel one open order")
    cancel.add_argument("order_id")

    fault = commands.add_parser(
        "fault", help="test set-up only: reads_fail, no_stop, lose_answer, fill, sell_fill")
    fault.add_argument("name")
    fault.add_argument("value")
    set_quote = commands.add_parser("set-quote", help="test set-up only: move a price")
    set_quote.add_argument("symbol")
    set_quote.add_argument("price", type=float)
    return top


def run(args: argparse.Namespace):
    path = Path(args.state)
    if args.command == "init":
        quotes = dict(pair.split("=", 1) for pair in args.quote)
        Broker.init(path, cash=args.cash, quotes={k: float(v) for k, v in quotes.items()})
        return {"ok": True}
    broker = Broker(path)
    if args.command == "account":
        return broker.account()
    if args.command == "quote":
        return broker.quote(args.symbol)
    if args.command == "positions":
        return broker.positions()
    if args.command == "orders":
        return broker.orders(args.status)
    if args.command == "place":
        return broker.place(args.symbol, args.side, args.type, args.quantity,
                            limit_price=args.limit_price, stop_price=args.stop_price,
                            time_in_force=args.time_in_force)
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
