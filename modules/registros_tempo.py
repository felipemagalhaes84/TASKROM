
import sqlite3
from datetime import datetime, timezone

from modules.database import get_connection


def iniciar_cronometro(tarefa_id):
    """
    Inicia um cronômetro para uma tarefa.
    Retorna o ID do registro criado ou None caso não seja possível iniciar.
    """

    conexao = get_connection()
    cursor = conexao.cursor()

    try:
        cursor.execute("""
            SELECT t.id, l.status
            FROM tarefas t
            JOIN listas l ON l.id = t.lista_id
            WHERE t.id = ?
        """, (tarefa_id,))

        tarefa = cursor.fetchone()

        if tarefa is None:
            print("Não foi possível iniciar: tarefa não encontrada.")
            return None

        if tarefa[1] != "aberta":
            print("Não foi possível iniciar: a lista está encerrada.")
            return None

        cursor.execute("""
            SELECT id
            FROM registros_tempo
            WHERE tarefa_id = ?
              AND origem = 'cronometro'
              AND termino IS NULL
        """, (tarefa_id,))

        if cursor.fetchone() is not None:
            print("Essa tarefa já possui um cronômetro em andamento.")
            return None

        inicio = datetime.now(timezone.utc).isoformat()

        cursor.execute("""
            INSERT INTO registros_tempo (
                tarefa_id, inicio, termino,
                duracao_segundos, origem
            )
            VALUES (?, ?, NULL, 0, 'cronometro')
        """, (tarefa_id, inicio))

        registro_id = cursor.lastrowid
        conexao.commit()

        print("Cronômetro iniciado com sucesso!")
        print(f"ID do registro: {registro_id}")

        return registro_id

    except sqlite3.IntegrityError as erro:
        conexao.rollback()
        print(f"Não foi possível iniciar o cronômetro: {erro}")
        return None

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"Erro no banco de dados: {erro}")
        return None

    finally:
        conexao.close()


def finalizar_cronometro(tarefa_id):
    """
    Finaliza o cronômetro ativo de uma tarefa.
    Retorna a duração em segundos ou None.
    """

    conexao = get_connection()
    cursor = conexao.cursor()

    try:
        cursor.execute("""
            SELECT r.id, r.inicio, l.status
            FROM registros_tempo r
            JOIN tarefas t ON t.id = r.tarefa_id
            JOIN listas l ON l.id = t.lista_id
            WHERE r.tarefa_id = ?
              AND r.origem = 'cronometro'
              AND r.termino IS NULL
        """, (tarefa_id,))

        cronometro = cursor.fetchone()

        if cronometro is None:
            print("Não existe cronômetro ativo para essa tarefa.")
            return None

        registro_id, inicio_texto, status_lista = cronometro

        if status_lista != "aberta":
            print("Não foi possível finalizar: a lista está encerrada.")
            return None

        inicio = datetime.fromisoformat(inicio_texto)
        termino = datetime.now(timezone.utc)

        duracao_segundos = int(
            (termino - inicio).total_seconds()
        )

        cursor.execute("""
            UPDATE registros_tempo
            SET termino = ?,
                duracao_segundos = ?
            WHERE id = ?
        """, (
            termino.isoformat(),
            duracao_segundos,
            registro_id
        ))

        conexao.commit()

        print("Cronômetro finalizado com sucesso!")
        print(f"Duração: {duracao_segundos} segundos")

        return duracao_segundos

    except (sqlite3.Error, ValueError) as erro:
        conexao.rollback()
        print(f"Erro ao finalizar cronômetro: {erro}")
        return None

    finally:
        conexao.close()


def registrar_tempo_manual(tarefa_id, duracao_minutos):
    """
    Registra manualmente o tempo dedicado a uma tarefa.
    Recebe minutos inteiros e retorna o ID do registro ou None.
    """

    conexao = get_connection()
    cursor = conexao.cursor()

    try:
        if isinstance(duracao_minutos, bool) or not isinstance(duracao_minutos, int):
            print("A duração deve ser informada em minutos inteiros.")
            return None

        if duracao_minutos <= 0:
            print("A duração deve ser maior que zero.")
            return None

        cursor.execute("""
            SELECT t.id, l.status
            FROM tarefas t
            JOIN listas l ON l.id = t.lista_id
            WHERE t.id = ?
        """, (tarefa_id,))

        tarefa = cursor.fetchone()

        if tarefa is None:
            print("Não foi possível registrar: tarefa não encontrada.")
            return None

        if tarefa[1] != "aberta":
            print("Não foi possível registrar: a lista está encerrada.")
            return None

        duracao_segundos = duracao_minutos * 60
        agora = datetime.now(timezone.utc).isoformat()

        cursor.execute("""
            INSERT INTO registros_tempo (
                tarefa_id, inicio, termino,
                duracao_segundos, origem
            )
            VALUES (?, ?, ?, ?, 'manual')
        """, (
            tarefa_id,
            agora,
            agora,
            duracao_segundos
        ))

        registro_id = cursor.lastrowid
        conexao.commit()

        print("Tempo registrado manualmente com sucesso!")
        print(f"Duração: {duracao_minutos} minuto(s)")
        print(f"ID do registro: {registro_id}")

        return registro_id

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"Erro ao registrar tempo: {erro}")
        return None

    finally:
        conexao.close()


