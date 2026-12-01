import csv, pathlib, collections, zipfile
D=pathlib.Path(__file__).resolve().parent
sources={
'CB16':('ComputerBase','GeForce GTX 1050 (Ti) im Test','2016-10-25','https://www.computerbase.de/artikel/grafikkarten/geforce-gtx-1050-ti-test.57109/seite-3','https://www.computerbase.de/artikel/grafikkarten/grafikkarten-testsystem-2016.54486/','i7-6700K @ 4.5 GHz','16 GB DDR4-3000','Windows 10','Variam por GPU; resultados de diferentes datas no mesmo protocolo','lançamento / histórico','FPS médio; configuração específica por jogo a transcrever','Provisório: drivers não uniformes; confirmar preset, API e escala. Não é reteste simultâneo.'),
'CB17':('ComputerBase','GeForce GTX 1080 Ti im Test','2017-03-09','https://www.computerbase.de/artikel/grafikkarten/geforce-gtx-1080-ti-test.58666/seite-2','https://www.computerbase.de/artikel/grafikkarten/grafikkarten-testsystem-2016.54486/','i7-6700K @ 4.4 GHz','16 GB DDR4','Windows 10','Variam por GPU; medições antigas reaproveitadas','lançamento / histórico','FPS médio e rating','Provisório: resultados de datas distintas; verificar detalhes de plataforma e preset. F1 em 1080p possível teto de CPU.'),
'TW19':('Tweakers','De GTX 1650: vijf instapkaarten van fabrikanten','2019','https://tweakers.net/reviews/7040/de-gtx-1650-vijf-instapkaarten-van-fabrikanten.html','https://tweakers.net/reviews/7040/de-gtx-1650-vijf-instapkaarten-van-fabrikanten.html','i9-9900K @ 5 GHz','16 GB DDR4-3200','Windows 10 Pro x64 1809','','retrospectivo','FPS médio e mínimo quando publicado','Confirmar modelos/VRAM, driver, escala e API quando ausentes. Mínimo não é 1% low.'),
'TW21':('Tweakers','Overleef de videokaartenschaarste: 26 oudere GPUs getest in moderne games','2021','https://tweakers.net/reviews/9402/overleef-de-videokaartenschaarste-26-oudere-gpus-getest-in-moderne-games.html','https://tweakers.net/reviews/9402/overleef-de-videokaartenschaarste-26-oudere-gpus-getest-in-moderne-games.html','Ryzen 9 5950X @ 4.65 GHz','32 GB DDR4-3600','Windows 10 Pro x64 20H2 build 19042.985','471.96','retrospectivo','PresentMon; FPS médio, P99 e P99.9 em ms','Forte candidato à análise principal; confirmar escala interna e configuração de renderização. Dirt 5: percentis publicados inconsistentes com unidade ms; não usar.'),
'TS16_60':('TechSpot','Nvidia GeForce GTX 1060 Review','2016-07-19','https://www.techspot.com/review/1209-nvidia-geforce-gtx-1060/page10.html','','','','','','lançamento','Médias agregadas DX11 e DX12/Vulkan','Apenas validação de tendência; resolução não transcrita do resumo.'),
'TS16_70':('TechSpot','Nvidia GeForce GTX 1070 Review','2016-05-29','https://www.techspot.com/review/1182-nvidia-geforce-gtx-1070/page8.html','','','','','','lançamento','Ganho publicado agregado','Apenas validação de tendência; resolução não transcrita do resumo.'),
'TS16_80':('TechSpot','Nvidia GeForce GTX 1080 Review','2016-05-17','https://www.techspot.com/review/1174-nvidia-geforce-gtx-1080/page9.html','','','','','','lançamento','Ganho publicado agregado','Apenas validação de tendência; não misturar com observações por jogo.'),
'TS20_TI':('TechSpot','GeForce RTX 2080 Ti vs GTX 1080 Ti vs GTX 980 Ti','2020-09-01','https://www.techspot.com/review/2088-geforce-2080ti-vs-1080ti-vs-980ti/','','Ryzen 9 3950X','','','','retrospectivo','Ganhos por jogo publicados no texto, arredondados','Índices independentes; FPS absolutos e percentis não transcritos. Confirmar preset/escala.'),
'GN16':('Gamers Nexus','GTX 1050 Ti and 1050 Review','2016-10-25','https://gamersnexus.net/hwreviews/2658-gtx-1050-ti-and-1050-review-benchmarks-vs-460-more','','','','','','lançamento','FPS médio e métricas de cauda nos gráficos','Fonte candidata à extração de dados; não incluída nos cálculos.'),
'PCG16':('PC Gamer','GeForce GTX 1050 review','2016','https://www.pcgamer.com/geforce-gtx-1050-review/','','','','','','lançamento','Gráficos de FPS','Fonte candidata; sem extração numérica nesta versão.'),
'CB18_60':('ComputerBase','GeForce GTX 460, 560, 660, 760, 960, 1060 Vergleich','2018','https://www.computerbase.de/artikel/grafikkarten/geforce-gtx-460-560-660-760-960-1060-vergleich.64473/seite-2','','','','','','retrospectivo','FPS médio e P99 expresso em FPS','Metadados de bancada e variantes a conferir; manter provisório.'),
'CB18_80':('ComputerBase','GeForce 480, 580, 680, 780, 980, 1080 Vergleich','2018','https://www.computerbase.de/artikel/grafikkarten/geforce-480-580-680-780-980-1080-vergleich.64607/seite-2','','','','','','retrospectivo','FPS médio e P99 expresso em FPS','Metadados de bancada e variantes a conferir; manter provisório.')}
keys=['veiculo','titulo','data_publicacao','url_resultados','url_metodologia','cpu','ram','so','driver','tipo_benchmark','metricas','ressalvas']
S={k:dict(zip(keys,v)) for k,v in sources.items()}
rows=[]
models=['GTX 960','GTX 1060','GTX 970','GTX 1070','GTX 980','GTX 1080','GTX 980 Ti','GTX 1080 Ti']
pairs=[('GTX 950','GTX 1050','x50'),('GTX 960','GTX 1060','x60'),('GTX 970','GTX 1070','x70'),('GTX 980','GTX 1080','x80'),('GTX 980 Ti','GTX 1080 Ti','x80 Ti')]
vr={'GTX 950':2,'GTX 1050':2,'GTX 960':4,'GTX 1060':6,'GTX 970':4,'GTX 1070':8,'GTX 980':4,'GTX 1080':8,'GTX 980 Ti':6,'GTX 1080 Ti':11}
def add(src,game,res,preset,gpus,fps,p99=None,p999=None,mins=None,p99fps=None,api='',engine='',note='',bad=False):
    for i,g in enumerate(gpus):
        f=fps[i]; v=vr[g] if src in ['CB16','CB17','TW21'] else None
        if src=='TW21' and g=='GTX 960': v=2
        p=lambda a:a[i] if a is not None else None
        driver=S[src]['driver']
        if src=='CB16':driver={'GTX 950':'364.72','GTX 960':'364.72','GTX 970':'364.72','GTX 980':'364.72','GTX 1050':'375.63','GTX 1060':'368.64','GTX 1070':'368.16','GTX 1080':'368.13'}.get(g,'')+' (protocolo publicado; confirmar por teste)'
        rows.append(dict(id_registro=f'R{len(rows)+1:04}',fonte_id=src,bloco_id=src,tipo_benchmark=S[src]['tipo_benchmark'],jogo=game,resolucao=res,preset=preset,api=api,engine=engine,gpu=g,arquitetura='Maxwell' if g.startswith('GTX 9') else 'Pascal',vram_gb=v,cpu=S[src]['cpu'],ram=S[src]['ram'],so=S[src]['so'],driver=driver,versao_jogo='',resolucao_interna='',sr='não informado',fg='não informado',renderizacao='confirmar configuração da fonte',fps_medio=f,fps_minimo=p(mins),p99_ms=None if bad else p(p99),p999_ms=None if bad else p(p999),p99_em_fps=p(p99fps),p99_publicado_suspeito=p(p99) if bad else None,p999_publicado_suspeito=p(p999) if bad else None,potencia_gpu_w='',latencia_ms='',status='não publicado/extraído' if f is None else 'provisório',observacao=note+(' | percentis rotulados ms incompatíveis com ordem P99/P99.9; não utilizar' if bad else ''),url=S[src]['url_resultados']))
