from datetime import date, datetime
from zoneinfo import ZoneInfo
from modules.database import get_connection


def replicar_lista(origem, destino):
    """Copia tarefas para uma lista vazia, criando-a se necessário."""
    origem = date.fromisoformat(origem).isoformat()
    destino = date.fromisoformat(destino).isoformat()
    if origem == destino:
        raise ValueError('Escolha datas diferentes.')
    if destino < datetime.now(ZoneInfo('America/Sao_Paulo')).date().isoformat():
        raise ValueError('Não é permitido replicar para datas passadas.')
    conn = get_connection()
    try:
        conn.execute('BEGIN IMMEDIATE')
        fonte = conn.execute('SELECT id FROM listas WHERE data = ?', (origem,)).fetchone()
        if fonte is None:
            raise ValueError('Lista de origem inexistente.')
        if not conn.execute('SELECT 1 FROM tarefas WHERE lista_id = ?', (fonte[0],)).fetchone():
            raise ValueError('A lista de origem não possui missões.')
        alvo = conn.execute('SELECT id, status FROM listas WHERE data = ?', (destino,)).fetchone()
        if alvo is None:
            alvo_id = conn.execute('INSERT INTO listas (data) VALUES (?)', (destino,)).lastrowid
        else:
            alvo_id, status = alvo
            if status != 'aberta':
                raise ValueError('A lista de destino está encerrada.')
            if conn.execute('SELECT 1 FROM tarefas WHERE lista_id = ?', (alvo_id,)).fetchone():
                raise ValueError('A lista de destino já possui missões.')
        cursor = conn.execute('''INSERT INTO tarefas (lista_id, descricao, categoria, prioridade, status)
            SELECT ?, descricao, categoria, prioridade, 'pendente'
            FROM tarefas WHERE lista_id = ? ORDER BY id''', (alvo_id, fonte[0]))
        quantidade = cursor.rowcount
        conn.commit()
        return quantidade
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
