#!/usr/bin/env python3
"""Z8: configura e habilita o tipo de midia Telegram. Idempotente. Le TELEGRAM_TOKEN e ZABBIX_TOKEN do .env."""
import json, os, subprocess, urllib.request

def env():
    d = {}
    for linha in open(".env"):
        if "=" in linha and not linha.startswith("#"):
            k, v = linha.split("=", 1)
            d[k.strip()] = v.strip()
    return d

E = env()
ip = subprocess.check_output(["docker", "inspect", "-f",
     '{{(index .NetworkSettings.Networks "clab-mgmt").IPAddress}}',
     "clab-cafeplanalto-zabbix-web"], text=True).strip()
URL = os.environ.get("ZABBIX_URL", f"http://{ip}:8080/api_jsonrpc.php")

def api(method, params):
    req = urllib.request.Request(
        URL,
        json.dumps({"jsonrpc": "2.0", "method": method, "params": params, "id": 1}).encode(),
        {"Content-Type": "application/json-rpc", "Authorization": "Bearer " + E["ZABBIX_TOKEN"]},
    )
    r = json.load(urllib.request.urlopen(req, timeout=30))
    if "error" in r:
        raise SystemExit(f"ERRO em {method}: {r['error']}")
    return r["result"]

m = api("mediatype.get", {"filter": {"name": ["Telegram"]}, "output": ["mediatypeid", "parameters"]})[0]
novos = {"api_token": E["TELEGRAM_TOKEN"], "api_parse_mode": ""}
params = [{"name": p["name"], "value": novos.get(p["name"], p["value"])} for p in m["parameters"]]
api("mediatype.update", {"mediatypeid": m["mediatypeid"], "parameters": params, "status": 0})
print(f"ok  Telegram (mediatypeid {m['mediatypeid']}) configurado e habilitado em {URL}")

# usuario Admin: midia Telegram com o chat_id (mantem as midias que ja existirem)
CHAT = E["TELEGRAM_CHAT_ID"]
u = api("user.get", {"filter": {"username": ["Admin"]}, "output": ["userid"], "selectMedias": "extend"})[0]
medias = [{"mediatypeid": x["mediatypeid"], "sendto": x["sendto"], "active": x["active"],
           "severity": x["severity"], "period": x["period"]}
          for x in u["medias"] if x["mediatypeid"] != m["mediatypeid"]]
medias.append({"mediatypeid": m["mediatypeid"], "sendto": CHAT, "active": 0,
               "severity": 63, "period": "1-7,00:00-24:00"})
api("user.update", {"userid": u["userid"], "medias": medias})
print(f"ok  Admin: midia Telegram -> chat {CHAT} (todas as severidades, 24x7)")

# acao: notifica problema e recuperacao (Average ou acima) pelo Telegram
NOME = "CP: notificar Telegram"
msg_p = ("Host: {HOST.NAME}\n"
         "Inicio: {EVENT.DATE} {EVENT.TIME}\nID do evento: {EVENT.ID}")
msg_r = ("Host: {HOST.NAME}\n"
         "Duracao: {EVENT.DURATION}\nRecuperado em: {EVENT.RECOVERY.DATE} {EVENT.RECOVERY.TIME}")
acao = {
    "name": NOME, "eventsource": 0, "status": 0, "esc_period": "1h",
    "filter": {"evaltype": 0, "conditions": [{"conditiontype": 4, "operator": 5, "value": "3"}]},
    "operations": [{"operationtype": 0, "esc_step_from": 1, "esc_step_to": 1,
                    "opmessage": {"default_msg": 0, "mediatypeid": m["mediatypeid"],
                                  "subject": "{EVENT.SEVERITY}: {EVENT.NAME}", "message": msg_p},
                    "opmessage_usr": [{"userid": u["userid"]}]}],
    "recovery_operations": [{"operationtype": 11,
                             "opmessage": {"default_msg": 0,
                                           "subject": "RESOLVIDO: {EVENT.NAME}", "message": msg_r}}],
}
ja = api("action.get", {"filter": {"name": [NOME]}, "output": ["actionid"]})
if ja:
    acao["actionid"] = ja[0]["actionid"]
    api("action.update", acao)
else:
    api("action.create", acao)
print(f"ok  acao '{NOME}' (Average ou acima, problema e recuperacao)")
