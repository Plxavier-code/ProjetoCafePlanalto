FROM coredns/coredns:1.11.3 AS coredns
FROM alpine:3.20
RUN apk add --no-cache iproute2 iputils traceroute bind-tools
COPY --from=coredns /coredns /usr/local/bin/coredns
RUN apk add --no-cache pcre2
COPY --from=zabbix/zabbix-agent2:alpine-8.0-latest /usr/sbin/zabbix_agent2 /usr/sbin/zabbix_agent2
COPY zabbix_agent2.conf /etc/zabbix/zabbix_agent2.conf
COPY entrypoint.sh /entrypoint.sh
COPY --from=prom/node-exporter:v1.9.1 /bin/node_exporter /usr/local/bin/node_exporter
ENTRYPOINT ["/entrypoint.sh"]
CMD ["coredns", "-conf", "/etc/coredns/Corefile"]
