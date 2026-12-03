FROM postgres:16-alpine
RUN apk add --no-cache iproute2 iputils
COPY init.sql /docker-entrypoint-initdb.d/init.sql
RUN apk add --no-cache pcre2
COPY --from=zabbix/zabbix-agent2:alpine-8.0-latest /usr/sbin/zabbix_agent2 /usr/sbin/zabbix_agent2
COPY --from=zabbix/zabbix-agent2:alpine-8.0-latest /usr/sbin/zabbix-agent2-plugin/postgresql /usr/sbin/zabbix-agent2-plugin/postgresql
COPY zabbix_agent2.conf /etc/zabbix/zabbix_agent2.conf
COPY entrypoint.sh /entrypoint.sh
COPY --from=prom/node-exporter:v1.9.1 /bin/node_exporter /usr/local/bin/node_exporter
COPY --from=prometheuscommunity/postgres-exporter:v0.17.1 /bin/postgres_exporter /usr/local/bin/postgres_exporter
ENTRYPOINT ["/entrypoint.sh"]
CMD ["postgres"]
