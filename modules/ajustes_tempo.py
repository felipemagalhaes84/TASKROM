from modules.database import get_connection


def inicializar_ajustes():
    with get_connection() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS ajustes_tempo (
            id INTEGER PRIMARY KEY, tarefa_id INTEGER NOT NULL REFERENCES tarefas(id),
            diferenca INTEGER NOT NULL, criado_em TEXT DEFAULT CURRENT_TIMESTAMP)''')
        c.execute('''CREATE TRIGGER IF NOT EXISTS proteger_ajuste BEFORE INSERT ON ajustes_tempo
        WHEN NOT EXISTS (SELECT 1 FROM tarefas t JOIN listas l ON l.id=t.lista_id
        WHERE t.id=NEW.tarefa_id AND t.status='pendente' AND l.status='aberta')
        BEGIN SELECT RAISE(ABORT,'Tarefa bloqueada'); END''')
    c.close()


def ajustes_lista(lista_id):
    c = get_connection()
    try:
        return dict(c.execute('SELECT a.tarefa_id,SUM(a.diferenca) FROM ajustes_tempo a JOIN tarefas t ON t.id=a.tarefa_id WHERE t.lista_id=? GROUP BY a.tarefa_id',(lista_id,)).fetchall())
    finally:
        c.close()


def ajustar_total(tid, total):
    if type(total) is not int or total < 0:
        return False
    c = get_connection()
    try:
        c.execute('BEGIN IMMEDIATE')
        if c.execute("SELECT 1 FROM registros_tempo WHERE tarefa_id=? AND origem='cronometro' AND termino IS NULL",(tid,)).fetchone():
            return False
        atual = c.execute('SELECT COALESCE(SUM(duracao_segundos),0) FROM registros_tempo WHERE tarefa_id=?',(tid,)).fetchone()[0]
        atual += c.execute('SELECT COALESCE(SUM(diferenca),0) FROM ajustes_tempo WHERE tarefa_id=?',(tid,)).fetchone()[0]
        if atual != total:
            c.execute('INSERT INTO ajustes_tempo(tarefa_id,diferenca) VALUES (?,?)',(tid,total-atual))
        c.commit()
        return True
    except Exception:
        c.rollback()
        return False
    finally:
        c.close()
