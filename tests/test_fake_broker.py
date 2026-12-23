import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.fake_broker.broker import Broker, BrokerError

ROOT = Path(__file__).resolve().parent.parent


class BrokerCase(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = Path(self.dir.name) / "state.json"
        self.broker = Broker.init(self.path, cash=1000.0, quotes={"NVDA": 100.0, "KO": 50.0})

    def buy(self, quantity=3, limit=100.0, symbol="NVDA"):
        return self.broker.place(symbol, "buy", "limit", quantity, limit_price=limit)

    def test_a_limit_buy_at_the_quote_fills_and_moves_cash_and_shares(self):
        order = self.buy()
        self.assertEqual(order["status"], "filled")
        self.assertEqual(order["filled_quantity"], 3)
        self.assertEqual(order["fill_price"], 100.0)
        self.assertEqual(self.broker.account()["cash"], 700.0)
        self.assertEqual(self.broker.positions(), [{"symbol": "NVDA", "quantity": 3, "average_price": 100.0}])

    def test_the_account_read_names_the_account_and_its_kind(self):
        self.assertEqual(self.broker.account()["account_number"], "PA0000001")
        self.assertIs(self.broker.account()["practice"], True)
        real = Broker.init(self.path, cash=1.0, quotes={}, account_number="555", practice=False)
        self.assertEqual(real.account()["account_number"], "555")
        self.assertIs(real.account()["practice"], False)

    def test_a_quote_has_a_bid_and_an_ask(self):
        self.assertEqual(self.broker.quote("NVDA"),
                         {"symbol": "NVDA", "bid": 99.99, "ask": 100.0, "last": 100.0})

    def test_the_clock_says_open_or_closed_and_can_be_fixed(self):
        self.broker.set_clock("2026-12-23T15:36:05+00:00")
        self.assertEqual(self.broker.clock(),
                         {"now": "2026-12-23T15:36:05+00:00", "market_open": True,
                          "closes_at": "2026-12-23T21:00:00+00:00"})
        self.broker.fault("market_closed", "true")
        self.assertIs(self.broker.clock()["market_open"], False)
        self.assertEqual(self.buy()["created_at"], "2026-12-23T15:36:05+00:00")

    def test_a_late_order_loses_its_answer_and_lands_after_some_reads(self):
        self.broker.fault("late_order", "2")
        with self.assertRaises(BrokerError):
            self.buy()
        self.assertEqual(self.broker.orders(), [])
        self.assertEqual([o["status"] for o in self.broker.orders()], ["filled"])
        self.assertEqual(self.broker.positions()[0]["quantity"], 3)
        self.assertEqual(self.buy(quantity=1)["status"], "filled")

    def test_one_order_is_read_by_its_id(self):
        order = self.buy()
        self.assertEqual(self.broker.order(order["id"])["status"], "filled")
        self.assertEqual(self.broker.order("ord-99")["status"], "no such order")

    def test_a_late_stop_rests_after_the_shares_are_gone(self):
        self.broker.fault("late_stop", 2)
        self.assertEqual(self.buy()["status"], "filled")
        with self.assertRaises(BrokerError):
            self.broker.place("NVDA", "sell", "stop", 3, stop_price=94.0, time_in_force="gtc")
        self.broker.place("NVDA", "sell", "market", 3)
        self.assertEqual(self.broker.orders("open"), [])
        self.assertEqual([o["order_type"] for o in self.broker.orders("open")], ["stop"])

    def test_reads_can_fail_from_the_next_order_on(self):
        self.broker.fault("reads_fail_after_order", True)
        self.assertEqual(self.broker.orders(), [])
        for call in (self.buy, self.broker.orders, self.broker.positions):
            with self.assertRaises(BrokerError):
                call()
        self.broker.fault("reads_fail", False)
        self.assertEqual(self.broker.orders()[0]["status"], "filled")

    def test_an_attached_stop_rests_only_after_a_full_fill(self):
        with self.assertRaises(BrokerError):
            self.broker.place("NVDA", "buy", "limit", 3, limit_price=100, attached_stop=94)
        broker = Broker.init(self.path, cash=1000.0, quotes={"NVDA": 100.0}, attached_stops=True)
        broker.place("NVDA", "buy", "limit", 4, limit_price=100, attached_stop=94)
        stop = broker.orders("open")[0]
        self.assertEqual((stop["side"], stop["quantity"], stop["stop_price"], stop["time_in_force"]),
                         ("sell", 4, 94, "gtc"))
        broker.fault("fill", "partial")
        broker.place("NVDA", "buy", "limit", 4, limit_price=100, attached_stop=94)
        self.assertEqual(len([o for o in broker.orders("open") if o["side"] == "sell"]), 1)

    def test_a_slow_cancel_can_fill_more_shares_before_it_settles(self):
        self.broker.fault("fill", "partial")
        self.broker.fault("slow_cancel", 2)
        self.broker.fault("cancel_fill", 1)
        order = self.buy(quantity=4)
        self.assertEqual(self.broker.cancel(order["id"])["status"], "pending_cancel")
        self.assertEqual(self.broker.orders()[0]["filled_quantity"], 2)
        settled = self.broker.orders()[0]
        self.assertEqual((settled["status"], settled["filled_quantity"]), ("cancelled", 3))

    def test_a_slow_cancel_of_a_stop_can_end_filled(self):
        self.buy()
        stop = self.broker.place("NVDA", "sell", "stop", 3, stop_price=94.0, time_in_force="gtc")
        self.broker.fault("slow_cancel", 1)
        self.broker.fault("cancel_fill", 3)
        self.broker.cancel(stop["id"])
        self.assertEqual(self.broker.orders()[-1]["status"], "filled")
        self.assertEqual(self.broker.positions(), [])

    def test_the_owner_can_sell_past_a_resting_stop(self):
        self.buy()
        self.broker.place("NVDA", "sell", "stop", 3, stop_price=94.0, time_in_force="gtc")
        self.assertEqual(self.broker.user_trade("NVDA", "sell", 3)["status"], "filled")
        self.assertEqual(self.broker.positions(), [])
        self.assertEqual(len(self.broker.orders("open")), 1)
        with self.assertRaises(BrokerError):
            self.broker.user_trade("NVDA", "sell", 1)

    def test_a_limit_buy_under_the_quote_rests_open(self):
        order = self.buy(limit=99.0)
        self.assertEqual(order["status"], "open")
        self.assertEqual(self.broker.positions(), [])
        self.assertEqual(self.broker.account()["cash"], 1000.0)

    def test_fill_none_leaves_the_order_open_until_cancelled(self):
        self.broker.fault("fill", "none")
        order = self.buy()
        self.assertEqual(order["status"], "open")
        cancelled = self.broker.cancel(order["id"])
        self.assertEqual(cancelled["status"], "cancelled")
        self.assertEqual(self.broker.orders("open"), [])

    def test_fill_partial_fills_half_and_cancel_ends_the_rest(self):
        self.broker.fault("fill", "partial")
        order = self.buy(quantity=5)
        self.assertEqual(order["status"], "partially_filled")
        self.assertEqual(order["filled_quantity"], 2)
        self.assertEqual(self.broker.positions()[0]["quantity"], 2)
        self.assertEqual(self.broker.cancel(order["id"])["status"], "cancelled")
        self.assertEqual(self.broker.positions()[0]["quantity"], 2)

    def test_fill_partial_fills_at_least_one_share(self):
        self.broker.fault("fill", "partial")
        self.assertEqual(self.buy(quantity=1)["filled_quantity"], 1)

    def test_a_stop_order_rests_and_reserves_the_shares(self):
        self.buy()
        stop = self.broker.place("NVDA", "sell", "stop", 3, stop_price=94.0, time_in_force="gtc")
        self.assertEqual(stop["status"], "open")
        sell = self.broker.place("NVDA", "sell", "market", 3)
        self.assertEqual(sell["status"], "rejected")
        self.assertIn("reserved", sell["reason"])
        self.broker.cancel(stop["id"])
        sold = self.broker.place("NVDA", "sell", "market", 3)
        self.assertEqual(sold["status"], "filled")
        self.assertEqual(self.broker.positions(), [])
        self.assertEqual(self.broker.account()["cash"], 1000.0)

    def test_no_stop_rejects_a_stop_order(self):
        self.buy()
        self.broker.fault("no_stop", True)
        stop = self.broker.place("NVDA", "sell", "stop", 3, stop_price=94.0, time_in_force="gtc")
        self.assertEqual(stop["status"], "rejected")
        self.assertEqual(self.broker.orders("open"), [])

    def test_a_sell_of_more_than_held_is_rejected(self):
        self.buy(quantity=1)
        self.assertEqual(self.broker.place("NVDA", "sell", "market", 2)["status"], "rejected")

    def test_a_buy_with_too_little_cash_is_rejected(self):
        self.assertEqual(self.buy(quantity=11)["status"], "rejected")

    def test_reads_fail_raises_on_every_read_and_writes_still_work(self):
        self.broker.fault("reads_fail", True)
        for read in (self.broker.account, self.broker.positions, self.broker.orders,
                     lambda: self.broker.quote("NVDA")):
            with self.assertRaises(BrokerError):
                read()
        self.assertEqual(self.buy()["status"], "filled")

    def test_bad_requests_raise(self):
        for call in (
            lambda: self.broker.quote("ZZZZ"),
            lambda: self.buy(quantity=0),
            lambda: self.buy(quantity=1.5),
            lambda: self.broker.place("NVDA", "buy", "limit", 1),
            lambda: self.broker.place("NVDA", "sell", "stop", 1),
            lambda: self.broker.place("NVDA", "hold", "market", 1),
            lambda: self.broker.cancel("nope"),
        ):
            with self.assertRaises(BrokerError):
                call()

    def test_ids_stay_unique_across_reloads_and_orders_filter_by_status(self):
        first = self.buy(quantity=1)
        second = Broker(self.path).place("KO", "buy", "limit", 1, limit_price=49.0)
        self.assertNotEqual(first["id"], second["id"])
        again = Broker(self.path)
        self.assertEqual([o["id"] for o in again.orders()], [first["id"], second["id"]])
        self.assertEqual([o["id"] for o in again.orders("open")], [second["id"]])

    def test_a_stop_at_or_above_the_price_is_rejected(self):
        self.buy()
        stop = self.broker.place("NVDA", "sell", "stop", 3, stop_price=100.0, time_in_force="gtc")
        self.assertEqual(stop["status"], "rejected")

    def test_a_price_move_triggers_a_resting_stop(self):
        self.buy()
        stop = self.broker.place("NVDA", "sell", "stop", 3, stop_price=94.0, time_in_force="gtc")
        self.broker.set_quote("NVDA", 95.0)
        self.assertEqual(self.broker.orders("open")[0]["id"], stop["id"])
        self.broker.set_quote("NVDA", 93.0)
        filled = self.broker.orders("filled")[-1]
        self.assertEqual((filled["id"], filled["fill_price"]), (stop["id"], 93.0))
        self.assertEqual(self.broker.positions(), [])
        self.assertEqual(self.broker.account()["cash"], 979.0)

    def test_a_price_move_fills_a_resting_limit_buy(self):
        order = self.buy(limit=99.0)
        self.broker.set_quote("NVDA", 98.5)
        self.assertEqual(self.broker.orders("filled")[0]["id"], order["id"])
        self.assertEqual(self.broker.positions()[0]["quantity"], 3)

    def test_sell_fill_none_leaves_a_market_sell_open_and_reserving(self):
        self.buy()
        self.broker.fault("sell_fill", "none")
        sale = self.broker.place("NVDA", "sell", "market", 3)
        self.assertEqual(sale["status"], "open")
        stop = self.broker.place("NVDA", "sell", "stop", 3, stop_price=94.0, time_in_force="gtc")
        self.assertEqual(stop["status"], "rejected")
        self.broker.cancel(sale["id"])
        again = self.broker.place("NVDA", "sell", "stop", 3, stop_price=94.0, time_in_force="gtc")
        self.assertEqual(again["status"], "open")

    def test_lose_answer_keeps_the_order_and_raises_once(self):
        self.broker.fault("lose_answer", True)
        with self.assertRaises(BrokerError):
            self.buy()
        orders = self.broker.orders()
        self.assertEqual([o["status"] for o in orders], ["filled"])
        self.assertEqual(self.buy(symbol="KO", limit=50.0, quantity=1)["status"], "filled")

    def test_every_order_has_a_time(self):
        self.assertRegex(self.buy()["created_at"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}")

    def test_cancel_of_a_finished_order_raises(self):
        order = self.buy()
        with self.assertRaises(BrokerError):
            self.broker.cancel(order["id"])


class CliCase(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "tests.fake_broker", *args],
            cwd=ROOT, capture_output=True, text=True)

    def test_the_cli_runs_a_buy_and_reports_errors_as_json(self):
        with tempfile.TemporaryDirectory() as folder:
            state = str(Path(folder) / "s.json")
            made = self.run_cli("--state", state, "init", "--cash", "1000", "--quote", "NVDA=100")
            self.assertEqual(made.returncode, 0, made.stderr)
            placed = self.run_cli("--state", state, "place", "--symbol", "NVDA", "--side", "buy",
                                  "--type", "limit", "--quantity", "2", "--limit-price", "100")
            self.assertEqual(json.loads(placed.stdout)["status"], "filled")
            self.run_cli("--state", state, "fault", "reads_fail", "true")
            failed = self.run_cli("--state", state, "positions")
            self.assertEqual(failed.returncode, 1)
            self.assertIn("error", json.loads(failed.stdout))

    def test_help_names_every_command(self):
        text = self.run_cli("--help").stdout
        for word in ("account", "quote", "positions", "orders", "place", "cancel", "fault", "init"):
            self.assertIn(word, text)


if __name__ == "__main__":
    unittest.main()
