SHELL   := /bin/bash
TOPO    := topologia.clab.yml
BRIDGES := sw-servicos sw-gerencia sw-filial
C       := clab-cafeplanalto

.PHONY: build bridges up down wait test test-app logs	recuperar	rota-wan

build: observabilidade
	docker build -t cafeplanalto/roteador:latest docker/roteador
	docker build -t cafeplanalto/host:latest docker/host
	docker build -t cafeplanalto/dns:latest docker/dns
	docker build -t cafeplanalto/db:latest docker/db
	docker build -t cafeplanalto/api:latest docker/api
	docker build -t cafeplanalto/web:latest docker/web
	docker build -t cafeplanalto/carga:latest carga
	docker build -t cafeplanalto/zabbix-db:latest docker/zabbix-db
	docker build -t cafeplanalto/zabbix-server:latest docker/zabbix-server
	docker build -t cafeplanalto/zabbix-web:latest docker/zabbix-web

.PHONY: observabilidade
observabilidade:
	bash alertmanager/preparar.sh
	@for n in prometheus alertmanager grafana loki alloy cadvisor sonda; do \
		docker build -t cafeplanalto/$$n:latest -f docker/observabilidade/$$n.Dockerfile docker/observabilidade || exit 1; \
	done

bridges:
	sudo -v
	@for b in $(BRIDGES); do \
		ip link show $$b >/dev/null 2>&1 || sudo ip link add name $$b type bridge; \
		sudo ip link set $$b up; \
	done
	@sudo iptables -C FORWARD -i sw-+ -o sw-+ -j ACCEPT 2>/dev/null || \
		sudo iptables -I FORWARD -i sw-+ -o sw-+ -j ACCEPT

up: build bridges
	sudo containerlab deploy -t $(TOPO) --reconfigure	
	docker update --restart=no $$(docker ps -q --filter name=clab-cafeplanalto)
	-python3 zabbix/pos_up.py
	-python3 zabbix/z5_web.py
	-python3 zabbix/z6_triggers.py
	-python3 zabbix/z7_mapa.py
	-python3 zabbix/z8_telegram.py

mapa:
	python3 zabbix/z7_mapa.py

down:
	-sudo containerlab destroy -t $(TOPO) --cleanup
	-@for b in $(BRIDGES); do sudo ip link del $$b 2>/dev/null; done

wait:
	@echo "Aguardando a loja ficar pronta (ate 60s)..."
	@for i in $$(seq 1 30); do \
		if docker exec $(C)-cliente-carga curl -sf -o /dev/null http://loja.cafeplanalto.lab/health; then \
			echo "loja OK"; exit 0; \
		fi; \
		sleep 2; \
	done; \
	echo "A loja nao respondeu em 60s. Veja: make logs"; exit 1

test:
	@echo "=== traceroute filial -> web ==="
	docker exec $(C)-cliente-carga traceroute -n 172.20.10.20
	@echo "=== DNS a partir da filial ==="
	docker exec $(C)-cliente-carga dig +short loja.cafeplanalto.lab
	@echo "=== ping filial -> db ==="
	docker exec $(C)-cliente-carga ping -c 2 172.20.10.22

test-app: wait
	@echo "=== health ==="
	docker exec $(C)-cliente-carga curl -s -w "\nHTTP %{http_code}\n" http://loja.cafeplanalto.lab/health
	@echo "=== produtos ==="
	docker exec $(C)-cliente-carga curl -s -w "\nHTTP %{http_code}\n" http://loja.cafeplanalto.lab/produtos
	@echo "=== stub_status do nginx ==="
	docker exec $(C)-cliente-carga curl -s http://loja.cafeplanalto.lab/stub_status

logs:
	@for n in db api web cliente-carga; do \
		echo "=== $$n ==="; docker logs --tail 8 $(C)-$$n 2>&1; \
	done

recuperar:
	@test -n "$(NO)" || (echo "uso: make recuperar NO=db|dns|web|api|cliente-carga|sonda"; exit 1)
	./scripts/recuperar.sh $(NO)

rota-wan:
	docker exec clab-cafeplanalto-r-filial ip link set eth1 up
	docker exec clab-cafeplanalto-r-filial ip route replace 172.20.10.0/24 via 10.0.0.1
	docker exec clab-cafeplanalto-r-filial ip route replace 172.20.99.0/24 via 10.0.0.1
	docker exec clab-cafeplanalto-r-matriz ip route replace 172.20.20.0/24 via 10.0.0.2
	docker exec clab-cafeplanalto-r-filial ip route
	docker exec clab-cafeplanalto-r-matriz ip route