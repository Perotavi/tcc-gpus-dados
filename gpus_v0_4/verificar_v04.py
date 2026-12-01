"""Recalcula as razões das comparações de SR/FG/MFG a partir dos dados publicados.
Não substitui FPS-base com FG ativo por FPS sem FG. Python 3, biblioteca padrão."""
import csv
from pathlib import Path
p=Path(__file__).resolve().parent
def ler(nome):
    with (p/nome).open(encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))
raw={r["id_registro"]:r for r in ler("sr_fg_mfg_raw_v04.csv")}
for nome,a,b in [("sr_fg_mfg_comparacoes_v04.csv","id_base","id_alvo"),("sr_fg_mfg_geracional_v04.csv","id_anterior","id_novo")]:
    for r in ler(nome):
        x,y=raw[r[a]],raw[r[b]]
        ganho=(float(y["fps_medio_publicado"])/float(x["fps_medio_publicado"])-1)*100
        assert abs(ganho-float(r["ganho_fps_pct"])) < .0001, r
        if "variacao_latencia_pct" in r:
            var=(float(y["latencia_pc_ms"])/float(x["latencia_pc_ms"])-1)*100
            assert abs(var-float(r["variacao_latencia_pct"]))<.0001, r
    print(nome, "OK")
