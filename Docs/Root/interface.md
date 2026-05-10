---

# 🚀 Tutorial de Instalação: nanobot-webui (Modo Desenvolvimento)

Este guia descreve como configurar o painel administrativo `nanobot-webui` localmente para desenvolvimento e testes, utilizando o gerenciador de pacotes Python `uv` e o runtime JavaScript `Bun`.

## 📌 Pré-requisitos
* **Sistema Operacional:** Linux (Ubuntu) ou WSL.
* **Ferramentas Básicas:** `git`, `curl`.
* **Python:** Instalado na sua máquina (versão compatível com o nanobot).
* **uv:** Gerenciador de pacotes Python de alta performance instalado (`curl -LsSf [https://astral.sh/uv/install.sh](https://astral.sh/uv/install.sh) | sh`).

---

## Passo 1: Clone do Repositório e Setup do Ambiente Virtual

O primeiro passo é preparar o diretório.

```bash
# 1. Clone o repositório oficial da UI
git clone https://github.com/Good0007/nanobot-webui.git

# 2. Acesse o diretório
cd nanobot-webui
```

> [!CAUTION]
> **Ambiente Virtual Integrado e Conflitos do CLI**
> Se você está executando este projeto como parte do ecossistema mestre do **Percival OS** (por exemplo, o terminal apresenta um aviso de venv ativo como `(unified-mcp-servers)` configurado na estrutura central), **Pule os passos 3 e 4 abaixo**. A inserção forçada de um novo ambiente fragmentado aqui dentro fará com que o plugin da web interface "perca" a sincronia de subcomandos Typer e o terminal emitirá o erro `No such command 'webui'` nos processos do nanobot raiz. 
> Utilize o seu ambiente que já está ativado.

```bash
# 3. Crie um ambiente virtual com o uv APENAS se você não possuir o central:
uv venv

# 4. Ative o ambiente virtual recém-criado em modo "stand-alone":
source .venv/bin/activate
```

## Passo 2: Instalação do Backend (Python/FastAPI)

Com o ambiente ativado, vamos instalar o projeto em **modo editável** (`-e`). Isso instala o FastAPI, baixa o core do `nanobot` como dependência e garante que qualquer alteração que você faça no código Python reflita no seu ambiente imediatamente.

```bash
uv pip install -e .
```

## Passo 3: Instalação do Bun (Frontend Runtime)

O backend em Python precisa servir os arquivos estáticos do React. Para compilar esses arquivos de forma ultra-rápida, o projeto utiliza o `Bun`.

```bash
# 1. Instale o Bun oficial via curl
curl -fsSL https://bun.sh/install | bash

# 2. ATENÇÃO: Recarregue o seu terminal para reconhecer o comando 'bun'
source ~/.bashrc

# Verifique se a instalação foi bem sucedida
bun --version
```

## Passo 4: Compilação do Frontend (React)

Agora vamos baixar as dependências do painel e transformá-las em arquivos HTML/CSS/JS puros.

```bash
# 1. Entre no diretório do código-fonte do frontend
cd web

# 2. Instale as dependências JavaScript/TypeScript
bun install

# 3. Compile o projeto para produção (gera a pasta dist/)
bun run build
```

## Passo 5: O Ajuste Arquitetural (Cópia do Build)

*Este é um passo crucial no modo de desenvolvimento manual.* O servidor FastAPI (`webui`) espera encontrar os arquivos estáticos compilados dentro do seu próprio pacote Python, e não na raiz de desenvolvimento do frontend. Precisamos mover os arquivos gerados para o local correto.

```bash
# 1. Volte para a raiz do repositório
cd ..

# 2. Crie o diretório de destino caso ele não exista
mkdir -p webui/web

# 3. Copie a pasta 'dist' gerada no passo anterior para dentro do pacote Python
cp -r web/dist webui/web/dist
```

## Passo 6: Executando o Servidor

Tudo pronto! Agora basta iniciar o painel administrativo. 

Se você quiser rodar apenas a interface gráfica sem iniciar o *long-polling* do Telegram (ideal para testar a UI enquanto o processo principal do bot roda em outro lugar), use a flag `--webui-only`:

```bash
nanobot webui start --webui-only
```
*(Se quiser subir a interface e o bot conectando ao Telegram ao mesmo tempo, use apenas `nanobot webui start`)*.

---

## 🔐 Primeiro Acesso

Com o servidor rodando, abra o seu navegador e acesse a interface:

* **URL:** `http://localhost:18780` (ou `[http://0.0.0.0:18780](http://0.0.0.0:18780)`)
* **Usuário Padrão:** `admin`
* **Senha Padrão:** `nanobot`

**Recomendação de Segurança:** Logo após o primeiro login, navegue até a aba **Users** e altere a sua senha imediatamente para garantir a segurança do seu centro de comando.
