#!/bin/sh
# espera o containerlab terminar a rede (o ultimo passo do exec grava o DNS)
i=0
until grep -q 172.20.10.10 /etc/resolv.conf 2>/dev/null || [ $i -ge 120 ]; do
  i=$((i+1)); sleep 1
done
chown zabbix:zabbix /dev/stdout /dev/stderr 2>/dev/null || chmod a+rw /dev/stdout /dev/stderr 2>/dev/null || true
exec su-exec zabbix:zabbix /usr/bin/docker-entrypoint "$@"