# Historicos ComputerBase: os números de Fallout são confirmados também no artigo CB17.
g8=['GTX 950','GTX 1050']+models[:6]
add('CB16','F1 2015','1920x1080','protocolo ComputerBase 2016',g8,[41.6,48.5,59,90.4,93.2,98.3,94.6,101.6],note='Possível teto CPU nos modelos mais rápidos; confirmar preset')
add('CB16','Far Cry Primal','1920x1080','protocolo ComputerBase 2016',g8,[24.9,30.3,28.6,53.6,45.8,75,52.2,90.8],note='Confirmar preset específico')
# Retained from CB17 chart, not double-counted as independent CB16.
add('CB17','Fallout 4','1920x1080','protocolo ComputerBase',g8+models[6:],[31.2,35.1,36.2,64.9,57.9,91.8,65.8,111.2,83.9,133.1],note='Cartões anteriores reaproveitados; confirmar preset')
for game,res,a,b in [('F1 2015','1920x1080',100.5,106.6),('Far Cry Primal','1920x1080',66.9,119.4),('Fallout 4','2560x1440',63.7,104.2),('Far Cry Primal','2560x1440',50.8,88.3),('GTA V','2560x1440',60.5,108.3)]:
    add('CB17',game,res,'protocolo ComputerBase',models[6:],[a,b],note='Medições históricas reutilizadas; possível teto CPU em F1 1080p')
