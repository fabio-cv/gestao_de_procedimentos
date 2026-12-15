# Requisitos — Gestão de Procedimentos

Especificação funcional e não funcional da API de gestão de concursos públicos, concursos restritos e ajustes directos.

Este documento foi elaborado a partir do comportamento já implementado (rotas, modelos, validações e testes), para preencher o passo de planeamento que ficou por fazer. Descreve o que o sistema **deve** fazer no estado actual. Não acrescenta funcionalidades que ainda não existem.

## 1. Âmbito

A aplicação é uma API REST que permite:

- registar e consultar concursos;
- acompanhar o estado de cada concurso e o respectivo histórico;
- associar anexos como referências a caminhos internos (sem carregamento de ficheiros).

Fora de âmbito neste momento:

- autenticação, perfis e a entidade `usuarios` presente apenas no modelo de dados (`db_model.dbml`);
- carregamento, armazenamento ou descarga de ficheiros;
- interface gráfica (o CORS apenas autoriza um cliente em `http://localhost:5173`);
- imposição de uma ordem obrigatória entre os tipos de estado.

## 2. Actores

| Actor | Papel |
| --- | --- |
| Cliente da API | Sistema ou aplicação que consome os endpoints para criar, consultar, actualizar e eliminar concursos, estados e anexos. |
| Base de dados | MySQL que persiste concursos, estados e anexos e garante unicidade e integridade referencial. |

Não há distinção de perfis de utilizador na API actual.

## 3. Conceitos

| Conceito | Definição |
| --- | --- |
| Concurso | Procedimento identificado por um código único, com título, tipo e data de publicação. |
| Tipo de procedimento | Um de: `Concurso Público`, `Concurso Restrito`, `Ajuste Direto`. |
| Estado | Registo da situação de um concurso. Tipos: `Inicial`, `Ato Público`, `Análise de Propostas`, `Adjudicação`. |
| Estado actual | O estado com o identificador mais alto daquele concurso (o último registado). |
| Anexo | Nome e caminho interno associados a um concurso e, quando aplicável, a um estado. Não é um ficheiro. |
| Código de procedimento | Identificador textual único do concurso, informado pelo cliente ou gerado pela API. |

## 4. Requisitos funcionais

### 4.1 Concursos

| ID | Requisito |
| --- | --- |
| RF-01 | O sistema deve permitir criar um concurso com título (1–255 caracteres), tipo de procedimento e data de publicação. A criação devolve o concurso criado, incluindo identificador, código, estado actual e anexos. |
| RF-02 | Na criação, o código de procedimento é opcional. Se for omitido, o sistema deve gerá-lo com o prefixo do tipo (`CP`, `CR` ou `AD`), os dois últimos dígitos do ano corrente e um número de 1 a 999, no formato `PREFIXO-AA-N`. |
| RF-03 | O sistema deve garantir que o código de procedimento é único. Um código já usado deve ser recusado. Para cada prefixo e ano, não podem existir mais de 999 códigos. |
| RF-04 | A criação de um concurso deve registar automaticamente o estado `Inicial`, sem data de acto público. |
| RF-05 | A criação pode incluir zero ou mais anexos. Esses anexos ficam ligados ao concurso e ao estado `Inicial`. |
| RF-06 | O sistema deve listar concursos ordenados por data de publicação descendente e, em empate, pelo identificador descendente. A listagem é paginada e devolve `items`, `total`, `limit`, `offset`, `has_next` e `next_offset`. |
| RF-07 | Na listagem, `limit` tem valor por omissão 100 e aceita valores de 1 a 500. `offset` tem valor por omissão 0 e não pode ser negativo. Cada item inclui o estado actual e os anexos. |
| RF-08 | O sistema deve permitir consultar um concurso pelo código de procedimento. |
| RF-09 | O sistema deve permitir actualizar o título, o tipo de procedimento e a data de publicação de um concurso existente. O código e o histórico de estados não são alterados por esta operação. |
| RF-10 | O sistema deve permitir eliminar um concurso pelo código. A eliminação remove também os estados e os anexos desse concurso. |
| RF-11 | O sistema deve listar os concursos cujo estado actual é o tipo pedido (`Inicial`, `Ato Público`, `Análise de Propostas` ou `Adjudicação`). Um concurso que já avançou para outro estado não aparece na lista do estado anterior. |
| RF-12 | O sistema deve devolver a contagem de concursos por estado actual, com as chaves `inicial`, `atoPublico`, `analisePropostas` e `adjudicacao`. Estados sem concursos devolvem zero. |

### 4.2 Estados

