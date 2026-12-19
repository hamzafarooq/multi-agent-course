"""Shared test setup. No test here calls a model or the network."""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def shop(tmp_path, monkeypatch):
    """A fresh shop database in a temporary folder, used by the MCP server's tools."""
    from app import shop_db, shop_server

    db = str(tmp_path / "shop.db")
    monkeypatch.setattr(shop_db, "DB", db)
    monkeypatch.setattr(shop_server, "DB", db)
    shop_db.build()
    return shop_server