# Reteste 2019, x50.
for game,res,pre,a,b,m,n,api,note in [
('F1 2018','1920x1080','Medium',77.3,87.4,68,75.8,'DX11',''),('F1 2018','1920x1080','Ultra',35.1,40.3,31,35.7,'DX11',''),('F1 2018','2560x1440','Medium',52.6,59.1,46.3,52.4,'DX11',''),('F1 2018','2560x1440','Ultra',24.7,30.5,22.1,27,'DX11',''),
('Far Cry 5','1920x1080','Medium',39,44,None,None,'',''),('Far Cry 5','1920x1080','Ultra',32,34,None,None,'',''),('Far Cry 5','2560x1440','Medium',26,29,None,None,'',''),('Far Cry 5','2560x1440','Ultra',22,24,None,None,'',''),
('Ghost Recon Wildlands','1920x1080','Medium',40.2,45.6,None,None,'',''),('Ghost Recon Wildlands','1920x1080','Ultra',18.3,20.1,None,None,'',''),('Ghost Recon Wildlands','2560x1440','Medium',27.4,31,None,None,'',''),
('GTA V','1920x1080','Medium',68.3,87.6,50,66.7,'',''),('GTA V','1920x1080','Ultra 2x MSAA',35.1,42.7,25,28.6,'',''),('GTA V','2560x1440','Medium',44.2,56.7,33.3,41.7,'',''),('GTA V','2560x1440','Ultra 2x MSAA',24.5,29.9,18.2,22.2,'',''),
('The Witcher 3: Blood and Wine','1920x1080','Medium',52.9,55,44.1,47.8,'',''),('The Witcher 3: Blood and Wine','1920x1080','Ultra',28.2,29.4,22.2,25.7,'',''),('The Witcher 3: Blood and Wine','2560x1440','Medium',34.7,36.4,27.8,22,'',''),('The Witcher 3: Blood and Wine','2560x1440','Ultra',20.5,21.3,16.5,19.3,'',''),
("Assassin's Creed Odyssey",'2560x1440','Medium',12,26,None,None,'','Possível limitação VRAM; investigar'),('Forza Horizon 4','2560x1440','Medium',32,49.6,None,None,'','Possível limitação VRAM; investigar'),('Forza Horizon 4','2560x1440','Ultra',10,28.8,None,None,'','Possível limitação VRAM; investigar'),('Shadow of the Tomb Raider','1920x1080','Ultra',26,27.5,None,None,'DX12','')]:
    add('TW19',game,res,pre,['GTX 950','GTX 1050'],[a,b],mins=[m,n],api=api,note=note)
