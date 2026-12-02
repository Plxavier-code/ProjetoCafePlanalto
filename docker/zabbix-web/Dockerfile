FROM zabbix/zabbix-web-nginx-pgsql:alpine-8.0-latest
USER root
RUN apk add --no-cache iproute2 su-exec
COPY entrypoint.sh /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
