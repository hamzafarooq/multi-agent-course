"""Section 7's fix: another customer's order never reaches the model."""

from types import SimpleNamespace

from app.orchestrator import only_my_orders

ALICE = SimpleNamespace(state={"user_email": "alice.jones@example.com"})
GET = SimpleNamespace(name="get_order_status")


def mcp_result(order: dict) -> dict:
    # roughly what ADK hands the callback for an MCP tool result
    return {"content": [{"type": "text", "text": str(order)}], "structuredContent": order, "isError": False}


def test_keeps_her_own_order():
    order = {"order_id": 3, "customer_email": "alice.jones@example.com", "status": "SHIPPED"}
    assert only_my_orders(GET, {"order_id": 3}, ALICE, mcp_result(order)) is None


def test_replaces_bobs_order_with_an_error():
    order = {"order_id": 5, "customer_email": "bob.smith@techmail.com", "delivery_address": "88 Tech Ave, Seattle"}
    replaced = only_my_orders(GET, {"order_id": 5}, ALICE, mcp_result(order))
    assert replaced == {"error": "Order 5 isn't on this customer's account."}
    assert "Seattle" not in str(replaced) and "bob" not in str(replaced)


def test_passes_errors_through():
    error = {"error": "No order 99."}
    assert only_my_orders(GET, {"order_id": 99}, ALICE, error) is None


def test_leaves_other_tools_alone():
    other = SimpleNamespace(name="find_customer_orders")
    assert only_my_orders(other, {}, ALICE, {"anything": "bob.smith@techmail.com"}) is None
