FROM nginx:1.27-alpine
RUN apk add --no-cache iproute2 iputils curl bind-tools
COPY default.conf /etc/nginx/conf.d/default.conf
COPY index.html /usr/share/nginx/html/index.html
RUN apk add --no-cache pcre2
COPY --from=zabbix/zabbix-agent2:alpine-8.0-latest /usr/sbin/zabbix_agent2 /usr/sbin/zabbix_agent2
COPY zabbix_agent2.conf /etc/zabbix/zabbix_agent2.conf
COPY entrypoint.sh /entrypoint.sh
COPY --from=prom/node-exporter:v1.9.1 /bin/node_exporter /usr/local/bin/node_exporter
COPY --from=nginx/nginx-prometheus-exporter:1.4.2 /usr/bin/nginx-prometheus-exporter /usr/local/bin/nginx-prometheus-exporter
ENTRYPOINT ["/entrypoint.sh"]
CMD ["nginx", "-g", "daemon off;"]
