"""The Workflow is wired as taught, and only the fixed variant has section 7's fix. Building it touches nothing."""

import pytest

from app.orchestrator import build_workflow, only_my_orders


def name(node):
    return getattr(node, "name", None) or getattr(node, "__name__", str(node))


def support_agent(workflow):
    return next(edge[0] for edge in workflow.edges if name(edge[0]) == "support_agent")


def test_fixed_has_the_fix():
    assert support_agent(build_workflow("fixed")).after_tool_callback is only_my_orders


def test_leaky_has_the_bug():
    assert support_agent(build_workflow("leaky")).after_tool_callback is None


def test_steps_in_order():
    edges = build_workflow("fixed").edges
    assert name(edges[0][1]) == "sanitize"
    assert [name(e[0]) for e in edges[1:]] == ["security_judge", "guardrail", "support_agent"]
    assert name(edges[3][1]) == "data_masker" and name(edges[3][2]) == "finish"


def test_unknown_variant_is_refused():
    with pytest.raises(ValueError):
        build_workflow("sometimes")


def test_a_preference_is_kept_for_the_customer_not_the_conversation():
    from types import SimpleNamespace

    from app.orchestrator import SUPPORT_INSTRUCTION, SUPPORT_TOOLS, remember_preference

    ctx = SimpleNamespace(state={})
    remember_preference("Leave parcels with the neighbour at number 125.", ctx)
    remember_preference("Leave parcels with the neighbour at number 125.", ctx)  # said twice, kept once
    remember_preference("Text, don't call.", ctx)
    # "user:" state is the customer's: ADK's session service hands it to every later conversation of theirs
    assert ctx.state["user:preferences"] == "Leave parcels with the neighbour at number 125. | Text, don't call."
    assert "error" in remember_preference("   ", ctx)
    assert "{user:preferences?}" in SUPPORT_INSTRUCTION and "get_shop_policy" in SUPPORT_TOOLS


def test_conversations_belong_to_one_sign_in():
    from app.main import ChatRequest

    alice = dict(user_email="alice.jones@example.com", message="hi")
    assert ChatRequest(**alice).owner == "alice.jones@example.com"
    assert ChatRequest(**alice, signin="a1").owner != ChatRequest(**alice, signin="b2").owner
