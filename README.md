# Painel de Manutenção Industrial

**Todos os dados deste projeto são simulados.** Eles foram gerados por um script em Python e não vêm de nenhuma empresa.

O projeto analisa as paradas de 10 máquinas durante o ano de 2025 e responde a três perguntas: quais máquinas ficam mais tempo paradas, por quais causas e em quais meses. Os dados são gerados em Python, guardados em um banco SQLite e analisados com SQL. Os arquivos de um painel em Power BI também estão no repositório.

![Prévia com indicadores e gráficos de horas paradas por máquina, por causa e por mês](imagens/previa.png)

*Prévia feita em Python e SQL. Não é uma captura de tela do Power BI.*

## Principais resultados

| Indicador | Valor |
|---|---|
| Paradas no ano | 255 (195 falhas e 60 preventivas) |
| Tempo parado | 1.155,2 h |
| MTTR (tempo médio de reparo) | 5,01 h |
| MTBF (tempo médio de funcionamento entre falhas) | 443,3 h |
| Disponibilidade | 98,68% |

- **Máquinas críticas:** a Prensa Hidráulica (323,9 h) e a Ponte Rolante 01 (275,1 h) somam 51,9% de todo o tempo parado.
- **Causa que mais pesa por ocorrência:** a falta de peça aparece em 11,3% das falhas, mas responde por 26,9% das horas de corretiva. Essas paradas duram 11,9 h em média, contra 4,1 h nas outras causas.
- **Oportunidade:** se as paradas por falta de peça durassem o mesmo que a média das outras, seriam 171,6 h a menos, ou 14,9% do tempo parado.

Esses padrões vêm dos parâmetros definidos na simulação. As duas máquinas críticas foram configuradas para falhar com mais frequência, e a falta de peça multiplica o tempo de reparo por 2,5. O projeto demonstra o método de análise e não traz conclusões sobre uma fábrica real.

## Organização

| Arquivo | O que faz |
|---|---|
| `gerar_dados.py` | Simula as paradas e cria o banco SQLite e os CSVs |
| `sql/esquema.sql` | Define as tabelas, as regras de validação e a view com a duração de cada parada |
| `sql/consultas.sql` | Calcula os indicadores gerais, por máquina, por causa e por mês |
| `analise.py` | Roda as consultas, mostra os resultados e gera a imagem de prévia |
| `test_painel.py` | Refaz as contas em Python e compara com o resultado do SQL |
| `dados/` | CSVs usados pelo Power BI |
| `powerbi/` | Projeto do Power BI (formato PBIP) |

## Como rodar

É preciso ter o Python 3 instalado. Na pasta do projeto:

```
pip install -r requirements.txt
python gerar_dados.py
python analise.py
python test_painel.py
```

A simulação usa uma semente fixa, então os números são sempre os mesmos. Se tudo estiver certo, o último comando mostra `ok`.

## Como abrir no Power BI

O painel ainda não foi aberto nem conferido no Power BI Desktop. Os passos previstos são:

1. Use uma versão recente do Power BI Desktop, que só existe para Windows.
2. Clone o repositório em uma pasta de caminho curto, como `C:\projetos`.
3. Abra `powerbi/Painel Manutencao.pbip` e clique em **Atualizar**. O painel abre vazio até essa etapa.
4. Se o programa pedir, escolha a credencial **Anônima** e o nível de privacidade **Público**.
5. Sem nenhum filtro, confira os cartões: 1.155,2 horas paradas, 255 paradas, MTTR de 5,01 h e disponibilidade de 98,68%.

Os dados são lidos dos CSVs deste repositório no GitHub. O endereço fica no parâmetro `FonteDados`.

## Simplificações

- As máquinas operam 24 horas por dia, o ano inteiro (8.760 h programadas para cada uma).
- As manutenções preventivas contam como tempo parado, mas não reduzem as falhas seguintes.
- Cada parada conta inteira no mês em que começou.
- Uma parada que passaria para 2026 é descartada.
