from pathlib import Path
import pandas as pd, numpy as np, matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
import sys
D=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent/'gpus_v0_6'; O=Path(__file__).parent
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':180})
c=pd.read_csv(D/'comparacoes_historicas_v06.csv'); sr=pd.read_csv(D/'sr_fg_mfg_raw_v06.csv'); en=pd.read_csv(D/'energia_pares_cumulativos_v06.csv'); er=pd.read_csv(D/'energia_pareada_registros_v06.csv'); idx=pd.read_csv(D/'indices_x60_frametime_v06.csv'); pr=pd.read_csv(D/'gpus_precos_v06.csv');
def save(f,n): f.tight_layout();f.savefig(O/f'{n}.png',dpi=200,bbox_inches='tight',facecolor='white');plt.close(f)
def gm(a):return (np.exp(np.log(1+a.dropna()/100).mean())-1)*100 if len(a.dropna()) else np.nan
# do not conflate different presets; no aggregate across benches; segment-level matrix covers each source separately.
trans=['Maxwell → Pascal','Pascal → Turing','Turing → Ampere','Ampere → Ada Lovelace','Ada Lovelace → Blackwell','Ampere → Blackwell']; seg=['x50','x60','x70','x80','x80 Ti','x90']; c['classe']=c.segmento.replace({'nominal x90':'x90','nominal Ti; variante VRAM a confirmar':'complementar','complementar SUPER versus não SUPER':'complementar'}); p=c.groupby(['classe','transicao']).size().unstack().reindex(index=seg+['complementar'],columns=trans).fillna(0); f,a=plt.subplots(figsize=(7,4.1)); im=a.imshow(p,cmap='Blues',aspect='auto');a.set_xticks(range(6),['M→P','P→T','T→A','A→Ada','Ada→B','A→B*'],fontsize=9);a.set_yticks(range(len(p)),p.index,fontsize=9);a.set_xlabel('Transição entre arquiteturas');
for i in range(len(p)):
 for j in range(len(trans)): a.text(j,i,int(p.iloc[i,j]),ha='center',va='center',color='white' if p.iloc[i,j]>25 else 'black')
save(f,'01_cobertura')
# historical aggregate within unique game/preset/bench/pair/resolution; separate source
k=['fonte_id','transicao','segmento','gpu_anterior','gpu_nova','vram_anterior_gb','vram_nova_gb','resolucao','preset']; rows=[]
for key,g in c.groupby(k,dropna=False):
 rows.append(dict(zip(k,key))|{'n':len(g),'ganho_geo_fps_pct':gm(g.ganho_fps_pct),'mediana_pct':g.ganho_fps_pct.median(),'ganho_geo_fps_usd_pct':gm(g.ganho_fps_por_dolar_pct),'ganho_geo_anual_pct':gm(g.ganho_anualizado_mes_aprox_pct),'preco_pct':g.variacao_preco_real_pct.iloc[0],'equiv_10':g.equivalencia_preco_10pct.iloc[0],'reducao_p99_pct':(1-np.exp(np.log(g.p99_novo_ms/g.p99_anterior_ms).mean()))*100 if (g.p99_anterior_ms.notna() & g.p99_novo_ms.notna()).any() else np.nan})
a=pd.DataFrame(rows);a.to_csv(O/'indices_por_bloco.csv',index=False);print('Grupos',len(a));
# historical selected x80 and x80Ti in 4K, same blocks/presets, sources separate; x80 series may span blocks.
sel=a[(a.resolucao=='3840x2160')&a.segmento.isin(['x80','x80 Ti','x90','nominal x90'])&(a.n>=2)].copy();sel=sel.sort_values(['segmento','transicao','fonte_id']); labels=[f'{r.gpu_anterior} → {r.gpu_nova}\n{r.fonte_id}; {r.preset}; n={r.n}' for r in sel.itertuples()];f,ax=plt.subplots(figsize=(8,max(3,0.6*len(sel)))); y=np.arange(len(sel));ax.barh(y,sel.ganho_geo_fps_pct,color='#345e8a');ax.set_yticks(y,labels,fontsize=8);ax.invert_yaxis();ax.set_xlabel('Ganho geométrico de FPS (%) — 4K');ax.axvline(0,color='black',lw=.6);ax.bar_label(ax.containers[0],fmt='%.1f',padding=3,fontsize=8);ax.set_xlim(min(0,sel.ganho_geo_fps_pct.min()-10),sel.ganho_geo_fps_pct.max()+15);save(f,'02_historico_4k');print(sel[['fonte_id','gpu_anterior','gpu_nova','preset','n','ganho_geo_fps_pct','reducao_p99_pct']].to_string(index=False))
# x60 relative heatmaps
x=c[c.fonte_id=='CB24_60'].copy();x['par']=x.gpu_anterior.str.replace('GTX ','').str.replace('RTX ','')+' → '+x.gpu_nova.str.replace('RTX ',''); x['p99_reducao']=(1-x.p99_novo_ms/x.p99_anterior_ms)*100
for col,num,title in [('ganho_fps_pct','03_x60_fps','Ganho de FPS médio (%)'),('p99_reducao','04_x60_p99','Redução do P99 derivado (%)')]:
 m=x.pivot(index='jogo',columns='par',values=col).reindex(columns=['1060 → 2060','2060 → 3060','3060 → 4060']);f,ax=plt.subplots(figsize=(7.3,5.6));v=max(abs(m.min().min()),abs(m.max().max()),1);im=ax.imshow(m,cmap='RdBu',norm=TwoSlopeNorm(vmin=-v,vcenter=0,vmax=v),aspect='auto');ax.set_xticks(range(3),['1060 → 2060','2060 → 3060','3060 → 4060'],fontsize=9);ax.set_yticks(range(len(m)),m.index,fontsize=8);ax.set_xlabel(title); 
 for i in range(len(m)):
  for j in range(3):
   val=m.iloc[i,j];ax.text(j,i,f'{val:.1f}'.replace('.',','),ha='center',va='center',fontsize=8,color='white' if abs(val)>v*.58 else 'black')
 f.colorbar(im,ax=ax,shrink=.87,pad=.035,label='%');save(f,num)
