# Quadro do barema

| Item | Dono | Status | Evidência |
|---|---|---|---|
| I: roteamento estático | Pedro | Feito; falta provar no PC do Dimi | traceroute por 172.20.20.1, 10.0.0.1, 172.20.10.20 |
| I: DNS | Pedro | Feito; falta provar no PC do Dimi | dig resolve a loja |
| I: ambiente reproduzível | Pedro | Feito; falta provar no PC do Dimi | |
| I4: diagrama, endereçamento e rotas | Davi | Em andamento | docs/topologia.png, README.md |
| A: loja em três camadas, instrumentação, carga contínua | Pedro | Feito | make test-app 200; commit 7bfa931 |
| Z1 servidor e banco | Pedro | Pronto e versionado (ramo pedro/zabbix) | Zabbix 8.0.0 |
| Z2 agentes | Pedro | Pronto e versionado (ramo pedro/zabbix) | zabbix/hosts-servidores.yaml |
| Z3 SNMP com LLD | Pedro | Pronto e versionado (ramo pedro/zabbix) | zabbix/hosts-rede.yaml |
| Z4 ICMP | Pedro | Pronto e versionado (ramo pedro/zabbix) | zabbix/hosts-rede.yaml |
| Z5 cenário web | Pedro | Pendente | |
| Z6 triggers e dependências | Pedro | Pendente | |
| Z7 mapa | Pedro | Pendente | |
| Z8 dashboard e Telegram | Pedro | Pendente | |
| P1 exporters | Dimi | Pendente | |
| P2 blackbox | Dimi | Pendente | |
| P3 alertas | Dimi | Pendente | |
| P4 dashboards | Dimi | Pendente | |
| O1 Loki | Dimi | Pendente | |
| O2 correlação | Dimi | Pendente | |
| O3 SLOs: definição e consultas | Davi | Rascunho; falta validar | docs/consultas-promql.md |
| O3 painel de orçamento de erro | Dimi | Pendente | |
| Falhas 1, 2, 3 | Os três | Ensaiadas no Zabbix; falta Prometheus e prints | relatorio/ensaio-falhas.md |
| Falhas 4, 5, 6, 7 | Os três | Ensaiadas | PREENCHER |
| Combinações de falhas | Os três | Pendente | |
| Relatório comparativo | Davi | Seções 1 a 4 em rascunho | relatorio/relatorio.md |
| README e organização | Davi | Rascunho | README.md |
| Arguição individual | Os três | Pendente | |
