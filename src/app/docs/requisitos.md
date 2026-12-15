# Requisitos — Gestão de Procedimentos

Especificação funcional e não funcional da API de gestão de concursos. O documento recupera o passo de requisitos que ficou por fazer no planeamento e descreve o comportamento que o sistema deve cumprir, para servir de referência de validação.

## 1. Objetivo e âmbito

O sistema deve permitir registar concursos públicos, acompanhar o estado de cada um e associar anexos por referência de caminho. É uma API REST. Não inclui interface gráfica nem armazenamento dos ficheiros em si.

Estão no âmbito:

- criação, consulta, atualização, listagem e eliminação de concursos;
- registo e consulta dos estados de um concurso, incluindo o histórico;
- associação de anexos a um concurso e a um estado;
- contagem e filtragem de concursos pelo estado atual.

Fora de âmbito:

- carregamento, descarga ou armazenamento de ficheiros;
- autenticação, autorização e gestão de utilizadores;
- imposição da ordem do ciclo de vida (o sistema não obriga a passar por `Inicial`, depois `Ato Público`, depois `Análise de Propostas` e só então `Adjudicação`);
- interface de utilizador (existe apenas a permissão de origem para um cliente em `http://localhost:5173`).

A tabela `usuarios` presente no modelo conceptual da base de dados não faz parte desta especificação.

## 2. Atores

| Ator | Papel |
| --- | --- |
| Cliente da API | Sistema ou aplicação que invoca os endpoints para gerir concursos, estados e anexos. |
| Administrador do ambiente | Pessoa que configura a ligação à base de dados, instala dependências e arranca o serviço. |

## 3. Requisitos funcionais

Prioridade **Essencial**: o sistema não cumpre o objetivo sem este requisito. Prioridade **Importante**: o sistema funciona, mas perde capacidade de consulta ou de apoio à operação.

### Concursos

| ID | Requisito | Prioridade |
| --- | --- | --- |
| RF01 | O sistema deve permitir criar um concurso com título, tipo de procedimento e data de publicação. | Essencial |
| RF02 | O sistema deve aceitar apenas os tipos `Concurso Público`, `Concurso Restrito` e `Ajuste Direto`. | Essencial |
| RF03 | O sistema deve aceitar um código de procedimento informado pelo cliente, com 1 a 30 caracteres, e rejeitar um código já existente. | Essencial |
| RF04 | Quando o código não for informado, o sistema deve gerar um código único no formato `{prefixo}-{ano com 2 dígitos}-{número}`, em que o prefixo é `CP`, `CR` ou `AD` conforme o tipo, o ano são os dois últimos dígitos do ano corrente e o número está entre 1 e 999. | Essencial |
| RF05 | O sistema deve recusar a criação quando já existirem 999 códigos para o mesmo prefixo (tipo e ano). | Importante |
| RF06 | Ao criar um concurso, o sistema deve registar automaticamente o estado `Inicial`, sem data de ato público. | Essencial |
| RF07 | O sistema deve permitir associar zero ou mais anexos no momento da criação. Esses anexos ficam ligados ao concurso e ao estado `Inicial`. | Essencial |
| RF08 | O sistema deve devolver o concurso criado, incluindo identificador, código, estado atual e anexos, com o código HTTP 201. | Essencial |
| RF09 | O sistema deve listar concursos por data de publicação descendente e, em empate, pelo identificador descendente. | Essencial |
| RF10 | A listagem deve ser paginada. O cliente indica `limit` (1 a 500, omissão 100) e `offset` (omissão 0). A resposta deve incluir `items`, `total`, `limit`, `offset`, `has_next` e `next_offset`. | Essencial |
| RF11 | Cada item da listagem e a consulta individual devem incluir o estado atual e os anexos do concurso. | Essencial |
| RF12 | O sistema deve permitir consultar um concurso pelo código de procedimento e responder 404 quando não existir. | Essencial |
| RF13 | O sistema deve permitir atualizar título, tipo de procedimento e data de publicação de um concurso existente, sem alterar o código nem o histórico de estados. | Essencial |
| RF14 | O sistema deve permitir eliminar um concurso pelo código. A eliminação deve remover também os estados e os anexos desse concurso. Se o código não existir, a resposta deve ser 404. Em caso de sucesso, a resposta deve ser 204 sem corpo. | Essencial |

### Estados

| ID | Requisito | Prioridade |
| --- | --- | --- |
| RF15 | O sistema deve permitir registar um estado para um concurso existente, com o tipo e, opcionalmente, anexos. | Essencial |
| RF16 | Os tipos de estado aceites são `Inicial`, `Ato Público`, `Análise de Propostas` e `Adjudicação`. | Essencial |
| RF17 | Cada tipo de estado só pode ser registado uma vez por concurso. Uma repetição deve ser rejeitada com o código HTTP 409. | Essencial |
| RF18 | Para o tipo `Ato Público`, `data_ato_publico` é obrigatória. Para os restantes tipos, esse campo não pode ser enviado. | Essencial |
| RF19 | O registo de um estado para um concurso inexistente deve ser rejeitado com o código HTTP 404. | Essencial |
| RF20 | O estado atual de um concurso é o último estado registado (o de maior identificador), independentemente da ordem dos nomes dos tipos. | Essencial |
| RF21 | O sistema deve permitir consultar o estado mais recente de um concurso. Se o concurso não existir, a resposta é 404. Se existir mas não tiver estados, a resposta também é 404, com mensagem distinta. | Essencial |
| RF22 | O sistema deve devolver o histórico de estados de um concurso pela ordem de registo. Um concurso inexistente produz 404. Um concurso sem estados produz uma lista vazia. | Essencial |
| RF23 | O sistema deve listar todos os estados registados, de todos os concursos, pela ordem de registo. Cada elemento inclui o código e o título do concurso e os anexos desse estado. | Importante |
| RF24 | O sistema deve listar os concursos cujo estado atual é o tipo indicado em `tipo_estado`. | Essencial |
| RF25 | O sistema deve devolver a contagem de concursos por estado atual, com as chaves `inicial`, `atoPublico`, `analisePropostas` e `adjudicacao`. Tipos sem concursos devem aparecer com o valor 0. Um concurso conta apenas no seu estado atual. | Essencial |
| RF26 | O sistema deve permitir acrescentar anexos a um estado já existente. O pedido tem de incluir pelo menos um anexo. O tipo de estado e a data do ato público não são alterados por esta operação. | Essencial |

