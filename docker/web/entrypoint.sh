#!/bin/sh
# --- ZABBIX (Pedro) ---
zabbix_agent2 -c /etc/zabbix/zabbix_agent2.conf &

# --- EXPORTERS (Dimi) ---

exec /docker-entrypoint.sh "$@"
