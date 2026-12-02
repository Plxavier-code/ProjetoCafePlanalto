FROM postgres:16-alpine
RUN apk add --no-cache iproute2 iputils
COPY init.sql /docker-entrypoint-initdb.d/init.sql
RUN apk add --no-cache pcre2
COPY --from=zabbix/zabbix-agent2:alpine-8.0-latest /usr/sbin/zabbix_agent2 /usr/sbin/zabbix_agent2
COPY --from=zabbix/zabbix-agent2:alpine-8.0-latest /usr/sbin/zabbix-agent2-plugin/postgresql /usr/sbin/zabbix-agent2-plugin/postgresql
COPY zabbix_agent2.conf /etc/zabbix/zabbix_agent2.conf
COPY entrypoint.sh /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
CMD ["postgres"]