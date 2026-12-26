"""Cria dados SIMULADOS de paradas de máquinas em 2025: banco SQLite + CSVs para o Power BI."""
import csv
import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

PASTA = Path(__file__).parent
INICIO, FIM = datetime(2025, 1, 1), datetime(2026, 1, 1)
INTERVALO_PREVENTIVA = timedelta(days=60)

# nome, setor, horas médias entre falhas, horas médias de reparo (valores inventados)
MAQUINAS = [
    ("Ponte Rolante 01", "Movimentação", 260, 7),
    ("Ponte Rolante 02", "Movimentação", 700, 5),
    ("Esteira Transportadora", "Movimentação", 450, 2.5),
    ("Torno CNC 01", "Usinagem", 500, 4),
    ("Torno CNC 02", "Usinagem", 650, 4),
    ("Centro de Usinagem", "Usinagem", 400, 6),
    ("Prensa Hidráulica", "Conformação", 220, 6),
    ("Dobradeira", "Conformação", 800, 3),
    ("Robô de Solda", "Soldagem", 350, 3.5),
    ("Compressor de Ar", "Utilidades", 600, 5),
]
# causa: (peso no sorteio, multiplicador do tempo de reparo)
CAUSAS = {
    "Mecânica": (35, 1.0),
    "Elétrica": (30, 0.8),
    "Erro de operação": (20, 0.4),
    "Falta de peça": (15, 2.5),
}


def simular(semente=42):
    sorteio = random.Random(semente)
    pesos = [peso for peso, _ in CAUSAS.values()]
    paradas = []
    for maquina_id, (_, _, entre_falhas, reparo) in enumerate(MAQUINAS, start=1):
        agora = INICIO
        preventiva = INICIO + timedelta(days=sorteio.randint(10, 60))
        while True:
            falha = agora + timedelta(hours=sorteio.expovariate(1 / entre_falhas))
            if preventiva <= falha:
                inicio, tipo, causa = max(preventiva, agora), "Preventiva", "Manutenção programada"
                horas = sorteio.uniform(2, 4)
                preventiva += INTERVALO_PREVENTIVA
            else:
                inicio, tipo = falha, "Corretiva"
                causa = sorteio.choices(list(CAUSAS), pesos)[0]
                horas = max(0.25, reparo * CAUSAS[causa][1] * sorteio.lognormvariate(-0.125, 0.5))
            fim = inicio + timedelta(hours=horas)
            if fim >= FIM:
                break
            paradas.append((maquina_id, inicio.isoformat(" ", "seconds"),
                            fim.isoformat(" ", "seconds"), tipo, causa))
            agora = fim
    return sorted(paradas, key=lambda p: p[1])


def criar_banco(caminho):
    banco = sqlite3.connect(caminho)
    banco.executescript((PASTA / "sql/esquema.sql").read_text(encoding="utf-8"))
    banco.executemany("INSERT INTO maquinas (nome, setor) VALUES (?, ?)", [m[:2] for m in MAQUINAS])
    banco.executemany(
        "INSERT INTO paradas (maquina_id, inicio, fim, tipo, causa) VALUES (?, ?, ?, ?, ?)", simular())
    banco.commit()
    return banco


def exportar_csv(banco, consulta, caminho):
    cursor = banco.execute(consulta)
    with open(caminho, "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow([coluna[0] for coluna in cursor.description])
        escritor.writerows(cursor)


if __name__ == "__main__":
    dados = PASTA / "dados"
    dados.mkdir(exist_ok=True)
    (dados / "manutencao.db").unlink(missing_ok=True)
    banco = criar_banco(dados / "manutencao.db")
    exportar_csv(banco, "SELECT * FROM maquinas", dados / "maquinas.csv")
    exportar_csv(banco, "SELECT * FROM vw_paradas", dados / "paradas.csv")
    print("Banco e CSVs criados em", dados)
