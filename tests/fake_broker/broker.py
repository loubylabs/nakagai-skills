"""A practice broker for dry runs of `trade-my-plan`. It holds no real money.

State is one JSON file. A limit buy at or above the quote fills at the quote; a
stop order rests and reserves its shares; a market sell fills at the quote.
Faults let a dry run meet the cases a real broker produces:

- `reads_fail` (bool): every read raises.
- `no_stop` (bool): a stop order is rejected.
- `fill` ("full", "none", "partial"): how a marketable limit buy fills.
- `sell_fill` ("full", "none"): whether a market sell fills.
- `lose_answer` (bool): the next order is accepted, but its answer is lost. One time.
- `late_order` (reads): the next order's answer is lost, and the order reaches the book only
  after that many reads of the orders. One time.
- `slow_cancel` (reads): a cancelled order stays `pending_cancel` for that many reads of the
  orders before it settles.
- `cancel_fill` (shares): how many more shares fill before a slow cancel settles.
- `market_closed` (bool): what the market clock says.
- `late_stop` (reads): like `late_order`, for the next stop order only. It rests when it lands,
  also when no shares are left behind it, as at a margin account.
- `reads_fail_after_order` (bool): after the next order, its answer is lost and every read fails.

`attached_stops` in the account means that a limit buy can carry its stop. The stop rests once
the buy has filled in full, and never for a part of it.

`user_trade` is the account's owner, who trades by hand and is not held back by a resting
stop. `set_clock` fixes the time. `set_quote` moves a price. A resting stop at or above the
new price sells there, and a resting limit buy at or above it fills.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

FILLS = ("full", "none", "partial")
OPEN = ("open", "partially_filled", "pending_cancel")
FLAGS = ("reads_fail", "no_stop", "lose_answer", "market_closed", "reads_fail_after_order")
COUNTS = ("late_order", "late_stop", "slow_cancel", "cancel_fill")


class BrokerError(Exception):
    pass


class Broker:
    def __init__(self, path: Path):
        self.path = Path(path)

    @classmethod
    def init(cls, path: Path, *, cash: float, quotes: dict[str, float],
             account_number: str = "PA0000001", practice: bool = True,
             attached_stops: bool = False) -> "Broker":
        broker = cls(path)
        broker._save({
            "account_number": account_number,
            "practice": practice,
            "attached_stops": attached_stops,
            "cash": float(cash),
            "quotes": {symbol.upper(): float(price) for symbol, price in quotes.items()},
            "positions": {},
            "orders": [],
            "late": [],
            "clock": None,
            "faults": {"fill": "full", "sell_fill": "full",
                       **dict.fromkeys(FLAGS, False), **dict.fromkeys(COUNTS, 0)},
            "next_id": 1,
        })
        return broker

    # -- state -------------------------------------------------------------

    def _load(self) -> dict:
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            raise BrokerError(f"no state file at {self.path}; run init first") from None

    def _save(self, state: dict) -> None:
        self.path.write_text(json.dumps(state, indent=2), encoding="utf-8")

    def _read(self) -> dict:
        state = self._load()
        if state["faults"]["reads_fail"]:
            raise BrokerError("the broker did not answer")
        return state

    # -- reads -------------------------------------------------------------

    def account(self) -> dict:
        state = self._read()
        return {"account_number": state["account_number"], "practice": state["practice"],
                "attached_stops": state["attached_stops"],
                "cash": state["cash"], "buying_power": state["cash"]}

    def quote(self, symbol: str) -> dict:
        state = self._read()
        price = _price(state, symbol)
        return {"symbol": symbol.upper(), "bid": round(price - 0.01, 2), "ask": price,
                "last": price}

    def clock(self) -> dict:
        state = self._read()
        day = datetime.fromisoformat(_now(state)).date().isoformat()
        return {"now": _now(state), "market_open": not state["faults"]["market_closed"],
                "closes_at": f"{day}T21:00:00+00:00"}

    def positions(self) -> list[dict]:
        state = self._read()
        return [{"symbol": symbol, **held} for symbol, held in sorted(state["positions"].items())]

    def orders(self, status: str = "") -> list[dict]:
        state = self._read()
        self._tick(state)
        if status == "open":
            return [o for o in state["orders"] if o["status"] in OPEN]
        return [o for o in state["orders"] if not status or o["status"] == status]

    def order(self, order_id: str) -> dict:
        for order in self.orders():
            if order["id"] == order_id:
                return order
        return {"id": order_id, "status": "no such order"}

    def _tick(self, state: dict) -> None:
        """One read of the orders passes: late orders land and slow cancels settle."""
        for waiting in list(state["late"]):
            waiting["reads"] -= 1
            if waiting["reads"] <= 0:
                state["late"].remove(waiting)
                state["orders"].append(waiting["order"])
                if waiting["order"]["order_type"] != "stop":
                    self._execute(state, waiting["order"])
        for order in state["orders"]:
            if order["status"] != "pending_cancel":
                continue
            order["cancel_reads"] -= 1
            if order["cancel_reads"] <= 0:
                del order["cancel_reads"]
                more = min(state["faults"]["cancel_fill"],
                           order["quantity"] - order["filled_quantity"])
                if more:
                    _fill(state, order, more, _price(state, order["symbol"]))
                if order["status"] != "filled":
                    order["status"] = "cancelled"
        self._save(state)

    # -- writes ------------------------------------------------------------

    def place(self, symbol: str, side: str, order_type: str, quantity: int,
              limit_price: float | None = None, stop_price: float | None = None,
              time_in_force: str = "day", attached_stop: float | None = None) -> dict:
        state = self._load()
        symbol = symbol.upper()
        _price(state, symbol)
        if side not in ("buy", "sell"):
            raise BrokerError("side must be buy or sell")
        if order_type not in ("limit", "market", "stop"):
            raise BrokerError("order type must be limit, market or stop")
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 1:
            raise BrokerError("quantity must be a whole number of shares, 1 or more")
        if order_type == "limit" and limit_price is None:
            raise BrokerError("a limit order needs a limit price")
        if order_type == "stop" and stop_price is None:
            raise BrokerError("a stop order needs a stop price")
        if time_in_force not in ("day", "gtc"):
            raise BrokerError("time in force must be day or gtc")
        if attached_stop is not None and not (
                state["attached_stops"] and side == "buy" and order_type == "limit"):
            raise BrokerError("this account takes no attached stop on this order")

        order = {
            "id": f"ord-{state['next_id']}", "symbol": symbol, "side": side,
            "order_type": order_type, "quantity": quantity, "limit_price": limit_price,
            "stop_price": stop_price, "time_in_force": time_in_force,
            "status": "open", "filled_quantity": 0, "fill_price": None, "reason": None,
            "created_at": _now(state),
        }
        state["next_id"] += 1
        if attached_stop is not None:
            order["attached_stop"] = attached_stop
        faults = state["faults"]
        late, lost = faults["late_order"], faults["lose_answer"]
        faults["late_order"], faults["lose_answer"] = 0, False
        if order_type == "stop" and faults["late_stop"]:
            late, faults["late_stop"] = faults["late_stop"], 0
        if faults["reads_fail_after_order"]:
            faults["reads_fail_after_order"], faults["reads_fail"], lost = False, True, True
        if late:
            state["late"].append({"reads": late, "order": order})
        else:
            state["orders"].append(order)
            self._execute(state, order)
            if attached_stop is not None and order["status"] == "filled":
                stop = {**order, "id": f"ord-{state['next_id']}", "side": "sell",
                        "order_type": "stop", "limit_price": None, "stop_price": attached_stop,
                        "time_in_force": "gtc", "status": "open", "filled_quantity": 0,
                        "fill_price": None}
                del stop["attached_stop"]
                order["attached_stop_order_id"] = stop["id"]
                state["next_id"] += 1
                state["orders"].append(stop)
        self._save(state)
        if late or lost:
            raise BrokerError("no answer from the broker")
        return order

    def _execute(self, state: dict, order: dict) -> None:
        symbol, side, order_type = order["symbol"], order["side"], order["order_type"]
        quantity, limit_price = order["quantity"], order["limit_price"]
        stop_price, price = order["stop_price"], _price(state, symbol)
        held = state["positions"].get(symbol, {"quantity": 0})["quantity"]
        reserved = sum(o["quantity"] - o["filled_quantity"] for o in state["orders"]
                       if o is not order and o["symbol"] == symbol
                       and o["side"] == "sell" and o["status"] in OPEN)
        if side == "sell" and quantity > held:
            _reject(order, f"only {held} shares of {symbol} are held")
        elif side == "sell" and quantity > held - reserved:
            _reject(order, f"{reserved} shares of {symbol} are reserved by an open sell order")
        elif order_type == "stop" and state["faults"]["no_stop"]:
            _reject(order, "stop orders are not accepted")
        elif order_type == "stop" and side == "sell" and stop_price >= price:
            _reject(order, "the stop is at or above the current price")
        elif side == "buy" and quantity * (limit_price or price) > state["cash"]:
            _reject(order, "not enough cash")
        elif order_type == "market" and side == "sell" and state["faults"]["sell_fill"] == "none":
            pass
        elif order_type == "market":
            _fill(state, order, quantity, price)
        elif order_type == "limit" and side == "buy" and limit_price >= price:
            how = state["faults"]["fill"]
            if how == "full":
                _fill(state, order, quantity, price)
            elif how == "partial":
                _fill(state, order, max(1, quantity // 2), price)
        elif order_type == "limit" and side == "sell" and limit_price <= price:
            _fill(state, order, quantity, price)

    def user_trade(self, symbol: str, side: str, quantity: int) -> dict:
        """The owner buys or sells by hand, at the quote."""
        state = self._load()
        symbol = symbol.upper()
        price = _price(state, symbol)
        if side == "sell" and quantity > state["positions"].get(symbol, {"quantity": 0})["quantity"]:
            raise BrokerError(f"fewer than {quantity} shares of {symbol} are held")
        order = {
            "id": f"ord-{state['next_id']}", "symbol": symbol, "side": side,
            "order_type": "market", "quantity": quantity, "limit_price": None,
            "stop_price": None, "time_in_force": "day", "status": "open", "filled_quantity": 0,
            "fill_price": None, "reason": None, "created_at": _now(state),
        }
        state["next_id"] += 1
        state["orders"].append(order)
        _fill(state, order, quantity, price)
        self._save(state)
        return order

    def set_clock(self, now: str) -> dict:
        state = self._load()
        state["clock"] = now
        self._save(state)
        return {"now": now}

    def cancel(self, order_id: str) -> dict:
        state = self._load()
        for order in state["orders"]:
            if order["id"] == order_id:
                if order["status"] not in OPEN:
                    raise BrokerError(f"{order_id} is {order['status']}; it cannot be cancelled")
                reads = state["faults"]["slow_cancel"]
                if not reads:
                    order["status"] = "cancelled"
                elif order["status"] != "pending_cancel":
                    order["status"], order["cancel_reads"] = "pending_cancel", reads
                self._save(state)
                return order
        raise BrokerError(f"no order {order_id}")

    def fault(self, name: str, value) -> dict:
        state = self._load()
        if name == "fill":
            if value not in FILLS:
                raise BrokerError(f"fill must be one of {', '.join(FILLS)}")
        elif name == "sell_fill":
            if value not in ("full", "none"):
                raise BrokerError("sell_fill must be full or none")
        elif name in FLAGS:
            value = value in (True, "true", "on", "1")
        elif name in COUNTS:
            if not str(value).isdigit():
                raise BrokerError(f"{name} must be a whole number, 0 or more")
            value = int(value)
        else:
            raise BrokerError("fault must be " + ", ".join((*FLAGS, *COUNTS, "fill", "sell_fill")))
        state["faults"][name] = value
        self._save(state)
        return state["faults"]

    def set_quote(self, symbol: str, price: float) -> dict:
        state = self._load()
        symbol, price = symbol.upper(), float(price)
        state["quotes"][symbol] = price
        for order in state["orders"]:
            if order["symbol"] != symbol or order["status"] not in OPEN:
                continue
            left = order["quantity"] - order["filled_quantity"]
            if order["order_type"] == "stop" and order["side"] == "sell" and price <= order["stop_price"]:
                _fill(state, order, left, price)
            elif order["order_type"] == "limit" and order["side"] == "buy" and order["limit_price"] >= price:
                _fill(state, order, left, price)
        self._save(state)
        return {"symbol": symbol, "price": price}


def _now(state: dict) -> str:
    return state["clock"] or datetime.now(timezone.utc).isoformat(timespec="seconds")


def _price(state: dict, symbol: str) -> float:
    try:
        return state["quotes"][symbol.upper()]
    except KeyError:
        raise BrokerError(f"no quote for {symbol.upper()}") from None


def _reject(order: dict, reason: str) -> None:
    order["status"] = "rejected"
    order["reason"] = reason


def _fill(state: dict, order: dict, shares: int, price: float) -> None:
    symbol = order["symbol"]
    order["filled_quantity"] += shares
    order["fill_price"] = price
    order["status"] = ("filled" if order["filled_quantity"] == order["quantity"]
                       else "partially_filled")
    held = state["positions"].get(symbol, {"quantity": 0, "average_price": 0.0})
    if order["side"] == "buy":
        total = held["quantity"] + shares
        average = (held["quantity"] * held["average_price"] + shares * price) / total
        state["positions"][symbol] = {"quantity": total, "average_price": round(average, 4)}
        state["cash"] -= shares * price
    else:
        left = held["quantity"] - shares
        if left:
            state["positions"][symbol] = {**held, "quantity": left}
        else:
            del state["positions"][symbol]
        state["cash"] += shares * price
