# GestÃ£o de Procedimentos

API REST para gerir concursos, os seus estados e anexos. A aplicaÃ§Ã£o foi desenvolvida com FastAPI, SQLAlchemy e MySQL.

Os requisitos funcionais e não funcionais estão em [requisitos.md](requisitos.md).

## Iniciar a aplicação

Depois de clonar o repositório, siga o [guia de instalação e arranque](init.md) para instalar as dependências, configurar a ligação MySQL e iniciar o servidor.

A API fica disponível em `http://127.0.0.1:8000`. Consulte a documentação interativa em `/docs` ou o esquema OpenAPI em `/openapi.json`.

Os requisitos funcionais e não funcionais estão em [`docs/requisitos.md`](docs/requisitos.md).

## Endpoints

### Concursos

| MÃ©todo e caminho | DescriÃ§Ã£o |
| --- | --- |
| `POST /concursos` | Cria um concurso e o estado inicial. Aceita anexos iniciais. |
| `GET /concursos?limit=100&offset=0` | Lista concursos por data de publicaÃ§Ã£o descendente. Devolve `items`, `total`, `limit`, `offset`, `has_next` e `next_offset`. `limit` aceita 1â€“500. |
| `GET /concursos/{codigo_procedimento}` | Consulta um concurso pelo cÃ³digo. |
| `PUT /concursos/{codigo_procedimento}` | Atualiza tÃ­tulo, tipo de procedimento e data de publicaÃ§Ã£o. |
| `DELETE /concursos/{codigo_procedimento}` | Elimina o concurso. |
| `GET /concursos/estado?tipo_estado=Inicial` | Lista concursos pelo estado atual. |
| `GET /concursos/estados/count` | Devolve a contagem por estado atual. |

Os tipos de procedimento aceites sÃ£o `Concurso PÃºblico`, `Concurso Restrito` e `Ajuste Direto`. Se nÃ£o for enviado `codigo_procedimento`, a API gera um cÃ³digo com prefixo `CP`, `CR` ou `AD`, o ano e um nÃºmero(atÃ© 3 digÃ­tos). O cÃ³digo tambÃ©m pode ser informado pelo cliente.

Exemplo de criaÃ§Ã£o:

```json
{
  "titulo": "AquisiÃ§Ã£o de equipamento",
  "tipo_procedimento": "Concurso PÃºblico",
  "data_publicacao": "2026-11-20",
  "anexos": [
    {
      "nome_anexo": "AnÃºncio",
      "caminho_anexo": "/documentos/anuncio.pdf"
    }
  ]
}
```

O campo `codigo_procedimento` Ã© opcional. O formato da resposta da listagem Ã© paginado; cada item de `items` inclui o estado atual e os anexos do concurso.

### Estados e anexos

| MÃ©todo e caminho | DescriÃ§Ã£o |
| --- | --- |
| `POST /estado_concursos` | Regista um estado para um concurso, opcionalmente com anexos. |
| `GET /estado_concursos` | Lista os estados registados. |
| `GET /estado_concursos/{id_concurso}` | Consulta o estado mais recente de um concurso. |
| `GET /estado_concursos/{id_concurso}/historico` | Consulta o histÃ³rico pela ordem de registo. |
| `PUT /estado_concursos/{id_estado}` | Acrescenta anexos a um estado existente. Exige pelo menos um anexo. |

Os tipos de estado sÃ£o `Inicial`, `Ato PÃºblico`, `AnÃ¡lise de Propostas` e `AdjudicaÃ§Ã£o`. Cada tipo sÃ³ pode ser registado uma vez por concurso. A criaÃ§Ã£o do concurso regista automaticamente o estado `Inicial`.

`POST /estado_concursos` recebe `id_concurso` (identificador numÃ©rico), `tipo_estado`, `data_ato_publico` e `anexos`. `data_ato_publico` Ã© obrigatÃ³ria para `Ato PÃºblico` e nÃ£o pode ser enviada para os outros estados. Exemplo:

```json
{
  "id_concurso": 1,
  "tipo_estado": "Ato PÃºblico",
  "data_ato_publico": "2026-11-20T10:00:00",
  "anexos": []
}
```

Cada anexo contÃ©m `nome_anexo` (1â€“100 caracteres) e `caminho_anexo` (1â€“255 caracteres). O caminho Ã© armazenado como referÃªncia interna; a API nÃ£o carrega ficheiros. NÃ£o sÃ£o aceites URLs externas nem caminhos com travessia de diretÃ³rios (`..`).

## Respostas e erros

- `201 Created`: registo criado.
- `204 No Content`: concurso eliminado.
- `404 Not Found`: concurso ou estado nÃ£o encontrado.
- `409 Conflict`: cÃ³digo duplicado ou estado jÃ¡ registado para o concurso.
- `422 Unprocessable Entity`: dados invÃ¡lidos, referÃªncia inexistente ou valor fora dos limites.

## Testes

Execute a suÃ­te de testes com:

```bash
uv run --locked pytest -q
```

Para gerar um relatÃ³rio de cobertura:

```bash
uv run --locked pytest --cov=src/app --cov-report=term-missing
```

