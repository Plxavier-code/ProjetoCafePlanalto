#!/usr/bin/env python3
"""Z6: triggers de rede com dependencias. Idempotente. Requer ZABBIX_TOKEN no .env."""
import json, os, urllib.request

def _url_api():
    if os.environ.get("ZABBIX_URL"):
        return os.environ["ZABBIX_URL"]
    import subprocess
    ip = subprocess.run(
        ["docker", "inspect", "-f",
         "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}",
         "clab-cafeplanalto-zabbix-web"],
        capture_output=True, text=True,
    ).stdout.strip()
    if not ip:
        raise SystemExit("z6: conteiner zabbix-web nao encontrado")
    return f"http://{ip}:8080/api_jsonrpc.php"


URL = _url_api()
if "ZABBIX_TOKEN" not in os.environ and os.path.exists(".env"):
    for linha in open(".env"):
        if linha.startswith("ZABBIX_TOKEN="):
            os.environ["ZABBIX_TOKEN"] = linha.split("=", 1)[1].strip()
TOKEN = os.environ["ZABBIX_TOKEN"]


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


REDE = ["wan-r-filial", "r-filial", "cliente-carga", "sonda"]
for h in REDE:  # a chave icmpping precisa existir
    if not api("item.get", {"host": h, "filter": {"key_": "icmpping"}, "output": ["itemid"]}):
        raise SystemExit(f"Host {h} sem item icmpping")

# 1) desabilita as triggers 'Unavailable by ICMP ping' do template (evita cascata)
for h in REDE:
    for t in api("trigger.get", {"host": h, "search": {"description": "Unavailable by ICMP ping"},
                                 "output": ["triggerid", "description"]}):
        api("trigger.update", {"triggerid": t["triggerid"], "status": 1})
        print(f"off {h}: {t['description']}")

# 2) triggers proprias
wan = garantir("wan-r-filial", "CP: Enlace WAN fora", "max(/wan-r-filial/icmpping,#3)=0", 5)
rf = garantir("r-filial", "CP: r-filial inacessivel", "max(/r-filial/icmpping,#3)=0 and last(/wan-r-filial/icmpping)=1", 4)
cc = garantir("cliente-carga", "CP: cliente-carga inacessivel", "max(/cliente-carga/icmpping,#3)=0 and last(/r-filial/icmpping)=1", 4)
so = garantir("sonda", "CP: sonda inacessivel", "max(/sonda/icmpping,#3)=0 and last(/r-filial/icmpping)=1", 4)

# 3) dependencias
for filho, pai in [(rf, wan), (cc, rf), (so, rf)]:
    api("trigger.update", {"triggerid": filho, "dependencies": [{"triggerid": pai}]})
print("dependencias ok")

# 4) diagnostico: triggers dos servidores para Z6 (CPU, servico, host indisponivel)
for h in ["api", "db", "dns", "web"]:
    for t in api("trigger.get", {"host": h, "output": ["description", "priority", "status"]}):
        d = t["description"].lower()
        if any(k in d for k in ("cpu", "service", "not available", "unavailable")):
            print(f"  [{h}] prio={t['priority']} status={t['status']} {t['description']}")

# 5) r-filial: o SNMP tambem atravessa a WAN; evita o problema extra "No SNMP data collection"
for t in api("trigger.get", {"host": "r-filial", "search": {"description": "No SNMP data collection"},
                             "output": ["triggerid", "description"]}):
    try:
        api("trigger.update", {"triggerid": t["triggerid"], "dependencies": [{"triggerid": wan}, {"triggerid": rf}]})
        print("dep r-filial: No SNMP data collection -> CP: Enlace WAN fora, CP: r-filial inacessivel")
    except SystemExit:
        api("trigger.update", {"triggerid": t["triggerid"], "status": 1})
        print("off r-filial: No SNMP data collection (dependencia recusada em trigger herdada)")

# 6) ruido: swap do host visto de dentro dos conteineres nao indica falha da loja
for h in ["api", "db", "dns", "web"]:
    for t in api("trigger.get", {"host": h, "search": {"description": "High swap space usage"},
                                 "output": ["triggerid", "description"]}):
        api("trigger.update", {"triggerid": t["triggerid"], "status": 1})
        print(f"off {h}: {t['description']}")

# 7) eth1 dos roteadores: o Link down duplica o "CP: Enlace WAN fora"
for h in ["r-matriz", "r-filial"]:
    for t in api("trigger.get", {"host": h, "search": {"description": "eth1(): Link down"},
                                 "filter": {"status": 0},
                                 "output": ["triggerid", "description"]}):
        api("trigger.update", {"triggerid": t["triggerid"], "status": 1})
        print(f"off {h}: {t['description']}")
