#!/bin/bash
# entrypoint.sh — percival.OS 0.2.0 container startup
# nanobot 0.2.0 includes native WebUI (no separate webui module needed)
set -e

# ── Resolve paths from env vars (with CasaOS defaults) ───────────────────────
NANOBOT_DIR="${NANOBOT_DIR:-/DATA/AppData/nanobot/.nanobot}"
WORKSPACE_DIR="${WORKSPACE_DIR:-/DATA/AppData/nanobot/workspace}"

# ── Export vars consumed by supervisord (via %(ENV_VAR)s syntax) ─────────────
export NANOBOT_CONFIG="${NANOBOT_DIR}/config.json"
export WORKSPACE_DIR="${WORKSPACE_DIR}"
export TZ="${TZ:-UTC}"

# ── Create directory structure if volumes are freshly mounted ─────────────────
echo "[entrypoint] Ensuring directory structure under ${NANOBOT_DIR}..."
mkdir -p \
    "${NANOBOT_DIR}" \
    "${NANOBOT_DIR}/history" \
    "${NANOBOT_DIR}/cron" \
    "${NANOBOT_DIR}/weixin" \
    "${WORKSPACE_DIR}" \
    "${WORKSPACE_DIR}/cron" \
    "/DATA/AppData/.collective-memory" \
    "/DATA/Documentos/Notas" \
    "/DATA/Documentos/Livros" \
    "/DATA/Documentos/Arquivos" \
    "/DATA/Downloads" \
    "/DATA/Gallery" \
    "/DATA/Media/Músicas" \
    "/DATA/Media/Rádio" \
    "/DATA/Media/Vídeos" \
    "/DATA/Media/cache_nanobot"

echo "[entrypoint] NANOBOT_CONFIG = ${NANOBOT_CONFIG}"
echo "[entrypoint] WORKSPACE_DIR  = ${WORKSPACE_DIR}"

# ── NOTE: o pacote `mempalace` foi DEPRECADO em favor de ──────────────────────
# `percival-collective-memory` (stub ainda não refatorado). Por isso este
# entrypoint não roda mais `mempalace mine` no primeiro start — quando o
# novo MCP existir, mover a lógica de mining/indexação para o entrypoint do
# próprio MCP (responsabilidade do pacote, não do orquestrador). A flag
# INIT_FLAG (`.collective-memory_initialized`) é reservada para uso futuro
# e por enquanto não é tocada aqui.

# ── Hand off to supervisord (or any CMD override) ─────────────────────────────
exec "$@"
