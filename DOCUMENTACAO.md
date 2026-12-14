# TASKROM — Documentação técnica

## 1. Objetivo e escopo

Aplicação local individual para planejar tarefas por data, registrar tempo e analisar a execução do planejamento. A interface Streamlit utiliza módulos Python e persistência SQLite. Não há modelo de inteligência artificial nesta versão: o componente analítico utiliza SQL, Pandas e estatística descritiva.

## 2. Organização dos componentes

| Componente | Responsabilidade |
|---|---|
| `app.py` | Interface, navegação, inicialização e integração |
| `modules/database.py` | Conexão, tabelas, índices e triggers |
| `modules/listas.py` | Criação, consulta e encerramento de listas |
| `modules/tarefas.py` | Operações de cadastro e manutenção de tarefas |
| `modules/registros_tempo.py` | Cronômetro e registros de duração |
| `modules/ajustes_tempo.py` | Correções do total de tempo |
| `modules/replicacao.py` | Cópia transacional de tarefas |
| `modules/analytics.py` | Consulta consolidada e indicadores |
| `modules/painel_analytics.py` | Filtros, gráficos e integração da exportação |
| `modules/exportacao.py` | Serialização CSV e Excel |
| `assets/` | Identidade visual |
| `database/todolist.db` | Banco local, não destinado à publicação |

## 3. Modelo relacional

```mermaid
erDiagram
    listas ||--o{ tarefas : contem
    tarefas ||--o{ registros_tempo : registra
    tarefas ||--o{ ajustes_tempo : corrige
    listas {
        INTEGER id PK
        TEXT data UK
        TEXT status
        TEXT criada_em
        TEXT encerrada_em
    }
    tarefas {
        INTEGER id PK
        INTEGER lista_id FK
        TEXT descricao
        TEXT categoria
        TEXT prioridade
        TEXT status
        TEXT criada_em
    }
    registros_tempo {
        INTEGER id PK
        INTEGER tarefa_id FK
        TEXT inicio
        TEXT termino
        INTEGER duracao_segundos
        TEXT origem
    }
    ajustes_tempo {
        INTEGER id PK
        INTEGER tarefa_id FK
        INTEGER diferenca
        TEXT criado_em
    }
```

A tabela `listas` possui uma data única e status `aberta` ou `encerrada`. Tarefas têm status `pendente` ou `realizada` e prioridade `alta`, `media` ou `baixa`. Registros de tempo têm origem `cronometro` ou `manual`. A diferença de um ajuste pode ser positiva ou negativa; a operação de ajuste rejeita um total pretendido negativo.

A conexão habilita chaves estrangeiras. Índices auxiliam consultas por lista e tarefa; um índice único parcial impede dois cronômetros ativos para a mesma tarefa. Triggers protegem operações em listas encerradas. O módulo de ajustes também protege a inserção de correções em tarefas que não estejam pendentes de listas abertas.

## 4. Regras de negócio

- Uma lista por data; tarefas pertencem a uma lista.
- Encerramento manual finaliza cronômetros ativos. Na versão de `listas.py` consultada, o encerramento automático é verificado durante a execução da aplicação para listas anteriores à data atual de Brasília, com corte de tempo na meia-noite seguinte à data da lista. Não é um serviço agendado independente.
- A correção do total insere a diferença em `ajustes_tempo`, preservando os registros originais nessa operação; não é permitida com cronômetro ativo.
- Replicação exige origem existente com tarefas, destino diferente, não anterior à data atual e vazio (ou inexistente). O destino existente deve estar aberto. A cópia mantém descrição, categoria e prioridade, reinicia o status para pendente e não copia tempos. A operação utiliza transação com rollback em caso de erro.

## 5. Pipeline analítico

1. Seleção do intervalo inclusivo por data da lista.
2. Extração SQL: CTEs agregam registros finalizados e ajustes separadamente por tarefa.
3. Consolidação: `LEFT JOIN` das agregações com tarefas e listas; `COALESCE` converte ausências em zero. A pré-agregação evita multiplicação de tempos por relacionamentos 1:N.
4. Transformação: `pandas.read_sql_query` produz um DataFrame com uma linha por tarefa: `id`, `data`, `descricao`, `categoria`, `prioridade`, `status`, `segundos`.
5. Análise: cálculo de indicadores e agrupamentos por categoria, data e prioridade.
6. Apresentação: métricas Streamlit, gráficos Plotly e relatórios para download.

```mermaid
flowchart TD
    L[Listas e tarefas] --> J[Consolidação SQL]
    R[Registros finalizados] --> T[Agregação por tarefa]
    A[Ajustes] --> C[Agregação por tarefa]
    T --> J
    C --> J
    J --> P[DataFrame: uma linha por tarefa]
    P --> I[Indicadores e gráficos]
    P --> E[Exportação]
```

### Períodos

| Filtro | Intervalo |
|---|---|
| Diário | Data selecionada |
| Semanal | Sete dias, incluindo a referência |
| Mensal | Primeiro dia do mês até a referência |
| Personalizado | Início e fim escolhidos |

O tempo é atribuído à data da lista, não repartido pela data efetiva de cada evento. Cronômetros ativos não entram no total analítico até sua finalização. A série diária preenche datas sem registros com zero.

### Indicadores

- Total = número de linhas do DataFrame.
- Concluídas = número de tarefas com status `realizada`.
- Pendentes = total menos concluídas.
- Taxa de conclusão = concluídas / total (zero se não houver tarefas).
- Tempo dedicado = soma dos segundos consolidados.
- Média por missão = divisão inteira do tempo total em segundos pelo total de tarefas (zero quando vazio).
- Conclusão por prioridade = proporção de realizadas em cada grupo.

## 6. Exportação

CSV: base consolidada, separador ponto e vírgula, UTF-8 com BOM, sem índice. Excel: arquivo em memória via `BytesIO`, Pandas e OpenPyXL, com abas Resumo, Missões, Categorias, Prioridades e Evolução diária. Cabeçalhos congelados, autofiltros, larguras ajustadas e taxas formatadas em percentual. Os tempos permanecem numéricos em segundos. O painel disponibiliza os downloads quando há missões no intervalo.

## 7. Validação

O desenvolvimento incluiu testes de criação e duplicidade de listas, proteção de listas encerradas, cronômetros, registros manuais, encerramento e somatórios. O usuário confirmou os testes manuais finais de integração (20 itens) e os testes de exportação (10 itens). Não se afirma cobertura automatizada integral nem execução de auditoria independente.

## 8. Segurança, privacidade e limitações

- Excluir banco pessoal, ambientes virtuais, caches, segredos e relatórios pessoais do versionamento.
- Fazer backup do banco local antes de mudanças de esquema ou migrações.
- O Excel exportado converte células identificadas como fórmulas em texto; o CSV atual não possui sanitização equivalente para fórmulas. Evitar abrir dados não confiáveis em planilhas sem proteção.
- O inicializador Windows usa espera fixa e não verifica instâncias existentes; melhorias possíveis incluem checagem de disponibilidade e reutilização do servidor.
- Não há autenticação multiusuário. Uma demonstração hospedada deve usar dados fictícios e considerar a persistência do SQLite.

## 9. Manutenção

A documentação foi elaborada a partir dos módulos e pacotes de atualização disponíveis e dos testes relatados. Antes da publicação, conferir a árvore final do projeto, o `requirements.txt` efetivo e a versão local de `listas.py`, pois os arquivos foram disponibilizados em etapas, não como um snapshot integral final.