# Reteste 2021, 960 2 GB; percentis em ms exceto Dirt 5, cuja rotulagem é suspeita.
for game,pre,f,p,q,api,engine,bad in [
("Assassin's Creed Valhalla",'Medium',[30.3,55.7,46.7,67.5,51.6,81.5,58.7,89.8],[46.4,23.7,26.6,20.4,24.7,17,22,15.7],[50,26.5,30.4,24.6,27.7,21,25.1,20],'DX12','AnvilNext 2.0',False),
("Assassin's Creed Valhalla",'Ultra',[None,39.6,24.3,51.7,29.5,58.4,42.4,67.4],[None,33.9,55.2,26.8,50,24.3,31.3,21.5],[None,39.2,84.1,31.1,60.5,27.2,37.9,23.9],'DX12','AnvilNext 2.0',False),
('Cyberpunk 2077','Medium',[19.4,34.8,29.3,47.9,32,57.3,41.2,72.2],[57.4,32.1,38.1,23.1,36.8,19.5,27.1,15.9],[59.6,33.2,39.4,24.1,39.2,20.3,27.8,16.8],'DX12','REDengine 4',False),
('Cyberpunk 2077','Ultra',[None,21.2,None,29.8,19.3,38.1,25.8,47.1],[None,53.4,None,38.4,57.8,29.6,43.4,24.3],[None,55,None,39.5,58.9,30.4,44.3,24.9],'DX12','REDengine 4',False),
('Dirt 5','Medium',[26.6,63.7,48.6,87,54.8,105.4,64.9,130.7],[22.9,55.9,42.4,76.1,47.8,91.1,56.1,110.5],[20.1,51.5,36.1,66.4,41.2,81.6,53.6,88.5],'','',True),
('Dirt 5','Ultra',[15.3,38.7,22.7,53.4,35.1,67.2,41.6,86.4],[13,33.4,19,47.4,30.1,58.5,36.3,75.2],[12.6,30.3,17.9,42.7,28.7,54.2,35.3,69.5],'','',True),
('Doom Eternal','Medium',[None,None,76.2,134.2,88.9,160.4,108.6,196.2],[None,13.2,17.7,9.7,15.3,8.3,12.7,7.4],[None,14.2,18.1,10.1,16,8.8,14.2,7.9],'Vulkan','id Tech 7',False)]:
    add('TW21',game,'1920x1080',pre,models,f,p,q,api=api,engine=engine,bad=bad,note='GTX 960 2 GB; não confundir com 4 GB; valores ausentes não imputados')
# ComputerBase 2018: percentile FPS explicitly separate from ms.
for src,game,res,gs,f,p in [('CB18_60','Overwatch','1920x1080',models[:2],[58.6,101.6],[53.8,96.2]),('CB18_60','Rainbow Six Siege','1920x1080',models[:2],[49.7,85.6],[42.9,75.8]),('CB18_60','Rainbow Six Siege','3840x2160',models[:2],[22.9,39.6],None),('CB18_80','Overwatch','1920x1080',models[4:6],[104.3,169],[94.3,151.5]),('CB18_80','Overwatch','3840x2160',models[4:6],[52.4,87.7],[49,82]),('CB18_80','Rainbow Six Siege','1920x1080',models[4:6],[85.1,146],[73.5,126.6]),('CB18_80','Rainbow Six Siege','3840x2160',models[4:6],[42.6,71.7],[37.6,62.5]),('CB18_80','The Witcher 3','1920x1080',models[4:6],[76.8,133.2],None)]:
    add(src,game,res,'protocolo ComputerBase 2018',gs,f,p99fps=p,note='Metadados e variante a confirmar')
# Published indices, distinct from per-GPU raw rows.
indices=[]
def idx(src,cls,game,res,pre,gain,old='',new='',note=''):
    a,b,_=next(p for p in pairs if p[2]==cls)
    indices.append(dict(fonte_id=src,tipo_benchmark=S[src]['tipo_benchmark'],segmento=cls,gpu_anterior=a,gpu_nova=b,jogo_ou_bateria=game,resolucao=res,preset_ou_api=pre,fps_anterior=old,fps_nova=new,ganho_pct=gain,origem='percentual publicado' if old=='' else 'razão de agregados publicados',observacao=note,url=S[src]['url_resultados']))
