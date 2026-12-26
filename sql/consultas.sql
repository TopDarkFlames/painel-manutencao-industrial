-- Cada máquina opera 24 h por dia em 2025: 365 * 24 = 8760 horas programadas.

-- nome: resumo
SELECT count(*)                                                        AS paradas,
       round(sum(horas_paradas), 1)                                    AS horas_paradas,
       round(avg(horas_paradas) FILTER (WHERE tipo = 'Corretiva'), 2)  AS mttr_horas,
       round(100 - 100.0 * sum(horas_paradas)
             / (8760 * (SELECT count(*) FROM maquinas)), 2)            AS disponibilidade_pct
FROM vw_paradas;

-- nome: por_maquina
-- MTTR = tempo médio de reparo. MTBF = tempo médio funcionando entre falhas.
-- Máquina sem falha corretiva fica com MTTR e MTBF vazios (NULL).
WITH m AS (
    SELECT q.nome,
           q.setor,
           coalesce(sum(p.horas_paradas), 0)                          AS horas,
           count(*) FILTER (WHERE p.tipo = 'Corretiva')               AS falhas,
           avg(p.horas_paradas) FILTER (WHERE p.tipo = 'Corretiva')   AS mttr
    FROM maquinas q
    LEFT JOIN vw_paradas p ON p.maquina_id = q.id
    GROUP BY q.id
)
SELECT nome,
       setor,
       round(horas, 1)                                                AS horas_paradas,
       falhas,
       round(mttr, 1)                                                 AS mttr_horas,
       round((8760 - horas) / falhas, 1)                              AS mtbf_horas,
       round(100 - 100.0 * horas / 8760, 1)                           AS disponibilidade_pct,
       round(100.0 * sum(horas) OVER (ORDER BY horas DESC, nome)
             / sum(horas) OVER (), 1)                                 AS pct_acumulado
FROM m
ORDER BY horas DESC, nome;

-- nome: por_causa
SELECT causa,
       count(*)                                                       AS paradas,
       round(sum(horas_paradas), 1)                                   AS horas_paradas,
       round(avg(horas_paradas), 1)                                   AS media_horas,
       round(100.0 * count(*) / sum(count(*)) OVER (), 1)             AS pct_paradas,
       round(100.0 * sum(horas_paradas) / sum(sum(horas_paradas)) OVER (), 1) AS pct_horas
FROM vw_paradas
WHERE tipo = 'Corretiva'
GROUP BY causa
ORDER BY horas_paradas DESC;

-- nome: por_mes
SELECT strftime('%m', data)                                           AS mes,
       round(coalesce(sum(horas_paradas) FILTER (WHERE tipo = 'Corretiva'), 0), 1) AS corretiva,
       round(coalesce(sum(horas_paradas) FILTER (WHERE tipo = 'Preventiva'), 0), 1) AS preventiva
FROM vw_paradas
GROUP BY mes
ORDER BY mes;
