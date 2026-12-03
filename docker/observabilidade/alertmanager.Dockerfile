FROM prom/alertmanager:v0.28.1 AS source
FROM alpine:3.22
RUN apk add --no-cache iproute2 ca-certificates curl bind-tools iputils
COPY --from=source /bin/alertmanager /usr/local/bin/alertmanager
COPY --from=source /bin/amtool /usr/local/bin/amtool
