from contextlib import closing
import pandas as pd
from modules.database import get_connection


def consultar_dados(inicio, fim):
    """Uma linha por tarefa; agrega registros e ajustes antes dos JOINs."""
    sql = '''WITH tempos AS (
        SELECT tarefa_id, SUM(duracao_segundos) AS segundos
        FROM registros_tempo WHERE termino IS NOT NULL GROUP BY tarefa_id
    ), ajustes AS (
        SELECT tarefa_id, SUM(diferenca) AS segundos
        FROM ajustes_tempo GROUP BY tarefa_id
    )
    SELECT t.id, l.data, t.descricao, t.categoria, t.prioridade, t.status,
           COALESCE(r.segundos,0)+COALESCE(a.segundos,0) AS segundos
    FROM tarefas t JOIN listas l ON l.id=t.lista_id
    LEFT JOIN tempos r ON r.tarefa_id=t.id
    LEFT JOIN ajustes a ON a.tarefa_id=t.id
    WHERE l.data BETWEEN ? AND ? ORDER BY l.data,t.id'''
    with closing(get_connection()) as conn:
        return pd.read_sql_query(sql, conn, params=(str(inicio), str(fim)))


def indicadores(df):
    total = len(df)
    concluidas = int(df.status.eq('realizada').sum())
    segundos = int(df.segundos.sum())
    return total, concluidas, total-concluidas, concluidas/total if total else 0, segundos, segundos//total if total else 0
