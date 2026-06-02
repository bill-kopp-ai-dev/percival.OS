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
    "/DATA/AppData/.mempalace" \
    "/DATA/AppData/.mempalace/palace" \
    "/DATA/Documentos/Notas" \
    "/DATA/Documentos/Livros" \
    "/DATA/Documentos/Arquivos" \
    "/DATA/Downloads" \
    "/DATA/Gallery" \
    "/DATA/Media/Músicas" \
    "/DATA/Media/Rádio" \
    "/DATA/Media/Vídeos" \
    "/DATA/Media/cache_nanobot"

chmod -R 777 /DATA/AppData/.mempalace 2>/dev/null || true

echo "[entrypoint] NANOBOT_CONFIG = ${NANOBOT_CONFIG}"
echo "[entrypoint] WORKSPACE_DIR  = ${WORKSPACE_DIR}"

# ── Mempalace Mining Automation (first-run initialization) ────────────────────
INIT_FLAG="${NANOBOT_DIR}/.mempalace_initialized"

if [ ! -f "$INIT_FLAG" ]; then
    echo "[percival.OS 0.2.0] First run detected. Starting Mempalace mining..."
    echo "Indexing conversation memories..."
    mempalace mine "${WORKSPACE_DIR}/memory" --mode convos 2>/dev/null || true
    echo "Indexing user documents..."
    mempalace mine "/DATA/Documentos" 2>/dev/null || true
    touch "$INIT_FLAG"
    echo "[percival.OS 0.2.0] Mempalace mining completed and recorded."
else
    echo "[percival.OS 0.2.0] Standard initialization. Mempalace data already indexed."
fi

# ── Hand off to supervisord (or any CMD override) ─────────────────────────────
exec "$@"