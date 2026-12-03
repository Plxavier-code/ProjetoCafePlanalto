#!/bin/bash
# Reconecta um no na rede do laboratorio depois de "docker stop" + "docker start".
# Uso: scripts/recuperar.sh db|dns|web|api|cliente-carga|sonda|zabbix-server|zabbix-web|zabbix-db
set -e
NO="$1"

case "$NO" in
  dns)           BR=sw-servicos; PORTA=s2; IP=172.20.10.10/24; GW=172.20.10.1 ;;
  web)           BR=sw-servicos; PORTA=s3; IP=172.20.10.20/24; GW=172.20.10.1 ;;
  api)           BR=sw-servicos; PORTA=s4; IP=172.20.10.21/24; GW=172.20.10.1 ;;
  db)            BR=sw-servicos; PORTA=s5; IP=172.20.10.22/24; GW=172.20.10.1 ;;
  cliente-carga) BR=sw-filial;   PORTA=f2; IP=172.20.20.20/24; GW=172.20.20.1 ;;
  sonda)         BR=sw-filial;   PORTA=f3; IP=172.20.20.30/24; GW=172.20.20.1 ;;
  zabbix-server) BR=sw-gerencia; PORTA=g2; IP=172.20.99.10/24; GW=172.20.99.1 ;;
  zabbix-web)    BR=sw-gerencia; PORTA=g3; IP=172.20.99.11/24; GW=172.20.99.1 ;;
  zabbix-db)     BR=sw-gerencia; PORTA=g4; IP=172.20.99.12/24; GW=172.20.99.1 ;;
  prometheus)    BR=sw-gerencia; PORTA=g5; IP=172.20.99.20/24; GW=172.20.99.1 ;;
  alertmanager)  BR=sw-gerencia; PORTA=g6; IP=172.20.99.21/24; GW=172.20.99.1 ;;
  grafana)       BR=sw-gerencia; PORTA=g7; IP=172.20.99.22/24; GW=172.20.99.1 ;;
  loki)          BR=sw-gerencia; PORTA=g8; IP=172.20.99.23/24; GW=172.20.99.1 ;;
  alloy)         BR=sw-gerencia; PORTA=g9; IP=172.20.99.24/24; GW=172.20.99.1 ;;
  cadvisor)      BR=sw-gerencia; PORTA=g10; IP=172.20.99.25/24; GW=172.20.99.1 ;;
  *) echo "uso: $0 db|dns|web|api|cliente-carga|sonda|zabbix-server|zabbix-web|zabbix-db|prometheus|alertmanager|grafana|loki|alloy|cadvisor"; exit 1 ;;
esac

C="clab-cafeplanalto-$NO"
TMP="tmp-$NO"
ENDERECO="${IP%/*}"

# garante que o conteiner esta rodando
[ "$(docker inspect -f '{{.State.Running}}' "$C")" = "true" ] || docker start "$C" >/dev/null
PID=$(docker inspect -f '{{.State.Pid}}' "$C")

# a bridge precisa existir no host
if ! ip link show "$BR" >/dev/null 2>&1; then
  echo "ERRO: a bridge $BR nao existe no host. Rode: make down && make up"
  exit 1
fi

# se o eth1 ja tem o IP certo, nao ha o que fazer
if docker exec "$C" ip -4 addr show eth1 2>/dev/null | grep -q "$ENDERECO"; then
  echo "$NO ja esta conectado; nada a fazer"; exit 0
fi

# remove restos de uma tentativa anterior (eth1 sem IP ou porta solta no host)
docker exec "$C" ip link del eth1 2>/dev/null || true
sudo ip link del "$PORTA" 2>/dev/null || true

# refaz o veth: uma ponta na bridge do host, a outra como eth1 dentro do conteiner
sudo ip link add "$PORTA" type veth peer name "$TMP"
sudo ip link set "$TMP" netns "$PID" name eth1
sudo ip link set "$PORTA" master "$BR" up

# mesma configuracao do bloco exec da topologia
docker exec "$C" ip link set eth1 up
docker exec "$C" ip addr add "$IP" dev eth1
docker exec "$C" ip route add 172.20.0.0/16 via "$GW"
docker exec "$C" ip route add 10.0.0.0/30 via "$GW"
docker exec "$C" sh -c "echo 'nameserver 172.20.10.10' > /etc/resolv.conf"

echo "$NO reconectado: $(docker exec "$C" ip -br addr show eth1)"
