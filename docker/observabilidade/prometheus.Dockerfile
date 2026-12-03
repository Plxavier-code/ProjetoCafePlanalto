FROM prom/prometheus:v3.5.0 AS source
FROM alpine:3.22
RUN apk add --no-cache iproute2 ca-certificates curl bind-tools iputils
COPY --from=source /bin/prometheus /usr/local/bin/prometheus
COPY --from=source /bin/promtool /usr/local/bin/promtool
