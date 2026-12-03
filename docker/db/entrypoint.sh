#!/bin/sh
# --- ZABBIX (Pedro) ---
zabbix_agent2 -c /etc/zabbix/zabbix_agent2.conf &

# --- EXPORTERS (Dimi) ---
node_exporter --web.listen-address=:9100 &
DATA_SOURCE_NAME="postgresql://monitor:monitor123@172.20.10.22:5432/loja?sslmode=disable" postgres_exporter &

exec docker-entrypoint.sh "$@"