### Anexos

| ID | Requisito | Prioridade |
| --- | --- | --- |
| RF27 | Cada anexo deve ter nome (1 a 100 caracteres) e caminho (1 a 255 caracteres). | Essencial |
| RF28 | O caminho é uma referência interna. O sistema deve rejeitar URLs externas (esquema, domínio, query ou fragmento) e caminhos com travessia de diretórios (`..`), barra invertida ou caráter nulo, incluindo formas com codificação percentual. | Essencial |
| RF29 | O sistema não deve receber nem guardar o conteúdo do ficheiro. Apenas guarda o nome e o caminho. | Essencial |

### Validação e erros

| ID | Requisito | Prioridade |
| --- | --- | --- |
| RF30 | Dados em falta, tipos incorretos, valores fora dos enumerados ou campos fora dos limites devem ser rejeitados com o código HTTP 422, sem gravar alterações. | Essencial |
| RF31 | A violação de unicidade deve produzir HTTP 409. Uma referência inexistente ou um valor demasiado longo para a coluna deve produzir HTTP 422. A mensagem não deve expor detalhes internos do motor de base de dados. | Essencial |
| RF32 | Se uma operação de escrita falhar, o sistema deve reverter as alterações dessa operação. | Essencial |

## 4. Requisitos não funcionais

### Segurança

| ID | Requisito |
| --- | --- |
| RNF01 | As credenciais da base de dados devem ser lidas de variáveis de ambiente (ficheiro `.env` local) e não devem ser submetidas ao repositório. |
| RNF02 | O sistema deve recusar caminhos de anexo que apontem para fora da aplicação, conforme RF28. |
| RNF03 | As respostas de erro de integridade devem ser genéricas e não devem incluir a consulta SQL nem a mensagem bruta do motor de base de dados. |

A API não autentica o cliente. Qualquer processo que alcance o serviço pode ler e alterar os dados. Isto é uma limitação aceite neste âmbito, não um controlo de segurança.

### Fiabilidade e integridade

| ID | Requisito |
| --- | --- |
| RNF04 | Os dados devem persistir numa base relacional. O ambiente de execução usa MySQL, com ligações em `utf8mb4`. |
| RNF05 | `codigo_procedimento` deve ser único. O par concurso e tipo de estado deve ser único. |
| RNF06 | A eliminação de um concurso deve propagar-se aos estados e aos anexos (exclusão em cascata). |
| RNF07 | `created_at` e `updated_at` devem ser preenchidos pelo servidor. `updated_at` deve refletir a última alteração do registo. |
| RNF08 | No arranque, o sistema deve criar as tabelas em falta. Uma falha nessa preparação deve impedir o arranque e ficar registada. |

### Compatibilidade e integração

| ID | Requisito |
| --- | --- |
| RNF09 | A interface externa deve ser HTTP com corpo JSON e códigos de estado coerentes com a operação (201 na criação, 204 na eliminação, 404 na ausência, 409 no conflito, 422 nos dados inválidos). |
| RNF10 | O contrato dos endpoints deve estar publicado em OpenAPI (`/openapi.json`) e ser consultável na documentação interativa (`/docs`). |
| RNF11 | O serviço deve aceitar pedidos com credenciais apenas da origem `http://localhost:5173`. |
| RNF12 | A aplicação deve executar em Python 3.14 ou superior. |

### Manutenibilidade e verificabilidade

| ID | Requisito |
| --- | --- |
| RNF13 | As regras de criação, estados, validação, paginação e tradução de erros de base de dados devem estar cobertas por testes automatizados. |
| RNF14 | A suíte de testes deve usar uma base isolada em memória e não deve depender da base MySQL do ambiente de execução. |
| RNF15 | Falhas de persistência devem ser registadas no log da aplicação, com o contexto da operação. |

### Desempenho e capacidade

| ID | Requisito |
| --- | --- |
| RNF16 | Uma listagem de concursos não deve devolver mais de 500 registos por pedido. |
| RNF17 | A geração de códigos deve suportar até 999 concursos por tipo de procedimento e por ano. |

Não há metas de tempo de resposta nem de utilizadores em simultâneo definidas para esta versão.

## 5. Rastreio resumido

| Área | Requisitos | Onde se verifica |
| --- | --- | --- |
| Concursos | RF01–RF14 | `tests/test_criacao_concurso.py`, `tests/test_contratos_endpoints.py` |
| Estados | RF15–RF26 | `tests/test_estados_concurso.py`, `tests/test_contratos_endpoints.py` |
| Anexos e validação | RF27–RF32 | `tests/test_validacao_modelos.py`, `tests/test_erros_base_dados.py` |
| Persistência e testes isolados | RNF04, RNF13, RNF14 | `tests/conftest.py`, `init.md` |
