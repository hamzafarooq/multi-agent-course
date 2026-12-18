#!/usr/bin/env bash
# The class demo for this lab, on Mac or Linux: the orchestrator in ADK web, with Phoenix traces.
#   ./start_demo.sh            start everything and open the browser tabs
#   ./start_demo.sh --record   also rerun section 6's order 5 scene and save it (order5_run.json)
#   ./stop_demo.sh             stop everything
# Uses the Module 5 setup from ../README.md: the environment in ../.venv and your key in ../.env.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
M5="$(dirname "$HERE")"
VENV="$M5/.venv"
LOGS="$HERE/logs"
mkdir -p "$LOGS"

up() { nc -z 127.0.0.1 "$1" 2>/dev/null; }
wait_for() { for _ in $(seq 1 90); do up "$1" && return 0; sleep 1; done; echo "Port $1 didn't open. Read the logs in $LOGS"; exit 1; }
open_url() { if command -v open >/dev/null; then open "$1"; elif command -v xdg-open >/dev/null; then xdg-open "$1" >/dev/null 2>&1; else echo "Open $1"; fi; }

# 1. Your key, from the Module 5 .env (or this folder's .env)
for f in "$M5/.env" "$HERE/.env"; do [ -f "$f" ] && { set -a; . "$f"; set +a; }; done
[ -n "$OPENAI_API_KEY" ] || { echo "Put OPENAI_API_KEY in $M5/.env first (copy .env.example)."; exit 1; }
export MODEL="${MODEL:-openai/gpt-5.6-luna}"

# 2. The environment, the same way ../README.md makes it (first run only)
if [ ! -x "$VENV/bin/adk" ]; then
  echo "Setting up $VENV (first run only, a few minutes)..."
  python3.12 -m venv "$VENV"
  "$VENV/bin/pip" install -q -r "$M5/requirements.txt"
fi
PY="$VENV/bin/python"

# 3. Networks that inspect HTTPS with their own certificate (many office networks) break Python's certificate
#    check. If that happens here, tell Python to trust the computer's own certificates instead.
if ! "$PY" - <<'PYCHECK' 2>/dev/null; then
import ssl, urllib.request, urllib.error
try:
    urllib.request.urlopen("https://api.openai.com/v1/models", timeout=10)
except urllib.error.HTTPError:
    pass  # 401 without a key: the connection itself worked
PYCHECK
  echo "This network re-signs HTTPS. Installing truststore so Python trusts this computer's certificates..."
  "$VENV/bin/pip" install -q truststore
  SP="$("$PY" -c 'import site; print(site.getsitepackages()[0])')"
  printf 'try:\n    import truststore\n    truststore.inject_into_ssl()\nexcept Exception:\n    pass\n' > "$SP/sitecustomize.py"
fi

# 4. A fresh shop database: Alice, Bob, Diana and the rest, and an empty actions log
(cd "$HERE" && "$PY" shop_db.py)

# 5. Phoenix, for traces (http://localhost:6006)
if ! up 6006; then
  echo "Starting Phoenix..."
  if command -v uvx >/dev/null; then
    nohup uvx --native-tls --from arize-phoenix phoenix serve > "$LOGS/phoenix.log" 2>&1 &
    echo $! > "$LOGS/phoenix.pid"
    wait_for 6006
  else
    echo "  uvx isn't installed, so no Phoenix this time (brew install uv, or pip install uv)."
  fi
fi

# 6. The two A2A security agents (Security Judge :10002, Data Masker :10003)
if ! up 10002; then
  echo "Starting the security agents..."
  (cd "$HERE" && nohup "$PY" security_agents.py > "$LOGS/security.log" 2>&1 & echo $! > "$LOGS/security.pid")
  wait_for 10002; wait_for 10003
fi

# 7. Optional: rerun and save the order 5 scene
if [ "$1" = "--record" ]; then
  (cd "$HERE" && "$PY" record_order5.py)
fi

# 8. ADK web (http://localhost:8000) with two apps: shop_support (the bug) and shop_support_fixed (the fix)
if ! up 8000; then
  echo "Starting ADK web..."
  nohup "$VENV/bin/adk" web --port 8000 "$HERE/adk_web" > "$LOGS/adk.log" 2>&1 &
  echo $! > "$LOGS/adk.pid"
  wait_for 8000
fi

up 6006 && open_url "http://localhost:6006"
open_url "http://localhost:8000/dev-ui/?app=shop_support"
echo
echo "Ready. Signed in as ${SHOP_USER:-alice.jones@example.com}."
echo "  ADK web  http://localhost:8000   shop_support (the bug), shop_support_fixed (the fix)"
echo "  Phoenix  http://localhost:6006   project customer-support-adk"
echo "  Stop everything with ./stop_demo.sh. The class run sheet is DEMO.md."
