FROM prom/blackbox-exporter:v0.26.0 AS source
FROM alpine:3.22
RUN apk add --no-cache iproute2 ca-certificates curl bind-tools iputils
COPY --from=source /bin/blackbox_exporter /usr/local/bin/blackbox_exporter
