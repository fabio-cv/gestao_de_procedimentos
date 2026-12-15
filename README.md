# Gestão de Procedimentos

API REST para gerir concursos, os seus estados e anexos. A aplicação foi desenvolvida com FastAPI, SQLAlchemy e MySQL.

## Requisitos

- Python 3.14 ou superior
- [uv](https://docs.astral.sh/uv/)
- Uma base de dados MySQL acessível. A base indicada em `DB_URL` deve existir.

## Configuração e execução

1. Instale as dependências, incluindo as de desenvolvimento:

   ```bash
   uv sync --dev
   ```

2. Copie `.env.example` para `.env` e configure a ligação à base de dados:

   ```env
   DB_URL="mysql+pymysql://utilizador:senha@localhost:3306/nome_base_dados?charset=utf8mb4"
   ```

   No arranque, a aplicação verifica e cria as tabelas necessárias.

3. Inicie o servidor de desenvolvimento:

   ```bash
   uv run uvicorn src.app.main:app --reload
   ```

A API fica disponível em `http://127.0.0.1:8000`. Consulte a documentação interativa em `/docs` ou o esquema OpenAPI em `/openapi.json`.

Os requisitos funcionais e não funcionais estão em [`docs/requisitos.md`](docs/requisitos.md).

## Endpoints

### Concursos

| Método e caminho | Descrição |
| --- | --- |
| `POST /concursos` | Cria um concurso e o estado inicial. Aceita anexos iniciais. |
| `GET /concursos?limit=100&offset=0` | Lista concursos por data de publicação descendente. Devolve `items`, `total`, `limit`, `offset`, `has_next` e `next_offset`. `limit` aceita 1–500. |
| `GET /concursos/{codigo_procedimento}` | Consulta um concurso pelo código. |
| `PUT /concursos/{codigo_procedimento}` | Atualiza título, tipo de procedimento e data de publicação. |
| `DELETE /concursos/{codigo_procedimento}` | Elimina o concurso. |
| `GET /concursos/estado?tipo_estado=Inicial` | Lista concursos pelo estado atual. |
| `GET /concursos/estados/count` | Devolve a contagem por estado atual. |

Os tipos de procedimento aceites são `Concurso Público`, `Concurso Restrito` e `Ajuste Direto`. Se não for enviado `codigo_procedimento`, a API gera um código com prefixo `CP`, `CR` ou `AD`, o ano e um número(até 3 digítos). O código também pode ser informado pelo cliente.

Exemplo de criação:

```json
{
  "titulo": "Aquisição de equipamento",
  "tipo_procedimento": "Concurso Público",
  "data_publicacao": "2026-11-20",
  "anexos": [
    {
      "nome_anexo": "Anúncio",
      "caminho_anexo": "/documentos/anuncio.pdf"
    }
  ]
}
```

O campo `codigo_procedimento` é opcional. O formato da resposta da listagem é paginado; cada item de `items` inclui o estado atual e os anexos do concurso.

### Estados e anexos

| Método e caminho | Descrição |
| --- | --- |
| `POST /estado_concursos` | Regista um estado para um concurso, opcionalmente com anexos. |
| `GET /estado_concursos` | Lista os estados registados. |
| `GET /estado_concursos/{id_concurso}` | Consulta o estado mais recente de um concurso. |
| `GET /estado_concursos/{id_concurso}/historico` | Consulta o histórico pela ordem de registo. |
| `PUT /estado_concursos/{id_estado}` | Acrescenta anexos a um estado existente. Exige pelo menos um anexo. |

Os tipos de estado são `Inicial`, `Ato Público`, `Análise de Propostas` e `Adjudicação`. Cada tipo só pode ser registado uma vez por concurso. A criação do concurso regista automaticamente o estado `Inicial`.

`POST /estado_concursos` recebe `id_concurso` (identificador numérico), `tipo_estado`, `data_ato_publico` e `anexos`. `data_ato_publico` é obrigatória para `Ato Público` e não pode ser enviada para os outros estados. Exemplo:

```json
{
  "id_concurso": 1,
  "tipo_estado": "Ato Público",
  "data_ato_publico": "2026-11-20T10:00:00",
  "anexos": []
}
```

Cada anexo contém `nome_anexo` (1–100 caracteres) e `caminho_anexo` (1–255 caracteres). O caminho é armazenado como referência interna; a API não carrega ficheiros. Não são aceites URLs externas nem caminhos com travessia de diretórios (`..`).

## Respostas e erros

- `201 Created`: registo criado.
- `204 No Content`: concurso eliminado.
- `404 Not Found`: concurso ou estado não encontrado.
- `409 Conflict`: código duplicado ou estado já registado para o concurso.
- `422 Unprocessable Entity`: dados inválidos, referência inexistente ou valor fora dos limites.

## Testes

Execute a suíte de testes com:

```bash
uv run --locked pytest -q
```

Para gerar um relatório de cobertura:

```bash
uv run --locked pytest --cov=src/app --cov-report=term-missing
```