# aggregate x60 with sensitivity, P99 versus FPS; note different metrics
f,ax=plt.subplots(figsize=(7.4,3.5));t=idx[idx.filtro=='todos'];u=idx[idx.filtro!='todos'];y=np.arange(3);w=.19
for vals,lab,off,color in [(t.ganho_geometrico_fps_pct,'FPS: 13 jogos',-1.5,'#345e8a'),(u.ganho_geometrico_fps_pct,'FPS: 10 jogos',-.5,'#7196b5'),(t.reducao_geometrica_p99_ms_pct,'P99: 13 jogos',.5,'#8a542d'),(u.reducao_geometrica_p99_ms_pct,'P99: 10 jogos',1.5,'#c79772')]:ax.bar(y+off*w,vals,w,label=lab,color=color)
ax.set_xticks(y,['1060→2060','2060→3060','3060→4060']);ax.set_ylabel('% (melhora)');ax.legend(fontsize=8,ncol=2);save(f,'05_x60_sensibilidade')
# economic groups that pass tolerance, multiple observations same preset
s=a[(a.equiv_10=='sim')&(a.n>=2)&a.ganho_geo_fps_usd_pct.notna()].sort_values(['transicao','fonte_id','resolucao']); f,ax=plt.subplots(figsize=(8,max(3,.55*len(s))));y=np.arange(len(s));labels=[f'{r.gpu_anterior} → {r.gpu_nova}\n{r.fonte_id}; {r.resolucao}; {r.preset}; n={r.n}' for r in s.itertuples()];ax.barh(y-.16,s.ganho_geo_fps_pct,.3,label='FPS',color='#345e8a');ax.barh(y+.16,s.ganho_geo_fps_usd_pct,.3,label='FPS/US$ real',color='#a86d3c');ax.set_yticks(y,labels,fontsize=8);ax.invert_yaxis();ax.set_xlabel('Ganho geométrico (%)');ax.legend(fontsize=8);save(f,'06_economia');print('\nECON',s[['fonte_id','gpu_anterior','gpu_nova','resolucao','preset','n','preco_pct','ganho_geo_fps_pct','ganho_geo_fps_usd_pct','ganho_geo_anual_pct']].to_string(index=False))
# energy external pairs, distinguish x80 vs x90
s=en[(en.fonte_id=='TW25_80')&(en.tipo_comparacao=='nominal')].copy();print('\nENERGY',s[['gpu_anterior','gpu_nova','ganho_fps_w_pct','variacao_w_pct']]); f,ax=plt.subplots(figsize=(7.5,3.4));y=np.arange(len(s));ax.bar(y-.2,s.variacao_w_pct,.4,label='Potência (W)',color='#a86d3c');ax.bar(y+.2,s.ganho_fps_w_pct,.4,label='FPS/W',color='#345e8a');ax.axhline(0,color='black',lw=.7);ax.set_xticks(y,[r.gpu_anterior.replace('RTX ','')+'→'+r.gpu_nova.replace('RTX ','') for r in s.itertuples()]);ax.set_ylabel('Variação (%)');ax.legend(fontsize=9);save(f,'07_energia_externa')
# telemetry raster 1080p CP2077; separate axes separate chart
s=er[(er.jogo=='Cyberpunk 2077')&(er.resolucao=='1920x1080')&(er.renderizacao=='raster')];f,ax=plt.subplots(figsize=(7,3.2));ax.bar(s.gpu,s.fps_w_calculado,color='#345e8a');ax.set_ylabel('FPS/W (telemetria)');ax.bar_label(ax.containers[0],fmt='%.3f');ax.set_ylim(0,s.fps_w_calculado.max()*1.2);save(f,'08_energia_telemetria')
# SR historical: horizontal bars avoid overlapping labels; use same records and nominal scales.
blocks=[('CB18_DLSS1','RTX 2080 Ti','3840x2160'),('CB20_DLSS2','RTX 2080 Ti','1920x1080'),('CB21_FSR1','GTX 1080','2560x1440'),('CB22_FSR2','RTX 3080','3840x2160')]
f,axs=plt.subplots(2,2,figsize=(8.0,6.0),gridspec_kw={'height_ratios':[1,1.55]})
for ax,(bid,gpu,res) in zip(axs.flat,blocks):
 q=sr[(sr.fonte_id==bid)&(sr.resolucao==res)&(sr.gpu==gpu)]; labels=[]
 for z,m in zip(q.escala_linear_nominal_v06,q.modo):
  if z==1: label='Nativo'
  elif pd.isna(z): label='DLSS 1 · ND'
  else:
   tech='FSR 1' if 'FSR 1.0' in m else 'FSR 2' if 'FSR 2.0' in m else 'DLSS 2'
   label=f'{tech} · {z*100:.1f}%'.replace('.',',')
  labels.append(label)
 y=np.arange(len(labels)); ax.barh(y,q.fps_medio_publicado,color='#345e8a'); ax.set_yticks(y,labels,fontsize=8); ax.invert_yaxis();ax.set_title(f'{q.jogo.iloc[0]}\n{gpu} | {res}',fontsize=9);ax.set_xlabel('FPS',fontsize=9);ax.bar_label(ax.containers[0],labels=[f'{v:.1f}'.replace('.',',') for v in q.fps_medio_publicado],fontsize=8,padding=3);ax.set_xlim(0,q.fps_medio_publicado.max()*1.28)
