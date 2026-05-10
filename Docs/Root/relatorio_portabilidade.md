# Relatório de Portabilidade: Projeto Percival.OS & Nanobot

Este documento sumariza as refatorações realizadas no ecossistema Percival.OS e no agente Nanobot para eliminar caminhos hardcoded e preparar o projeto para uma maior portabilidade entre diferentes usuários e sistemas operacionais Linux.

## 1. Alterações Realizadas

Ao longo desta bateria de manutenções estruturais, foram identificadas diversas instâncias em que o usuário antigo do sistema (`bill-kopp`) estava consolidado nos arquivos de configuração, código base e áreas de armazenamento do agente. Foram implementadas as seguintes correções:

### 1.1 Código e Servidores MCP (percival.OS_Dev)
- **Caminhos Dinâmicos em Código**:
  - `mcp_servers/percival_image_creator_mcp/tools/image_generation_tools.py`: A constante `DEFAULT_OUTPUT_DIRECTORY` passou a utilizar `"~/Pictures"` ao invés de um caminho absoluto do usuário logado.
  - `mcp_servers/percival_image_creator_mcp/utils/nanobot_profile.py`: Substituição análoga do path de saída, adequando as preferências de diretório.
- **Configurações Sandbox**: 
  - O arquivo `config_ex.json` teve as propriedades estritas de permissão de pasta (ex: `PERCIVAL_VISION_MCP_ALLOWED_ROOTS`) corrigidas de `/home/bill-kopp/...` para o diretório atual em `/home/bill-bot/...`.
- **Documentação Padronizada**:
  - Toda a literatura em `mcp_servers/*/README.md` foi revista, mapeando todos os exemplos de instalação (`export UV_PROJECT_ENVIRONMENT=...`) e comandos para diretórios portáveis iniciados por `~/`.

### 1.2 Área de Configuração Local e Skills (~/.nanobot)
- **Refatoramento de Instruções (SKILL.md)**:
  - Skills do agente (Video Search, Music Search, Book Search, etc.) que delimitavam diretórios estritos (ex: `/home/bill-kopp/Radio`) foram modificados para usar representações agnósticas (ex: `~/Documentos/Radio/`).
  - Compatibilização ao formato XDG (PT-BR): `Music` foi alterado para `~/Músicas`, `Videos` para `~/Vídeos`.
- **Scripts em Python**:
  - Em aplicações como `organize_music.py`, a variável estática `BASE_PATH` foi substituída pelo método `os.path.expanduser("~/Músicas")` tornando-a independente da raiz `/home/username`.
- **Limpeza de Base de Memória**:
  - Para mitigar alucinações onde o LLM tenta revisitar antigas sessões, o histórico (`HISTORY.md`) e os logs de sessões passadas (`workspace/sessions/*.jsonl`) foram higienizados via scripts do sistema (`sed`) para trocar legados absolutos por flexíveis. 
  - As notas pessoais do agente em `.nanobot/personal_notes/` também tiveram caminhos de arquivos absolutos varridos e consertados.

---

## 2. Sugestões de Estratégias Futuras (Best Practices)

Tendo a base existente agora higienizada, as etapas seguintes devem concentrar em arquiteturas sistemáticas que impeçam a re-inserção destes problemas. Seguem sugestões recomendadas para os mantenedores:

### Estratégia A: Conformidade ao "XDG Base Directory Specification"
Ao invés de operar em áreas arbitrárias como o diretório home cru (`~/.nanobot` ou `~/Pictures`), a estrutura deveria mapear padrões que todos os modernos ambientes Linux seguem:
- **Configs**: `~/.config/nanobot/`
- **Dados persistentes**: `~/.local/share/nanobot/`
- **Cache**: `~/.cache/nanobot/`

**Vantagem**: Reduz interações conflituosas com permissões da Home. As ferramentas de segurança compreendem as localizações XDG naturalmente.

### Estratégia B: Injeção de Caminhos via Variáveis de Ambiente (ENV)
Para arquivos cruciais de código e MCP Servers, todas as referências residuais de "onde salvar arquivos" devem ser transformadas em constantes puxadas de variáveis de ambiente do SO:
```python
# Utilizar Python pathlib
from pathlib import Path
import os

# Resolução de Fallback
DOWNLOAD_DIR = Path(os.getenv("NANOBOT_DOWNLOAD_DIR", Path.home() / "Downloads"))
```
Desta forma, contêineres Docker, rodadas de testes CI, ou computadores de múltiplos usuários podem sobrescrever a pasta temporária na linha de instrução da sua inicialização.

### Estratégia C: Detectando Namespaces de Idioma em SO 
Um dos obstáculos enfrentados foi a transição entre pastas como `Music/` para `Músicas/` e `Documents/` para `Documentos/`. Para um desenvolvimento mais avançado e 100% agnóstico e internacional:
1. Usar integração com as variáveis unificadas (através de comandos XDG, ex:`xdg-user-dir DOCUMENTS` ou bibliotecas python integradas). 

### Estratégia D: Templates vs Arquivos Concretos
Instruções longas ou arquivos de configuração compartilhados deveriam existir no repositório como arquivos .template (ex: `config.json.template`). Um script de bootstrapper na instalação `make install` ou `uv run preflight` deveria instanciar o documento preenchendo o nome de usuário local via template engines (como Jinja2) ou `envsubst` antes da sua ativação. Isso impede acidentes de commit em diretórios privados de um desenvolvedor para branch pública.
