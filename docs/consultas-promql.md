# Consultas PromQL

> Métricas `http_*` são suposição: conferir nomes e rótulos em `172.20.10.21:8000/metrics`.
> Os contêineres de um mesmo host compartilham o kernel: node_exporter pode mostrar números do host físico.

## Infraestrutura (USE)
| Painel | Consulta |
|---|---|
| CPU % | `100 * (1 - avg by (instance) (rate(node_cpu_seconds_total{job="node",mode="idle"}[5m])))` |
| Saturação (load) | `node_load1{job="node"}` |
| Memória % | `100 * (1 - node_memory_MemAvailable_bytes{job="node"} / node_memory_MemTotal_bytes{job="node"})` |
| Tráfego recebido | `rate(node_network_receive_bytes_total{job="node",device!="lo"}[5m]) * 8` |
| Erros de rede | `rate(node_network_receive_errs_total{job="node"}[5m])` |
| CPU por contêiner | `sum by (name) (rate(container_cpu_usage_seconds_total{job="cadvisor",name=~"clab-cafeplanalto-.*"}[5m]))` |
| Memória por contêiner | `container_memory_working_set_bytes{job="cadvisor",name=~"clab-cafeplanalto-.*"}` |

## Aplicação (RED)
| Painel | Consulta |
|---|---|
| Requisições/s | `sum(rate(http_requests_total{job="api"}[5m]))` |
| Erros % | `100 * loja:erros:ratio_5m` |
| Latência p95 | `loja:latencia_p95:5m` |
| Nginx req/s | `rate(nginx_http_requests_total{job="nginx"}[5m])` |
| Conexões no banco | `sum(pg_stat_database_numbackends{job="postgres"})` |
| Banco no ar | `pg_up{job="postgres"}` |

## Rede e sondas
| Painel | Consulta |
|---|---|
| Loja, DNS, ICMP | `probe_success{job=~"blackbox-.*"}` |
| Tempo da sonda | `probe_duration_seconds{job=~"blackbox-.*"}` |

## Negócio
| Painel | Consulta |
|---|---|
| Pedidos aceitos em 1 h | CONFIRMAR métrica; alternativa: `sum(increase(http_requests_total{job="api",method="POST",handler="/pedidos",status=~"2.."}[1h]))` |

## SLOs (janela de 1 h para a demonstração)
| SLO | Meta | SLI | Orçamento restante (1 = intacto) |
|---|---|---|---|
| Disponibilidade | 99% sem 5xx | `1 - sum(rate(http_requests_total{job="api",status=~"5.."}[1h])) / sum(rate(http_requests_total{job="api"}[1h]))` | `1 - (1 - SLI) / 0.01` |
| Latência | 95% até 500 ms | `sum(rate(http_request_duration_seconds_bucket{job="api",le="0.5"}[1h])) / sum(rate(http_request_duration_seconds_count{job="api"}[1h]))` | `1 - (1 - SLI) / 0.05` |

Substituir `SLI` pela expressão. O bucket `le="0.5"` precisa existir. O SLI medido na api não enxerga queda da WAN; para isso, mostrar também `avg_over_time(probe_success{job="blackbox-http"}[1h])`.
