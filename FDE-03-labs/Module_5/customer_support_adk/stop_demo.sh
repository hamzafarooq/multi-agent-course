#!/usr/bin/env bash
# Stop what start_demo.sh started: ADK web, the security agents and Phoenix.
HERE="$(cd "$(dirname "$0")" && pwd)"
for name in adk security phoenix; do
  f="$HERE/logs/$name.pid"
  [ -f "$f" ] && kill "$(cat "$f")" 2>/dev/null && echo "stopped $name"
  rm -f "$f"
done
# Anything still on the demo's ports, such as a copy started by hand
for port in 8000 10002 10003 6006; do
  pids="$(lsof -ti tcp:$port -sTCP:LISTEN 2>/dev/null)"
  [ -n "$pids" ] && kill $pids 2>/dev/null && echo "freed port $port"
done
exit 0
