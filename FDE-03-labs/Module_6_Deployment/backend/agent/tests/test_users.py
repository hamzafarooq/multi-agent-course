"""The class's login: stored hashed, checked in constant time, and only for customers who exist."""

import sqlite3

import pytest
from fastapi.testclient import TestClient

from app import main, settings, shop_db, users

ALICE = "alice.jones@example.com"
KEY = "test-internal-key"


@pytest.fixture
def db(shop):  # shop: a fresh shop database in a temporary folder (conftest.py)
    users.set_password(ALICE, "right-password")
    return shop_db.DB


def test_the_right_password_signs_in(db):
    assert users.check_password(ALICE, "right-password") == {"email": ALICE, "name": "Alice Jones"}
    assert users.check_password(" Alice.Jones@Example.com ", "right-password")["email"] == ALICE


def test_a_wrong_password_or_another_customer_does_not(db):
    assert users.check_password(ALICE, "wrong") is None
    assert users.check_password("bob.smith@techmail.com", "right-password") is None  # Bob is a customer, with no login
    assert users.check_password("mallory@evil.example", "right-password") is None


def test_the_password_is_not_stored_as_text(db):
    with sqlite3.connect(db) as c:
        salt, stored = c.execute("SELECT salt, password_hash FROM logins WHERE email = ?", (ALICE,)).fetchone()
    assert b"right-password" not in stored and len(salt) == 16


def test_only_shop_customers_can_get_a_login(shop):
    with pytest.raises(ValueError):
        users.set_password("mallory@evil.example", "x")


def test_module_5s_tables_are_unchanged(db):
    with sqlite3.connect(db) as c:
        cols = [r[1] for r in c.execute("PRAGMA table_info(users)")]
    assert cols == ["email", "full_name", "is_premium", "items_purchased"]


def test_the_login_endpoint(db, monkeypatch):
    monkeypatch.setattr(settings, "INTERNAL_API_KEY", KEY)
    with TestClient(main.create_app(runner=object())) as c:
        post = lambda body, key=KEY: c.post("/v1/auth/login", json=body, headers={"X-Internal-Key": key})  # noqa: E731
        assert post({"email": ALICE, "password": "right-password"}).json() == {"email": ALICE, "name": "Alice Jones"}
        assert post({"email": ALICE, "password": "wrong"}).status_code == 401
        assert post({"email": ALICE, "password": "right-password"}, key="nope").status_code == 401
