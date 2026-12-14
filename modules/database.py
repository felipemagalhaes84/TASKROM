
from pathlib import Path
import sqlite3
import os


# Caminho principal do projeto
BASE_DIR = Path(__file__).resolve().parent.parent

# Local onde o banco será armazenado
DEMO_MODE = os.getenv("TASKROM_DEMO", "").strip().lower() == "true"
DB_PATH = BASE_DIR / "database" / ("todolist_demo.db" if DEMO_MODE else "todolist.db")


def get_connection():
    """Cria uma conexão com o banco de dados SQLite."""

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def initialize_database():
    """Cria as tabelas e regras do banco de dados."""

    conn = get_connection()
    cursor = conn.cursor()

    # TABELA 1: LISTAS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS listas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL UNIQUE,
            status TEXT NOT NULL DEFAULT 'aberta'
                CHECK (status IN ('aberta', 'encerrada')),
            criada_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            encerrada_em TEXT
        )
    """)

    # TABELA 2: TAREFAS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tarefas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lista_id INTEGER NOT NULL,
            descricao TEXT NOT NULL,
            categoria TEXT NOT NULL
                CHECK (categoria IN (
                    'Estudos',
                    'Trabalho',
                    'Saúde e exercícios',
                    'Tarefas domésticas',
                    'Projetos pessoais'
                )),
            prioridade TEXT NOT NULL DEFAULT 'media'
                CHECK (prioridade IN ('alta', 'media', 'baixa')),
            status TEXT NOT NULL DEFAULT 'pendente'
                CHECK (status IN ('pendente', 'realizada')),
            criada_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (lista_id)
                REFERENCES listas(id)
        )
    """)

    # TABELA 3: REGISTROS DE TEMPO
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS registros_tempo (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tarefa_id INTEGER NOT NULL,
            inicio TEXT,
            termino TEXT,
            duracao_segundos INTEGER NOT NULL DEFAULT 0
                CHECK (duracao_segundos >= 0),
            origem TEXT NOT NULL
                CHECK (origem IN ('cronometro', 'manual')),

            FOREIGN KEY (tarefa_id)
                REFERENCES tarefas(id)
        )
    """)

    # ÍNDICES PARA FACILITAR AS CONSULTAS
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_tarefas_lista
        ON tarefas(lista_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_tempo_tarefa
        ON registros_tempo(tarefa_id)
    """)

    # PROTEÇÃO: UM ÚNICO CRONÔMETRO ATIVO POR TAREFA
    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_cronometro_ativo_tarefa
        ON registros_tempo(tarefa_id)
        WHERE origem = 'cronometro'
          AND termino IS NULL
    """)

    # PROTEÇÃO: NÃO PERMITIR ALTERAR OU EXCLUIR LISTAS ENCERRADAS
    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS proteger_lista_encerrada
        BEFORE UPDATE ON listas
        WHEN OLD.status = 'encerrada'
        BEGIN
            SELECT RAISE(ABORT, 'Esta lista está encerrada.');
        END;
    """)

    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS impedir_exclusao_lista_encerrada
        BEFORE DELETE ON listas
        WHEN OLD.status = 'encerrada'
        BEGIN
            SELECT RAISE(ABORT, 'Esta lista está encerrada.');
        END;
    """)

    # PROTEÇÃO: TAREFAS DE LISTAS ENCERRADAS
    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS proteger_insercao_tarefa
        BEFORE INSERT ON tarefas
        WHEN (
            SELECT status FROM listas WHERE id = NEW.lista_id
        ) = 'encerrada'
        BEGIN
            SELECT RAISE(ABORT, 'A lista está encerrada.');
        END;
    """)

    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS proteger_alteracao_tarefa
        BEFORE UPDATE ON tarefas
        WHEN
            (SELECT status FROM listas WHERE id = OLD.lista_id) = 'encerrada'
            OR
            (SELECT status FROM listas WHERE id = NEW.lista_id) = 'encerrada'
        BEGIN
            SELECT RAISE(ABORT, 'A lista está encerrada.');
        END;
    """)

    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS proteger_exclusao_tarefa
        BEFORE DELETE ON tarefas
        WHEN (
            SELECT status FROM listas WHERE id = OLD.lista_id
        ) = 'encerrada'
        BEGIN
            SELECT RAISE(ABORT, 'A lista está encerrada.');
        END;
    """)

    # PROTEÇÃO: REGISTROS DE TEMPO DE LISTAS ENCERRADAS
    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS proteger_insercao_tempo
        BEFORE INSERT ON registros_tempo
        WHEN (
            SELECT l.status
            FROM listas l
            JOIN tarefas t ON t.lista_id = l.id
            WHERE t.id = NEW.tarefa_id
        ) = 'encerrada'
        BEGIN
            SELECT RAISE(ABORT, 'A lista está encerrada.');
        END;
    """)

    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS proteger_alteracao_tempo
        BEFORE UPDATE ON registros_tempo
        WHEN (
            SELECT l.status
            FROM listas l
            JOIN tarefas t ON t.lista_id = l.id
            WHERE t.id = OLD.tarefa_id
        ) = 'encerrada'
        OR (
            SELECT l.status
            FROM listas l
            JOIN tarefas t ON t.lista_id = l.id
            WHERE t.id = NEW.tarefa_id
        ) = 'encerrada'
        BEGIN
            SELECT RAISE(ABORT, 'A lista está encerrada.');
        END;
    """)

    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS proteger_exclusao_tempo
        BEFORE DELETE ON registros_tempo
        WHEN (
            SELECT l.status
            FROM listas l
            JOIN tarefas t ON t.lista_id = l.id
            WHERE t.id = OLD.tarefa_id
        ) = 'encerrada'
        BEGIN
            SELECT RAISE(ABORT, 'A lista está encerrada.');
        END;
    """)

    conn.commit()
    conn.close()

    print("Banco de dados criado com sucesso!")
    print(f"Localização: {DB_PATH}")


if __name__ == "__main__":
    initialize_database()