| ID | Requisito |
| --- | --- |
| RF-13 | O sistema deve permitir registar um estado para um concurso existente, identificado pelo `id_concurso` numérico, com tipo de estado e, opcionalmente, anexos. |
| RF-14 | Cada tipo de estado só pode ser registado uma vez por concurso. Uma segunda tentativa do mesmo tipo deve ser recusada. |
| RF-15 | `data_ato_publico` é obrigatória quando o tipo é `Ato Público` e não pode ser enviada para os outros tipos. |
| RF-16 | O sistema não impõe a sequência `Inicial` → `Ato Público` → `Análise de Propostas` → `Adjudicação`. O estado actual é sempre o último registado. |
| RF-17 | O sistema deve devolver o estado mais recente de um concurso. |
| RF-18 | O sistema deve devolver o histórico de estados de um concurso pela ordem de registo. Um concurso sem estados devolve uma lista vazia; um concurso inexistente é um erro. |
| RF-19 | O sistema deve listar todos os estados registados, com o código e o título do concurso a que pertencem e os respectivos anexos. |
| RF-20 | O sistema deve permitir acrescentar um ou mais anexos a um estado já existente. A operação acrescenta; não substitui os anexos anteriores. Um pedido sem anexos é inválido. O tipo de estado e a data de acto público não são alterados por esta operação. |

### 4.3 Anexos

| ID | Requisito |
| --- | --- |
| RF-21 | Cada anexo tem `nome_anexo` (1–100 caracteres) e `caminho_anexo` (1–255 caracteres, após normalização dos espaços nas extremidades). |
| RF-22 | O caminho é uma referência interna. O sistema deve recusar URLs (esquema, domínio, query ou fragmento), caminhos vazios, o carácter nulo, barras invertidas e travessia de directórios (`..`), incluindo formas codificadas em percentagem. |
| RF-23 | O sistema não recebe, grava nem devolve o conteúdo dos ficheiros. Apenas persiste o nome e o caminho. |

### 4.4 Respostas

| ID | Requisito |
| --- | --- |
| RF-24 | Criação de concurso ou de estado responde `201`. Eliminação de concurso responde `204` sem corpo. |
| RF-25 | Concurso ou estado inexistente responde `404`, com mensagem que distingue concurso em falta de concurso sem estados. |
| RF-26 | Código de procedimento duplicado, esgotamento de códigos e estado já registado para o concurso respondem `409`. |
| RF-27 | Dados inválidos (campos obrigatórios, limites de tamanho, enumerações, datas, caminhos de anexo, referência que a base de dados não aceita) respondem `422`. |

## 5. Regras de negócio

| ID | Regra |
| --- | --- |
| RN-01 | Os únicos tipos de procedimento são `Concurso Público`, `Concurso Restrito` e `Ajuste Direto`. |
| RN-02 | Os únicos tipos de estado são `Inicial`, `Ato Público`, `Análise de Propostas` e `Adjudicação`. |
| RN-03 | Todo o concurso nasce no estado `Inicial`. |
| RN-04 | O par (concurso, tipo de estado) é único. |
| RN-05 | A data de acto público existe apenas no estado `Ato Público`. |
| RN-06 | O estado actual usado em filtros e contagens é o último estado registado daquele concurso. |
| RN-07 | Eliminar um concurso elimina em cascata os seus estados e anexos. |
| RN-08 | Há no máximo 999 códigos geráveis por prefixo de tipo e ano. |

## 6. Requisitos não funcionais

### 6.1 Plataforma

| ID | Requisito |
| --- | --- |
| RNF-01 | A API deve ser implementada em Python 3.14 ou superior, com FastAPI, SQLAlchemy e o driver PyMySQL. |
| RNF-02 | A persistência de produção é MySQL. A ligação é configurada pela variável `DB_URL`, lida de ambiente ou de um ficheiro `.env` na raiz do projecto, e não deve ficar escrita no código. |
| RNF-03 | Ligações MySQL devem usar o conjunto de caracteres `utf8mb4`. |
| RNF-04 | No arranque, a aplicação deve verificar e criar as tabelas em falta. Uma falha nessa preparação deve impedir o arranque e ficar registada. |
| RNF-05 | A documentação interactiva deve estar disponível em `/docs` e o esquema OpenAPI em `/openapi.json`. |

### 6.2 Dados e integridade

