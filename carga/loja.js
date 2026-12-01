import http from 'k6/http';
import { check } from 'k6';

export const options = {
  scenarios: {
    loja: {
      executor: 'constant-arrival-rate',
      rate: 10,            // requisicoes por segundo
      timeUnit: '1s',
      duration: '30m',
      preAllocatedVUs: 20,
      maxVUs: 100,
    },
  },
};

const BASE = 'http://loja.cafeplanalto.lab';
const JSON_HDR = { headers: { 'Content-Type': 'application/json' } };

export default function () {
  if (Math.random() < 0.8) {
    const r = http.get(`${BASE}/produtos`);
    check(r, { 'catalogo 200': (x) => x.status === 200 });
  } else {
    const corpo = JSON.stringify({
      produto_id: 1 + Math.floor(Math.random() * 4),
      quantidade: 1 + Math.floor(Math.random() * 3),
    });
    const r = http.post(`${BASE}/pedidos`, corpo, JSON_HDR);
    check(r, { 'pedido 201': (x) => x.status === 201 });
  }
}