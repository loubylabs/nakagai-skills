"""A practice broker for dry runs of `trade-my-plan`. It holds no real money.

State is one JSON file. A limit buy at or above the quote fills at the quote; a
stop order rests and reserves its shares; a market sell fills at the quote.
Faults let a dry run meet the cases a real broker produces:

- `reads_fail` (bool): every read raises.
- `no_stop` (bool): a stop order is rejected.
- `fill` ("full", "none", "partial"): how a marketable limit buy fills.
- `sell_fill` ("full", "none"): whether a market sell fills.
- `lose_answer` (bool): the next order is accepted, but its answer is lost. One time.

`set_quote` moves a price. A resting stop at or above the new price sells there, and a
resting limit buy at or above it fills.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

FILLS = ("full", "none", "partial")
OPEN = ("open", "partially_filled")


class BrokerError(Exception):
    pass


class Broker:
    def __init__(self, path: Path):
        self.path = Path(path)

    @classmethod
    def init(cls, path: Path, *, cash: float, quotes: dict[str, float]) -> "Broker":
        broker = cls(path)
        broker._save({
            "cash": float(cash),
            "quotes": {symbol.upper(): float(price) for symbol, price in quotes.items()},
            "positions": {},
            "orders": [],
            "faults": {"reads_fail": False, "no_stop": False, "fill": "full",
                       "sell_fill": "full", "lose_answer": False},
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
        return {"cash": state["cash"], "buying_power": state["cash"]}

    def quote(self, symbol: str) -> dict:
        state = self._read()
        return {"symbol": symbol.upper(), "price": _price(state, symbol)}

    def positions(self) -> list[dict]:
        state = self._read()
        return [{"symbol": symbol, **held} for symbol, held in sorted(state["positions"].items())]

    def orders(self, status: str = "") -> list[dict]:
        state = self._read()
        if status == "open":
            return [o for o in state["orders"] if o["status"] in OPEN]
        return [o for o in state["orders"] if not status or o["status"] == status]

    # -- writes ------------------------------------------------------------

    def place(self, symbol: str, side: str, order_type: str, quantity: int,
              limit_price: float | None = None, stop_price: float | None = None,
              time_in_force: str = "day") -> dict:
        state = self._load()
        symbol = symbol.upper()
        price = _price(state, symbol)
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

        order = {
            "id": f"ord-{state['next_id']}", "symbol": symbol, "side": side,
            "order_type": order_type, "quantity": quantity, "limit_price": limit_price,
            "stop_price": stop_price, "time_in_force": time_in_force,
            "status": "open", "filled_quantity": 0, "fill_price": None, "reason": None,
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        state["next_id"] += 1
        state["orders"].append(order)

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
        lost = state["faults"]["lose_answer"]
        state["faults"]["lose_answer"] = False
        self._save(state)
        if lost:
            raise BrokerError("no answer from the broker")
        return order

    def cancel(self, order_id: str) -> dict:
        state = self._load()
        for order in state["orders"]:
            if order["id"] == order_id:
                if order["status"] not in OPEN:
                    raise BrokerError(f"{order_id} is {order['status']}; it cannot be cancelled")
                order["status"] = "cancelled"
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
        elif name in ("reads_fail", "no_stop", "lose_answer"):
            value = value in (True, "true", "on", "1")
        else:
            raise BrokerError("fault must be reads_fail, no_stop, lose_answer, fill or sell_fill")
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
