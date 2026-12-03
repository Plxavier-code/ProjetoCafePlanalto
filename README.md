# Projeto Café Planalto

## Objetivo
Montar em Containerlab uma rede com matriz e filial, ligadas por uma WAN, que hospeda uma loja em três camadas (web, api, banco), e monitorá-la com duas pilhas: Zabbix e Prometheus/Grafana/Loki.

![Topologia](docs/topologia.png)

## Endereçamento
| Rede | Faixa | Uso |
|---|---|---|
| LAN Serviços | 172.20.10.0/24 | gateway .1, dns .10, web .20, api .21 (:8000), db .22 |
| WAN | 10.0.0.0/30 | r-matriz .1, r-filial .2 |
| LAN Filial | 172.20.20.0/24 | r-filial .1, cliente-carga .20, sonda .30 |
| LAN Gerência | 172.20.99.0/24 | r-matriz .1; zabbix-server .10, zabbix-web .11, zabbix-db .12, prometheus .20, alertmanager .21, grafana .22, loki .23 |
| Gerência do Containerlab | 172.30.0.0/24 | eth0; acesso às interfaces web. Nunca usada para coleta |

Portas da sw-gerencia: g1 r-matriz; g2 zabbix-server; g3 zabbix-web; g4 zabbix-db; g5 prometheus; g6 alertmanager; g7 grafana; g8 loki.

| Roteador | Interfaces |
|---|---|
| r-matriz | eth1 WAN 10.0.0.1; eth2 Serviços 172.20.10.1; eth3 Gerência 172.20.99.1 |
| r-filial | eth1 WAN 10.0.0.2; eth2 Filial 172.20.20.1 |

## Rotas
Roteamento estático entre r-matriz e r-filial pela WAN 10.0.0.0/30.
Nós da Gerência: `172.20.0.0/16` e `10.0.0.0/30` via `172.20.99.1`; DNS `172.20.10.10`.
Tabelas dos roteadores (colar a saída de `ip route`):

r-filial (omitidas a rota default e a 172.30.0.0/24, da gerência fora de banda):

    10.0.0.0/30 dev eth1 proto kernel scope link src 10.0.0.2
    172.20.10.0/24 via 10.0.0.1 dev eth1
    172.20.20.0/24 dev eth2 proto kernel scope link src 172.20.20.1
    172.20.99.0/24 via 10.0.0.1 dev eth1

r-matriz (mesmas omissões):

    10.0.0.0/30 dev eth1 proto kernel scope link src 10.0.0.1
    172.20.10.0/24 dev eth2 proto kernel scope link src 172.20.10.1
    172.20.20.0/24 via 10.0.0.2 dev eth1
    172.20.99.0/24 dev eth3 proto kernel scope link src 172.20.99.1

## Como usar
Requisitos: Linux, Docker Engine e Containerlab 0.83.0.

| Comando | O que faz |
|---|---|
| `make up` | Sobe o laboratório |
| `make test` | Testa a infraestrutura |
| `make test-app` | Testa a loja (esperado: 200) |
| `make recuperar NO=db` | Reconecta um nó após `docker stop` e `docker start` |
| `make rota-wan` | Restaura as rotas do r-filial pela WAN |
| `make down` | Derruba o laboratório |

IPs das interfaces web: `sudo containerlab inspect -t topologia.clab.yml`

## Zabbix
1. Rodar `make up` e aguardar o primeiro boot (alguns minutos).
2. Descobrir o IP eth0 do zabbix-web com `sudo containerlab inspect -t topologia.clab.yml` e abrir `http://IP:8080`.
3. Login inicial padrão do Zabbix: usuário `Admin`, senha `zabbix` (CONFIRMAR se a equipe trocou).
4. Importar os YAMLs da pasta `zabbix/`, nesta ordem:
   - Templates: Data collection > Templates > Import
   - Hosts: Data collection > Hosts > Import
   - Mapa: Monitoring > Maps > Import
   - Tipo de mídia: Alerts > Media types > Import
5. Nomes dos arquivos: PREENCHER.
6. Recriar o que a importação não traz (CONFIRMAR): token do Telegram, mídia do usuário, ação de notificação e dashboard.

## Problemas conhecidos
| Problema | O que fazer |
|---|---|
| Nó parado e reiniciado perde o eth1 | `make recuperar NO=nome` (validado em db e dns) |
| Rotas do r-filial após `ip link set eth1 up` | As rotas via 10.0.0.1 somem. Recuperar com `make rota-wan` |
| Imagens oficiais do Zabbix rodam sem root | Se `ip addr add` falhar, usar `user: root` |
| Primeiro boot do Zabbix demora | Aguardar a criação do esquema |
| Pouca memória (8 GB) | Limitar contêineres, subir só uma pilha, usar swap |

## Segredos
Tokens ficam em `.env`, fora do Git. Exceção documentada: senhas de laboratório `loja123` e `monitor123`.
