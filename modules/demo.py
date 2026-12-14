"""Carga fictícia inicial, exclusiva do banco demonstrativo."""
from contextlib import closing
from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo
from modules.database import get_connection, DEMO_MODE, DB_PATH

FUSO = ZoneInfo('America/Sao_Paulo')
# Dias anteriores, descrição, categoria, prioridade, minutos, status.
MISSOES = (
    (6, 'Estudar Python e Pandas', 'Estudos', 'alta', 90, 'realizada'),
    (5, 'Praticar consultas SQL', 'Estudos', 'alta', 60, 'realizada'),
    (4, 'Desenvolver dashboard', 'Projetos pessoais', 'alta', 120, 'realizada'),
    (3, 'Revisar relatório financeiro', 'Trabalho', 'media', 45, 'realizada'),
    (2, 'Realizar treino funcional', 'Saúde e exercícios', 'media', 40, 'realizada'),
    (1, 'Organizar escritório', 'Tarefas domésticas', 'baixa', 25, 'realizada'),
    (0, 'Estudar Machine Learning', 'Estudos', 'alta', 30, 'pendente'),
    (0, 'Atualizar portfólio', 'Projetos pessoais', 'media', 0, 'pendente'),
)


def gerar_demo(hoje):
    if not DEMO_MODE or DB_PATH.name != 'todolist_demo.db':
        return False
    with closing(get_connection()) as conn, conn:
        conn.execute('BEGIN IMMEDIATE')
        if conn.execute('SELECT 1 FROM listas LIMIT 1').fetchone():
            return False
        agora = datetime.now(timezone.utc)
        for atraso in range(6, -1, -1):
            dia = hoje - timedelta(days=atraso)
            inicio = datetime.combine(dia, time.min, FUSO).astimezone(timezone.utc)
            registro = min(inicio + timedelta(hours=12), agora).isoformat()
            lista = conn.execute('INSERT INTO listas (data, criada_em) VALUES (?, ?)', (dia.isoformat(), inicio.isoformat())).lastrowid
            for offset, descricao, categoria, prioridade, minutos, status in MISSOES:
                if offset != atraso:
                    continue
                tarefa = conn.execute('INSERT INTO tarefas (lista_id, descricao, categoria, prioridade, status, criada_em) VALUES (?, ?, ?, ?, ?, ?)', (lista, descricao, categoria, prioridade, status, inicio.isoformat())).lastrowid
                if minutos:
                    conn.execute("INSERT INTO registros_tempo (tarefa_id, inicio, termino, duracao_segundos, origem) VALUES (?, ?, ?, ?, 'manual')", (tarefa, registro, registro, minutos * 60))
            if atraso:
                fim = datetime.combine(dia + timedelta(days=1), time.min, FUSO).astimezone(timezone.utc).isoformat()
                conn.execute("UPDATE listas SET status='encerrada', encerrada_em=? WHERE id=?", (fim, lista))
        return True
