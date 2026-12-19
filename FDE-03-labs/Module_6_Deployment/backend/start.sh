#!/bin/bash
# Runs the backend's two programs in one container: the agent service (Python) and the gateway (Node).
# Docker expects one program per container, so this script is that one program: it starts both, and if
# either stops, it stops the other and exits. Docker (or Fly) then sees the container stop and restarts it,
# instead of leaving it half-working.
set -uo pipefail

# The two programs share a key, and the gateway signs sign-in tokens with a secret. Nothing outside this
# container needs either, so if they aren't set, make fresh ones (a restart then signs everyone out, which
# is fine: conversations are kept in memory and a restart loses them anyway).
new_secret() { python -c 'import secrets; print(secrets.token_hex(32))'; }
export INTERNAL_API_KEY="${INTERNAL_API_KEY:-$(new_secret)}"
export SESSION_SECRET="${SESSION_SECRET:-$(new_secret)}"

# 1. The agent service, on 127.0.0.1: nothing outside the container can reach it
(cd /srv/agent && exec uvicorn app.main:app --host 127.0.0.1 --port 8081 --workers 1 --no-access-log) &
agent=$!

# 2. The gateway, the one door in
(cd /srv/gateway && AI_BACKEND_URL=http://127.0.0.1:8081 PORT="${PORT:-8080}" exec node src/server.js) &
gateway=$!

# When Docker or Fly asks the container to stop, pass it on to both
trap 'kill -TERM "$agent" "$gateway" 2>/dev/null' TERM INT

# Wait until either one stops, then stop the other
status=0
wait -n "$agent" "$gateway" || status=$?
kill -TERM "$agent" "$gateway" 2>/dev/null
wait
echo "{\"event\": \"stopped\", \"exit_code\": $status}"
exit "$status"
