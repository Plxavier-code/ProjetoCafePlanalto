import asyncio
import json
import os
import random
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest
from psycopg_pool import ConnectionPool
from pydantic import BaseModel

DSN = (f"host={os.getenv('DB_HOST', '172.20.10.22')} dbname={os.getenv('DB_NAME', 'loja')} "
       f"user={os.getenv('DB_USER', 'loja')} password={os.getenv('DB_PASSWORD', 'loja123')}")

# open=False: a api sobe mesmo se o banco ainda nao estiver pronto
pool = ConnectionPool(DSN, min_size=2, max_size=10, timeout=3, open=False,
                      check=ConnectionPool.check_connection)

# ---------- Metricas (o Prometheus acrescenta _total nos Counters) ----------
REQS = Counter("http_requests", "Requisicoes HTTP", ["rota", "metodo", "status"])
DUR = Histogram("http_request_duration_seconds", "Duracao das requisicoes", ["rota"],
                buckets=(0.05, 0.1, 0.25, 0.3, 0.5, 1, 2.5, 5))
PEDIDOS = Counter("pedidos_criados", "Pedidos criados")
VALOR = Counter("pedidos_valor_reais", "Faturamento em reais")
EM_USO = Gauge("db_pool_conexoes_em_uso", "Conexoes do pool em uso")
EM_USO.set_function(
    lambda: (lambda s: s.get("pool_size", 0) - s.get("pool_available", 0))(pool.get_stats())
)

caos = {"latencia_ms": 0, "taxa_erro": 0.0}
ROTAS = {"/produtos", "/pedidos", "/health", "/metrics", "/admin/caos"}


def log(nivel, **campos):
    print(json.dumps({"timestamp": datetime.now(timezone.utc).isoformat(), "nivel": nivel, **campos},
                     ensure_ascii=False), flush=True)


@asynccontextmanager
async def lifespan(app):
    pool.open(wait=False)
    yield
    pool.close()


app = FastAPI(lifespan=lifespan)


@app.middleware("http")
async def observar(request: Request, call_next):
    inicio = time.perf_counter()
    trace_id = request.headers.get("x-request-id") or os.urandom(8).hex()
    # qualquer caminho desconhecido vira "outra": evita explosao de cardinalidade
    rota = request.url.path if request.url.path in ROTAS else "outra"
    status = 500
    try:
        if rota in ("/produtos", "/pedidos"):
            if caos["latencia_ms"] > 0:
                await asyncio.sleep(caos["latencia_ms"] / 1000)
            if random.random() < caos["taxa_erro"]:
                status = 500
                return JSONResponse({"erro": "falha injetada"}, status_code=500)
        resp = await call_next(request)
        status = resp.status_code
        return resp
    finally:
        dur = time.perf_counter() - inicio
        REQS.labels(rota, request.method, str(status)).inc()
        DUR.labels(rota).observe(dur)
        if rota != "/metrics":
            log("ERROR" if status >= 500 else "INFO", rota=rota, metodo=request.method,
                status=status, duracao_ms=round(dur * 1000, 1), trace_id=trace_id)


def banco_indisponivel(e):
    log("ERROR", mensagem=f"erro de conexao com o banco: {e}")
    raise HTTPException(503, "banco indisponivel")


@app.get("/produtos")
def produtos():
    try:
        with pool.connection() as c:
            rows = c.execute("SELECT id, nome, preco FROM produtos ORDER BY id").fetchall()
    except Exception as e:
        banco_indisponivel(e)
    return [{"id": r[0], "nome": r[1], "preco": float(r[2])} for r in rows]


class Pedido(BaseModel):
    produto_id: int
    quantidade: int = 1


@app.post("/pedidos", status_code=201)
def criar_pedido(p: Pedido):
    try:
        with pool.connection() as c:
            row = c.execute("SELECT preco FROM produtos WHERE id=%s", (p.produto_id,)).fetchone()
            if not row:
                raise HTTPException(404, "produto inexistente")
            total = float(row[0]) * p.quantidade
            pid = c.execute(
                "INSERT INTO pedidos (produto_id, quantidade, valor) VALUES (%s,%s,%s) RETURNING id",
                (p.produto_id, p.quantidade, total)).fetchone()[0]
    except HTTPException:
        raise
    except Exception as e:
        banco_indisponivel(e)
    PEDIDOS.inc()
    VALOR.inc(total)
    return {"id": pid, "valor": total}


@app.get("/health")
def health():
    try:
        with pool.connection() as c:
            c.execute("SELECT 1")
    except Exception as e:
        banco_indisponivel(e)
    return {"status": "ok"}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


class Caos(BaseModel):
    latencia_ms: int | None = None
    taxa_erro: float | None = None


@app.post("/admin/caos")
def definir_caos(c: Caos):
    if c.latencia_ms is not None:
        caos["latencia_ms"] = c.latencia_ms
    if c.taxa_erro is not None:
        caos["taxa_erro"] = c.taxa_erro
    log("WARN", mensagem=f"caos alterado: {caos}")
    return caos