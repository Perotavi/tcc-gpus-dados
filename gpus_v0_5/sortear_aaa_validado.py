from pathlib import Path
import csv, random, argparse
p=argparse.ArgumentParser(); p.add_argument("candidatos"); p.add_argument("--universo-validado",action="store_true"); p.add_argument("--saida",default="aaa_sorteados.csv"); a=p.parse_args()
if not a.universo_validado: raise SystemExit("O universo completo deve ser auditado antes do sorteio.")
with open(a.candidatos,encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
if not rows: raise SystemExit("Universo vazio.")
required={"id_jogo","ano","titulo","elegivel","fonte_catalogo","fonte_aaa","fonte_requisitos","motivo_exclusao"}
if not required.issubset(rows[0]): raise SystemExit("Colunas obrigatórias ausentes.")
if len({r["id_jogo"] for r in rows})!=len(rows): raise SystemExit("IDs duplicados.")
if any(r["elegivel"].lower() not in {"sim","não"} or not r["fonte_catalogo"] or (r["elegivel"].lower()=="sim" and (not r["fonte_aaa"] or not r["fonte_requisitos"])) or (r["elegivel"].lower()=="não" and not r["motivo_exclusao"]) for r in rows): raise SystemExit("Triagem incompleta.")
rng=random.Random(20261201); sample=[]
for year in range(2016,2027):
    pool=[r for r in rows if int(r["ano"])==year]
    if not pool: raise SystemExit(f"Ano {year} não enumerado; documentar mesmo anos sem elegíveis.")
    eligible=sorted((r for r in pool if r["elegivel"].lower()=="sim"),key=lambda r:r["id_jogo"])
    sample.extend(rng.sample(eligible,min(5,len(eligible))))
with open(a.saida,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(sample)
