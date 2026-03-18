import mysql.connector
import os
import time
from dotenv import load_dotenv

load_dotenv()


def get_connection(retries=10, delay=3):
    """Tenta conectar ao MySQL com retentativas (aguarda o container subir)."""
    for attempt in range(retries):
        try:
            conn = mysql.connector.connect(
                host=os.getenv("MYSQL_HOST", "db"),
                port=int(os.getenv("MYSQL_PORT", 3306)),
                user=os.getenv("MYSQL_USER", "ambtech"),
                password=os.getenv("MYSQL_PASSWORD", "ambtech123"),
                database=os.getenv("MYSQL_DATABASE", "monitoramento"),
            )
            return conn
        except mysql.connector.Error as e:
            print(f"[DB] Tentativa {attempt + 1}/{retries} falhou: {e}")
            if attempt < retries - 1:
                time.sleep(delay)
    raise Exception("Não foi possível conectar ao banco de dados após várias tentativas.")


def salvar_leituras(registros):
    """
    Recebe uma lista de dicts com keys: entry_id, data_hora, temperatura, umidade
    e insere no banco MySQL.
    """
    if not registros:
        return 0

    conn = get_connection()
    cursor = conn.cursor()
    inseridos = 0

    try:
        for r in registros:
            # Verifica se o entry_id já existe para não duplicar
            cursor.execute(
                "SELECT id FROM leituras WHERE entry_id = %s", (r["entry_id"],)
            )
            if cursor.fetchone() is None:
                cursor.execute(
                    """
                    INSERT INTO leituras (entry_id, data_hora, temperatura, umidade, origem_dado)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        r["entry_id"],
                        r["data_hora"],
                        r["temperatura"],
                        r["umidade"],
                        "ThingSpeak",
                    ),
                )
                inseridos += 1
        conn.commit()
    finally:
        cursor.close()
        conn.close()

    return inseridos


def buscar_ultimas_leituras(limite=20):
    """Retorna os últimos registros salvos no MySQL."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = f"""
            SELECT id, entry_id,
                   DATE_FORMAT(data_hora, '%d/%m/%Y %H:%i:%s') AS data_hora,
                   temperatura, umidade, origem_dado,
                   DATE_FORMAT(data_insercao, '%d/%m/%Y %H:%i:%s') AS data_insercao
            FROM leituras
            ORDER BY data_hora DESC
            LIMIT {int(limite)}
        """
        cursor.execute(query)
        return cursor.fetchall()
    finally:
        cursor.close()