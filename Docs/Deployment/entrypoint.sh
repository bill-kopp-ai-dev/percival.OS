#!/bin/bash
# entrypoint.sh — Nanobot OS container startup
# Runs before supervisord to prepare volumes and export env vars.
set -e

# ── Resolve paths from env vars (with CasaOS defaults) ───────────────────────
NANOBOT_DIR="${NANOBOT_DIR:-/DATA/AppData/nanobot/.nanobot}"
WORKSPACE_DIR="${WORKSPACE_DIR:-/DATA/AppData/nanobot/workspace}"

# ── Export vars consumed by supervisord (via %(ENV_VAR)s syntax) ─────────────
export NANOBOT_CONFIG="${NANOBOT_DIR}/config.json"
export WORKSPACE_DIR="${WORKSPACE_DIR}"
export WEBUI_PORT="${WEBUI_PORT:-18780}"
export WEBUI_HOST="${WEBUI_HOST:-0.0.0.0}"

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
echo "[entrypoint] WEBUI_PORT     = ${WEBUI_PORT}"

# ── Automação de Mineração (Mempalace) ────────────────────────────────────────
INIT_FLAG="${NANOBOT_DIR}/.mempalace_initialized"

if [ ! -f "$INIT_FLAG" ]; then
    echo "[Percival OS] Primeira execução detectada. Iniciando mineração do Mempalace..."
    
    # 1. Indexação de Memórias de Conversa
    echo "Indexando memórias de conversas..."
    mempalace mine "${WORKSPACE_DIR}/memory" --mode convos || true
    
    # 2. Indexação de Documentos Gerais
    echo "Indexando documentos de usuário..."
    mempalace mine "/DATA/Documentos" || true
    
    touch "$INIT_FLAG"
    echo "[Percival OS] Mineração concluída e registrada."
else
    echo "[Percival OS] Inicialização padrão. Dados do Mempalace já indexados."
fi

# ── Hand off to supervisord (or any CMD override) ─────────────────────────────
exec "$@"
