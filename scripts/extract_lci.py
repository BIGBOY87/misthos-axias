import json
from pathlib import Path
d=json.loads(Path('lci.tmp.json').read_text(encoding='utf-8-sig'))
keys={'freq':'Q','s_adj':'SCA','unit':'I20','lcstruct':'D11','geo':'EL'}
rows=[]
for code in ['B-S']+list('BCDEFGHIJKLMNPQRS'):
 row={'code':code,'label':d['dimension']['nace_r2']['category']['label'][code]}
 for name,period in [('base','2022-Q2'),('latest','2026-Q2')]:
  idx=0
  for k,n in zip(d['id'],d['size']):idx=idx*n+d['dimension'][k]['category']['index'][code if k=='nace_r2' else period if k=='time' else keys[k]]
  row[name]=d['value'].get(str(idx));row[name+'Flag']=d.get('status',{}).get(str(idx))
 if row['base'] and row['latest']:row['change']=round(100*(row['latest']/row['base']-1),2)
 print(row);rows.append(row)
assert rows[0]['base']>0 and rows[0]['latest']>0
Path('data/eurostat-wages-2026q2.json').write_text(json.dumps({'dataset':'lc_lci_r2_q','base':'2022-Q2','latest':'2026-Q2','retrieved':'2026-11-28','filters':keys,'rows':rows,'url':'https://ec.europa.eu/eurostat/databrowser/product/view/lc_lci_r2_q?lang=en'},ensure_ascii=False,indent=2),encoding='utf-8')