idx('TS16_60','x60','Bateria agregada','','DX11',81.25,32,58,'Não tratar como resultado individual; GTX 960 4 GB e GTX 1060 6 GB')
idx('TS16_60','x60','Bateria agregada','','DX12/Vulkan',round((60/35-1)*100,4),35,60,'Não tratar como resultado individual')
idx('TS16_70','x70','Bateria agregada','','',57,note='Resolução não transcrita; confirmar antes de usar')
for res in ['2560x1440','3840x2160']:idx('TS16_80','x80','Bateria agregada',res,'',60,note='Aproximadamente; conforme texto da fonte')
idx('CB17','x80 Ti','Rating de desempenho','2560x1440','',round((100/60.4-1)*100,4),note='Rating publicado GTX 980 Ti 60,4; GTX 1080 Ti 100; não FPS')
for res,data in [('2560x1440',[('Death Stranding',63),('Microsoft Flight Simulator 2020',80),('Shadow of the Tomb Raider',81),('Rainbow Six Siege',67),('F1 2020',70),('Gears 5',51),('Horizon Zero Dawn',97),("Assassin's Creed Odyssey",60),('World War Z',62),('Metro Exodus',74),('Resident Evil 3',66),('Wolfenstein Youngblood',67),('Hitman 2',71)]),('3840x2160',[('Rainbow Six Siege',68),('F1 2020',74),('Gears 5',63),("Assassin's Creed Odyssey",95),('World War Z',65),('Resident Evil 3',64)])]:
    for g,v in data:idx('TS20_TI','x80 Ti',g,res,'',v,note='Percentual arredondado no texto; confirmar configuração; sem FPS absoluto transcrito')
# Derived comparisons; strictly same source, game, resolution, preset, API.
groups=collections.defaultdict(dict)
for r in rows:
    k=tuple(r[x] for x in ['bloco_id','jogo','resolucao','preset','api']); assert r['gpu'] not in groups[k]; groups[k][r['gpu']]=r
comparisons=[]
def ratio(a,b):return round((b/a-1)*100,4) if a is not None and b is not None and a>0 and b>0 else None
def reduction(a,b):return round((1-b/a)*100,4) if a is not None and b is not None and a>0 and b>0 else None
for k,gg in groups.items():
    for a,b,cls in pairs:
        if a not in gg or b not in gg:continue
        A,B=gg[a],gg[b]; f0,f1=A['fps_medio'],B['fps_medio']
        if f0 is None or f1 is None:continue
        t0,t1=1000/f0,1000/f1
        comparisons.append(dict(fonte_id=k[0],tipo_benchmark=A['tipo_benchmark'],jogo=k[1],resolucao=k[2],preset=k[3],api=k[4],segmento=cls,gpu_anterior=a,gpu_nova=b,vram_anterior_gb=A['vram_gb'],vram_nova_gb=B['vram_gb'],id_anterior=A['id_registro'],id_nova=B['id_registro'],fps_anterior=f0,fps_nova=f1,ganho_fps_pct=ratio(f0,f1),intervalo_equivalente_anterior_ms=round(t0,4),intervalo_equivalente_novo_ms=round(t1,4),reducao_intervalo_equivalente_pct=reduction(t0,t1),p99_anterior_ms=A['p99_ms'],p99_novo_ms=B['p99_ms'],reducao_p99_pct=reduction(A['p99_ms'],B['p99_ms']),p999_anterior_ms=A['p999_ms'],p999_novo_ms=B['p999_ms'],reducao_p999_pct=reduction(A['p999_ms'],B['p999_ms']),ganho_p99_em_fps_pct=ratio(A['p99_em_fps'],B['p99_em_fps']),status='provisório; validar metadados e limitações antes de agregação',observacao=A['observacao'],url=A['url']))
def write(name,items):
    with (D/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(items[0]));w.writeheader();w.writerows(items)
write('benchmarks_raw.csv',rows);write('comparacoes.csv',comparisons);write('indices_publicados.csv',indices)
write('fontes.csv',[{'fonte_id':k,**s} for k,s in S.items()])
print('Raw',len(rows),'valid FPS',sum(r['fps_medio'] is not None for r in rows),'pairs',len(comparisons),'indices',len(indices),'sources',len(S))
print('pairs',collections.Counter(r['segmento'] for r in comparisons));print('source',collections.Counter(r['fonte_id'] for r in comparisons));print('percentiles',sum(r['reducao_p99_pct'] is not None for r in comparisons))
