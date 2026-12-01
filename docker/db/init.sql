CREATE TABLE produtos (
    id    SERIAL PRIMARY KEY,
    nome  TEXT NOT NULL,
    preco NUMERIC(10,2) NOT NULL
);

CREATE TABLE pedidos (
    id         SERIAL PRIMARY KEY,
    produto_id INT NOT NULL REFERENCES produtos(id),
    quantidade INT NOT NULL,
    valor      NUMERIC(10,2) NOT NULL,
    criado_em  TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO produtos (nome, preco) VALUES
  ('Cafe Bourbon Amarelo 250g', 42.90),
  ('Cafe Catuai Vermelho 250g', 38.50),
  ('Cafe Microlote Fermentado 250g', 65.00),
  ('Cafe Descafeinado 250g', 47.00);

-- usuario somente leitura para o postgres_exporter (Fase 4)
CREATE USER monitor WITH PASSWORD 'monitor123';
GRANT pg_monitor TO monitor;