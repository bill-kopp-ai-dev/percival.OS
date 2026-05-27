#!/bin/bash
# build_and_export.sh — Build percival.OS 0.2.0 Docker image and export to installer
# Usage: ./build_and_export.sh [--arch <arm64|amd64|all>]
#
# IMPORTANT: Não use sudo para executar este script!
# O docker deve funcionar com o usuário atual se estiver no grupo docker.
#
set -e

DIR=$(dirname "$(readlink -f "$0")")
INSTALLER_DIR="$DIR/../nanobot-installer"

ARCH_TARGET="all"
while [[ "$#" -gt 0 ]]; do
    case $1 in
        --arch) ARCH_TARGET="$2"; shift 2 ;;
        --help)
            echo "Uso: ./build_and_export.sh [--arch arm64|amd64|all]"
            echo ""
            echo "Importante: NÃO use sudo! Execute como usuário normal."
            echo "O docker deve funcionar sem sudo se o usuário estiver no grupo docker."
            exit 0
            ;;
        *) echo "Parâmetro desconhecido: $1"; exit 1 ;;
    esac
done

# ── Verificação: NÃO usar sudo ─────────────────────────────────────────────────
if [ "$EUID" -eq 0 ]; then
    echo "═══════════════════════════════════════════════════════════════════════"
    echo " ERRO: NÃO execute este script com sudo!"
    echo "═══════════════════════════════════════════════════════════════════════"
    echo ""
    echo "Este script NÃO deve ser executado como root ou com sudo."
    echo "O Docker deve ser executado com seu usuário normal."
    echo ""
    echo "Soluções possíveis:"
    echo "  1. Adicione seu usuário ao grupo docker: sudo usermod -aG docker \$USER"
    echo "  2. Ou execute sem sudo: ./build_and_export.sh"
    echo ""
    echo "Se você está no CasaOS e precisa de privilégios, execute:"
    echo "  sudo usermod -aG docker $(whoami)"
    echo "  exit  # Faça logout e login novamente para aplicar"
    echo ""
    exit 1
fi

echo ""
echo "╔═══════════════════════════════════════════════════════════════════════╗"
echo "║  percival.OS 0.2.0 - Build & Export Script                            ║"
echo "╚═══════════════════════════════════════════════════════════════════════╝"
echo ""

# ── Verifica docker ────────────────────────────────────────────────────────────
if ! command -v docker &>/dev/null; then
    echo "ERRO: Docker não está instalado."
    echo "Instale o Docker primeiro: https://docs.docker.com/engine/install/"
    exit 1
fi

# ── Verifica se usuário está no grupo docker ───────────────────────────────────
if ! groups | grep -q docker; then
    echo "AVISO: Seu usuário não está no grupo docker."
    echo "O Docker pode não funcionar corretamente."
    echo ""
    echo "Para resolver, execute (precisa de sudo uma vez):"
    echo "  sudo usermod -aG docker $(whoami)"
    echo "  # Faça logout e login novamente"
    echo ""
    echo "Continuando mesmo assim..."
fi

# ── Parse do argumento --arch ────────────────────────────────────────────────
if [[ "$ARCH_TARGET" == "--arch" ]]; then
    echo "ERRO: --arch requer um valor"
    exit 1
fi

echo "Arquitetura alvo: $ARCH_TARGET"
echo ""

# ── Setup QEMU para Cross-Compilation ─────────────────────────────────────────
echo "[+] Configurando suporte multi-arquitetura (QEMU)..."
if ! docker run --privileged --rm tonistiigi/binfmt --install all > /dev/null 2>&1; then
    echo "    [AVISO] binfmt não pôde ser configurado automaticamente."
    echo "    Docker tentará baixar a imagem se necessário."
    docker run --privileged --rm tonistiigi/binfmt --install all 2>/dev/null || true
fi

# ── Setup buildx ──────────────────────────────────────────────────────────────
echo "[+] Configurando buildx..."
if ! docker buildx inspect percival-builder > /dev/null 2>&1; then
    echo "    [-] Criando builder 'percival-builder'..."
    docker buildx create --name percival-builder --use
fi
docker buildx use percival-builder

# ── Função de build ───────────────────────────────────────────────────────────
build_arch() {
    local arch=$1
    local tag="percival-os-0.2.0:${arch}"
    local tar_file="${INSTALLER_DIR}/percival-os-${arch}.tar"

    echo ""
    echo "─────────────────────────────────────────────────────────────────────"
    echo "[+] Buildando imagem para: linux/${arch}"
    echo "    Tag: ${tag}"
    echo "    Output: ${tar_file}"
    echo "─────────────────────────────────────────────────────────────────────"

    mkdir -p "$INSTALLER_DIR"

    # Build sem cache de registry (não temos registry configurado)
    docker buildx build \
        --platform "linux/${arch}" \
        -t "${tag}" \
        --output type=docker,dest="${tar_file}" \
        --progress=plain \
        "$DIR"

    local size=$(du -h "${tar_file}" | cut -f1)
    echo ""
    echo "    [✓] Build ${arch} concluído! Tamanho: ${size}"

    # Ajusta permissões do arquivo
    chmod 644 "${tar_file}"
}

# ── Executa builds ────────────────────────────────────────────────────────────
if [[ "$ARCH_TARGET" == "arm64" || "$ARCH_TARGET" == "all" ]]; then
    build_arch "arm64"
fi

if [[ "$ARCH_TARGET" == "amd64" || "$ARCH_TARGET" == "all" ]]; then
    build_arch "amd64"
fi

# ── Resumo ────────────────────────────────────────────────────────────────────
echo ""
echo "═══════════════════════════════════════════════════════════════════════"
echo "  [✓] Build e export concluídos com sucesso!"
echo "═══════════════════════════════════════════════════════════════════════"
echo ""
echo "Arquivos gerados em: $INSTALLER_DIR"
ls -lh "$INSTALLER_DIR"/*.tar 2>/dev/null || echo "  (nenhum arquivo .tar encontrado)"
echo ""
echo "Próximos passos:"
echo "  1. Copie os arquivos .tar para o diretório nanobot-installer"
echo "  2. NoCasaOS: cd nanobot-installer && sudo bash install.sh"
echo ""
echo "Imagens maiores que 100MB podem requerer Git LFS ou transferência via pendrive."
echo ""