"""Many customers at once: how long do answers take, and does anything break? Python's standard library only.

    python scripts/load_test.py --url http://localhost:4000 --password <the class password> --users 30

Everyone signs in as the class account, like a real class does.

Each user signs in (as one of the four demo customers) and asks "What is the status of order 3?" once, all at the
same time. About 5 model calls per user: 20 users is about 100 calls, a few cents.
Reports the median (p50) and slowest-5% (p95) times and every error by its code.
"""

import argparse
import collections
import concurrent.futures
import json
import os
import statistics
import time
import urllib.error
import urllib.request



def post(url, body, token=None):
    headers = {"Content-Type": "application/json", **({"Authorization": f"Bearer {token}"} if token else {})}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")
    except OSError as e:
        return 0, {"error": type(e).__name__}


def one_user(url, email, password):
    _, login = post(f"{url}/api/login", {"email": email, "password": password})
    start = time.monotonic()
    status, body = post(f"{url}/api/chat/once", {"message": "What is the status of order 3?"}, login.get("token"))
    return status, body.get("error"), time.monotonic() - start


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--url", required=True)
    p.add_argument("--email", default="alice.jones@example.com")
    p.add_argument("--password", default=os.environ.get("DEMO_PASSWORD"), required=not os.environ.get("DEMO_PASSWORD"))
    p.add_argument("--users", type=int, default=20)
    a = p.parse_args()
    url = a.url.rstrip("/")

    started = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.users) as pool:
        results = list(pool.map(lambda i: one_user(url, a.email, a.password), range(a.users)))
    wall = time.monotonic() - started

    ok = sorted(t for s, _, t in results if s == 200)
    errors = collections.Counter(f"{s} {e}" for s, e, _ in results if s != 200)
    print(f"{a.users} users at once, {wall:.1f}s from first to last")
    print(f"answered: {len(ok)}/{a.users}")
    if ok:
        p95 = ok[min(len(ok) - 1, int(round(0.95 * (len(ok) - 1))))]
        print(f"p50 {statistics.median(ok):.1f}s   p95 {p95:.1f}s   slowest {ok[-1]:.1f}s")
    for err, n in errors.most_common():
        print(f"error {err}: {n}")


if __name__ == "__main__":
    main()
