<p align="center"><img src="assets/logo.jpg" alt="TASKROM" width="420"></p>

# TASKROM — To-Do List & Analytics

**Desenvolvido com Python. Inspirado nos anos 80. Movido por dados.**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white) ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white) ![Pandas](https://img.shields.io/badge/Pandas-150458?logo=pandas&logoColor=white)

[![Acessar TASKROM](https://img.shields.io/badge/Acessar-TASKROM%20Online-00E676?logo=streamlit&logoColor=white)](https://taskrom.streamlit.app/) ![Versão](https://img.shields.io/badge/Versão-1.0.0-FF8800)

## Experimente online

**[Acessar o TASKROM no Streamlit Community Cloud](https://taskrom.streamlit.app/)**

A versão online é uma demonstração pública. Utilize somente dados fictícios: os registros podem ser compartilhados entre visitantes e não há garantia de persistência permanente.

## Sobre o projeto

TASKROM é uma aplicação de gerenciamento de tarefas e análise de produtividade pessoal, com interface inspirada em consoles retrô. O projeto transforma registros cotidianos de atividades em indicadores que permitem acompanhar a execução do planejamento e a distribuição do tempo.

Desenvolvido como projeto de portfólio em Ciência de Dados e desenvolvimento de software, integra persistência relacional, regras de negócio, consultas SQL, transformação de dados, visualização interativa e exportação de relatórios.

## Funcionalidades

- Listas por data e cadastro, consulta, edição, conclusão e exclusão de missões, respeitando as regras de proteção.
- Categorias: Estudos, Trabalho, Saúde e exercícios, Tarefas domésticas e Projetos pessoais.
- Prioridades alta, média e baixa.
- Cronômetro, registro manual e correção do tempo acumulado.
- Replicação de listas sem copiar status de conclusão ou histórico de tempo.
- Encerramento manual e automático de listas antigas.
- Dashboard com filtros diário, semanal, mensal e personalizado.
- Exportação CSV e Excel com cinco abas analíticas.
- Inicializador local e atalho personalizado no Windows.

## TASKROM Analytics

| Indicador | Interpretação |
|---|---|
| Missões cadastradas | Total de tarefas no período |
| Concluídas e pendentes | Distribuição por status |
| Taxa de conclusão | Proporção de missões realizadas |
| Tempo dedicado | Soma dos tempos finalizados e ajustes |
| Média por missão | Tempo total dividido pelo número de missões |

O painel apresenta ainda tempo por categoria, evolução diária e conclusão por prioridade. A taxa de conclusão representa adesão ao planejamento, não uma medida absoluta de produtividade.

## Tecnologias

| Tecnologia | Aplicação |
|---|---|
| Python | Regras de negócio e integração |
| SQLite / SQL | Persistência, integridade e consultas analíticas |
| Streamlit | Interface web local e online |
| Pandas | Agregações, indicadores e exportação |
| Plotly | Visualizações interativas |
| OpenPyXL | Relatórios Excel |
| ZoneInfo / tzdata | Tratamento de fuso horário |

## Como executar (Windows / PowerShell)

Após obter o código do projeto, abra o terminal na pasta que contém `app.py`.

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Acesse `http://localhost:8501`. O banco local é inicializado pela aplicação. Se o ambiente virtual já existir, não é necessário recriá-lo.

Opcionalmente, execute `Iniciar_TASKROM.bat` para iniciar a aplicação pelo atalho do Windows, caso o inicializador esteja disponível e o Chrome esteja instalado.

## Arquitetura

```mermaid
flowchart LR
    U[Usuário] --> S[Streamlit]
    S --> M[Módulos de negócio]
    M --> D[(SQLite)]
    D --> A[SQL + Pandas]
    A --> V[Dashboard Plotly]
    A --> E[CSV / Excel]
```

Consulte a [documentação técnica](DOCUMENTACAO.md) para detalhes da modelagem e dos indicadores.

## Validação e limitações

As funcionalidades foram verificadas durante o desenvolvimento e em um checklist manual de integração com 20 itens, incluindo persistência, replicação, controle de tempo e exportação. Após o deploy no Streamlit Community Cloud, outros 13 itens de validação manual foram aprovados, incluindo controle de tempo, replicação, indicadores e exportação. Esses testes não equivalem a uma auditoria de segurança ou de desempenho.

A aplicação foi concebida para uso local individual. Não inclui autenticação multiusuário nem garantia de persistência em hospedagens com disco efêmero. Os dados pessoais e o banco de uso real não devem ser publicados no repositório.

## Próximos passos

- Preparação de dados fictícios para demonstração dos indicadores.
- Criação da release oficial v1.0.0 no GitHub.
- Ampliação da cobertura de testes automatizados.
