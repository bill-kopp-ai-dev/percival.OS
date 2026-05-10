---
contexto: Análise de portabilidade e dockerização do Percival.OS
projeto: percival.OS_Dev
autor: Data (AI Agent)
destinatário: Bill (Lead Programmer)
data: 2026-04-06
status: Aguardando finalização da versão definitiva do app
---

# Análise de Portabilidade Docker: Percival.OS

Esta análise verifica a arquitetura atual do `percival.OS_Dev`, compostos pelos agentes `nanobot`, os servidores de ferramentas `mcp_servers` e a interface `nanobot-webui`, identificando as modificações necessárias para suportar a sua execução totalmente encapsulada, portátil e unificada através do Docker em distribuições Linux.

> [!IMPORTANT]
> A principal premissa para a dockerização bem-sucedida é que o contêiner não deve depender das pastas relativas ao usuário local (`/home/bill-kopp/...`) disponíveis no anfitrião (Host OS). A imagem do contêiner precisa comportar os executáveis em caminhos padrões isolados (como `/app`).

## 1. Topologia de Contêineres e Orquestração
Atualmente, o projeto contém dois conjuntos isolados de Docker:
- `nanobot/Dockerfile` e `docker-compose.yml`
- `nanobot-webui/Dockerfile` e `docker-compose.yml`

**Modificações Necessárias:**
- É necessária a criação de um único `docker-compose.yml` global na raiz de `percival.OS_Dev` que suba os três componentes lógicos (Gateway/Agent, MCP Servers e WebUI) de uma vez, os organizando na mesma sub-rede privada nativa do compose.
- O WebUI define acesso ao Backend via configuração de API host. Sem esse compose unificado, as redes entre serviços ficam dessincronizadas.

## 2. Dependências e Imagem dos Servidores MCP
Os `mcp_servers` são chamados estaticamente e atualmente baseiam-se em um `venv` (Virtual Environment) local e independente. O `nanobot/Dockerfile` não faz cópia desses servidores para dentro do contêiner durante seu *build*.

**Modificações Necessárias:**
- O `Dockerfile` responsável pelo ecossistema do `nanbot` precisará espelhar as pastas dos `mcp_servers` (`COPY mcp_servers /app/mcp_servers`).
- A etapa de preparação do contêiner deverá criar o `.venv` interno instalando unificadamente as dependências necessárias para os *MCP servers*, possivelmente por meio do `uv sync` ou de um agrupamento em arquivo `pyproject.toml` comum.

## 3. Parametrizações Hardcoded no Config.json (`~/.nanobot/config.json`)
O coração do problema de portabilidade reside no arquivo de configuração do sistema atual, que utiliza as referências da máquina nativa:

- `UV_PROJECT_ENVIRONMENT`: `/home/bill-kopp/Documents/percival.OS/percival.OS_Dev/.venv`
- `PYTHONPATH`: `/home/bill-kopp/Documents/percival.OS/percival.OS_Dev/mcp_servers/...`
- Caminhos para argumentos (`args`): `[..., "--directory", "/home/bill-kopp/..."]`

**Modificações Necessárias:**
- Estes caminhos precisam adotar a infraestrutura isolada do contêiner (ex: trocar para `/app/.venv` e `/app/mcp_servers/...`).
- Como a pasta `~/.nanobot` continuará a ser exposta via *Mount/Volumes* a fim de armazenar a memória, histórico e definições globais, ela precisará carregar um `config.json` genérico sem chumbos para `bill-kopp`.
- **A técnica recomendada**: Em vez do projeto ter um config.json hardcoded final na pasta do projeto, você armazena no repositório um config_template.json repleto de variáveis (ex: $DIRETORIO_MCP, $API_HOST). Quando o contêiner do cliente é iniciado, o entrypoint.sh usa uma ferramenta chamada envsubst para ler as variáveis de ambiente ativas no momento (daquele cliente logado) e as sobrepõe automaticamente construindo em questão de milissegundos o arquivo config.json verdadeiro em memória antes de ligar o serviço Python. Isso impede alterações indevidas, facilita atualizações e garante que nenhuma máquina vai bater cabeça com endereços fixados.

## 4. Bind Networking (Exposição de API)
No arquivo `~/.nanobot/config.json`:
- `api.host`: Atualmente fixado para `127.0.0.1` (localhost).

**Modificações Necessárias:**
- Quando o `nanobot` for executado na sua *sandbox* do Docker, os outros terminais Docker (como o WebUI) não estarão no mesmo "localhost". Logo, a instrução precisa prever `api.host: "0.0.0.0"` para abrir as portas para as conexões provenientes das faixas de IP da rede Docker.

## 5. Permissões de Volume e Pastas
A pasta config local mapeada via `volumes: - ~/.nanobot:/root/.nanobot` fará com que o Linux hospedeiro troque arquivos com o contêiner rodando sob o usuário `root`.

**Modificações Necessárias:**
- **A Prática Recomendada**: Rodar o contêiner em modo Non-Root (redução de privilégios). No seu docker-compose.yml, passamos as variáveis user: "1000:1000" (seu UID e GID no Linux). Assim, o agente lerá e escreverá em .nanobot agindo de forma idêntica ao usuário comum do SO. Isso preserva suas permissões impecavelmente e isola a segurança em disco da máquina hospedeira.

## 6. Início automático com a máquina (Autostart)
Não será necessário configurar serviços `systemd` cronometrados do Linux. Basta adicionar a diretriz `restart: unless-stopped` no `docker-compose.yml`. Desta forma, o daemon do Docker garantirá a inicialização automática junto com a máquina.

## 7. Atualizações automatizadas via What's Up Docker (WUD)
Para o sucesso das atualizações via WUD:
- **Zero armazenamento interno**: Todo dado gerado deve estar em *Volumes* (como a `~/.nanobot`), pois o WUD destrói o contêiner inteiro e recria um novo do zero.
- **Graceful Shutdown**: Configure o agente para lidar com o sinal de `SIGTERM` adequadamente, fechando conexões corretamente antes de parar.
- **Tags Semânticas**: Evite depender apenas da tag `latest`; use versionamento (`v1.2.3`) para controle rígido dos updates automáticos.
