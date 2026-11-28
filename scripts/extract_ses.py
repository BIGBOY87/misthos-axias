import json
from pathlib import Path
d=json.loads(Path('eurostat.tmp.json').read_text(encoding='utf-8-sig'))
dims=d['dimension']; keys={'freq':'A','nace_r2':'B-S_X_O','worktime':'FT','age':'TOTAL','sex':'T','geo':'EL','time':'2022'}
rows=[]
for oc in ['TOTAL']+['OC'+str(i) for i in range(1,10)]:
 row={'code':oc,'label':dims['isco08']['category']['label'][oc]}
 for name,indicator in [('mean','MEAN_E_EUR'),('median','MED_E_EUR'),('d1','D1_E_EUR'),('d9','D9_E_EUR')]:
  idx=0
  for k,n in zip(d['id'],d['size']):idx=idx*n+dims[k]['category']['index'][oc if k=='isco08' else indicator if k=='indic_se' else keys[k]]
  value=d['value'].get(str(idx));status=d.get('status',{}).get(str(idx))
  row[name]=value;row[name+'_flag']=status
 rows.append(row)
 print(row)
out={'dataset':'earn_ses_monthly','year':2022,'retrieved':'2026-11-28','filters':keys,'rows':rows,'source':'https://ec.europa.eu/eurostat/databrowser/product/view/earn_ses_monthly?lang=en','metadata':'https://ec.europa.eu/eurostat/cache/metadata/EN/earn_ses2022_esqrs_el.htm','api':'https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/earn_ses_monthly?lang=EN&geo=EL&time=2022'}
Path('data/eurostat-ses-2022.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
