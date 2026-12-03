# Projeto Café Planalto: relatório
Equipe: Pedro, Dimi e Davi

## 1. Introdução
O projeto reproduz a rede de uma empresa com matriz e filial, que depende de uma loja acessada pela WAN. O objetivo é construir o ambiente de forma reproduzível, monitorá-lo, provocar falhas e comparar o que duas abordagens de monitoramento mostram: Zabbix e a combinação Prometheus, Grafana e Loki.

## 2. Arquitetura
![Topologia](../docs/topologia.png)

A matriz tem a LAN de serviços (172.20.10.0/24), com DNS, servidor web, api e banco PostgreSQL. A filial (172.20.20.0/24) alcança a matriz pelo enlace WAN 10.0.0.0/30, entre r-filial e r-matriz, com rotas estáticas. A LAN Gerência (172.20.99.0/24), ligada ao r-matriz, recebe as ferramentas de monitoramento: o Zabbix já está no ar, e Prometheus, Alertmanager, Grafana e Loki ainda serão adicionados. A coleta usa somente as redes de dados, nunca a rede de gerência do Containerlab (172.30.0.0/24), para que falhas na rede monitorada sejam percebidas.

A conectividade base foi verificada: o traceroute passa por 172.20.20.1, 10.0.0.1 e 172.20.10.20, o dig resolve a loja e o teste da aplicação retorna 200. A injeção de 800 ms de atraso e de 20% de erros também foi validada.

## 3. Decisões
| Decisão | Justificativa |
|---|---|
| Containerlab | Topologia descrita em arquivo e recriada por comando |
| Roteamento estático | Rede pequena, com um único caminho entre matriz e filial |
| PostgreSQL também no Zabbix | Mesma tecnologia da loja, uma imagem a menos para aprender |
| Telegram para notificações | Entrega no celular; o Alertmanager tem receptor nativo |
| Zabbix na versão LTS mais recente | Suporte mais longo. Versão: 8.0.0 |
| Retenção do Prometheus de 3 dias e limites de memória | Computadores com recursos limitados |
| Sonda blackbox na filial | A medição atravessa a WAN, como o usuário |
| Logs em JSON no Loki | Permitem filtrar por campos como status |
| Segredos em .env | Evita publicar tokens no Git |

## 4. SLOs
| SLO | SLI | Meta | Orçamento de erro |
|---|---|---|---|
| Disponibilidade | Proporção de requisições sem resposta 5xx | 99% | 1% das requisições |
| Latência | Proporção de requisições atendidas em até 500 ms | 95% | 5% das requisições |

A janela é de 1 hora, adequada à demonstração; em produção seria usual uma janela de semanas, como 30 dias. As metas são compatíveis com os experimentos de caos: 20% de erros consome o orçamento de disponibilidade rapidamente, e 800 ms de atraso viola o limite de latência. Como o SLI é medido na api, uma queda da WAN não aparece nele e é acompanhada pela sonda na filial.

## 5. Comparação entre as ferramentas
| Critério | Zabbix | Prometheus, Grafana e Loki |
|---|---|---|
| Memória medida (docker stats) | 194 MiB (server 43, web 54, db 97) | PREENCHER |
| Tempo para detectar as falhas | Latência: 3 a 4 min; demais: PREENCHER | PREENCHER |
| Esforço de configuração | PREENCHER | PREENCHER |
| Reprodutibilidade | PREENCHER | PREENCHER |

Memória do laboratório base: PREENCHER

## 6. Ensaio de falhas
No Zabbix, a queda de enlace gerou "Unavailable by ICMP ping" (High), enquanto a latência gerou "High ICMP ping response time" (Warning), com 300 ms e 0% de perda, 3 a 4 minutos após a injeção. Após a falha do enlace, religar a eth1 não recriou as rotas do r-filial via 10.0.0.1; foi necessário `make rota-wan`, e os problemas ficaram abertos por 9 minutos.

Falha 2, demais falhas e a visão do Prometheus: PREENCHER.

## 7. Conclusão
PREENCHER após os ensaios.
