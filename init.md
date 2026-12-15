# Iniciar a aplicação

Este guia descreve como preparar e iniciar a aplicação depois de clonar o repositório.

## Requisitos

- Python 3.14 ou superior
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Um servidor MySQL acessível e uma base de dados já criada

## Preparação

1. Na raiz do repositório, instale as dependências do projeto:

   ```bash
   uv sync --dev
   ```

   O `uv` cria o ambiente virtual `.venv` e instala as dependências definidas no projeto.

2. Crie o ficheiro `.env` a partir do exemplo.

   macOS, Linux ou Git Bash:

   ```bash
   cp .env.example .env
   ```

   PowerShell:

   ```powershell
   Copy-Item .env.example .env
   ```

3. Edite `.env` e configure a ligação à base de dados. A base indicada deve existir:

   ```env
   DB_URL="mysql+pymysql://utilizador:senha@localhost:3306/nome_base_dados?charset=utf8mb4"
   ```

   Substitua utilizador, senha, endereço, porta e nome da base pelos valores do seu ambiente. Não partilhe nem submeta o ficheiro `.env`.

## Arranque

Inicie o servidor de desenvolvimento:

```bash
uv run uvicorn src.app.main:app --reload
```

A API fica disponível em <http://127.0.0.1:8000>. A documentação interativa está em <http://127.0.0.1:8000/docs>. No arranque, a aplicação cria as tabelas necessárias na base de dados.

## Se ainda não tiver o uv

No Windows, instale-o com:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Para outros sistemas e opções de instalação, consulte a [documentação oficial do uv](https://docs.astral.sh/uv/getting-started/installation/).
