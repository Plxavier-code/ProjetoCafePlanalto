#!/usr/bin/env python3
"""Pos-deploy do Zabbix: redescobre as interfaces SNMP dos roteadores.
O ifIndex muda a cada deploy; sem isso os itens SNMP ficam 'not supported'."""
import json
import os
import subprocess
import sys
import time
import urllib.request

ROTEADORES = ["r-matriz", "r-filial"]
INICIO = int(time.time())


def ler_env(chave):
    if chave in os.environ:
        return os.environ[chave]
    if os.path.exists(".env"):
        with open(".env", encoding="utf-8") as arq:
            for linha in arq:
                if linha.startswith(chave + "="):
                    return linha.split("=", 1)[1].strip()
    return None


def url_api():
    if os.environ.get("ZABBIX_URL"):
        return os.environ["ZABBIX_URL"]
    ip = subprocess.run(
        [
            "docker",
            "inspect",
            "-f",
            "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}",
            "clab-cafeplanalto-zabbix-web",
        ],
        capture_output=True,
        text=True,
    ).stdout.strip()
    if not ip:
        sys.exit("pos_up: conteiner zabbix-web nao encontrado")
    return f"http://{ip}:8080/api_jsonrpc.php"


TOKEN = ler_env("ZABBIX_TOKEN")
if not TOKEN:
    print("pos_up: ZABBIX_TOKEN ausente no .env; pulando a redescoberta SNMP")
    sys.exit(0)

URL = url_api()


def api(metodo, params, auth=True):
    cab = {"Content-Type": "application/json-rpc"}
    if auth:
        cab["Authorization"] = "Bearer " + TOKEN
    req = urllib.request.Request(
        URL,
        json.dumps(
            {"jsonrpc": "2.0", "method": metodo, "params": params, "id": 1}
        ).encode(),
        cab,
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        r = json.load(resp)
    if "error" in r:
        raise RuntimeError(f"{metodo}: {r['error']}")
    return r["result"]


print(f"pos_up: aguardando a API em {URL} ...")
limite = time.time() + 240
while True:
    try:
        api("apiinfo.version", {}, auth=False)
        api("host.get", {"limit": 1, "output": ["hostid"]})
        break
    except Exception as e:
        if time.time() > limite:
            sys.exit(f"pos_up: a API nao ficou pronta: {e}")
        time.sleep(5)

print("pos_up: aguardando o servidor voltar a coletar ...")
fim = time.time() + 180
while time.time() < fim:
    itens = api(
        "item.get",
        {
            "host": "wan-r-filial",
            "filter": {"key_": "icmpping"},
            "output": ["lastclock"],
        },
    )
    if itens and int(itens[0]["lastclock"]) >= INICIO:
        break
    time.sleep(5)
else:
    print("pos_up: aviso: o servidor ainda nao coletou; seguindo mesmo assim")

hosts = api(
    "host.get", {"filter": {"host": ROTEADORES}, "output": ["hostid", "host"]}
)
ids = {h["host"]: h["hostid"] for h in hosts}
regras = api(
    "discoveryrule.get",
    {"hostids": list(ids.values()), "output": ["itemid", "name"]},
)
api("task.create", [{"type": 6, "request": {"itemid": r["itemid"]}} for r in regras])
print(f"pos_up: descoberta enviada para {len(regras)} regras; aguardando 75s")
time.sleep(75)

for nome, hid in ids.items():
    itens = api(
        "item.get",
        {
            "hostids": hid,
            "search": {"key_": "net.if.in["},
            "output": ["key_", "state"],
        },
    )
    ok = [i for i in itens if i["state"] == "0"]
    print(
        f"pos_up: {nome}: {len(ok)} itens net.if.in ativos de {len(itens)} (os antigos saem sozinhos)"
    )
