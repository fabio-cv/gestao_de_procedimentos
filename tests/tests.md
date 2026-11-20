# Testes do projeto

## Execução registada

Comando utilizado:

```bash
uv run --locked pytest -q
```


Para executar novamente a suíte a partir da raiz do projeto, use o comando acima. Para gerar um relatório de cobertura no terminal:

```bash
uv run --locked pytest --cov=src/app --cov-report=term-missing
```

## Testes documentados

| Ficheiro | O que verifica |
| --- | --- |
| `tests/test_criacao_concurso.py` | Criação de concursos com e sem anexos; criação do estado inicial; código duplicado; respostas para concursos inexistentes; atualização sem alterar o histórico; eliminação e remoção dos registos relacionados. |
| `tests/test_estados_concurso.py` | Prevenção de estados duplicados; referências a concursos inexistentes; regras de `data_ato_publico`; adição de anexos; consulta do estado mais recente e do histórico; filtro pelo estado atual; concurso sem estados. |
| `tests/test_validacao_modelos.py` | Limites e campos obrigatórios; validação de anexos e caminhos; rejeição de URLs externas e travessia de diretórios; valores inválidos para enumerações e datas. |
| `tests/test_erros_base_dados.py` | Conversão de erros de unicidade, chaves estrangeiras e valores demasiado longos em respostas HTTP. |
| `tests/test_contratos_endpoints.py` | Resposta vazia da listagem paginada; metadados, ordem e limites da paginação; códigos gerados para cada tipo de procedimento; contagem por estado atual e valores zero; listas vazias e respostas para estados ou concursos inexistentes. |

## Configuração dos testes

O `tests/conftest.py` configura `DB_URL` para SQLite em memória antes de importar a aplicação. Cada teste que usa o cliente HTTP recebe uma base isolada; as chaves estrangeiras do SQLite são ativadas. Assim, os testes não usam a base MySQL definida para a execução normal da aplicação.

## Limitações

- A execução documentada foi feita com SQLite, não com MySQL. Compatibilidade específica com MySQL, incluindo DDL, enums e comportamento concorrente, continua por verificar.
- A suíte valida os casos implementados nos ficheiros indicados; a tabela não significa que todas as combinações possíveis de pedidos e falhas estejam cobertas.
- O resultado de 47 testes corresponde à execução registada nesta documentação e pode mudar quando a suíte for alterada.
