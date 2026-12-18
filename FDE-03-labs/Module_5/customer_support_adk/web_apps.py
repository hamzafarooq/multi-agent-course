"""The orchestrator from customer_support_adk.py, for `adk web`.

Loads the lab once, up to the end of section 4 (the Workflow), without its demo calls, and builds two versions:

  leaky_root  the orchestrator as taught: get_order_status returns any order to anyone who asks (the order 5 bug)
  fixed_root  the same with section 7's fix: an after_tool_callback drops any order that isn't the signed-in
              customer's, before the model sees it

Both start with sign_in, because adk web opens sessions with empty state and the support agent's instruction reads
{user_email} from it. Choose the customer with SHOP_USER (default alice.jones@example.com).
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_USER = os.environ.get("SHOP_USER", "alice.jones@example.com")

src = open(os.path.join(HERE, "customer_support_adk.py"), encoding="utf-8").read().split("# # **5. Memory")[0]
src = re.sub(r"^_ = go\(ask\(.*$", "", src, flags=re.M)
src = re.sub(r"^for remote, text in \[.*?^    _ = go\(ask\(Workflow.*?$", "", src, flags=re.M | re.S)
src = re.sub(r"^go\(list_tools\(\)\)$", "", src, flags=re.M)
lab = {"__file__": os.path.join(HERE, "customer_support_adk.py"), "__name__": "lab"}
exec(compile(src, "customer_support_adk.py", "exec"), lab)

from google.adk import Event, Workflow  # noqa: E402


def sign_in(ctx, node_input):
    """Sign the conversation in as the demo customer, unless the session already says who it is."""
    ctx.state.setdefault("user_email", DEFAULT_USER)
    return Event(output=node_input)


def only_my_orders(tool, args, tool_context, tool_response):
    """Section 7's solution: runs after every tool call, before the model sees the result."""
    if tool.name != "get_order_status":
        return None
    text = json.dumps(tool_response, default=str)
    if tool_context.state["user_email"] in text or '"error"' in text:
        return None
    return {"error": f"Order {args.get('order_id')} isn't on this customer's account."}


def orchestrator(agent):
    return Workflow(
        name="support_orchestrator",
        edges=[
            ("START", sign_in, lab["sanitize"], {"ok": lab["judge"], "blocked": lab["refuse"]}),
            (lab["judge"], lab["after_judge"], {"ok": lab["guardrail"], "blocked": lab["refuse"]}),
            (lab["guardrail"], lab["after_guardrail"], {"ok": agent, "blocked": lab["refuse"]}),
            (agent, lab["masker"], lab["finish"]),
        ],
    )


leaky_root = orchestrator(lab["support_agent"])
fixed_root = orchestrator(lab["support_agent"].clone(update={"after_tool_callback": only_my_orders}))
