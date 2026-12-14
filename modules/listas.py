
import sqlite3
from datetime import datetime, timezone, timedelta, time
from zoneinfo import ZoneInfo

from modules.database import get_connection


FUSO_BRASILIA = ZoneInfo("America/Sao_Paulo")


def _finalizar_cronometros_lista(cursor, lista_id, instante_encerramento):
    """
    Finaliza todos os cronômetros ativos de uma lista.

    O instante de encerramento é recebido com fuso horário.
    Retorna a quantidade de cronômetros finalizados.
    """

    cursor.execute("""
        SELECT r.id, r.inicio
        FROM registros_tempo r
        JOIN tarefas t ON t.id = r.tarefa_id
        WHERE t.lista_id = ?
          AND r.origem = 'cronometro'
          AND r.termino IS NULL
    """, (lista_id,))

    cronometros = cursor.fetchall()

    quantidade = 0

    for registro_id, inicio_texto in cronometros:

        inicio = datetime.fromisoformat(inicio_texto)

        duracao_segundos = int(
            (instante_encerramento - inicio).total_seconds()
        )

        duracao_segundos = max(0, duracao_segundos)

        cursor.execute("""
            UPDATE registros_tempo
            SET termino = ?,
                duracao_segundos = ?
            WHERE id = ?
              AND termino IS NULL
        """, (
            instante_encerramento.isoformat(),
            duracao_segundos,
            registro_id
        ))

        quantidade += cursor.rowcount

    return quantidade


def criar_lista(data):
    """Cria uma lista para determinada data."""

    conexao = get_connection()
    cursor = conexao.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO listas (data)
            VALUES (?)
            """,
            (data,)
        )

        conexao.commit()

        print(f"Lista do dia {data} criada com sucesso!")

    except sqlite3.IntegrityError:
        conexao.rollback()
        print("Já existe uma lista para essa data.")

    finally:
        conexao.close()


def consultar_lista(data):
    """Consulta uma lista pela data."""

    conexao = get_connection()
    cursor = conexao.cursor()

    try:
        cursor.execute(
            """
            SELECT *
            FROM listas
            WHERE data = ?
            """,
            (data,)
        )

        return cursor.fetchone()

    finally:
        conexao.close()


def consultar_todas_listas():
    """Consulta todas as listas cadastradas."""

    conexao = get_connection()
    cursor = conexao.cursor()

    try:
        cursor.execute(
            """
            SELECT *
            FROM listas
            ORDER BY data DESC
            """
        )

        return cursor.fetchall()

    finally:
        conexao.close()


def encerrar_lista(data):
    """
    Encerra manualmente uma lista.

    Finaliza os cronômetros ativos antes de encerrar a lista.
    """

    conexao = get_connection()
    cursor = conexao.cursor()

    try:
        cursor.execute("BEGIN IMMEDIATE")

        cursor.execute("""
            SELECT id
            FROM listas
            WHERE data = ?
              AND status = 'aberta'
        """, (data,))

        lista = cursor.fetchone()

        if lista is None:
            print("Lista não encontrada ou já encerrada.")
            conexao.rollback()
            return

        lista_id = lista[0]

        instante_encerramento = datetime.now(timezone.utc)

        quantidade_cronometros = _finalizar_cronometros_lista(
            cursor,
            lista_id,
            instante_encerramento
        )

        cursor.execute("""
            UPDATE listas
            SET status = 'encerrada',
                encerrada_em = CURRENT_TIMESTAMP
            WHERE id = ?
              AND status = 'aberta'
        """, (lista_id,))

        conexao.commit()

        print(f"Lista do dia {data} encerrada com sucesso!")
        print(
            f"Cronômetros finalizados: {quantidade_cronometros}"
        )

    except (sqlite3.Error, ValueError) as erro:
        conexao.rollback()
        print(f"Erro ao encerrar lista: {erro}")

    finally:
        conexao.close()


def encerrar_listas_antigas():
    """
    Encerra todas as listas abertas cuja data seja anterior
    à data atual de Brasília.

    Os cronômetros são finalizados considerando a meia-noite
    seguinte à data de cada lista.
    """

    hoje = datetime.now(FUSO_BRASILIA).date()

    conexao = get_connection()
    cursor = conexao.cursor()

    try:
        cursor.execute("BEGIN IMMEDIATE")

        cursor.execute("""
            SELECT id, data
            FROM listas
            WHERE status = 'aberta'
              AND data < ?
            ORDER BY data
        """, (hoje.isoformat(),))

        listas_antigas = cursor.fetchall()

        quantidade_listas = 0
        quantidade_cronometros = 0

        for lista_id, data_lista in listas_antigas:

            data_objeto = datetime.strptime(
                data_lista,
                "%Y-%m-%d"
            ).date()

            meia_noite_seguinte = datetime.combine(
                data_objeto + timedelta(days=1),
                time.min,
                tzinfo=FUSO_BRASILIA
            )

            instante_encerramento = meia_noite_seguinte.astimezone(
                timezone.utc
            )

            quantidade_cronometros += _finalizar_cronometros_lista(
                cursor,
                lista_id,
                instante_encerramento
            )

            cursor.execute("""
                UPDATE listas
                SET status = 'encerrada',
                    encerrada_em = CURRENT_TIMESTAMP
                WHERE id = ?
                  AND status = 'aberta'
            """, (lista_id,))

            quantidade_listas += cursor.rowcount

        conexao.commit()

        if quantidade_listas > 0:
            print(
                f"{quantidade_listas} lista(s) antiga(s) "
                "encerrada(s) com sucesso!"
            )
        else:
            print("Não existem listas antigas abertas para encerrar.")

        print(
            f"Cronômetros finalizados: {quantidade_cronometros}"
        )

        return quantidade_listas

    except (sqlite3.Error, ValueError) as erro:
        conexao.rollback()
        print(f"Erro no encerramento automático: {erro}")
        return 0

    finally:
        conexao.close()