| ID | Requisito |
| --- | --- |
| RNF-06 | `codigo_procedimento` é único. O par (`id_concurso`, `tipo_estado`) é único. |
| RNF-07 | Estados e anexos referenciam um concurso existente. Ao eliminar o concurso, estados e anexos são removidos (`ON DELETE CASCADE`). |
| RNF-08 | Cada registo de concurso, estado e anexo deve guardar `created_at` e `updated_at`. `updated_at` deve reflectir a última alteração. |
| RNF-09 | Operações de escrita que falhem devem reverter a transacção, para não deixar concurso sem estado inicial nem estado sem os anexos pedidos na mesma operação. |
| RNF-10 | Violações de unicidade, de chave estrangeira e de tamanho de coluna detectadas pela base de dados devem ser convertidas nas respostas HTTP de RF-26 e RF-27, sem expor o erro interno do motor. |

### 6.3 Interface e validação

| ID | Requisito |
| --- | --- |
| RNF-11 | Os pedidos e as respostas são JSON. A validação de entrada ocorre antes da escrita na base de dados. |
| RNF-12 | Os limites de tamanho dos campos da API são: código até 30 caracteres, título até 255, nome do anexo até 100, caminho do anexo até 255. |
| RNF-13 | A listagem de concursos deve ser paginada, com página máxima de 500 registos, para limitar o volume de cada resposta. |
| RNF-14 | O cliente autorizado por CORS é apenas `http://localhost:5173`. Métodos e cabeçalhos são permitidos; credenciais são aceites nesse origem. |

### 6.4 Segurança

| ID | Requisito |
| --- | --- |
| RNF-15 | Caminhos de anexo devem ser rejeitados quando representam URL externa, caminho vazio, travessia de directórios ou carácter nulo (RF-22). |
| RNF-16 | A API actual não autentica nem autoriza pedidos. Qualquer cliente que alcance o serviço pode ler e alterar os dados. Isto é uma limitação conhecida do âmbito, não uma garantia de acesso controlado. |
| RNF-17 | Credenciais da base de dados ficam fora do código-fonte, no ambiente ou no `.env`, e o `.env` não deve ser versionado. |

### 6.5 Operação e qualidade

| ID | Requisito |
| --- | --- |
| RNF-18 | A aplicação deve registar em diário o arranque, a preparação das tabelas e as falhas de acesso a dados, com data, nível e origem. |
| RNF-19 | O conjunto de ligações à base de dados deve verificar se a ligação ainda está utilizável antes de a reutilizar (`pool_pre_ping`). |
| RNF-20 | O comportamento descrito nos requisitos funcionais deve estar coberto por testes automáticos executáveis com `pytest`, sem depender da base MySQL de desenvolvimento. A suíte pode usar SQLite em memória, com chaves estrangeiras activas e base isolada por teste. |
| RNF-21 | A compatibilidade específica com MySQL (DDL, enumerações e concorrência) não fica demonstrada pela suíte em SQLite e deve ser verificada à parte contra uma instância MySQL. |
| RNF-22 | Dependências e a forma de as instalar devem estar declaradas no projecto (`pyproject.toml` e ficheiro de lock), de modo a permitir uma instalação reproduzível. |

## 7. Rastreio dos requisitos aos endpoints

| Requisito | Endpoint |
| --- | --- |
| RF-01 a RF-05 | `POST /concursos` |
| RF-06, RF-07 | `GET /concursos` |
| RF-08 | `GET /concursos/{codigo_procedimento}` |
| RF-09 | `PUT /concursos/{codigo_procedimento}` |
| RF-10 | `DELETE /concursos/{codigo_procedimento}` |
| RF-11 | `GET /concursos/estado` |
| RF-12 | `GET /concursos/estados/count` |
| RF-13 a RF-15 | `POST /estado_concursos` |
| RF-17 | `GET /estado_concursos/{id_concurso}` |
| RF-18 | `GET /estado_concursos/{id_concurso}/historico` |
| RF-19 | `GET /estado_concursos` |
| RF-20 | `PUT /estado_concursos/{id_estado}` |

## 8. Critérios de aceitação (resumo)

- Criar um concurso sem código gera um código `CP`, `CR` ou `AD` conforme o tipo, cria o estado `Inicial` e, se forem enviados, grava os anexos nesse estado.
- Repetir um código ou um tipo de estado no mesmo concurso responde `409`.
- `Ato Público` sem data, ou qualquer outro estado com data, responde `422`.
- Um caminho `https://...` ou com `..` é recusado.
- Actualizar o concurso muda título, tipo e data, e deixa o histórico de estados intacto.
- Eliminar o concurso remove estados e anexos associados.
- A listagem paginada respeita `limit` e `offset` e indica se há página seguinte.
- Filtrar ou contar por estado usa só o último estado de cada concurso.
