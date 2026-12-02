FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
      iproute2 iputils-ping curl dnsutils \
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir fastapi uvicorn "psycopg[binary,pool]" prometheus-client
WORKDIR /app
COPY app.py .
RUN apt-get update && apt-get install -y --no-install-recommends libpcre2-8-0 libssl3t64 \
    && rm -rf /var/lib/apt/lists/*
COPY --from=zabbix/zabbix-agent2:ubuntu-8.0-latest /usr/sbin/zabbix_agent2 /usr/sbin/zabbix_agent2
COPY zabbix_agent2.conf /etc/zabbix/zabbix_agent2.conf
COPY entrypoint.sh /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]