-- O SQLite só confere a chave estrangeira com esta opção ligada (vale por conexão).
PRAGMA foreign_keys = ON;

CREATE TABLE maquinas (
    id    INTEGER PRIMARY KEY,
    nome  TEXT NOT NULL UNIQUE,
    setor TEXT NOT NULL
);

CREATE TABLE paradas (
    id         INTEGER PRIMARY KEY,
    maquina_id INTEGER NOT NULL REFERENCES maquinas(id),
    -- Só aceita data válida no formato AAAA-MM-DD HH:MM:SS.
    inicio     TEXT NOT NULL CHECK (inicio IS datetime(inicio)),
    fim        TEXT NOT NULL CHECK (fim IS datetime(fim)),
    tipo       TEXT NOT NULL CHECK (tipo IN ('Corretiva', 'Preventiva')),
    causa      TEXT NOT NULL,
    CHECK (fim > inicio)
);

-- Cada parada com a duração em horas. O mês e o dia são os do início da parada.
CREATE VIEW vw_paradas AS
SELECT id,
       maquina_id,
       inicio,
       fim,
       date(inicio) AS data,
       tipo,
       causa,
       round((julianday(fim) - julianday(inicio)) * 24, 2) AS horas_paradas
FROM paradas;