def consultar_registros_tempo(tarefa_id=None, lista_id=None):
    """
    Consulta registros de tempo por tarefa ou lista.
    Retorna uma lista de tuplas.
    """

    conexao = get_connection()
    cursor = conexao.cursor()

    try:
        consulta = """
            SELECT
                r.id,
                r.tarefa_id,
                t.descricao,
                t.categoria,
                r.inicio,
                r.termino,
                r.duracao_segundos,
                r.origem
            FROM registros_tempo r
            JOIN tarefas t ON t.id = r.tarefa_id
        """

        condicoes = []
        parametros = []

        if tarefa_id is not None:
            condicoes.append("r.tarefa_id = ?")
            parametros.append(tarefa_id)

        if lista_id is not None:
            condicoes.append("t.lista_id = ?")
            parametros.append(lista_id)

        if condicoes:
            consulta += " WHERE " + " AND ".join(condicoes)

        consulta += " ORDER BY r.id"

        cursor.execute(consulta, parametros)

        return cursor.fetchall()

    except sqlite3.Error as erro:
        print(f"Erro ao consultar registros de tempo: {erro}")
        return []

    finally:
        conexao.close()


def consultar_tempo_total(tarefa_id=None, lista_id=None):
    """
    Calcula o tempo total registrado em segundos.
    """

    conexao = get_connection()
    cursor = conexao.cursor()

    try:
        consulta = """
            SELECT COALESCE(SUM(r.duracao_segundos), 0)
            FROM registros_tempo r
            JOIN tarefas t ON t.id = r.tarefa_id
        """

        condicoes = []
        parametros = []

        if tarefa_id is not None:
            condicoes.append("r.tarefa_id = ?")
            parametros.append(tarefa_id)

        if lista_id is not None:
            condicoes.append("t.lista_id = ?")
            parametros.append(lista_id)

        if condicoes:
            consulta += " WHERE " + " AND ".join(condicoes)

        cursor.execute(consulta, parametros)

        resultado = cursor.fetchone()

        return resultado[0]

    except sqlite3.Error as erro:
        print(f"Erro ao calcular tempo total: {erro}")
        return 0

    finally:
        conexao.close()


def atualizar_registro_tempo(registro_id, duracao_minutos):
    """
    Atualiza a duração de um registro manual.
    Retorna True se a atualização for realizada e False caso contrário.
    """

    conexao = get_connection()
    cursor = conexao.cursor()

    try:
        if isinstance(duracao_minutos, bool) or not isinstance(duracao_minutos, int):
            print("A duração deve ser informada em minutos inteiros.")
            return False

        if duracao_minutos <= 0:
            print("A duração deve ser maior que zero.")
            return False

        cursor.execute("""
            SELECT r.id, r.origem, l.status
            FROM registros_tempo r
            JOIN tarefas t ON t.id = r.tarefa_id
            JOIN listas l ON l.id = t.lista_id
            WHERE r.id = ?
        """, (registro_id,))

        registro = cursor.fetchone()

        if registro is None:
            print("Não foi possível atualizar: registro não encontrado.")
            return False

        registro_id, origem, status_lista = registro

        if origem != "manual":
            print("Não é possível editar registros de cronômetro.")
            return False

        if status_lista != "aberta":
            print("Não foi possível atualizar: a lista está encerrada.")
            return False

        duracao_segundos = duracao_minutos * 60

        cursor.execute("""
            UPDATE registros_tempo
            SET duracao_segundos = ?
            WHERE id = ?
        """, (duracao_segundos, registro_id))

        conexao.commit()

        print("Registro de tempo atualizado com sucesso!")
        print(f"Nova duração: {duracao_minutos} minuto(s)")

        return True

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"Erro ao atualizar registro de tempo: {erro}")
        return False

    finally:
        conexao.close()


def excluir_registro_tempo(registro_id):
    """
    Exclui um registro manual de tempo.

    Retorna True se a exclusão for realizada e False caso contrário.
    """

    conexao = get_connection()
    cursor = conexao.cursor()

    try:
        cursor.execute("""
            SELECT r.id, r.origem, l.status
            FROM registros_tempo r
            JOIN tarefas t ON t.id = r.tarefa_id
            JOIN listas l ON l.id = t.lista_id
            WHERE r.id = ?
        """, (registro_id,))

        registro = cursor.fetchone()

        if registro is None:
            print("Não foi possível excluir: registro não encontrado.")
            return False

        registro_id, origem, status_lista = registro

        if origem != "manual":
            print("Não é possível excluir registros de cronômetro.")
            return False

        if status_lista != "aberta":
            print("Não foi possível excluir: a lista está encerrada.")
            return False

        cursor.execute("""
            DELETE FROM registros_tempo
            WHERE id = ?
        """, (registro_id,))

        conexao.commit()

        print("Registro de tempo excluído com sucesso!")

        return True

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"Erro ao excluir registro de tempo: {erro}")
        return False

    finally:
        conexao.close()
