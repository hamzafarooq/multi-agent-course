"""Who can sign in. The logins live in the shop's own database, next to the customers they belong to.

The shop's `users` table (from Module 5) lists every customer. This adds a `logins` table beside it, so
Module 5's tables stay exactly as they were. For the class, one customer gets a login: DEMO_USER_EMAIL, with
the password DEMO_PASSWORD, set when the service starts. Passwords are stored salted and hashed with scrypt,
never as text.
"""

import hashlib
import hmac
import os
import sqlite3

from app import shop_db


def _hash(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)


def set_password(email: str, password: str, db: str | None = None) -> None:
    """Give a customer a login (or a new password). The customer must already be in the shop."""
    with sqlite3.connect(db or shop_db.DB) as c:
        c.execute("CREATE TABLE IF NOT EXISTS logins (email TEXT PRIMARY KEY REFERENCES users(email), "
                  "salt BLOB NOT NULL, password_hash BLOB NOT NULL)")
        if not c.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
            raise ValueError(f"{email} is not a customer in the shop")
        salt = os.urandom(16)
        c.execute("INSERT OR REPLACE INTO logins VALUES (?, ?, ?)", (email, salt, _hash(password, salt)))


def check_password(email: str, password: str, db: str | None = None) -> dict | None:
    """{"email", "name"} if this email and password match a login, otherwise None."""
    with sqlite3.connect(db or shop_db.DB) as c:
        try:
            row = c.execute("SELECT l.salt, l.password_hash, u.full_name FROM logins l "
                            "JOIN users u ON u.email = l.email WHERE l.email = ?", (email.strip().lower(),)).fetchone()
        except sqlite3.OperationalError:  # no logins table: nobody can sign in
            row = None
    if row is None:
        _hash(password, b"\0" * 16)  # take as long as a real check, so timing doesn't reveal which emails exist
        return None
    salt, stored, name = row
    return {"email": email.strip().lower(), "name": name} if hmac.compare_digest(_hash(password, salt), stored) else None
