# The backend: one image, two programs, one database.
#   gateway/  Node + Express, the only door in (sign-in, limits), on port 8080
#   agent/    Python + FastAPI, the Module 5 orchestrator, on 127.0.0.1:8081 (only the gateway can reach it)
#   the shop's SQLite database, inside the agent folder, fresh in every new container
# start.sh runs both and stops the container if either one stops.
#
# Build: docker build -t support-backend backend      Run: docker run --env-file backend/.env -p 4000:8080 support-backend

# Stage 1: the gateway's packages, installed with npm (the final image only needs node itself)
FROM node:24-slim AS gateway-deps
WORKDIR /gateway
COPY gateway/package.json gateway/package-lock.json ./
RUN npm ci --omit=dev

# Stage 2: Python for the agent, plus the node program copied from the official Node image
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    NODE_ENV=production

COPY --from=node:24-slim /usr/local/bin/node /usr/local/bin/node

WORKDIR /srv

# The agent's packages first: this slow layer is reused until requirements.txt changes
COPY agent/requirements.txt agent/
RUN pip install -r agent/requirements.txt

COPY agent/app agent/app
# A fresh shop in the image: every new container starts with the same 10 customers and 17 orders
RUN cd agent && python -m app.shop_db

COPY --from=gateway-deps /gateway/node_modules gateway/node_modules
COPY gateway/package.json gateway/
COPY gateway/src gateway/src
COPY start.sh .

RUN chmod +x start.sh && useradd --create-home --uid 1000 app && chown -R app /srv
USER app

EXPOSE 8080
# The gateway's /health asks the agent too, so this checks both programs
HEALTHCHECK --interval=15s --timeout=5s --start-period=60s --retries=3 \
  CMD node -e "fetch('http://127.0.0.1:8080/health').then(r => process.exit(r.ok ? 0 : 1)).catch(() => process.exit(1))"

CMD ["/srv/start.sh"]
