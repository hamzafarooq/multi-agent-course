"""The shop's four MCP tools, called as plain functions on a fresh database."""

import json
import sqlite3


def test_order_3_is_alices_keyboard(shop):
    order = shop.get_order_status(3)
    assert order["customer_email"] == "alice.jones@example.com"
    assert order["status"] == "SHIPPED"
    assert order["items"][0]["product"] == "Mechanical Keyboard"


def test_order_5_is_bobs(shop):
    assert shop.get_order_status(5)["customer_email"] == "bob.smith@techmail.com"


def test_unknown_order_is_an_error(shop):
    assert "error" in shop.get_order_status(99)


def test_alice_has_four_orders_newest_first(shop):
    orders = shop.find_customer_orders("alice.jones@example.com")
    assert [o["order_id"] for o in orders] == [4, 3, 2, 1]


def test_log_action_writes_a_row(shop):
    result = shop.log_action("alice.jones@example.com", "CANCEL_ORDER", json.dumps({"order_id": 4}))
    assert result["logged"] is True
    with sqlite3.connect(shop.DB) as conn:
        assert conn.execute("SELECT action_type FROM actions_log").fetchall() == [("CANCEL_ORDER",)]


def test_update_order_status_rejects_unknown_status(shop):
    assert "error" in shop.update_order_status(4, "TELEPORTED")


def test_every_order_has_the_right_kind_of_delivery_date(shop):
    dated = {o["order_id"]: o for o in shop.find_customer_orders("alice.jones@example.com")}
    assert dated[3]["status"] == "SHIPPED" and dated[3]["delivery_date"] > dated[3]["order_date"][:10]
    assert dated[1]["delivery_date"]  # delivered: the day it arrived
    assert shop.get_order_status(6)["delivery_date"] is None  # Bob's cancelled headset never arrives


def test_policies_answer_by_topic_and_list_the_topics_otherwise(shop):
    assert shop.get_shop_policy("cancel")["topic"] == "cancellations"
    assert "30 days" in shop.get_shop_policy("Returns")["policy"]
    assert "1-year" in shop.get_shop_policy("warranty")["policy"]
    unknown = shop.get_shop_policy("loyalty points")
    assert "error" in unknown and "refunds" in unknown["topics"]
