# Gestão de Procedimentos

API para gerir concursos, os respetivos estados e anexos. A aplicação usa FastAPI, SQLAlchemy e MySQL.

## Requisitos

- Python 3.14 ou superior
- [uv](https://docs.astral.sh/uv/)
- Uma base de dados MySQL acessível

## Configuração e execução

1. Instale as dependências:

   ```bash
   uv sync --dev
   ```

2. Crie um ficheiro `.env` na raiz do projeto e configure `DB_URL` com os dados da base de dados. Exemplo:

   ```env
   DB_URL=mysql+pymysql://utilizador:senha@localhost:3306/nome_base_dados
   ```

   A base de dados indicada deve existir. Ao iniciar, a aplicação verifica e cria as tabelas necessárias.

3. Inicie a API:

   ```bash
   uv run uvicorn src.app.main:app --reload
   ```

A documentação interativa fica disponível em `http://127.0.0.1:8000/docs`.

## API

### Concursos

- `POST /concursos`: cria um concurso e regista automaticamente o estado `Inicial`. Pode receber anexos iniciais.
- `GET /concursos`: lista os concursos.
- `GET /concursos/{codigo_procedimento}`: consulta um concurso pelo código.
- `PUT /concursos/{codigo_procedimento}`: atualiza o título, o tipo de procedimento e a data de publicação.
- `DELETE /concursos/{codigo_procedimento}`: elimina um concurso.
- `GET /concursos/estado?tipo_estado=...`: lista concursos cujo estado atual corresponde ao filtro.
- `GET /concursos/estados/count`: devolve a contagem de concursos por estado atual (`inicial`, `atoPublico`, `analisePropostas`, `adjudicacao`).

Tipos de procedimento aceites: `Concurso Público`, `Concurso Restrito` e `Ajuste Direto`.

### Estados e anexos

- `POST /estado_concursos`: regista um estado para um concurso, podendo incluir anexos.
- `GET /estado_concursos`: lista os estados registados.
- `GET /estado_concursos/{id_concurso}`: consulta o estado mais recente de um concurso.
- `GET /estado_concursos/{id_concurso}/historico`: consulta o histórico por ordem de registo.
- `PUT /estado_concursos/{id_estado}`: acrescenta anexos a um estado. A lista `anexos` não pode estar vazia.

Tipos de estado aceites: `Inicial`, `Ato Público`, `Análise de Propostas` e `Adjudicação`. Cada tipo de estado só pode ser registado uma vez por concurso. `data_ato_publico` é obrigatória para `Ato Público` e não deve ser enviada para os restantes estados.

Um anexo contém `nome_anexo` (até 100 caracteres) e `caminho_anexo` (até 255 caracteres). A API guarda o caminho informado; o ficheiro não é carregado pela API.

## Testes

Execute a suíte de testes com:

```bash
uv run --locked pytest -q
```

Para gerar um relatório de cobertura:

```bash
uv run --locked pytest --cov=app --cov-report=term-missing
```
