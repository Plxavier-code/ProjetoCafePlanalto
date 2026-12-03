FROM grafana/loki:3.4.2 AS source
FROM alpine:3.22
RUN apk add --no-cache iproute2 ca-certificates curl bind-tools iputils
COPY --from=source /usr/bin/loki /usr/local/bin/loki
