"""Rode com: python test_painel.py"""
from datetime import datetime

from analise import rodar
from gerar_dados import MAQUINAS, criar_banco, simular

assert simular() == simular(), "a mesma semente tem que gerar os mesmos dados"

paradas = simular()
horas = {i: 0 for i in range(1, len(MAQUINAS) + 1)}
corretivas = {}  # causa -> horas de cada falha
falhas = {i: 0 for i in horas}
meses = [0] * 12
fim_anterior = {}
for maquina, inicio, fim, tipo, causa in paradas:
    assert fim_anterior.get(maquina, "") <= inicio, "paradas da mesma máquina não podem se sobrepor"
    fim_anterior[maquina] = fim
    duracao = (datetime.fromisoformat(fim) - datetime.fromisoformat(inicio)).total_seconds() / 3600
    horas[maquina] += duracao
    meses[int(inicio[5:7]) - 1] += duracao
    if tipo == "Corretiva":
        falhas[maquina] += 1
        corretivas.setdefault(causa, []).append(duracao)

# O total refeito em Python tem que bater com o das consultas SQL.
r = rodar(criar_banco(":memory:"))
total = sum(horas.values())
assert r["resumo"][0]["paradas"] == len(paradas)
assert abs(r["resumo"][0]["horas_paradas"] - total) < 2
assert abs(r["resumo"][0]["disponibilidade_pct"] - (100 - 100 * total / (8760 * len(MAQUINAS)))) < 0.05
for linha in r["por_maquina"]:
    maquina = [m[0] for m in MAQUINAS].index(linha["nome"]) + 1
    assert abs(linha["horas_paradas"] - horas[maquina]) < 1
    assert linha["falhas"] == falhas[maquina]
    assert abs(linha["mtbf_horas"] - (8760 - horas[maquina]) / falhas[maquina]) < 0.2
assert r["por_maquina"][-1]["pct_acumulado"] == 100
assert abs(r["resumo"][0]["mttr_horas"] - sum(map(sum, corretivas.values())) / sum(falhas.values())) < 0.02
assert len(r["por_causa"]) == len(corretivas)
for linha in r["por_causa"]:
    assert linha["paradas"] == len(corretivas[linha["causa"]])
    assert abs(linha["horas_paradas"] - sum(corretivas[linha["causa"]])) < 1
assert len(r["por_mes"]) == 12
for linha, esperado in zip(r["por_mes"], meses):
    assert abs(linha["corretiva"] + linha["preventiva"] - esperado) < 1
print("ok")
