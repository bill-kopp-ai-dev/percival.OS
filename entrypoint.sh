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

# ── Create directory structure that is NOT covered by a bind-mount subpath ───
# Critério de design (refatoração 2026-07-19):
#   - Bind-mounts no compose + install -d no 20-deploy.sh cuidam dos paths
#     persistentes (percivalDocs / percivalMidias / percivalDownloads /
#     percivalNotes, .collective-memory, o workspace do nanobot). Esses paths
#     JÁ existem quando este entrypoint roda (20-deploy.sh criou com UID:GID
#     1000:1000 antes do compose up). Nada a fazer aqui para eles.
#   - As subpastas ABAIXO NÃO são alvo de bind-mount subpath — o agente
#     popula em runtime e o conteúdo fica no host via bind-mount do path
#     PAI (nanobot/.nanobot/) — então a criação aqui é correta e necessária.
#   - WORKSPACE_DIR e workspace/memory/ NÃO são criados aqui — o 20-deploy.sh
#     criou /opt/percival/data/AppData/nanobot/workspace, e o MemoryStore do
#     nanobot cria workspace/memory/ no 1º boot (memory.py:54). Removeram-se
#     as chamadas de mkdir correspondentes aqui para não tocar o path em
#     runtime (que poderia bagunçar o dono caso USER Stage 2 mudasse).
#   - Não recriamos mais as pastas legadas /DATA/Documentos /Downloads
#     /Gallery /Media (alguns vinham do fork CasaOS). Elas não tinham
#     bind-mount no compose, então o conteúdo vivia apenas na camada
#     overlay do container e SUMIA em rebuild.
echo "[entrypoint] Ensuring directory structure under ${NANOBOT_DIR}..."
mkdir -p \
    "${NANOBOT_DIR}/history" \
    "${NANOBOT_DIR}/cron" \
    "${NANOBOT_DIR}/weixin"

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
