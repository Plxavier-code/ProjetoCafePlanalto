# Ficha de ensaio de falhas

Combinações (ex.: 3 com 5): usar o mesmo modelo.

## Falha 1: WAN
- Horário de início / detecção / recuperação: PREENCHER (problemas abertos por 9 min)
- Comando:
- O que o Zabbix mostrou: "Unavailable by ICMP ping" (High)
- O que o Prometheus, Grafana e Loki mostraram:
- Causa: enlace derrubado; ip link set eth1 up sozinho não recria as rotas via 10.0.0.1 no r-filial
- Recuperação: make rota-wan
- Prints: pendente (Zabbix: Problems > History)

## Falha 2: Rota
- Horário de início / detecção / recuperação:
- Comando:
- O que o Zabbix mostrou: ensaiada; PREENCHER o observado
- O que o Prometheus, Grafana e Loki mostraram:
- Causa:
- Recuperação:
- Prints: pendente (Zabbix: Problems > History)

## Falha 3: Latência
- Horário de início / detecção / recuperação: detecção 3 a 4 min após o início; horários PREENCHER
- Comando: tc qdisc add (PREENCHER comando completo)
- O que o Zabbix mostrou: "High ICMP ping response time" (Warning), 300 ms, perda 0%
- O que o Prometheus, Grafana e Loki mostraram:
- Causa:
- Recuperação:
- Prints: pendente (Zabbix: Problems > History)

## Falha 4: PREENCHER nome
- Horário de início / detecção / recuperação:
- Comando:
- O que o Zabbix mostrou:
- O que o Prometheus, Grafana e Loki mostraram:
- Causa:
- Recuperação:
- Prints:

## Falha 5: PREENCHER nome
- Horário de início / detecção / recuperação:
- Comando:
- O que o Zabbix mostrou:
- O que o Prometheus, Grafana e Loki mostraram:
- Causa:
- Recuperação:
- Prints:

## Falha 6: PREENCHER nome
- Horário de início / detecção / recuperação:
- Comando:
- O que o Zabbix mostrou:
- O que o Prometheus, Grafana e Loki mostraram:
- Causa:
- Recuperação:
- Prints:

## Falha 7: PREENCHER nome
- Horário de início / detecção / recuperação:
- Comando:
- O que o Zabbix mostrou:
- O que o Prometheus, Grafana e Loki mostraram:
- Causa:
- Recuperação:
- Prints:
