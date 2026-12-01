from pathlib import Path
import csv, math, statistics
from collections import defaultdict
D=Path(__file__).resolve().parent

def read(name):
    with (D/'entrada_v0_1'/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(name,rows,fields=None):
    if fields is None: fields=list(dict.fromkeys(k for r in rows for k in r))
    with (D/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def pct(a,b):return round((b/a-1)*100,4)
def num(x):
    try:return float(x)
    except (TypeError,ValueError):return None
raw,comp,src,idx=map(read,['benchmarks_raw.csv','comparacoes.csv','fontes.csv','indices_publicados.csv'])
S={r['fonte_id']:r for r in src}
def source(id,veiculo,titulo,date,url,tipo,metricas,ressalvas,met='',cpu='',ram='',so='',driver=''):
    r=dict(fonte_id=id,veiculo=veiculo,titulo=titulo,data_publicacao=date,url_resultados=url,url_metodologia=met,cpu=cpu,ram=ram,so=so,driver=driver,tipo_benchmark=tipo,metricas=metricas,ressalvas=ressalvas);src.append(r);S[id]=r
CB='https://www.computerbase.de/artikel/grafikkarten/'
TS='https://www.techspot.com/review/'
GN='https://gamersnexus.net/gpus/'
source('CB24_60','ComputerBase','Grafikkarten-Generationen im Test: GeForce GTX 1060, RTX 2060, 3060 & 4060 im Vergleich','2024-03-21',CB+'grafikkarten-generationen-geforce-gtx-1060-rtx-2060-3060-4060-test.87229/seite-3','retrospectivo','FPS médio; percentil de 1% em FPS','13 jogos; configurações em capturas da fonte ainda a auditar; possíveis limitações de VRAM e diferenças de textura; SR/FG não confirmados por título.',CB+'grafikkarten-generationen-geforce-gtx-1060-rtx-2060-3060-4060-test.87229/','Ryzen 7 7800X3D','64 GB DDR5-6400','Windows 11 23H2','551.76')
source('CB24_70_SUM','ComputerBase','Resumo da retrospectiva x70 na publicação x60','2024-03-21',S['CB24_60']['url_resultados'],'retrospectivo','Índices agregados publicados','Bateria x70 distinta da x60; não pressupor mesma seleção de jogos ou bancada.')
source('TS25_70','TechSpot','Nvidia’s RTX 70 Series, Ranked: From the 2070 to the 5070','2025-11-18',TS+'3057-nvidia-geforce-rtx-70-series/','retrospectivo','Ganho agregado, custo por quadro','Sete jogos; separar resolução e qualidade; percentuais publicados arredondados; verificar SR/RT e presets antes de classificar como nativo.')
source('TS25_60','TechSpot','Nvidia GeForce RTX 60 Series comparison','2025',TS+'3012-nvidia-geforce-rtx-60-class/','retrospectivo','Ganho agregado, faixas de ganho','Sete jogos; faixas sem identificação de qual extremo pertence a qual resolução preservadas como faixas; verificar presets e SR.')
source('GN25_80','Gamers Nexus','NVIDIA GeForce RTX 5080 Founders Edition Review','2025-01',GN+'nvidia-geforce-rtx-5080-founders-edition-review-benchmarks-vs-5090-7900-xtx-4080-more','lançamento','FPS médio, ganho publicado, potência da placa','Raster/RT identificados nos resultados; SR e escala interna ainda a conferir quando não explícitos. Valores arredondados no texto.')
source('CB18_EN','ComputerBase','AMD- und Nvidia-Grafikkarten-Generationen im Vergleich','2018',CB+'amd-nvidia-grafikkarten-generationen-vergleich.64979/','retrospectivo','Índices publicados FPS/W','Usa dados das retrospectivas ComputerBase 2018; não é confirmação independente. Conferir composição e denominador antes de usar em índice principal.')
source('CB17_EN','ComputerBase','GeForce GTX 1060 und GTX 1080 Speichertest','2017',CB+'geforce-gtx-1060-1080-speicher-test.59299/seite-4','lançamento / histórico','Potência medida da placa','Média de quatro jogos e Battlefield 1 em 4K; modelos custom/FE; FPS correspondente não extraído deste bloco.')
source('CB20_EN','ComputerBase','Grafikkarten-Testparcours 2020','parcours 2020',CB+'grafikkarten-testparcours-2020.70183/seite-3','retrospectivo','Potência média da placa','Protocolo 2020; confirmar data exata, variantes e FPS do mesmo bloco.')
source('CB19_EN','ComputerBase','Grafikkarten-Testparcours 2019','2019',CB+'grafikkarten-testparcours-2019.67805/seite-2','retrospectivo','Índice FPS/W publicado','Índice arredondado; validar composição da bateria e denominador.')
source('CB20_3080_EN','ComputerBase','GeForce RTX 3080 im Test','2020',CB+'geforce-rtx-3080-test.73540/seite-5','lançamento','Índice FPS/W publicado','RTX 2080 Super não equivale nominalmente à 2080; comparação complementar.')
source('CB22_EN','ComputerBase','Nvidia, Asus, MSI, Zotac GeForce RTX 4080 im Test','2022',CB+'nvidia-aus-msi-zotac-geforce-rtx-4080-test.82422/seite-3','lançamento','Índice FPS/W publicado','Sem limite de FPS; validar composição e condições antes de índice principal.')
source('CB25_POWER','ComputerBase','Grafikkarten 2025: Leistungsaufnahme','2025-05-27',CB+'grafikkarten-2025-leistungsaufnahme.92789/','retrospectivo','Potência medida da placa','Média de cinco jogos 1440p e Avowed em 1440p/4K; não combinar com FPS de outros artigos.')
source('GN25_90_EN','Gamers Nexus','NVIDIA GeForce RTX 5090 Founders Edition Review','2025-01-24',GN+'nvidia-geforce-rtx-5090-founders-edition-review-benchmarks-gaming-thermals-power','lançamento','Potência medida e FPS/W publicados','Mesma carga F1 24 4K RT; eficiência arredondada; não combinar com FPS de outra condição.')
# Modelo, VRAM, arquitetura, segmento, mês, MSRP inicial EUA, MSRP FE quando distinto, fonte
nv='https://nvidianews.nvidia.com/news/'
ng='https://www.nvidia.com/en-us/geforce/news/'
price_rows=[
('GTX 950',2,'Maxwell','x50','2015-08',159,None,'https://www.techspot.com/specs/gpu/121801-nvidia-geforce-gtx-950.html'),
('GTX 960',2,'Maxwell','x60','2015-01',199,None,'https://www.techspot.com/specs/gpu/114711-nvidia-geforce-gtx-960.html'),
('GTX 960',4,'Maxwell','x60','',None,None,''),
('GTX 970',4,'Maxwell','x70','2014-09',329,None,TS+'885-nvidia-geforce-gtx-970-gtx-980/'),
('GTX 980',4,'Maxwell','x80','2014-09',549,None,TS+'885-nvidia-geforce-gtx-970-gtx-980/'),
('GTX 980 Ti',6,'Maxwell','x80 Ti','2015-06',649,None,'https://www.techspot.com/specs/gpu/119772-nvidia-geforce-gtx-980-ti.html'),
('GTX 1050',2,'Pascal','x50','2016-10',109,None,'https://www.techspot.com/specs/gpu/153722-nvidia-geforce-gtx-1050.html'),
('GTX 1060',6,'Pascal','x60','2016-07',249,299,nv+'a-quantum-leap-for-every-gamer-nvidia-unveils-the-geforce-gtx-1060'),
('GTX 1070',8,'Pascal','x70','2016-06',379,449,nv+'a-quantum-leap-in-gaming%3A-nvidia-introduces-geforce-gtx-1080'),
('GTX 1080',8,'Pascal','x80','2016-05',599,699,nv+'a-quantum-leap-in-gaming%3A-nvidia-introduces-geforce-gtx-1080'),
('GTX 1080 Ti',11,'Pascal','x80 Ti','2017-03',699,None,'https://www.techspot.com/specs/gpu/162528-nvidia-geforce-gtx-1080-ti.html'),
('GTX 1650',4,'Turing','x50','2019-04',149,None,'https://www.techspot.com/news/79764-nvidia-turing-architecture-trickles-down-entry-level-149.html'),
('RTX 2060',6,'Turing','x60','2019-01',349,None,S['TS25_60']['url_resultados']),
('RTX 2070',8,'Turing','x70','2018-10',499,599,TS+'2677-geforce-4070-vs-2070/'),
('RTX 2080',8,'Turing','x80','2018-09',699,799,nv+'10-years-in-the-making-nvidia-brings-real-time-ray-tracing-to-gamers-with-geforce-rtx'),
('RTX 2080 Ti',11,'Turing','x80 Ti','2018-09',999,1199,nv+'10-years-in-the-making-nvidia-brings-real-time-ray-tracing-to-gamers-with-geforce-rtx'),
('RTX 3060',12,'Ampere','x60','2021-02',329,None,S['TS25_60']['url_resultados']),
('RTX 3070',8,'Ampere','x70','2020-10',499,None,ng+'introducing-rtx-30-series-graphics-cards/'),
('RTX 3080',10,'Ampere','x80','2020-09',699,None,ng+'introducing-rtx-30-series-graphics-cards/'),
('RTX 3080 Ti',12,'Ampere','x80 Ti','2021-06',1199,None,'https://www.techspot.com/specs/gpu/223294-nvidia-geforce-rtx-3080-ti.html'),
('RTX 3090',24,'Ampere','x90','2020-09',1499,None,ng+'introducing-rtx-30-series-graphics-cards/'),
('RTX 4060',8,'Ada Lovelace','x60','2023-06',299,None,ng+'geforce-rtx-4060-game-ready-driver/'),
('RTX 4070',12,'Ada Lovelace','x70','2023-04',599,None,ng+'geforce-rtx-4070/'),
('RTX 4080',16,'Ada Lovelace','x80','2022-11',1199,None,'https://www.nvidia.com/pt-br/geforce/news/rtx-40-series-graphics-cards-announcements/'),
('RTX 4090',24,'Ada Lovelace','x90','2022-10',1599,None,'https://www.nvidia.com/pt-br/geforce/news/rtx-40-series-graphics-cards-announcements/'),
('RTX 5060',8,'Blackwell','x60','2025-05',299,None,ng+'even-more-dlss-4-multi-frame-gen-games-and-updates-released/'),
('RTX 5070',12,'Blackwell','x70','2025-03',549,None,'https://www.techspot.com/news/107027-nvidia-rtx-5070-founders-edition-missing-launch-third.html'),
('RTX 5070 Ti',16,'Blackwell','x70 Ti','2025-02',749,None,nv+'nvidia-blackwell-geforce-rtx-50-series-opens-new-world-of-ai-computer-graphics'),
('RTX 5080',16,'Blackwell','x80','2025-01',999,None,nv+'nvidia-blackwell-geforce-rtx-50-series-opens-new-world-of-ai-computer-graphics'),
('RTX 5090',32,'Blackwell','x90','2025-01',1999,None,nv+'nvidia-blackwell-geforce-rtx-50-series-opens-new-world-of-ai-computer-graphics')]
cpi={'2014-09':238.031,'2015-08':238.316,'2015-01':233.707,'2015-06':238.638,'2016-05':240.229,'2016-06':241.018,'2016-07':240.628,'2016-10':241.729,'2017-03':243.801,'2018-09':252.439,'2018-10':252.885,'2019-01':251.712,'2019-04':255.548,'2020-09':260.280,'2020-10':260.388,'2021-02':263.014,'2021-06':271.696,'2022-10':298.012,'2022-11':297.711,'2023-04':303.363,'2023-06':305.109,'2025-01':317.671,'2025-02':319.082,'2025-03':319.799,'2025-05':321.465,'2026-01':325.252}
base=cpi['2026-01']
cpi_url='https://www.bls.gov/regions/mid-atlantic/data/consumerpriceindexhistorical_us_table.htm'
old_cpi_url='https://www.bls.gov/regions/northeast/data/consumerpriceindex_us_table.htm'
prices=[]; P={}; model={}
for g,v,a,s,m,p,fe,u in price_rows:
    adj=p*base/cpi[m] if p and m else None
    r=dict(gpu=g,vram_gb=v,arquitetura=a,segmento=s,mes_lancamento=m,msrp_usd=p,msrp_fe_usd=fe,cpi_u_lancamento=cpi.get(m),cpi_u_base=base,mes_base='2026-01',msrp_usd_2026=round(adj,4) if adj else None,url_preco=u,url_cpi=old_cpi_url if m and m<'2016-01' else cpi_url,status='provisório: validar edição e fonte' if p else 'MSRP da variante não verificado',observacao='MSRP inicial dos EUA; não preço efetivo de AIB, varejo ou Brasil. Variante de referência ainda a validar.' if p else 'Não atribuir o MSRP da variante de 2 GB à de 4 GB.')
    prices.append(r); P[(g,str(v))]=r; model[g]=(a,s,v) if g!='GTX 960' or v==2 else model[g]
save('gpus_precos.csv',prices)
save('cpi_u.csv',[dict(mes=m,cpi_u=v,serie='CUUR0000SA0',ajuste_sazonal='não',url=old_cpi_url if m<'2016-01' else cpi_url) for m,v in sorted(cpi.items())])
archs=['Maxwell','Pascal','Turing','Ampere','Ada Lovelace','Blackwell']
# Candidate prices are computed independently of test performance, only from currently catalogued variants.
pricepairs=[]
for a,b in zip(archs,archs[1:]):
    for x in [r for r in prices if r['arquitetura']==a and r['msrp_usd_2026']]:
        candidates=sorted([y for y in prices if y['arquitetura']==b and y['msrp_usd_2026'] and abs(y['msrp_usd_2026']/x['msrp_usd_2026']-1)<=.10],key=lambda y:abs(y['msrp_usd_2026']/x['msrp_usd_2026']-1))
        for rank,y in enumerate(candidates or [None],1):
            pricepairs.append(dict(transicao=a+' → '+b,gpu_anterior=x['gpu'],vram_anterior=x['vram_gb'],preco_anterior=x['msrp_usd_2026'],gpu_candidata=y['gpu'] if y else '',vram_candidata=y['vram_gb'] if y else '',preco_candidata=y['msrp_usd_2026'] if y else '',variacao_preco_pct=pct(x['msrp_usd_2026'],y['msrp_usd_2026']) if y else '',ordem_proximidade=rank if y else '',status='candidato preliminar; requer bateria comum' if y else 'sem candidato no catálogo atual (incompleto)',observacao='O universo de modelos/variantes e disponibilidade de benchmark ainda não foi fechado.'))
save('pares_precos_candidatos.csv',pricepairs)
# Add raw records and direct pairs.
nextid=max(int(r['id_registro'][1:]) for r in raw)+1
newraw=[]; newcomp=[]
def rawrow(s,g,v,game,res,preset,fps,p1=None,note='',render='a validar',block=None):
    global nextid
    f=S[s]; a=model[g][0];r=dict(id_registro=f'R{nextid:04d}',fonte_id=s,bloco_id=block or s,tipo_benchmark=f['tipo_benchmark'],jogo=game,resolucao=res,preset=preset,api='',engine='',gpu=g,arquitetura=a,vram_gb=str(v),cpu=f['cpu'],ram=f['ram'],so=f['so'],driver=f['driver'],sr='não confirmado',fg='não confirmado',renderizacao=render,fps_medio=fps,p99_em_fps=p1 if p1 is not None else '',status='provisório',observacao=note+' Verificar configuração, escala interna e SR/FG; 1% percentil em FPS não equivale automaticamente a 1% low.',url=f['url_resultados']);nextid+=1;raw.append(r);newraw.append(r);return r

def pair(x,y,seg):
    assert all(x[k]==y[k] for k in ['fonte_id','bloco_id','jogo','resolucao','preset','api'])
    a,b=float(x['fps_medio']),float(y['fps_medio']); p,q=num(x.get('p99_em_fps')),num(y.get('p99_em_fps'))
    r=dict(fonte_id=x['fonte_id'],tipo_benchmark=x['tipo_benchmark'],jogo=x['jogo'],resolucao=x['resolucao'],preset=x['preset'],api=x['api'],segmento=seg,gpu_anterior=x['gpu'],gpu_nova=y['gpu'],vram_anterior_gb=x['vram_gb'],vram_nova_gb=y['vram_gb'],id_anterior=x['id_registro'],id_nova=y['id_registro'],fps_anterior=a,fps_nova=b,ganho_fps_pct=pct(a,b),intervalo_equivalente_anterior_ms=round(1000/a,4),intervalo_equivalente_novo_ms=round(1000/b,4),reducao_intervalo_equivalente_pct=round((1-a/b)*100,4),ganho_p99_em_fps_pct=pct(p,q) if p and q else '',status='provisório; validar configurações e limitações antes de agregar',observacao=x['observacao']+' | '+y['observacao'],url=x['url']);comp.append(r);newcomp.append(r)
cbgames=[
('Anno 1800',[51.2,83,94,120.7],[41.7,61.7,67.9,81.2],''),
("Baldur's Gate 3",[40.8,82.7,91.8,119],[29.9,62.9,72.9,93.8],'Fonte relata problemas de textura com 6 GB; validar.'),
('Cities: Skylines II',[11.5,19.4,23.2,27.2],[7.7,13.9,17.6,20.2],''),
('Diablo II: Resurrected',[35.2,80.5,95.4,121.5],[22.1,53.4,66.4,81.7],''),
('Doom Eternal',[75.8,141,170.1,216],[41.9,78.7,99,126.6],'Limitação de textura pela VRAM nos modelos de 6 GB; verificar equivalência, não agregar automaticamente.'),
('Final Fantasy XIV',[86.3,136.9,146.9,188.6],[75.9,113.1,114.8,120.5],''),
('GTA V',[97.8,145.3,158.1,169],[71.9,102.1,107.4,118.2],''),
('Horizon Zero Dawn',[43.3,74.7,87.5,110.1],[37.3,63.1,69.4,86],''),
('Overwatch 2',[87.1,130.4,152.2,199.2],[74,107,125.3,154.5],''),
('Ratchet & Clank: Rift Apart',[26.3,52.9,75.8,77.2],[13.7,26.1,48.6,29.1],'Limitação de VRAM apontada pela fonte; verificar texturas e configurações.'),
('Starfield',[20.1,37.2,46.9,60.8],[17.2,31.6,40,49.1],'Verificar escala interna/SR.'),
('Total War: Warhammer III',[22,40.1,44.7,54],[17,30,33,41.5],''),
('Warhammer 40,000: Darktide',[27.9,56.2,61,73.8],[21.2,41.6,45.2,54],'')]
for game,fps,p1,note in cbgames:
    rr=[rawrow('CB24_60',g,v,game,'1920x1080','configuração da fonte; validar capturas',f,p,note) for g,v,f,p in zip(['GTX 1060','RTX 2060','RTX 3060','RTX 4060'],[6,6,12,8],fps,p1)]
    for x,y in zip(rr,rr[1:]):pair(x,y,'x60')
for game,fs in [('Black Myth: Wukong',[67,86]),('Starfield',[92,108]),("Dragon's Dogma 2",[98,133])]:
    rr=[rawrow('GN25_80',g,v,game,'3840x2160','configuração da fonte',f,note='FPS médio arredondado no texto; verificar metodologia e escala.',render='rasterização reportada') for g,v,f in zip(['RTX 4090','RTX 5090'],[24,32],fs)]
    pair(*rr,'x90')
for game,preset,gs,fs in [('Cyberpunk 2077','Low',['RTX 2070','RTX 3070','RTX 4070'],[88,141,191]),('Call of Duty: Black Ops 6','Basic',['RTX 2070','RTX 3070'],[109,161])]:
    rr=[rawrow('TS25_70',g,model[g][2],game,'1920x1080',preset,f,note='FPS publicados no texto, arredondados.') for g,f in zip(gs,fs)]
    for x,y in zip(rr,rr[1:]):pair(x,y,'x70')
# Preserve v0.1 values unchanged, add fields. Price comparisons only if exact model + VRAM is known.
raw_by_id={r['id_registro']:r for r in raw}
assert len(raw_by_id)==len(raw)
for r in raw:
    r.setdefault('fps_base_fg_ativo','');r.setdefault('fps_apresentado_fg_ativo','');r.setdefault('versao_sr','');r.setdefault('versao_fg','');r.setdefault('gpu_busy_ms','');r.setdefault('cpu_busy_ms','');r.setdefault('utilizacao_gpu_pct','')
    p=P.get((r['gpu'],str(r['vram_gb'])))
    for k in ['mes_lancamento','msrp_usd','msrp_usd_2026']:r[k]=p.get(k,'') if p else ''
for r in comp:
    x=raw_by_id.get(r['id_anterior']);y=raw_by_id.get(r['id_nova']); r['transicao']=(x['arquitetura']+' → '+y['arquitetura']) if x and y else ''
    a=P.get((r['gpu_anterior'],str(r['vram_anterior_gb'])));b=P.get((r['gpu_nova'],str(r['vram_nova_gb'])))
    ap=a['msrp_usd_2026'] if a else None;bp=b['msrp_usd_2026'] if b else None
    r['msrp_anterior_2026']=ap;r['msrp_novo_2026']=bp
    r['variacao_preco_real_pct']=pct(ap,bp) if ap and bp else ''
    r['equivalencia_preco_10pct']='sim' if ap and bp and abs(bp/ap-1)<=.1 else 'não' if ap and bp else 'não avaliada'
    fa=num(r['fps_anterior']);fb=num(r['fps_nova'])
    r['ganho_fps_por_dolar_pct']=pct(fa/ap,fb/bp) if ap and bp and fa and fb else ''
    if a and b and a['mes_lancamento'] and b['mes_lancamento'] and fa and fb:
        ma,mb=[int(z[:4])*12+int(z[5:]) for z in [a['mes_lancamento'],b['mes_lancamento']]];r['ganho_anualizado_mes_aprox_pct']=round(((fb/fa)**(12/(mb-ma))-1)*100,4) if mb>ma else ''
    else:r['ganho_anualizado_mes_aprox_pct']=''
    r['nota_economica']='MSRP inicial EUA ajustado; não preço real da placa testada; datas mensais aproximadas; não confirma equivalência definitiva.'
# Published aggregate and per-title percentages; don't reconstruct raw FPS from percentages.
def index(s,seg,a,b,game,res,pre,gain,fa='',fb='',note=''):
    idx.append(dict(fonte_id=s,tipo_benchmark=S[s]['tipo_benchmark'],segmento=seg,gpu_anterior=a,gpu_nova=b,jogo_ou_bateria=game,resolucao=res,preset_ou_api=pre,fps_anterior=fa,fps_nova=fb,ganho_pct=gain,origem='percentual publicado (arredondado)',observacao=note+' Não misturar com observações individuais.',url=S[s]['url_resultados']))
for s,seg,gs,fs,gn in [('CB24_60','x60',['GTX 1060','RTX 2060','RTX 3060','RTX 4060'],[40,72,84,102],[79,17,22]),('CB24_70_SUM','x70',['GTX 1070','RTX 2070','RTX 3070','RTX 4070'],[59,85,138,170],[44,63,24])]:
    for i,g in enumerate(gn):index(s,seg,gs[i],gs[i+1],'Bateria agregada','1920x1080','configurações da fonte',g,fs[i],fs[i+1],'Índice e FPS agregados publicados arredondados; x60 e x70 são baterias distintas.')
for i,res in enumerate(['1920x1080','2560x1440','3840x2160']):
    for a,b,g in [('RTX 2070','RTX 3070',[55,59,62]),('RTX 3070','RTX 4070',[31,27,24]),('RTX 4070','RTX 5070',[14,20,22])]:index('TS25_70','x70',a,b,'Média geométrica de 7 jogos',res,'Low/Medium',g[i])
    for a,b,g in [('RTX 3070','RTX 4070',[33,30,27]),('RTX 4070','RTX 5070',[16,20,23])]:index('TS25_70','x70',a,b,'Média geométrica de 7 jogos',res,'High/Ultra',g[i])
for res,g in [('1920x1080',7),('2560x1440',9),('3840x2160',12)]:index('GN25_80','x80','RTX 4080','RTX 5080','Black Myth: Wukong',res,'rasterização reportada',g,note='Verificar escala interna.')
for res,g1,g2 in [('1920x1080',18,35),('2560x1440',19,32)]:
    index('TS25_60','x60','RTX 2060','RTX 3060','Rainbow Six Siege X',res,'Medium',g1)
    index('TS25_60','x60','RTX 4060','RTX 5060','Rainbow Six Siege X',res,'Medium',g2)
for a,b,g in [('RTX 2060','RTX 3060',15),('RTX 3060','RTX 4060',16),('RTX 4060','RTX 5060',28)]:index('TS25_60','x60',a,b,'Rainbow Six Siege X','2560x1440','Ultra+',g)
for res in ['1920x1080','2560x1440']:index('TS25_60','x60','RTX 4060','RTX 5060','Kingdom Come: Deliverance II',res,'Medium',34)
for res,g in [('1920x1080',6),('2560x1440',22)]:index('TS25_60','x60','RTX 4060','RTX 5060','Call of Duty: Black Ops 6',res,'Extreme',g)
faixas=[]
for pre,rs in [('Low/Medium',[(16,17),(14,16),(26,28)]),('High/Ultra',[(19,21),(7,8),(21,22)])]:
    for (a,b),(lo,hi) in zip(zip(['RTX 2060','RTX 3060','RTX 4060'],['RTX 3060','RTX 4060','RTX 5060']),rs):faixas.append(dict(fonte_id='TS25_60',gpu_anterior=a,gpu_nova=b,resolucoes='1080p e 1440p',preset=pre,ganho_min_pct=lo,ganho_max_pct=hi,observacao='Faixa publicada; extremos não atribuídos a uma resolução sem verificar gráfico.',url=S['TS25_60']['url_resultados']))
faixas.append(dict(fonte_id='TS25_70',gpu_anterior='RTX 2070',gpu_nova='RTX 3070',resolucoes='1080p, 1440p e 4K',preset='High/Ultra',ganho_min_pct=57,ganho_max_pct=68,observacao='Faixa publicada; não imputar valores por resolução.',url=S['TS25_70']['url_resultados']))
save('faixas_publicadas.csv',faixas)
save('custo_por_quadro_publicado.csv',[dict(fonte_id='TS25_70',gpu_anterior=a,gpu_nova=b,resolucao='2560x1440',reducao_custo_por_quadro_pct=g,observacao='Índice com inflação ajustada publicado pela fonte; base própria; não juntar aos nossos MSRP sem conferir cálculo.',url=S['TS25_70']['url_resultados']) for a,b,g in [('RTX 2070','RTX 3070',43),('RTX 3070','RTX 4070',22),('RTX 4070','RTX 5070',28)]])
# Separate energy measurements: no division of FPS by W across articles.
energy=[]
def en(s,res,load,data,metric='potencia_gpu_w',note='',render='não confirmado'):
    for g,v,val in data:
        energy.append(dict(id_energia=f'E{len(energy)+1:04d}',fonte_id=s,tipo_benchmark=S[s]['tipo_benchmark'],gpu=g,vram_gb=v,resolucao=res,carga=load,renderizacao=render,metrica=metric,valor=val,unidade='W' if metric=='potencia_gpu_w' else 'FPS/W',status='provisório',observacao=note,url=S[s]['url_resultados']))
for res,vals in [('1920x1080',[.47,.77,.51,.81]),('3840x2160',[.22,.37,.25,.44])]:en('CB18_EN',res,'índice agregado da fonte',[(g,v,f) for (g,v),f in zip([('GTX 960',4),('GTX 1060',6),('GTX 980',4),('GTX 1080',8)],vals)],'fps_w_publicado','Índice arredondado; confirmar variante GTX 960 e denominador; não combinar com watts de outro gráfico.')
old=[('GTX 960',4),('GTX 1060',6),('GTX 970',4),('GTX 1070',8),('GTX 1080',8),('GTX 980 Ti',6),('GTX 1080 Ti',11)]
for load,vals in [('Média de quatro jogos',[108,111,163,139,157,219,212]),('Battlefield 1',[106,110,153,139,159,213,214])]:en('CB17_EN','3840x2160',load,[(g,v,f) for (g,v),f in zip(old,vals)],note='Potência da placa; GTX 960 Strix, GTX 970 MSI Gaming, modelos FE/custom; FPS da mesma carga ainda não extraído.')
en('CB20_EN','3840x2160','média da bateria da fonte',[('GTX 1060',6,112),('RTX 2060',6,160),('GTX 1070',8,140),('GTX 970',4,170),('GTX 1080',8,178),('GTX 1080 Ti',11,250),('RTX 2080 Ti',11,271)],note='Potência medida; verificar correspondência dos modelos e FPS da mesma bateria.')
for res,data in [('2560x1440',[('GTX 1070',8,.33),('RTX 2070',8,.38),('GTX 1080',8,.33),('RTX 2080',8,.35),('GTX 1080 Ti',11,.30),('RTX 2080 Ti',11,.37)]),('3840x2160',[('GTX 1080',8,.19),('RTX 2080',8,.22),('GTX 1080 Ti',11,.19),('RTX 2080 Ti',11,.24)])]:en('CB19_EN',res,'índice agregado da fonte',data,'fps_w_publicado','Índice arredondado publicado; validar composição.')
for res,a,b in [('3840x2160',.18,.22),('2560x1440',.33,.37)]:en('CB20_3080_EN',res,'índice agregado da fonte',[('RTX 2080 Super',8,a),('RTX 3080',10,b)],'fps_w_publicado','Super versus modelo padrão: complementar, não par nominal.')
for res,a,b in [('3840x2160',.48,.80),('2560x1440',.83,1.42)]:en('CB22_EN',res,'índice agregado sem limite de FPS',[('RTX 3080',10,a),('RTX 4080',16,b)],'fps_w_publicado','Valores arredondados; verificar composição e condições.')
modern=[('RTX 4060',8),('RTX 4060 Ti',8),('RTX 5060 Ti',16),('RTX 4070',12),('RTX 3060 Ti',8),('RTX 4070 Super',12),('RTX 5070',12),('RTX 5070 Ti',16),('RTX 5080',16),('RTX 4080 Super',16),('RTX 4070 Ti Super',16),('RTX 4090',24),('RTX 5090',32)]
for res,load,vals in [('2560x1440','média de cinco jogos',[124,147,158,195,205,220,227,261,276,279,283,368,457]),('3840x2160','Avowed',[122,150,158,195,206,223,234,277,292,296,288,396,502]),('2560x1440','Avowed',[122,150,148,191,206,215,214,249,261,266,278,346,428])]:en('CB25_POWER',res,load,[(g,v,f) for (g,v),f in zip(modern,vals)],note='Potência medida na placa, não TDP. Média pode incluir Avowed; não tratar como independente. FPS correspondente pendente.')
en('GN25_90_EN','3840x2160','F1 24',[('RTX 4090',24,428),('RTX 5090',32,569)],note='Potência da placa no teste de eficiência.',render='RT')
en('GN25_90_EN','3840x2160','F1 24',[('RTX 4090',24,.20),('RTX 5090',32,.21)],'fps_w_publicado','Eficiência publicada arredondada na mesma carga; não reconstruir FPS.',render='RT')
en('GN25_90_EN','3840x2160','Final Fantasy XIV',[('RTX 4090',24,391.7)],note='Sem valor correspondente de potência RTX 5090 extraído nesta publicação.')
en('GN25_90_EN','3840x2160','Final Fantasy XIV',[('RTX 4090',24,.35)],'fps_w_publicado','Eficiência publicada arredondada.')
en('GN25_90_EN','2560x1440','Final Fantasy XIV',[('RTX 5090',32,520)],note='Potência da placa.')
en('GN25_90_EN','2560x1440','Final Fantasy XIV',[('RTX 5090',32,.61)],'fps_w_publicado','Eficiência publicada arredondada.')
en('GN25_80','2560x1440','Final Fantasy XIV',[('RTX 5080',16,290),('RTX 4080 Super',16,268),('RTX 4090',24,386)],note='Potência medida; comparação 4080 Super complementar.')
en('GN25_80','2560x1440','Final Fantasy XIV',[('RTX 5080',16,.75),('RTX 4080 Super',16,.75)],'fps_w_publicado','Empate após arredondamento; comparação complementar.')
en('GN25_80','3840x2160','Final Fantasy XIV',[('RTX 5080',16,298),('RTX 4080 Super',16,269)],note='Potência medida; comparação complementar.')
en('GN25_80','3840x2160','F1 24',[('RTX 5080',16,330),('RTX 4080 Super',16,291)],note='Potência medida; comparação complementar.',render='RT')
# Pair energy values only within exact source/metric/load/resolution and adjacent nominal architectures.
epairs=[]; blocks=defaultdict(list)
for r in energy:blocks[tuple(r[k] for k in ['fonte_id','resolucao','carga','renderizacao','metrica'])].append(r)
extras=[('RTX 2080 Super','RTX 3080'),('RTX 4080 Super','RTX 5080'),('RTX 4060 Ti','RTX 5060 Ti')]
nominal=[]
for a,b in zip(archs,archs[1:]):
    for g,(ar,seg,v) in model.items():
        if ar!=a:continue
        for h,(br,seg2,v2) in model.items():
            if br==b and seg==seg2:nominal.append((g,h))
for block,rs in blocks.items():
    by={r['gpu']:r for r in rs}
    for a,b in nominal+extras:
        if a not in by or b not in by:continue
        x,y=by[a],by[b];epairs.append(dict(fonte_id=x['fonte_id'],resolucao=x['resolucao'],carga=x['carga'],renderizacao=x['renderizacao'],metrica=x['metrica'],gpu_anterior=a,gpu_nova=b,vram_anterior=x['vram_gb'],vram_nova=y['vram_gb'],valor_anterior=x['valor'],valor_novo=y['valor'],variacao_pct=pct(x['valor'],y['valor']),id_anterior=x['id_energia'],id_novo=y['id_energia'],tipo='complementar (variante não equivalente)' if (a,b) in extras else 'nominal',status='provisório; validar protocolo e variante',observacao='Variação de potência não mede eficiência por si só. FPS/W é o índice publicado, arredondado; não recalculado com fontes distintas.',url=x['url']))
# Coverage/inventory: no aggregate 'overall' until rendering and exact comparability audited.
save('energia_medicoes.csv',energy);save('energia_comparacoes.csv',epairs)
save('benchmarks_raw.csv',raw);save('comparacoes.csv',comp);save('fontes.csv',src);save('indices_publicados.csv',idx)
# Source-specific counts (distinct observations; may overlap across articles; no pooled mean).
counts=defaultdict(int)
for r in comp:counts[(r.get('transicao',''),r['segmento'],r['fonte_id'],r['resolucao'])]+=1
save('cobertura_benchmarks.csv',[dict(transicao=a,segmento=b,fonte_id=c,resolucao=d,comparacoes=n) for (a,b,c,d),n in sorted(counts.items())])
pend=[('3.1','Variantes de referência e universo de modelos','parcial','Verificar popularidade/vendas ou recorrência; catálogo de preços ainda não inclui todas as variantes.'),('3.2/3.3','Metadados e comparabilidade','parcial','Auditar capturas de presets, API, escala interna, versões, bloqueios CPU/VRAM; separar lançamento e retrospectiva; não agrupar artigos incompatíveis.'),('3.4','Frametime e consistência','parcial','P99/P99,9 em ms da v0.1; novos percentis em FPS não são 1% low; verificar método e unidade.'),('3.4','Potência medida e FPS/W','parcial','Potência e índices FPS/W publicados coletados; extrair FPS da mesma condição em cada fonte para calcular eficiência própria.'),('3.4/3.6','Preço real e equivalência econômica','parcial','MSRP EUA corrigido pelo CPI-U janeiro 2026; ±10%; ampliar catálogo e extrair pares em mesma bancada; varejo e Brasil não medidos.'),('3.5/3.7','SR, FG, MFG e renderização','pendente','Registrar nativo, SR, FG e SR+FG separadamente, versões, escala e multiplicador; FPS-base com FG ativo e FPS apresentado.'),('3.4/3.7','Latência e diagnóstico','pendente','Latência de sistema em protocolo homogêneo; GPU Busy/CPU Busy/utilização quando disponíveis.'),('3.6','Índices geracionais finais','pendente','Média geométrica e mediana dentro de blocos auditados; comparar resoluções e pares nominal/econômico separadamente; anualização exata por data comercial.'),('3.8','Materiais comerciais NVIDIA','pendente','Corpus oficial por arquitetura; codificar métrica, configuração nativa/SR/FG/MFG, notas e ausência de informação.'),('3.8','Requisitos oficiais AAA','pendente','Cinco jogos elegíveis por ano 2016–2026 via sorteio Python com semente fixa; registrar candidatos, exclusões e data de corte.'),('3.9','Limites da inferência','contínuo','Benchmarks não demonstram causalidade sobre otimização ou intenção; qualidade visual e impactos ambientais não medidos diretamente.')]
save('pendencias_metodologia.csv',[dict(secao=a,dimensao=b,status=c,proximo_passo=d) for a,b,c,d in pend])
assert len({r['fonte_id'] for r in src})==len(src)
assert all(r['id_anterior'] in raw_by_id and r['id_nova'] in raw_by_id for r in comp)
print('RAW',len(raw),'comparações',len(comp),'fontes',len(src),'índices',len(idx),'energia',len(energy),'pares energia',len(epairs),'preços',len(prices),'preços preenchidos',sum(r['msrp_usd'] is not None for r in prices),'candidatos',sum(bool(r['gpu_candidata']) for r in pricepairs))
# Derive economic ratios only for published indices with the standard variants identified.
econ=[]
for r in idx:
    if r['fonte_id'] not in ['CB24_60','CB24_70_SUM','TS25_70','TS25_60']:continue
    a,b=r['gpu_anterior'],r['gpu_nova']
    if a not in model or b not in model:continue
    pa=P[(a,str(model[a][2]))]['msrp_usd_2026'];pb=P[(b,str(model[b][2]))]['msrp_usd_2026'];g=num(r['ganho_pct'])
    if not pa or not pb or g is None:continue
    ratio=(1+g/100)*pa/pb
    econ.append(dict(fonte_id=r['fonte_id'],gpu_anterior=a,gpu_nova=b,jogo_ou_bateria=r['jogo_ou_bateria'],resolucao=r['resolucao'],preset=r['preset_ou_api'],ganho_fps_publicado_pct=g,msrp_anterior_2026=pa,msrp_novo_2026=pb,variacao_preco_real_pct=pct(pa,pb),equivalencia_preco_10pct='sim' if abs(pb/pa-1)<=.1 else 'não',ganho_fps_por_dolar_pct=round((ratio-1)*100,4),variacao_custo_por_fps_pct=round((1/ratio-1)*100,4),status='estimativa derivada de percentual arredondado; validar variante e condições',observacao='MSRP inicial do modelo (EUA), não preço de varejo; não agregar com testes individuais.',url=r['url']))
save('indices_economicos_publicados.csv',econ)
