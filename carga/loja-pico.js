// PROPOSTA. CONFIRMAR o corpo do POST /pedidos no código da api.
import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE = __ENV.BASE_URL || 'http://loja.cafeplanalto.lab';

export const options = {
  stages: [
    { duration: '1m', target: 5 },
    { duration: '2m', target: 30 },
    { duration: '1m', target: 5 },
  ],
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: ['p(95)<500'],
  },
};

export default function () {
  check(http.get(`${BASE}/produtos`), { 'produtos 200': (r) => r.status === 200 });
  const corpo = JSON.stringify({ produto_id: 1, quantidade: 1 });
  const r = http.post(`${BASE}/pedidos`, corpo, { headers: { 'Content-Type': 'application/json' } });
  check(r, { 'pedido aceito': (x) => x.status === 200 || x.status === 201 });
  sleep(1);
}
