"""Sorteio estratificado conforme 3.8. Não roda sem cadastro completo e revisado.
Entrada CSV: id_jogo,ano,titulo, elegivel (sim/nao), fonte_catalogo, fonte_aaa,
fonte_requisitos, motivo_exclusao. Decisão proposta: seed 20261201, ainda não utilizada.
Congelar lista antes do sorteio; não filtrar por presença de SR/FG.
Uso: python sortear_aaa.py candidatos_aaa.csv amostra_aaa.csv
"""
import csv, random, sys
from collections import defaultdict
if len(sys.argv)!=3: raise SystemExit(__doc__)
with open(sys.argv[1],encoding="utf-8-sig",newline="") as f:
    registros=list(csv.DictReader(f))
if not registros: raise SystemExit("Cadastro vazio")
if len({r["id_jogo"] for r in registros})!=len(registros): raise SystemExit("IDs duplicados")
grupos=defaultdict(list)
for r in registros:
    ano=int(r["ano"])
    if ano not in range(2016,2027): raise ValueError("Ano fora do recorte")
    if r["elegivel"] not in ("sim","nao"): raise ValueError("Elegibilidade não decidida")
    if not r["fonte_catalogo"]: raise ValueError("Sem fonte de catálogo")
    if r["elegivel"]=="sim":
        if not r["fonte_aaa"] or not r["fonte_requisitos"]: raise ValueError("Evidência incompleta")
        grupos[ano].append(r)
    elif not r["motivo_exclusao"]: raise ValueError("Exclusão sem motivo")
rng=random.Random(20261201)
amostra=[]
for ano in range(2016,2027):
    g=sorted(grupos[ano], key=lambda r:r["id_jogo"])
    amostra.extend(rng.sample(g,min(5,len(g))))
with open(sys.argv[2],"w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(registros[0]))
    w.writeheader(); w.writerows(amostra)
print(f"{len(amostra)} selecionados; confira a cobertura por ano.")
