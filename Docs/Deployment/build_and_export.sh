#!/bin/bash
# build_and_export.sh — Builda a imagem Docker e a exporta para o nanobot-installer
# Uso: ./build_and_export.sh [--arch <arm64|amd64|all>]
set -e

DIR=$(dirname "$(readlink -f "$0")")
INSTALLER_DIR="$DIR/../nanobot-installer"

# Processar argumentos
ARCH_TARGET="all" # Default: build para ambas as arquiteturas
while [[ "$#" -gt 0 ]]; do
    case $1 in
        --arch) ARCH_TARGET="$2"; shift ;;
        *) echo "Parâmetro desconhecido: $1"; exit 1 ;;
    esac
    shift
done

echo "[+] Iniciando processo de build da imagem Nanobot OS..."

# 1. Setup QEMU para Cross-Compilation se necessário
echo "  [-] Verificando suporte a multi-arquitetura (QEMU)..."
if ! docker run --privileged --rm tonistiigi/binfmt --install all > /dev/null 2>&1; then
    echo "      [AVISO] tonistiigi/binfmt não conseguiu rodar imediatamente."
    echo "      O docker tentará realizar pull da imagem se ela não existir localmente."
    docker run --privileged --rm tonistiigi/binfmt --install all
fi

# Cria um builder do buildx se não existir
if ! docker buildx inspect nanobot-builder > /dev/null 2>&1; then
    docker buildx create --name nanobot-builder --use
fi
docker buildx use nanobot-builder

# Função de build
build_arch() {
    local arch=$1
    local tag="nanobot-os:${arch}"
    local tar_file="${INSTALLER_DIR}/nanobot-os-${arch}.tar"
    
    echo "  [-] Buildando imagem: ${tag} (Platform: linux/${arch})"
    
    mkdir -p "$INSTALLER_DIR"
    
    # O buildx exportará diretamente a imagem para um tar do tipo docker
    docker buildx build \
        --platform "linux/${arch}" \
        -t "${tag}" \
        --output type=docker,dest="${tar_file}" \
        "$DIR"
    
    local size=$(du -h "${tar_file}" | cut -f1)
    echo "  [✓] Exportação (${arch}) concluída! Tamanho final: ${size}"
    
    # 3. Ajusta permissões se rodando com sudo
    if [ -n "$SUDO_USER" ]; then
        chown -R "$SUDO_USER:$SUDO_USER" "${INSTALLER_DIR}"
        chmod 644 "${tar_file}"
    fi
}

# 2. Executa os builds
if [[ "$ARCH_TARGET" == "arm64" || "$ARCH_TARGET" == "all" ]]; then
    build_arch "arm64"
fi

if [[ "$ARCH_TARGET" == "amd64" || "$ARCH_TARGET" == "all" ]]; then
    build_arch "amd64"
fi

echo ""
echo "[✓] Processo de build e exportação finalizado com sucesso!"
echo "Atenção: Imagens maiores que 100MB exigem Git LFS ou transferência via pendrive."
