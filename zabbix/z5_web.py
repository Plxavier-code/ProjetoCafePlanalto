#!/usr/bin/env python3
"""Z5: cenario web da loja + trigger 'Loja fora'. Idempotente. Requer ZABBIX_TOKEN no .env."""
import json, os, subprocess, time, urllib.request


def _url_api():
    if os.environ.get("ZABBIX_URL"):
        return os.environ["ZABBIX_URL"]
    ip = subprocess.run(
        ["docker", "inspect", "-f",
         "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}",
         "clab-cafeplanalto-zabbix-web"],
        capture_output=True, text=True,
    ).stdout.strip()
    if not ip:
        raise SystemExit("z5: conteiner zabbix-web nao encontrado")
    return f"http://{ip}:8080/api_jsonrpc.php"


URL = _url_api()
if "ZABBIX_TOKEN" not in os.environ and os.path.exists(".env"):
    for linha in open(".env"):
        if linha.startswith("ZABBIX_TOKEN="):
            os.environ["ZABBIX_TOKEN"] = linha.split("=", 1)[1].strip()
TOKEN = os.environ.get("ZABBIX_TOKEN")
if not TOKEN:
    raise SystemExit("z5: ZABBIX_TOKEN ausente no .env")


def api(method, params):
    req = urllib.request.Request(
        URL,
        json.dumps({"jsonrpc": "2.0", "method": method, "params": params, "id": 1}).encode(),
        {"Content-Type": "application/json-rpc", "Authorization": "Bearer " + TOKEN},
    )
    r = json.load(urllib.request.urlopen(req, timeout=30))
    if "error" in r:
        raise SystemExit(f"ERRO em {method}: {r['error']}")
    return r["result"]


def garantir(host, nome, expr, prio):
    achados = api("trigger.get", {"host": host, "filter": {"description": nome}, "output": ["triggerid"]})
    if achados:
        tid = achados[0]["triggerid"]
        api("trigger.update", {"triggerid": tid, "expression": expr, "priority": prio})
    else:
        tid = api("trigger.create", {"description": nome, "expression": expr, "priority": prio})["triggerids"][0]
    print(f"ok  {host}: {nome}")
    return tid


HOST = "web"
CENARIO = "loja-cafe-planalto"
PASSOS = [("pagina-inicial", "/"), ("health-api", "/health"), ("produtos-api", "/produtos")]

hosts = api("host.get", {"filter": {"host": [HOST]}, "output": ["hostid"], "selectInterfaces": ["ip"]})
if not hosts:
    raise SystemExit(f"z5: host {HOST} nao encontrado no Zabbix")
hostid = hosts[0]["hostid"]
ip = hosts[0]["interfaces"][0]["ip"]  # acessa pelo IP: o cenario nao depende do DNS

# 1) cenario web (so cria se nao existir)
if api("httptest.get", {"hostids": hostid, "filter": {"name": CENARIO}, "output": ["httptestid"]}):
    print(f"ok  {HOST}: cenario {CENARIO} ja existe")
else:
    api("httptest.create", {
        "name": CENARIO,
        "hostid": hostid,
        "delay": "30s",
        "retries": 1,
        "steps": [
            {"no": i, "name": nome, "url": f"http://{ip}{caminho}",
             "status_codes": "200", "timeout": "5s"}
            for i, (nome, caminho) in enumerate(PASSOS, 1)
        ],
    })
    print(f"ok  {HOST}: cenario {CENARIO} criado ({len(PASSOS)} passos)")

# 2) trigger: web.test.fail vale 0 quando tudo passa e o numero do passo que falhou caso contrario
chave = f"web.test.fail[{CENARIO}]"
for _ in range(15):
    if api("item.get", {"hostids": hostid, "webitems": True, "filter": {"key_": chave}, "output": ["itemid"]}):
        break
    time.sleep(1)
else:
    raise SystemExit(f"z5: item {chave} nao apareceu")

garantir(HOST, "Loja fora", f"last(/{HOST}/{chave})<>0", 4)
