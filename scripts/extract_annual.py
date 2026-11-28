import json
from pathlib import Path
d=json.loads(Path('eurostat-annual.tmp.json').read_text(encoding='utf-8-sig'))
keys={'freq':'A','sex':'T','indic_se':'ERN','age':'TOTAL','sizeclas':'GE10','unit':'EUR','geo':'EL','time':'2022'}
rows=[]
for code in ['TOTAL']+['OC'+str(i) for i in range(1,10)]:
 idx=0
 for k,n in zip(d['id'],d['size']):idx=idx*n+d['dimension'][k]['category']['index'][code if k=='isco08' else keys[k]]
 row={'code':code,'label':d['dimension']['isco08']['category']['label'][code],'annualMean':d['value'].get(str(idx)),'flag':d.get('status',{}).get(str(idx))}
 print(row);rows.append(row)
Path('data/eurostat-annual-2022.json').write_text(json.dumps({'dataset':'earn_ses22_28','year':2022,'retrieved':'2026-11-28','filters':keys,'rows':rows,'url':'https://ec.europa.eu/eurostat/databrowser/view/earn_ses22_28/default/table?lang=en'},ensure_ascii=False,indent=2),encoding='utf-8')
