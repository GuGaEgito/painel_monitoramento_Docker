import os
import random
import requests
from datetime import datetime, timezone
from flask import Flask, render_template, redirect, url_for, flash
from dotenv import load_dotenv
from banco import salvar_leituras, buscar_ultimas_leituras

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "ambtech-secret-2024")

CHANNEL_ID    = os.getenv("CHANNEL_ID",    "3304192")
WRITE_API_KEY = os.getenv("WRITE_API_KEY", "")
READ_API_KEY  = os.getenv("READ_API_KEY",  "")

THINGSPEAK_WRITE_URL = "https://api.thingspeak.com/update"
THINGSPEAK_READ_URL  = f"https://api.thingspeak.com/channels/{CHANNEL_ID}/feeds.json"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def gerar_simulacao():
    """Gera valores simulados de temperatura (15-35 °C) e umidade (30-90 %)."""
    temperatura = round(random.uniform(15.0, 35.0), 2)
    umidade     = round(random.uniform(30.0, 90.0), 2)
    return temperatura, umidade


def enviar_thingspeak(temperatura, umidade):
    """Envia um par temp/umid ao ThingSpeak e retorna True se bem-sucedido."""
    params = {
        "api_key": WRITE_API_KEY,
        "field1":  temperatura,
        "field2":  umidade,
    }
    try:
        resp = requests.get(THINGSPEAK_WRITE_URL, params=params, timeout=10)
        # ThingSpeak retorna 0 quando falha e um número > 0 quando ok
        return resp.text.strip() != "0" and resp.status_code == 200
    except requests.RequestException as e:
        print(f"[ThingSpeak WRITE] Erro: {e}")
        return False


def ler_thingspeak(quantidade=20):
    """
    Lê os últimos `quantidade` registros do canal ThingSpeak.
    Retorna lista de dicts com: entry_id, data_hora, temperatura, umidade.
    """
    params = {"results": quantidade}
    if READ_API_KEY:
        params["api_key"] = READ_API_KEY

    try:
        resp = requests.get(THINGSPEAK_READ_URL, params=params, timeout=10)
        resp.raise_for_status()
        dados = resp.json()
    except Exception as e:
        print(f"[ThingSpeak READ] Erro: {e}")
        return []

    feeds = dados.get("feeds", [])
    registros = []
    for feed in feeds:
        try:
            # ThingSpeak retorna ISO 8601 UTC, ex: "2024-01-15T20:07:41Z"
            dt_str  = feed.get("created_at", "")
            dt_utc  = datetime.strptime(dt_str, "%Y-%m-%dT%H:%M:%SZ")
            # Ajuste para horário de Brasília (UTC-3)
            from datetime import timedelta
            dt_brt  = dt_utc - timedelta(hours=3)
            temp    = float(feed.get("field1") or 0)
            umid    = float(feed.get("field2") or 0)
            entry   = int(feed.get("entry_id", 0))
            registros.append({
                "entry_id":    entry,
                "data_hora":   dt_brt,
                "temperatura": temp,
                "umidade":     umid,
            })
        except (ValueError, TypeError):
            continue

    return registros


def formatar_para_template(registros):
    """Converte datetime para string formatada para exibição no HTML."""
    resultado = []
    for r in registros:
        resultado.append({
            "entry_id":    r["entry_id"],
            "data_hora":   r["data_hora"].strftime("%d/%m/%Y %H:%M:%S")
                           if isinstance(r["data_hora"], datetime)
                           else str(r["data_hora"]),
            "temperatura": r["temperatura"],
            "umidade":     r["umidade"],
        })
    return resultado


# ---------------------------------------------------------------------------
# Rotas
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    """Página principal: lê dados do ThingSpeak, salva no MySQL e exibe."""
    registros_raw  = ler_thingspeak(quantidade=20)
    registros_html = formatar_para_template(registros_raw)

    # Salva novos registros no banco
    try:
        salvar_leituras(registros_raw)
    except Exception as e:
        print(f"[DB] Erro ao salvar: {e}")

    # Últimos registros do MySQL
    try:
        historico_db = buscar_ultimas_leituras(limite=20)
    except Exception as e:
        print(f"[DB] Erro ao buscar histórico: {e}")
        historico_db = []

    # Valores de destaque (último registro)
    ultima_temp = registros_html[-1]["temperatura"] if registros_html else "—"
    ultima_umid = registros_html[-1]["umidade"]     if registros_html else "—"
    quantidade  = len(registros_html)

    return render_template(
        "index.html",
        registros=registros_html,
        historico_db=historico_db,
        ultima_temp=ultima_temp,
        ultima_umid=ultima_umid,
        quantidade=quantidade,
        channel_id=CHANNEL_ID,
    )


@app.route("/enviar")
def enviar():
    """Gera dados simulados e envia ao ThingSpeak."""
    temperatura, umidade = gerar_simulacao()
    sucesso = enviar_thingspeak(temperatura, umidade)
    if sucesso:
        flash(f"✅ Dados enviados ao ThingSpeak — Temp: {temperatura} °C | Umid: {umidade} %", "success")
    else:
        flash("❌ Falha ao enviar dados ao ThingSpeak. Verifique a API Key e o canal.", "error")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
