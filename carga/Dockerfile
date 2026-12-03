FROM grafana/k6:0.54.0 AS k6
FROM alpine:3.20
RUN apk add --no-cache iproute2 iputils traceroute curl bind-tools
COPY --from=k6 /usr/bin/k6 /usr/local/bin/k6
COPY loja.js /loja.js
COPY loja-pico.js /loja-pico.js
# o contêiner sobe antes de rede e DNS estarem prontos; o loop tenta de novo
CMD ["sh", "-c", "while true; do k6 run --quiet /loja.js; sleep 2; done"]