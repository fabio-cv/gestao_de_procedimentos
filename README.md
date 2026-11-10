# Gestão de Procedimentos

API para gerir concursos, os respetivos estados e anexos. A aplicação usa FastAPI, SQLAlchemy e MySQL.

## Requisitos

- Python 3.14 ou superior
- [uv](https://docs.astral.sh/uv/)
- Uma base de dados MySQL acessível

## Configuração e execução

1. Crie o ambiente virtual e instale as dependências:

   ```bash
   uv sync --dev
   ```

2. Copie `.env.example` para `.env` e configure `DB_URL` com os dados da sua base de dados MySQL. Exemplo:

   ```env
   DB_URL=mysql+pymysql://utilizador:senha@localhost:3306/gestao_procedimentos
   ```

3. Inicie a API:

   ```bash
   uv run uvicorn src.app.main:app --reload
   ```

A documentação interativa fica disponível em `http://127.0.0.1:8000/docs`.

## Endpoints principais

- `/concursos`: criar, listar, consultar, atualizar e eliminar concursos.
- `/concursos/estado`: filtrar concursos pelo estado atual (`tipo_estado`).
- `/estado_concursos`: criar e listar estados.
- `/estado_concursos/{id_concurso}`: consultar o estado mais recente do concurso.
- `/estado_concursos/{id_concurso}/historico`: consultar o histórico de estados.

## Testes

Execute a suíte de testes com:

```bash
uv run --locked pytest -q
```

Para gerar um relatório de cobertura:

```bash
uv run --locked pytest --cov=app --cov-report=term-missing
```
