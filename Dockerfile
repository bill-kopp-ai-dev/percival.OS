FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

# ── System dependencies ───────────────────────────────────────────────────────
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        curl ca-certificates gnupg git bubblewrap openssh-client \
        supervisor build-essential tzdata && \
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
ENV PYTHONUNBUFFERED=1 \
    HOME=/root

# ── Stage 1: Copy full source tree ───────────────────────────────────────────
COPY pyproject.toml uv.lock ./
COPY nanobot/ nanobot/
COPY mcp_servers/ mcp_servers/

# ── Build the WebUI ──────────────────────────────────────────────────────────
WORKDIR /app/nanobot/webui
RUN bun install && bun run build

# ── Build the WhatsApp/Weixin bridge ─────────────────────────────────────────
WORKDIR /app/nanobot/bridge
RUN git config --global --add url."https://github.com/".insteadOf ssh://git@github.com/ && \
    git config --global --add url."https://github.com/".insteadOf git@github.com: && \
    npm install && npm run build && npm cache clean --force

WORKDIR /app

# ── Install the entire workspace into /app/.venv ─────────────────────────────
# uv sync creates /app/.venv with all dependencies from pyproject.toml + uv.lock,
# including MCP servers referenced in [tool.uv.sources].
# This aligns with UV_PROJECT_ENVIRONMENT=/app/.venv set in every MCP server config.
RUN uv sync --frozen --no-dev --no-cache

# ── Make nanobot CLI available system-wide ────────────────────────────────────
# Apenas `nanobot` é exposto via /usr/local/bin. O antigo `mempalace` foi
# DEPRECADO em favor de `percival-collective-memory` — o symlink
# correspondente será adicionado quando o pacote for refatorado em
# mcp_servers/percival-collective-memory/.
RUN ln -sf /app/.venv/bin/nanobot /usr/local/bin/nanobot

# ── Runtime directories ───────────────────────────────────────────────────────
RUN mkdir -p /var/log/supervisor /DATA /root/.nanobot

# ── Supervisord and entrypoint ────────────────────────────────────────────────
COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf
COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh && \
    sed -i 's/\r$//' /usr/local/bin/entrypoint.sh

# ── Ports ────────────────────────────────────────────────────────────────────
EXPOSE 8765 18780 18790

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["/usr/bin/supervisord", "-n", "-c", "/etc/supervisor/conf.d/supervisord.conf"]