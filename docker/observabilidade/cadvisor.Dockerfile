FROM gcr.io/cadvisor/cadvisor:v0.49.2
USER root
RUN apk add --no-cache iproute2
