FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

# ── System dependencies ───────────────────────────────────────────────────────
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        curl ca-certificates gnupg git bubblewrap openssh-client \
        supervisor build-essential && \
    mkdir -p /etc/apt/keyrings && \
    curl -fsSL https://deb.nodesource.com/gpgkey/nodesource-repo.gpg.key | gpg --dearmor -o /etc/apt/keyrings/nodesource.gpg && \
    echo "deb [signed-by=/etc/apt/keyrings/nodesource.gpg] https://deb.nodesource.com/node_20.x nodistro main" > /etc/apt/sources.list.d/nodesource.list && \
    apt-get update && \
    apt-get install -y --no-install-recommends nodejs && \
    npm install -g bun && \
    apt-get purge -y gnupg && \
    apt-get autoremove -y && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# ── Environment ───────────────────────────────────────────────────────────────
# UV_SYSTEM_PYTHON=1: installs to system python (no virtualenv)
# HOME=/root: ensures Path.home() in Python resolves correctly (used by nanobot for config paths)
ENV UV_SYSTEM_PYTHON=1 \
    PYTHONUNBUFFERED=1 \
    HOME=/root

# ── Stage 1: Copy full source tree ───────────────────────────────────────────
# All components must be present before install because [tool.uv.sources]
# references local paths (editable installs) that uv resolves at install time.
COPY pyproject.toml uv.lock ./
COPY nanobot/ nanobot/
COPY nanobot-webui/ nanobot-webui/
COPY mcp_servers/ mcp_servers/

# ── Build the WhatsApp/Weixin bridge ─────────────────────────────────────────
WORKDIR /app/nanobot/bridge
RUN git config --global --add url."https://github.com/".insteadOf ssh://git@github.com/ && \
    git config --global --add url."https://github.com/".insteadOf git@github.com: && \
    npm install && npm run build && npm cache clean --force

# ── Build the Frontend (WebUI) ───────────────────────────────────────────────
WORKDIR /app/nanobot-webui/web
RUN bun install && bun run build && bun pm cache rm
WORKDIR /app/nanobot-webui
RUN mkdir -p webui/web && rm -rf webui/web/dist && cp -r web/dist webui/web/dist

WORKDIR /app

# Install the entire workspace (all components + local editable packages)
# NOTE: This must run AFTER the frontend build so that the `web/dist` folder is
# packaged into the python module by setuptools.
RUN uv pip install --no-cache .

# ── Runtime directories ───────────────────────────────────────────────────────
# /DATA will be volume-mounted from CasaOS; pre-create so supervisord can start
# even without the volume (useful for dev/testing without the full mount).
RUN mkdir -p /var/log/supervisor /DATA /root/.nanobot

# ── Supervisord and entrypoint ────────────────────────────────────────────────
COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf
COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh && \
    sed -i 's/\r$//' /usr/local/bin/entrypoint.sh

# ── Ports ────────────────────────────────────────────────────────────────────
EXPOSE 18780 18790

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
# -n = nodaemon (runs supervisord in foreground as required by Docker)
CMD ["/usr/bin/supervisord", "-n", "-c", "/etc/supervisor/conf.d/supervisord.conf"]
