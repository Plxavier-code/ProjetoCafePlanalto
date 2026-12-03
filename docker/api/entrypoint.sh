#!/bin/sh
# --- ZABBIX (Pedro) ---
zabbix_agent2 -c /etc/zabbix/zabbix_agent2.conf &

# --- EXPORTERS (Dimi) ---
node_exporter --web.listen-address=:9100 &

exec "$@"
