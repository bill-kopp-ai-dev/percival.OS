# 🤖 Percival OS - Ambiente de Desenvolvimento

[![Build Status](https://img.shields.io/badge/build-active-brightgreen.svg)]()
[![Platform](https://img.shields.io/badge/platform-ARM64%20|%20AMD64-blue.svg)]()
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)]()
[![Language](https://img.shields.io/badge/language-Python-yellow.svg)]()

Repositório central para o ecossistema **Percival OS**. Este ambiente integra o agente autônomo Nanobot, uma interface Web moderna e uma rede de servidores MCP (Model Context Protocol) para expansão de capacidades.

---

## 🏗️ Estrutura da Aplicação

A arquitetura do Percival OS é modular, dividida em três pilares principais: o Agente (Core), a Interface (WebUI) e os Servidores de Habilidades (MCP).

```text
percival.OS_Dev/
├── 📂 nanobot/                # 🧠 Core do Agente Nanobot
│   ├── 📂 nanobot/            # Lógica interna, ferramentas e API
│   ├── 📂 bridge/             # Integração de protocolos de comunicação
│   └── 📄 Dockerfile          # Build específico do agente
├── 📂 nanobot-webui/          # 🎨 Interface Gráfica do Usuário
│   ├── 📂 webui/              # Frontend moderno (Vite/React ou similar)
│   └── 📄 docker-compose.yml  # Orquestração local da UI
├── 📂 mcp_servers/            # 🔌 Ecossistema de Servidores MCP
│   ├── 📂 google_workspace_mcp/ # Integração com Docs, Sheets e Calendar
│   ├── 📂 percival-deep-research/ # Busca e análise profunda na web
│   ├── 📂 percival_image_creator_mcp/ # Geração de imagens via IA
│   ├── 📂 merlin_cv_mcp/      # Visão computacional e análise de tela
│   └── ... (outros servidores especializados)
├── 📄 Dockerfile              # 🐳 Dockerfile Unificado (Produção)
├── 📄 supervisord.conf        # ⚙️ Orquestrador de processos interno
├── 📄 build_and_export.sh     # 🚀 Script de build multi-arquitetura
└── 📄 entrypoint.sh           # Inicializador do sistema
```

---

## 🛠️ Ferramentas de Build

O sistema utiliza **Docker Buildx** com suporte a **QEMU** para garantir que o Percival OS rode tanto em Raspberry Pi quanto em Servidores Cloud.

### Como Buildar para Multiarquitetura

Utilize o script `build_and_export.sh` para gerar as imagens. O script detecta automaticamente se você possui as dependências necessárias.

```bash
# Para Raspberry Pi (ARM64) - Destino principal (CasaOS)
sudo ./build_and_export.sh --arch arm64

# Para PC/Cloud (AMD64)
sudo ./build_and_export.sh --arch amd64

# Build completo para todas as plataformas
sudo ./build_and_export.sh --arch all
```

> [!TIP]
> O arquivo `.tar` gerado será exportado automaticamente para a pasta `../nanobot-installer/`, pronto para o deploy final.

---

## ⚙️ Orquestração e Inicialização

O Percival OS adota uma estratégia robusta de inicialização voltada para ambientes NAS como o CasaOS:

1. **Mineração Automática (Mempalace)**: O `entrypoint.sh` identifica o primeiro boot do contêiner e realiza automaticamente a indexação vetorial de suas memórias de conversas e documentos de usuário, garantindo uma experiência "zero-config".
2. **Processo Unificado (Percival Core)**: Através do **Supervisor**, um processo unificado (`nanobot-webui start`) é mantido ativo na porta `18780`. Este comando é responsável por levantar, simultaneamente:
   - O Agente Core (Motor de IA e memória)
   - A Interface Gráfica (WebUI)
   - O Gateway de Mensagens (Integração com WhatsApp/Telegram)

Essa arquitetura monolítica simplifica a gestão de recursos no CasaOS, enquanto o Supervisor garante a reinicialização automática em caso de falhas.

---

## 🚀 Fluxo de Desenvolvimento

1.  **Desenvolvimento**: Modifique as skills em `nanobot/` ou adicione novos servidores em `mcp_servers/`.
2.  **Teste Local**: Utilize o `docker-compose` se disponível ou execute os módulos via `uv`.
3.  **Build**: Gere a imagem final com o script de exportação.
4.  **Deploy**: Use o instalador no dispositivo de destino.

---

## 📄 Licença e Contribuição

Este projeto é parte do ecossistema Percival OS. Para diretrizes de contribuição, consulte o arquivo `CONTRIBUTING.md` dentro da pasta `nanobot/`.