save(f,'09_sr_historico')
# FG with same scale, latency separate panels (units distinct)
s=sr[(sr.fonte_id=='CB26_GOTHIC_FG')&(sr.gpu=='RTX 5070 Ti')];f,axs=plt.subplots(2,1,figsize=(7,5.0));labels=['SR','SR+Reflex','FG 2×','MFG 4×','MFG 6×'];
for ax,col,lab in [(axs[0],'fps_medio_publicado','FPS apresentado'),(axs[1],'latencia_publicada_ms_v06','Latência (ms)')]:ax.bar(labels,s[col],color='#345e8a' if col.startswith('fps') else '#a86d3c');ax.set_ylabel(lab);ax.bar_label(ax.containers[0],fmt='%.1f',fontsize=8);ax.set_ylim(0,s[col].max()*1.2)
save(f,'10_fg_latencia')
# SR scale nominal; not same image quality. 
f,ax=plt.subplots(figsize=(7.2,3.1));names=['Nativo','FSR1 UQ','DLSS/FSR Q','XeSS 1.3 Q','SR 50%','SR 33,3%'];v=np.array([1,1/1.3,2/3,1/1.7,.5,1/3]);ax.bar(names,v*v*100,color='#345e8a');ax.set_ylabel('Pixels internos / pixels de saída (%)');ax.bar_label(ax.containers[0],fmt='%.1f%%',fontsize=8);ax.set_ylim(0,116);ax.tick_params(axis='x',labelsize=8);save(f,'11_escalas')
# additional direct comparison sets: fixed 4K Ultra in TW25_80 (not DXR)
s=c[(c.fonte_id=='TW25_80')&(c.preset=='Ultra')&(c.resolucao=='3840x2160')&(~c.gpu_anterior.str.contains('SUPER',case=False))];f,ax=plt.subplots(figsize=(7,3.2)); ax.bar([x.replace('RTX ','')+'→'+y.replace('RTX ','') for x,y in zip(s.gpu_anterior,s.gpu_nova)],s.ganho_fps_pct,color='#345e8a');ax.set_ylabel('Ganho FPS (%)');ax.bar_label(ax.containers[0],fmt='%.1f');ax.set_ylim(0,s.ganho_fps_pct.max()*1.2);save(f,'12_historico_tw25')
# Reference Maxwell-Pascal comparisons launch vs retrospective, split presets; no pooling across source
s=a[(a.transicao=='Maxwell → Pascal')&(a.resolucao=='1920x1080')&(a.n>=2)&(a.fonte_id.isin(['CB16','CB17','CB18_60','CB18_80','TW19','TW21']))].copy();s=s.sort_values(['segmento','fonte_id','preset']);f,ax=plt.subplots(figsize=(8,7));y=np.arange(len(s));ax.barh(y,s.ganho_geo_fps_pct,color='#345e8a');ax.set_yticks(y,[f'{r.segmento} | {r.fonte_id} | {r.preset.replace("protocolo ComputerBase 2016","protocolo").replace("protocolo ComputerBase","protocolo")} | n={r.n}' for r in s.itertuples()],fontsize=8);ax.invert_yaxis();ax.set_xlabel('Ganho geométrico de FPS (%)');ax.bar_label(ax.containers[0],fmt='%.1f',padding=3,fontsize=8);ax.set_xlim(0,s.ganho_geo_fps_pct.max()*1.16);save(f,'13_maxwell_pascal')
