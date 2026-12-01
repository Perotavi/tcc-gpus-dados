import csv, math, shutil, zipfile, collections, pathlib
ROOT=pathlib.Path(__file__).resolve().parent; ROOT=ROOT.parent if ROOT.name=='gpus_v0_3' else ROOT; OLD=ROOT/'gpus_v0_2'; OUT=ROOT/'gpus_v0_3_reproduzida'
ARCHIVE=ROOT/'Base_TCC_GPUs_v0.2.zip'
if not ARCHIVE.exists(): ARCHIVE=ROOT/'versoes_anteriores'/'Base_TCC_GPUs_v0.2.zip'
if not OLD.exists():
 with zipfile.ZipFile(ARCHIVE) as z: z.extractall(OLD)
if OUT.exists(): raise SystemExit('A pasta reproduzida já existe; renomeie-a antes de repetir.')
shutil.copytree(OLD,OUT)
def read(n):
 with (OLD/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(n,rows,fields=None):
 fields=list(dict.fromkeys(fields or [k for r in rows for k in r]))
 with (OUT/n).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
raw=read('benchmarks_raw.csv'); comp=read('comparacoes.csv'); ens=read('energia_medicoes.csv'); ec=read('energia_comparacoes.csv'); sources=read('fontes.csv'); indices=read('indices_publicados.csv'); prices=read('gpus_precos.csv'); audit=[]; paired=[]; candidates=[]; new=[]; newpairs=[]; newenergy=[]; newec=[]
arch={r['gpu']:r['arquitetura'] for r in prices};arch.update({'GTX 1050 Ti':'Pascal','GTX 1650 SUPER':'Turing','RTX 3050':'Ampere','RTX 5050':'Blackwell','RTX 3090 Ti':'Ampere','RTX 4080 SUPER':'Ada Lovelace'})
price={(r['gpu'],float(r['vram_gb'])):r for r in prices}
def num(v):
 try:return float(v)
 except (ValueError,TypeError):return None
def ratio(a,b):return round((b/a-1)*100,4) if a and b is not None else ''
def reduction(a,b):return round((1-b/a)*100,4) if a and b is not None else ''
def src(id,title,url,date,cpu,ram,so,driver,typ,metric,note):
 sources.append(dict(fonte_id=id,veiculo='ComputerBase' if id.startswith('CB') else 'Tweakers',titulo=title,data_publicacao=date,url_resultados=url,url_metodologia=url,cpu=cpu,ram=ram,so=so,driver=driver,tipo_benchmark=typ,metricas=metric,ressalvas=note));return sources[-1]
S={r['fonte_id']:r for r in sources}
for s in sources:
 s['auditoria_v03']='metadados e números pendentes de conferência individual nesta rodada'
S['TW19']['data_publicacao']='2019-05-06'; S['TW19']['auditoria_v03']='plataforma revisitada; data corrigida de ano para data completa; subconjunto Far Cry 5/Ghost Recon conferido'
S['TW21']['auditoria_v03']='driver 471.96 e PresentMon conferidos; Dirt 5 percentis inconsistentes; demais valores não reextraídos integralmente'
S['CB24_60']['auditoria_v03']='plataforma e driver conferidos; Anno 1800 e Baldur’s Gate 3 rechecados; demais jogos pendentes de reextração'
for r in raw:
 r['auditoria_v03']='herdado v0.2; metadados numéricos não rechecados integralmente'
 if r['fonte_id']=='TW21':r['auditoria_v03']='plataforma/driver revisados; valores individuais não reextraídos integralmente; manter ressalvas v0.2'
 if r['fonte_id']=='TW19':r['auditoria_v03']='plataforma revisada; valores individuais não reextraídos integralmente'
 if r['fonte_id']=='CB24_60':r['auditoria_v03']='plataforma/driver revisados; demais valores ainda não reextraídos'
 if r['fonte_id']=='CB24_60' and ('Anno 1800' in r['jogo'] or 'Baldur' in r['jogo']):
  expected={'GTX 1060':(51.2,41.7),'RTX 2060':(83,61.7),'RTX 3060':(94,67.9),'RTX 4060':(120.7,81.2)} if 'Anno' in r['jogo'] else {'GTX 1060':(40.8,29.9),'RTX 2060':(82.7,62.9),'RTX 3060':(91.8,72.9),'RTX 4060':(119,93.8)}
  if r['gpu'] in expected:
   expected_f,expected_p=expected[r['gpu']];ok=num(r['fps_medio'])==expected_f and num(r['p99_em_fps'])==expected_p
   r['auditoria_v03']='FPS médio e percentil em FPS conferidos' if ok else 'divergência em reextração; não usar até reconciliar'
   audit.append(dict(escopo='registro',id=r['id_registro'],verificacao='FPS e percentil em FPS, CB24',resultado='confere' if ok else 'diverge',detalhe=f'Fonte: {expected_f}; {expected_p}',url=r['url']))
   if 'Baldur' in r['jogo'] and r['gpu']=='GTX 1060':r['observacao']+=' | Fonte relata limitações de carregamento de texturas; equivalência visual a avaliar.'
 if r['fonte_id']=='TW21' and 'Dirt 5' in r['jogo']:r['auditoria_v03']+=' | Percentis originais inconsistentes não usar.'
for s in sources:audit.append(dict(escopo='fonte',id=s['fonte_id'],verificacao='auditoria de cobertura',resultado=s['auditoria_v03'],detalhe=s['ressalvas'],url=s['url_resultados']))
byid={r['id_registro']:r for r in raw}
for c in comp:
 a=byid.get(c['id_anterior']);b=byid.get(c['id_nova']);ok=a and b and num(a['fps_medio'])==num(c['fps_anterior']) and num(b['fps_medio'])==num(c['fps_nova']) and abs(ratio(num(a['fps_medio']),num(b['fps_medio']))-float(c['ganho_fps_pct']))<0.001 and all(a[k]==b[k] for k in ['fonte_id','jogo','resolucao','preset'])
 c['auditoria_v03']='IDs, condições textuais e aritmética conferem' if ok else 'divergência interna; revisar'
 audit.append(dict(escopo='comparacao v0.2',id=c['id_anterior']+'→'+c['id_nova'],verificacao='integridade referencial e ganho FPS',resultado='confere' if ok else 'diverge',detalhe='Conferência interna, não autenticação externa dos valores.',url=c['url']))
for r in raw:
 p,q=num(r['p99_ms']),num(r['p999_ms']);
 if p is not None and q is not None and q<p:audit.append(dict(escopo='registro',id=r['id_registro'],verificacao='ordem dos percentis ms',resultado='diverge',detalhe=f'P99 {p} > P99,9 {q}',url=r['url']))
# All transcriptions are observations; distinguish exact setting/driver limitations from internal pairing.
CB=src('CB24_50','GeForce RTX 3050 8 GB vs. 6 GB im Test','https://www.computerbase.de/artikel/grafikkarten/geforce-rtx-3050-6gb-test.86897/seite-2','2024-02-07','Ryzen 9 7900','32 GB DDR5-5200 CL38','Windows 11','551.23; fonte lista 551.32 para RTX 3050 8 GB','retrospectivo','FPS, percentil em FPS, TGP medido/reportado','TGP publicado em carga; método de aquisição elétrica ainda a confirmar; placas 4 GB podem limitar qualidade em Cyberpunk; drivers distintos.')
T21=src('TW21_TI','Nvidia GeForce RTX 3080 Ti - het onverkrijgbare vlaggenschip','https://tweakers.net/reviews/9080/nvidia-geforce-rtx-3080-ti-het-onverkrijgbare-vlaggenschip.html','2021-06','Ryzen 9 5950X @ 4.65 GHz','32 GB DDR4-3600 CL16','Windows 10 Pro x64 2004','466.47; 3080 Ti 466.54','lançamento / histórico','FPS, P99/P99,9 ms; eficiência publicada','Drivers diferentes; 3090 MSI Gaming X Trio; demais FE conforme fonte; não juntar potência de outro preset.')
T22=src('TW22_80','Nvidia GeForce RTX 4080 - De enige echte 4080','https://tweakers.net/reviews/10638/nvidia-geforce-rtx-4080-de-enige-echte-4080.html','2022-11','Core i9-13900K P-cores 5.5 GHz; E-cores desligados','32 GB DDR5-7200','Windows 11','526.72','lançamento / histórico','FPS, P99/P99,9 ms; W em preset Extreme','Metro Exodus original, não Enhanced; 3090 Ti Gigabyte Gaming OC, demais FE; preset da medição de potência diferente do FPS Ultra, não combinar.')
T25=src('TW25_80','Nvidia GeForce RTX 5080 - Vooral interessant dankzij de extra AI-frames','https://tweakers.net/reviews/12896/nvidia-geforce-rtx-5080-vooral-interessant-dankzij-de-extra-ai-frames.html','2025-01','Ryzen 7 9800X3D @ 5.4 GHz','32 GB DDR5-6000','Windows 11','566.36 anteriores; 571.86 RTX 5090; 572.02 RTX 5080','lançamento / histórico','FPS, P99 ms, potência de placa Benchlab','Riser e medição externa da placa; drivers diferentes; verificar detalhes de escala interna e SR/FG antes do índice nativo definitivo.')
for s in [CB,T21,T22,T25]:S[s['fonte_id']]=s;s['auditoria_v03']='metadados e tabelas selecionadas transcritos; ressalvas mantidas'
# explicit SKU / memory
G50=[('GTX 1050 Ti',4),('GTX 1650',4),('GTX 1650 SUPER',4),('RTX 3050',6),('RTX 3050',8),('GTX 1070',8)]
G21=[('GTX 1080 Ti',11),('RTX 2080',8),('RTX 2080 Ti',11),('RTX 3080',10),('RTX 3080 Ti',12),('RTX 3090',24)]
G22=[('GTX 1080 Ti',11),('RTX 2080',8),('RTX 2080 Ti',11),('RTX 3080',10),('RTX 3090',24),('RTX 3090 Ti',24),('RTX 4080',16),('RTX 4090',24)]
G25=[('RTX 3080',10),('RTX 3090',24),('RTX 4080',16),('RTX 4080 SUPER',16),('RTX 4090',24),('RTX 5080',16),('RTX 5090',32)]
def row(s,game,res,preset,api,g,v,fps,p99=None,p999=None,pfps=None,w=None,minimum=None,render='rasterização; SR/FG a confirmar',sr='não confirmado',fg='não confirmado',note='',power_method='',version=''):
 r=dict(id_registro=f'R{len(raw)+len(new)+1:04d}',fonte_id=s['fonte_id'],bloco_id=s['fonte_id'],tipo_benchmark=s['tipo_benchmark'],jogo=game,resolucao=res,preset=preset,api=api,gpu=g,arquitetura=arch[g],vram_gb=v,cpu=s['cpu'],ram=s['ram'],so=s['so'],driver=s['driver'],versao_jogo=version,resolucao_interna=res if sr=='desativado conforme fonte' else '',sr=sr,fg=fg,renderizacao=render,fps_medio=fps,fps_minimo=minimum,p99_ms=p99,p999_ms=p999,p99_em_fps=pfps,potencia_gpu_w=w,status='provisório; validar variante, driver e configuração antes do índice principal',observacao=note,url=s['url_resultados'],auditoria_v03='valor transcrito da tabela indicada; não verificação independente',metodo_potencia=power_method,localizador=f'{game} | {res} | {preset}')
 pr=price.get((g,v),{});r.update({k:pr.get(k,'') for k in ['mes_lancamento','msrp_usd','msrp_usd_2026']});new.append(r);return r

def group(s,game,res,preset,api,gpus,fps,p99=None,p999=None,pfps=None,w=None,**kw):
 result={}
 for i,(g,v) in enumerate(gpus):
  if fps[i] is None:continue
  get=lambda arr:arr[i] if arr else None
  r=row(s,game,res,preset,api,g,v,fps[i],get(p99),get(p999),get(pfps),get(w),**kw);result[g,v]=r
 return result

def compare(a,b,seg,kind='nominal',note=''):
 if not a or not b:return
 fa,fb=num(a['fps_medio']),num(b['fps_medio']);pa,pb=num(a.get('msrp_usd_2026')),num(b.get('msrp_usd_2026'));p1,p2=num(a.get('p99_ms')),num(b.get('p99_ms'));q1,q2=num(a.get('p999_ms')),num(b.get('p999_ms'))
 if not fa or not fb:return
 trans=a['arquitetura']+' → '+b['arquitetura']; c=dict(fonte_id=a['fonte_id'],tipo_benchmark=a['tipo_benchmark'],jogo=a['jogo'],resolucao=a['resolucao'],preset=a['preset'],api=a['api'],segmento=seg,gpu_anterior=a['gpu'],gpu_nova=b['gpu'],vram_anterior_gb=a['vram_gb'],vram_nova_gb=b['vram_gb'],id_anterior=a['id_registro'],id_nova=b['id_registro'],fps_anterior=fa,fps_nova=fb,ganho_fps_pct=ratio(fa,fb),intervalo_equivalente_anterior_ms=round(1000/fa,4),intervalo_equivalente_novo_ms=round(1000/fb,4),reducao_intervalo_equivalente_pct=reduction(1000/fa,1000/fb),p99_anterior_ms=p1,p99_novo_ms=p2,reducao_p99_pct=reduction(p1,p2),p999_anterior_ms=q1,p999_novo_ms=q2,reducao_p999_pct=reduction(q1,q2),ganho_p99_em_fps_pct=ratio(num(a.get('p99_em_fps')),num(b.get('p99_em_fps'))),status='provisório; '+kind,observacao=note,url=b['url'],transicao=trans,msrp_anterior_2026=pa,msrp_novo_2026=pb,variacao_preco_real_pct=ratio(pa,pb),equivalencia_preco_10pct='sim' if pa and pb and abs(pb/pa-1)<=.1 else 'não' if pa and pb else '',ganho_fps_por_dolar_pct=ratio(fa/pa,fb/pb) if pa and pb else '',nota_economica='MSRP v0.2, não preço real; variantes/edições ainda a validar',auditoria_v03='pareamento por fonte, jogo, resolução, preset; ressalvas de driver e variante',tipo_comparacao_v03=kind)
 newpairs.append(c)
 # linked power only exact test; no cross-source joining
 wa,wb=num(a.get('potencia_gpu_w')),num(b.get('potencia_gpu_w'))
 if wa and wb:
  paired.append(dict(fonte_id=a['fonte_id'],jogo=a['jogo'],resolucao=a['resolucao'],preset=a['preset'],gpu_anterior=a['gpu'],gpu_nova=b['gpu'],vram_anterior=a['vram_gb'],vram_nova=b['vram_gb'],id_anterior=a['id_registro'],id_nova=b['id_registro'],transicao=trans,segmento=seg,tipo_comparacao=kind,fps_anterior=fa,fps_novo=fb,ganho_fps_pct=ratio(fa,fb),w_anterior=wa,w_novo=wb,variacao_w_pct=ratio(wa,wb),fps_w_anterior=round(fa/wa,6),fps_w_novo=round(fb/wb,6),ganho_fps_w_pct=ratio(fa/wa,fb/wb),j_quadro_anterior=round(wa/fa,6),j_quadro_novo=round(wb/fb,6),reducao_j_quadro_pct=reduction(wa/fa,wb/fb),metodo=a.get('metodo_potencia'),status='pareamento de condição publicado; provisório: drivers/variantes e método a validar',observacao=note,url=b['url']))
def makepairs(g,ps):
 for a,b,seg,kind in ps:compare(g.get(a),g.get(b),seg,kind)
# TW19: reuse old 1050 rows when identical to transcribed source; preserve all old observations.
s=S['TW19']; s['tipo_benchmark']='2019; retrospectivo para Maxwell–Pascal, contemporâneo a GTX 1650'
for game,res,preset,api,old,ti,newfps in [
('Far Cry 5','1920x1080','Medium','DX11',44,52,67),('Far Cry 5','1920x1080','Ultra','DX11',34,44,52),('Far Cry 5','2560x1440','Medium','DX11',29,34,45),('Far Cry 5','2560x1440','Ultra','DX11',24,28,34),('Ghost Recon Wildlands','1920x1080','Medium','DX11',45.6,51.4,64.4),('Ghost Recon Wildlands','1920x1080','Ultra','DX11',20.1,25,32.8),('Ghost Recon Wildlands','2560x1440','Medium','DX11',31,36,44.4),('Ghost Recon Wildlands','2560x1440','Ultra','DX11',6.5,18.7,22.9),('Battlefield V','1920x1080','Ultra','DX12',41.1,42.2,46.6),('Battlefield V','2560x1440','Medium','DX12',41.3,44.2,54),('Battlefield V','2560x1440','Ultra','DX12',28.2,29.1,43.8),('Shadow of the Tomb Raider','2560x1440','Ultra','DX12',18.4,24,30),('Total War: Warhammer II','1920x1080','Medium','DX12',47,52.7,64.9),('Total War: Warhammer II','1920x1080','Ultra','DX12',27.9,30.9,37.6)]:
 matches=[r for r in raw if r['fonte_id']=='TW19' and r['jogo']==game and r['resolucao']==res and r['preset']==preset and r['gpu']=='GTX 1050']; note='GTX 1650 e 1050 testadas na mesma publicação; modelo AIB/driver a validar.'
 if old<10:note+=' FPS-base muito baixo; possível limitação VRAM; análise complementar.'
 if matches:
  a=matches[0];a['auditoria_v03']='FPS médio conferido na fonte' if num(a['fps_medio'])==old else 'divergência; não usar';audit.append(dict(escopo='registro',id=a['id_registro'],verificacao='FPS médio TW19',resultado='confere' if num(a['fps_medio'])==old else 'diverge',detalhe=f'Fonte {old}',url=a['url']))
  if num(a['fps_medio'])!=old:continue
  a=dict(a);a['tipo_benchmark']='lançamento GTX 1650 / histórico';a['api']=api
 else:a=row(s,game,res,preset,api,'GTX 1050',2,old,note=note)
 t=row(s,game,res,preset,api,'GTX 1050 Ti',4,ti,note=note);b=row(s,game,res,preset,api,'GTX 1650',4,newfps,note=note);a['tipo_benchmark']='lançamento GTX 1650 / histórico'
 compare(a,b,'x50','nominal complementar' if old<10 else 'nominal',note);compare(t,b,'x50','variante cruzada complementar',note)
# CB50 three exact games; distinguish TGP sensor vs externally measured
for game,preset,api,f,p,w,note,ver in [('Counter-Strike 2','High','', [113,136.6,182.4,184.6,223.2,229.4],[58.9,83.8,108.5,105.9,127.9,125.6],[68,69,95,68,107,128],'Possível limitação de CPU a FPS altos; Reflex desativado.',''),('Diablo IV','Medium','',[54.1,70.5,99.4,103.9,128.8,122.6],[43.1,56.3,75.2,76.1,96.4,99.8],[68,73,99,68,122,141],'FSR/DLSS desligados conforme fonte.',''),('Cyberpunk 2077: Phantom Liberty','High','DX12',[13.4,23.4,30.4,36.0,45.5,35.2],[12,20.9,26.8,31.6,40.2,31.3],[67,74,95,69,128,138],'Possíveis limitações de VRAM em 4 GB; tratar como complementar.','2.11')]:
 g=group(CB,game,'1920x1080',preset,api,G50,f,pfps=p,w=w,render='rasterização nativa conforme protocolo',sr='desativado conforme fonte',fg='não reportado',note=note,power_method='TGP medido/reportado no gráfico da fonte; método externo não confirmado',version=ver)
 makepairs(g,[(('GTX 1650',4),('RTX 3050',8),'x50','nominal' if 'Cyberpunk' not in game else 'nominal complementar'),(('GTX 1650',4),('RTX 3050',6),'x50','variante complementar'),(('GTX 1650 SUPER',4),('RTX 3050',8),'x50','variante cruzada complementar'),(('GTX 1050 Ti',4),('GTX 1650',4),'x50','variante cruzada complementar')])
# TW21 3080 Ti
for res,preset,f,p,q in [('3840x2160','Ultra',[42.3,49.5,63.5,82.9,93.3,95.5],[None,24.7,19.1,14.8,13.2,12.8],[29.9,25.3,19.4,15.2,13.5,13.2]),('3840x2160','Medium',[None,72.2,90.7,113.5,128.3,130.3],[None,16.8,13.4,10.8,9.6,9.4],[None,17.3,13.8,11.2,9.9,9.8]),('2560x1440','Ultra',[None,93,115.4,145.7,162.4,164.1],[None,13.5,11.1,8.9,8.1,8.1],[None,13.8,11.4,9.2,8.4,8.5]),('2560x1440','Medium',[None,125.4,152.8,184.5,197.9,193.5],[None,10,8.3,7.3,7,7.4],[None,10.4,8.6,7.9,7.8,8.1]),('1920x1080','Ultra',[115.5,136,164.6,190.4,204.4,203.5],[11.3,10.4,8.2,7.4,7.1,7.4],[11.7,10.7,8.5,8.2,8,8.2]),('1920x1080','Medium',[None,178.2,199.3,215.2,220.5,216.4],[None,7.5,7.2,7.2,7.1,7.2],None)]:
 g=group(T21,'Shadow of the Tomb Raider',res,preset,'DX12',G21,f,p,q,note='Drivers diferentes no lançamento; '+('possível teto CPU.' if res=='1920x1080' else 'confirmar SR/RT no protocolo.'))
 makepairs(g,[(('GTX 1080 Ti',11),('RTX 2080 Ti',11),'x80 Ti','nominal'),(('RTX 2080 Ti',11),('RTX 3080 Ti',12),'x80 Ti','nominal'),(('RTX 2080',8),('RTX 3080',10),'x80','nominal')])
# Metro Exodus original
for preset,f,p,q in [('Ultra',[38.6,42.9,55.1,70.4,79.3,91.9,109.1,144.6],[40.09,35.38,27.78,21.16,18.86,16.47,13.88,11.75],[42.6,37.4,29.6,23.3,21.2,18.1,15.7,14.4]),('Medium',[None,61.6,79.3,102.5,115.4,132.1,199.8,220.6],[28.84,26.67,20.39,15.56,13.87,12.37,10.59,9.88],[30.4,28.5,21.8,17.3,15.4,13.6,12.7,12.3])]:
 g=group(T22,'Metro Exodus','3840x2160',preset,'DX12',G22,f,p,q,note='Não confundir Metro Exodus original com Enhanced Edition; potência Extreme não pertence a esta observação.')
 makepairs(g,[(('GTX 1080 Ti',11),('RTX 2080 Ti',11),'x80 Ti','nominal'),(('RTX 2080',8),('RTX 3080',10),'x80','nominal'),(('RTX 3080',10),('RTX 4080',16),'x80','nominal'),(('RTX 3090',24),('RTX 4090',24),'x90','nominal'),(('RTX 3090 Ti',24),('RTX 4090',24),'x90','variante cruzada complementar')])
# Cyberpunk power matched 4K Ultra, raster. DXR separate.
for preset,f,p,w,render in [('Ultra',[39.9,45.3,58.2,57.1,76.1,72.4,112.6],[31,27.4,21.9,23,17.7,17.9,12.1],[322.76,354.44,313.52,300.47,401.93,324.19,562.61],'rasterização sem RT; confirmar SR/FG'),('Medium',[61.3,68.2,89.6,91.5,121.1,106.9,170.2],[None,17.3,13.4,13.2,10.2,12.1,7.4],None,'rasterização sem RT; confirmar SR/FG'),('DXR Ultra',[None,21.8,30.8,31,43.8,35,59.7],[None,55.5,38.7,38.1,26.7,35.1,20],None,'ray tracing; confirmar SR/FG')]:
 g=group(T25,'Cyberpunk 2077','3840x2160',preset,'DX12',G25,f,p99=p,w=w,render=render,note='Driver de imprensa diferente para 5080/5090; não equiparar DXR a rasterização.',power_method='Benchlab, riser e alimentação da placa; carga Cyberpunk 4K Ultra' if w else '')
 makepairs(g,[(('RTX 3080',10),('RTX 4080',16),'x80','nominal'),(('RTX 4080',16),('RTX 5080',16),'x80','nominal'),(('RTX 3090',24),('RTX 4090',24),'x90','nominal'),(('RTX 4090',24),('RTX 5090',32),'x90','nominal'),(('RTX 4080 SUPER',16),('RTX 5080',16),'x80','variante cruzada complementar')])
# Energy records: add measured watts for exact linked conditions plus published/standalone separate.
def energy(s,g,v,res,carga,render,metrica,val,unidade,note,link=''):
 e=dict(id_energia=f'E{len(ens)+len(newenergy)+1:04d}',fonte_id=s['fonte_id'],tipo_benchmark=s['tipo_benchmark'],gpu=g,vram_gb=v,resolucao=res,carga=carga,renderizacao=render,metrica=metrica,valor=val,unidade=unidade,status='provisório',observacao=note,url=s['url_resultados'],id_registro_fps=link);newenergy.append(e);return e
links={}
for r in new:
 w=num(r.get('potencia_gpu_w'))
 if w:
  s=S[r['fonte_id']];links[r['id_registro']]=energy(s,r['gpu'],r['vram_gb'],r['resolucao'],r['jogo']+' | '+r['preset'],r['renderizacao'],'potencia_gpu_w',w,'W',r['metodo_potencia'],r['id_registro'])
for (g,v),w in zip(G22,[199.61,225.79,274.01,335.19,365.13,468.88,324.57,436.50]):energy(T22,g,v,'3840x2160','Metro Exodus | Extreme','não confirmado','potencia_gpu_w',w,'W','Preset Extreme no gráfico de potência; não juntar a FPS Ultra/Medium.')
for (g,v),w in zip(G22,[None,None,.16,.17,.18,.16,.27,.27]):
 if w is not None:energy(T22,g,v,'3840x2160','Metro Exodus | índice publicado','não confirmado','fps_w_publicado',w,'FPS/W','Denominador/preset não reconciliado com tabela FPS Ultra; não recalcular.')
for (g,v),w in zip(G21,[.33,.43,.41,None,.48,.46]):
 if w is not None:energy(T21,g,v,'2560x1440','índice publicado','não confirmado','fps_w_publicado',w,'FPS/W','Denominador agregado da fonte a confirmar; não juntar a FPS individual.')
for p in paired:
 a,b=links[p['id_anterior']],links[p['id_nova']]
 for metric,va,vb in [('potencia_gpu_w',p['w_anterior'],p['w_novo']),('fps_w_calculado',p['fps_w_anterior'],p['fps_w_novo'])]:
  newec.append(dict(fonte_id=p['fonte_id'],resolucao=p['resolucao'],carga=p['jogo']+' | '+p['preset'],renderizacao=a['renderizacao'],metrica=metric,gpu_anterior=p['gpu_anterior'],gpu_nova=p['gpu_nova'],vram_anterior=p['vram_anterior'],vram_nova=p['vram_nova'],valor_anterior=va,valor_novo=vb,variacao_pct=ratio(va,vb),id_anterior=a['id_energia'],id_novo=b['id_energia'],tipo=p['tipo_comparacao'],status=p['status'],observacao=p['metodo'],url=p['url']))
# Candidate source registry, no untranscribed numerical claims.
for v,t,url,seg,note in [
('Tweakers','RTX 2080 e 2080 Ti (2018)','https://tweakers.net/reviews/6553/rtx-2080-en-2080-ti-een-nieuwe-maar-dure-prestatiekroon.html','x80/x80 Ti','prioridade: GTX 1080→2080'),('Tweakers','RTX 3080 (2020)','https://tweakers.net/reviews/8152/nvidia-geforce-rtx-3080-maakt-nvidia-de-hoge-verwachtingen-waar.html','x80/x80 Ti','lançamento; validar drivers'),('Tweakers','RTX 3090 (2020)','https://tweakers.net/reviews/8194/nvidia-geforce-rtx-3090-de-overtreffende-trap-van-ampere.html','x90','sem antecessora x90 Turing; comparações econômicas'),('TechSpot','RTX 3050 6GB (2024)','https://www.techspot.com/review/2816-nvidia-geforce-rtx-3050-6gb/','x50','variantes 6 e 8 GB separadas'),('TechSpot','RTX 3050 (2022)','https://www.techspot.com/review/2403-nvidia-geforce-rtx-3050/','x50','consumo sistema, não combinar com board power'),('TechSpot','RTX 5050 (2025)','https://www.techspot.com/review/3011-nvidia-geforce-rtx-5050/','x50','sem Ada x50 desktop; avaliar comparações econômicas'),('ComputerBase','RTX 5050 (2025)','https://www.computerbase.de/artikel/grafikkarten/nvidia-geforce-rtx-5050-test.93679/','x50','verificar variantes e modos SR'),('TechSpot','RX 9050 8GB (2026)','https://www.techspot.com/review/3162-amd-radeon-rx-9050-8gb/','x50','possível comparação 3050→5050, não consecutiva; verificar versão da 3050'),('ComputerBase','RTX 3050 (2022)','https://www.computerbase.de/artikel/grafikkarten/nvidia-geforce-rtx-3050-test.79429/','x50','validar consumo e 1650 SUPER vs 1650'),('Tweakers','RTX 2080 Super (2019)','https://tweakers.net/reviews/7236/rtx-2080-super-niet-zo-super-als-de-rest.html','x80','variantes complementares'),('Gamers Nexus','RTX 5090 (2025)','https://gamersnexus.net/gpus/nvidia-geforce-rtx-5090-founders-edition-review-benchmarks-gaming-thermals-power','x90','medição elétrica externa; complementar v0.2'),('ComputerBase','RTX 5080/5090, Leistungsaufnahme 2025','https://www.computerbase.de/artikel/grafikkarten/grafikkarten-2025-leistungsaufnahme.92789/','x80/x90','parear somente jogos/presets idênticos')]:
 candidates.append(dict(veiculo=v,titulo=t,url=url,segmento=seg,status='localizada; extração adicional pendente',prioridade=note))
# Additional complete 2018 4K sample and two explicit 1080p/1440p subsets.
T18=src('TW18_80','RTX 2080 en 2080 Ti - Een nieuwe, maar dure prestatiekroon','https://tweakers.net/reviews/6553/rtx-2080-en-2080-ti-een-nieuwe-maar-dure-prestatiekroon.html','2018-09-19','Core i9-7900X @ 4.5 GHz','32 GB DDR4-3200 CL14 (tabela; texto diz 16 GB)','Windows 10 Pro','398.11 Pascal; 411.51 Turing','lançamento / histórico','FPS médio; potência de placa em Rise of the Tomb Raider','Fonte informa reteste de todas as placas; driver de Turing distinto. RAM conflitante entre texto e tabela. RTX Founders Edition; MSRP inicial não necessariamente preço FE. Potência sem resolução/preset explicitados.')
S[T18['fonte_id']]=T18;T18['auditoria_v03']='FPS e protocolo transcritos; RAM conflitante, drivers diferentes'
G18=[('GTX 1080',8),('RTX 2080',8),('GTX 1080 Ti',11),('RTX 2080 Ti',11)]
for game,res,api,f in [("Assassin's Creed: Origins",'3840x2160','DX11',[38,52,48,63]),('Battlefield 1','3840x2160','DX12',[54.8,80.1,72.2,100.7]),('F1 2018','3840x2160','DX11',[58,77.1,76.2,99.4]),('Far Cry 5','3840x2160','DX11',[42,56,54,74]),('Forza Motorsport 7','3840x2160','DX12',[71.8,99.6,89.1,116.6]),('Ghost Recon Wildlands','3840x2160','DX11',[28.9,38.8,36.9,47.5]),('GTA V','3840x2160','DX11',[43.3,58.1,57.5,70.5]),('Rise of the Tomb Raider','3840x2160','DX12',[41.7,57,55,71.4]),('Total War: Warhammer II','3840x2160','DX12',[34.3,48,46.2,58.2]),('The Witcher 3: Blood and Wine','3840x2160','DX11',[40,57.3,52.7,75.9]),('Wolfenstein II: The New Colossus','3840x2160','Vulkan',[63.4,96.4,80.8,125.6]),("Assassin's Creed: Origins",'2560x1440','DX11',[62,80,76,95]),("Assassin's Creed: Origins",'1920x1080','DX11',[81,100,95,115]),('Far Cry 5','2560x1440','DX11',[81,104,100,118]),('Far Cry 5','1920x1080','DX11',[110,121,122,127]),('F1 2018','1920x1080','DX11',[118.8,156.3,149.1,188.6]),('Rise of the Tomb Raider','1920x1080','DX12',[123,155.8,156,172.3]),('Wolfenstein II: The New Colossus','1920x1080','Vulkan',[151.8,245.2,192.5,301.5]),('Battlefield 1','2560x1440','DX12',[98.9,133.2,126.5,159.8])]:
 g=group(T18,game,res,'Ultra',api,G18,f,render='rasterização convencional; escala interna a confirmar',fg='não disponível na época',note='Turing FE, driver distinto; 1080p pode apresentar teto CPU. FPS da tabela sem HDR.')
 makepairs(g,[(('GTX 1080',8),('RTX 2080',8),'x80','nominal'),(('GTX 1080 Ti',11),('RTX 2080 Ti',11),'x80 Ti','nominal')])
for (g,v),w in zip(G18,[181.1,232.7,256.9,273.6]):energy(T18,g,v,'','Rise of the Tomb Raider | resolução/preset não informados no trecho','rasterização sem RT/DLSS','potencia_gpu_w',w,'W','Riser PCIe e alimentação externa. Não ligar a FPS até identificar resolução/preset.')
# 2026 retrospective: explicit FPS only, no guessed RTX 3050 memory variant.
TS26=src('TS26_50','AMD Radeon RX 9050 8GB Review: Budget GPU, Zero Budget Value','https://www.techspot.com/review/3162-amd-radeon-rx-9050-8gb/','2026','Ryzen 7 9800X3D','DDR5-6000 CL30; capacidade a confirmar','Windows 11 25H2','GeForce 610.88','retrospectivo','FPS médio','RTX 3050 sem indicação explícita de VRAM no texto consultado; confirmar variante e escala interna. Salto Ampere→Blackwell, não consecutivo.')
TS26['veiculo']='TechSpot';TS26['auditoria_v03']='plataforma/driver e FPS textual de Starfield conferidos; variante 3050 pendente';S[TS26['fonte_id']]=TS26
r1=row(TS26,'Starfield','1920x1080','Ultra','','RTX 3050','',28,note='Variante 3050 não especificada no texto; resultado complementar.')
r2=row(TS26,'Starfield','1920x1080','Ultra','','RTX 5050',8,41,note='Sem x50 desktop Ada; não consecutivo. Confirmar escala interna.')
compare(r1,r2,'x50','salto não consecutivo complementar','Não usar no índice principal de transições consecutivas; variante 3050 a confirmar.')
# Candidate registry deduplicates newly extracted sources.
candidates=[c for c in candidates if c['url'] not in {T18['url_resultados'],TS26['url_resultados']}]

# outputs
write('benchmarks_raw.csv',raw+new);write('comparacoes.csv',comp+newpairs);write('fontes.csv',sources);write('energia_medicoes.csv',ens+newenergy);write('energia_comparacoes.csv',ec+newec);write('fps_potencia_pareados_v03.csv',paired);write('auditoria_v03.csv',audit);write('fontes_candidatas_v03.csv',candidates)
write('cobertura_benchmarks.csv',[dict(transicao=k[0],segmento=k[1],fonte_id=k[2],resolucao=k[3],comparacoes=v) for k,v in sorted(collections.Counter((c['transicao'],c['segmento'],c['fonte_id'],c['resolucao']) for c in comp+newpairs).items())])
write('lacunas_nominais_v03.csv',[dict(segmento='x50',transicao='Ampere → Ada Lovelace → Blackwell',status='sem x50 desktop em Ada no recorte',tratamento='RTX 3050→5050 somente complementar, salto de duas arquiteturas'),dict(segmento='x80 Ti',transicao='Ampere → Ada Lovelace → Blackwell',status='sem sucessora nominal x80 Ti no recorte',tratamento='não substituir automaticamente por x80 ou x90'),dict(segmento='x90',transicao='Pascal/Turing → Ampere',status='sem antecessora GeForce x90 nominal moderna',tratamento='comparação cruzada por faixa real de preço, se elegível')])
# updated status: no claims that all past source rows have been verified.
summary=f'''BASE TCC GPU v0.3 — 2026-12-01\nVersão cumulativa, preserva v0.2. CSV UTF-8 com BOM.\nRegistros: {len(raw)+len(new)} ({len(new)} novos); comparações: {len(comp)+len(newpairs)} ({len(newpairs)} novas, incluindo variantes complementares); energia: {len(ens)+len(newenergy)} ({len(newenergy)} novas); {len(paired)} pares FPS/potência na mesma carga, dos quais {sum(p['fonte_id']=='TW25_80' for p in paired)} com Benchlab externo e {sum(p['fonte_id']=='CB24_50' for p in paired)} com TGP reportado (método a confirmar).\n\nNão agregar automaticamente as comparações: campos tipo_comparacao_v03, status, observacao distinguem nominal e complementar; não tratar RT como rasterização. Nas fontes Tweakers anteriores, drivers e SR/FG devem ser validados antes do índice principal. Limites de CPU/VRAM e variantes não equivalentes podem impedir inclusão. A data mensal da fonte não substitui data comercial exata. Nenhum dado faltante foi imputado.\n\nAuditoria: conferência aritmética e referencial de todas as comparações v0.2, conferência parcial de valores externos de CB24_60 e TW19, revisão parcial dos metadados TW19/TW21/CB24. Ver arquivo auditoria_v03.csv. O restante da v0.2 não foi reextraído integralmente.\n\nEnergia: fps_potencia_pareados_v03.csv contém apenas pares na mesma publicação e carga. FPS/W e joule/quadro calculados a partir da potência média e FPS; no caso CB24, TGP reportado, método de medição ainda a verificar. TW22 Metro Extreme tem potência, mas Ultra/Medium têm FPS; não combinados. Não usar TDP como potência medida.\n\nPreços, índices econômicos e outros arquivos herdados da v0.2 permanecem como estavam, sem afirmar validação integral. Novos registros enriquecidos apenas quando a variante exata possui preço no catálogo anterior. RTX 3050/5050 ainda requerem MSRP e CPI-U, e todas as variantes precisam de auditoria de preço.\n\nPendências: ampliar RTX3050→5050 (complementar) com identificação da variante; cobertura de todos os pares em vários jogos, fontes independentes e resoluções; medição de latência/SR/FG/MFG, popularidade de variantes, análise documental e sorteio dos jogos 3.8. A lista de fontes candidatas não é uma coleção de dados já extraídos.\n\nReprodução: executar montar_v0_3.py junto à pasta gpus_v0_2 no mesmo diretório pai; não altera a v0.2.\n'''
(OUT/'LEIA_ME_v0_3.txt').write_text(summary,encoding='utf-8');shutil.copyfile(__file__,OUT/'montar_v0_3.py')
# Portable script path
p=OUT/'montar_v0_3.py';p.write_text(p.read_text().replace("ROOT=pathlib.Path(__file__).resolve().parent; ROOT=ROOT.parent if ROOT.name=='gpus_v0_3' else ROOT;", "ROOT=pathlib.Path(__file__).resolve().parent; ROOT=ROOT.parent if ROOT.name=='gpus_v0_3' else ROOT;"),encoding='utf-8')
with zipfile.ZipFile(ROOT/'Base_TCC_GPUs_v0.3_reproduzida.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in OUT.iterdir():z.write(f,'gpus_v0_3/'+f.name)
 z.write(ARCHIVE,'versoes_anteriores/Base_TCC_GPUs_v0.2.zip')
print(summary);print('AUDIT',collections.Counter(a['resultado'] for a in audit if a['escopo']=='comparacao v0.2'));print('new nominal',collections.Counter((c['transicao'],c['segmento']) for c in newpairs if c['tipo_comparacao_v03']=='nominal'));print('paired',[(p['gpu_anterior'],p['gpu_nova'],p['ganho_fps_pct'],p['variacao_w_pct'],p['ganho_fps_w_pct']) for p in paired if p['fonte_id']=='TW25_80']);print('ZIP', (ROOT/'Base_TCC_GPUs_v0.3_reproduzida.zip').stat().st_size)
