
import sqlite3
from modules.database import get_connection


def criar_tarefa(lista_id, descricao, categoria, prioridade="media"):
    """Cadastra uma nova tarefa em determinada lista."""

    conexao = get_connection()
    cursor = conexao.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO tarefas (lista_id, descricao, categoria, prioridade)
            VALUES (?, ?, ?, ?)
            """,
            (lista_id, descricao, categoria, prioridade)
        )

        conexao.commit()

        print("Tarefa cadastrada com sucesso!")

    except sqlite3.IntegrityError as erro:
        print(f"Não foi possível cadastrar a tarefa: {erro}")

    finally:
        conexao.close()


def consultar_tarefas(lista_id):
    """Consulta todas as tarefas de determinada lista."""

    conexao = get_connection()
    cursor = conexao.cursor()

    try:
        cursor.execute(
            """
            SELECT *
            FROM tarefas
            WHERE lista_id = ?
            ORDER BY id
            """,
            (lista_id,)
        )

        resultados = cursor.fetchall()

        return resultados

    finally:
        conexao.close()


def atualizar_tarefa(tarefa_id, descricao, categoria, prioridade):
    """Atualiza os dados de uma tarefa existente."""

    conexao = get_connection()
    cursor = conexao.cursor()

    try:
        cursor.execute(
            """
            UPDATE tarefas
            SET descricao = ?,
                categoria = ?,
                prioridade = ?
            WHERE id = ?
            """,
            (descricao, categoria, prioridade, tarefa_id)
        )

        conexao.commit()

        if cursor.rowcount > 0:
            print("Tarefa atualizada com sucesso!")
        else:
            print("Tarefa não encontrada.")

    except sqlite3.IntegrityError as erro:
        print(f"Não foi possível atualizar a tarefa: {erro}")

    finally:
        conexao.close()


def atualizar_status(tarefa_id, status):
    """Atualiza o status de uma tarefa."""

    conexao = get_connection()
    cursor = conexao.cursor()

    try:
        cursor.execute(
            """
            UPDATE tarefas
            SET status = ?
            WHERE id = ?
            """,
            (status, tarefa_id)
        )

        conexao.commit()

        if cursor.rowcount > 0:
            print("Status atualizado com sucesso!")
        else:
            print("Tarefa não encontrada.")

    except sqlite3.IntegrityError as erro:
        print(f"Não foi possível atualizar o status: {erro}")

    finally:
        conexao.close()


def excluir_tarefa(tarefa_id):
    """Exclui uma tarefa pelo seu ID."""

    conexao = get_connection()
    cursor = conexao.cursor()

    try:
        cursor.execute(
            """
            DELETE FROM tarefas
            WHERE id = ?
            """,
            (tarefa_id,)
        )

        conexao.commit()

        if cursor.rowcount > 0:
            print("Tarefa excluída com sucesso!")
        else:
            print("Tarefa não encontrada.")

    except sqlite3.IntegrityError as erro:
        print(f"Não foi possível excluir a tarefa: {erro}")

    finally:
        conexao.close()
