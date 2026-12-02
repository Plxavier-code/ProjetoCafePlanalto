FROM coredns/coredns:1.11.3 AS coredns
FROM alpine:3.20
RUN apk add --no-cache iproute2 iputils traceroute bind-tools
COPY --from=coredns /coredns /usr/local/bin/coredns
COPY entrypoint.sh /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
CMD ["coredns", "-conf", "/etc/coredns/Corefile"]