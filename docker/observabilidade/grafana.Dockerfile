FROM grafana/grafana:11.6.0
USER root
RUN apk add --no-cache iproute2 curl
