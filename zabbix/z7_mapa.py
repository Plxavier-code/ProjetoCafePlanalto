#!/usr/bin/env python3
"""Z7: mapa de rede da Cafe Planalto. Idempotente. Requer ZABBIX_TOKEN no .env."""
import json
import os
import subprocess
import sys
import urllib.request

NOME_MAPA = "Cafe Planalto - Topologia"
ROTEADORES = {"r-matriz": (160, 130), "r-filial": (640, 130)}
SERVIDORES = {"dns": (20, 360), "web": (150, 360), "api": (280, 360), "db": (410, 360)}
FILIAL = {"cliente-carga": (580, 360), "sonda": (710, 360)}
LIGACOES = (
    [("r-matriz", n) for n in SERVIDORES]
    + [("r-filial", n) for n in FILIAL]
    + [("r-matriz", "r-filial")]
)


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
        ["docker", "inspect", "-f",
         "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}",
         "clab-cafeplanalto-zabbix-web"],
        capture_output=True, text=True,
    ).stdout.strip()
    if not ip:
        sys.exit("z7: conteiner zabbix-web nao encontrado")
    return f"http://{ip}:8080/api_jsonrpc.php"


TOKEN = ler_env("ZABBIX_TOKEN")
if not TOKEN:
    sys.exit("z7: ZABBIX_TOKEN ausente no .env")
URL = url_api()


def api(metodo, params):
    req = urllib.request.Request(
        URL,
        json.dumps({"jsonrpc": "2.0", "method": metodo, "params": params, "id": 1}).encode(),
        {"Content-Type": "application/json-rpc", "Authorization": "Bearer " + TOKEN},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        r = json.load(resp)
    if "error" in r:
        raise SystemExit(f"ERRO em {metodo}: {r['error']}")
    return r["result"]


def icone(tentativas):
    imagens = api("image.get", {"output": ["imageid", "name"], "filter": {"imagetype": 1}})
    for partes in tentativas:
        for img in imagens:
            if all(p.lower() in img["name"].lower() for p in partes):
                return img["imageid"]
    return imagens[0]["imageid"]


def chave_trafego(host, prefixo):
    itens = api("item.get", {
        "host": host,
        "search": {"key_": prefixo, "name": "eth1"},
        "filter": {"state": 0},
        "output": ["key_", "lastclock"],
    })
    if not itens:
        return None
    return max(itens, key=lambda i: int(i["lastclock"]))["key_"]


nomes = list(ROTEADORES) + list(SERVIDORES) + list(FILIAL)
hosts = {h["host"]: h["hostid"] for h in api("host.get", {"filter": {"host": nomes}, "output": ["hostid", "host"]})}
for n in nomes:
    if n not in hosts:
        print(f"z7: aviso: host {n} nao existe no Zabbix; fora do mapa")

ico_router = icone([["router", "96"], ["router"]])
ico_server = icone([["server", "96"], ["server"]])

selements, ids = [], {}
for grupo, ico in ((ROTEADORES, ico_router), (SERVIDORES, ico_server), (FILIAL, ico_server)):
    for nome, (x, y) in grupo.items():
        if nome not in hosts:
            continue
        sid = str(len(selements) + 1)
        ids[nome] = sid
        selements.append({
            "selementid": sid, "elementtype": 0,
            "elements": [{"hostid": hosts[nome]}],
            "iconid_off": ico, "x": x, "y": y, "label": nome,
        })

gatilhos = {
    t["description"]: t["triggerid"]
    for t in api("trigger.get", {
        "filter": {"description": ["CP: Enlace WAN fora", "CP: r-filial inacessivel"]},
        "output": ["triggerid", "description"],
    })
}

rx = chave_trafego("r-matriz", "net.if.in[")
tx = chave_trafego("r-matriz", "net.if.out[")
rotulo_wan = "WAN 10.0.0.0/30"
if rx and tx:
    rotulo_wan += "\nrx {?last(/r-matriz/" + rx + ")}  tx {?last(/r-matriz/" + tx + ")}"
else:
    print("z7: aviso: itens de trafego do eth1 do r-matriz nao encontrados; link sem rotulo de trafego")

links = []
for a, b in LIGACOES:
    if a not in ids or b not in ids:
        continue
    link = {"selementid1": ids[a], "selementid2": ids[b], "drawtype": 2, "color": "00AA00"}
    if (a, b) == ("r-matriz", "r-filial"):
        link["label"] = rotulo_wan
        link["indicator_type"] = 1  # a cor do link passa a vir dos triggers
        link["linktriggers"] = [
            {"triggerid": gatilhos[d], "color": cor, "drawtype": 2}
            for d, cor in (("CP: Enlace WAN fora", "DD0000"), ("CP: r-filial inacessivel", "F57C00"))
            if d in gatilhos
        ]
    links.append(link)

mapa = {
    "name": NOME_MAPA, "width": 900, "height": 520,
    "label_type": 0, "label_location": 0,
    "highlight": 1, "markelements": 1, "expandproblem": 1,
    "selements": selements, "links": links,
}
achados = api("map.get", {"filter": {"name": NOME_MAPA}, "output": ["sysmapid"]})
if achados:
    mapa["sysmapid"] = achados[0]["sysmapid"]
    api("map.update", mapa)
    mid = mapa["sysmapid"]
else:
    mid = api("map.create", mapa)["sysmapids"][0]
print(f"z7: mapa pronto com {len(selements)} elementos e {len(links)} links")
print(URL.replace("api_jsonrpc.php", f"zabbix.php?action=map.view&sysmapid={mid}"))
