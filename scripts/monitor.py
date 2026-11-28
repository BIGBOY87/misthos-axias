"""Daily public-source and endpoint monitoring. Never modifies legal rules."""
import concurrent.futures as cf
import datetime as dt
import hashlib, json, re, sys, urllib.request, urllib.parse, unicodedata
from html.parser import HTMLParser
from pathlib import Path
NOW=dt.datetime.now(dt.timezone.utc).isoformat()
BASE='https://bigboy87.github.io/misthos-axias/'
SOURCES={
 'lci':('Eurostat · δείκτης ωριαίων μισθών D11','https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/lc_lci_r2_q?lang=EN&geo=EL&lcstruct=D11&s_adj=SCA&unit=I20&nace_r2=B-S&lastTimePeriod=5'),
 'hotel_cba':('ΟΜΕΔ · Ξενοδοχοϋπάλληλοι','https://www.omed.gr/el/print/2324952'),
 'food_cba':('ΟΜΕΔ · Επισιτισμός','https://www.omed.gr/el/print/2485435'),
 'cba_registry':('Υπουργείο · μητρώο ΣΣΕ','https://ypergasias.gov.gr/syllogikes-rythmiseis-ergasias/'),
 'business_cba_2026':('Υπουργείο · επιχειρησιακές ΣΣΕ 2026','https://ypergasias.gov.gr/epicheirisiakes-sse-etous-2026-a-examino/'),
 'omed':('ΟΜΕΔ · συλλογικές ρυθμίσεις','https://www.omed.gr/el'),
 'elstat':('ΕΛΣΤΑΤ · ημερολόγιο δημοσιεύσεων','https://www.statistics.gr/el/web/guest/calendar'),
 'randstad':('Randstad HR Trends','https://www.randstad.gr/hr-trends/'),
 'aade':('ΑΑΔΕ','https://www.aade.gr/deltia-typoy-anakoinoseis'),
 'labour':('Υπουργείο Εργασίας','https://ypergasias.gov.gr/'),
 'finance':('Υπουργείο Οικονομικών','https://minfin.gov.gr/'),
 'efka':('e-ΕΦΚΑ','https://www.e-efka.gov.gr/el/egkyklioi-kai-genika-eggrapha'),
 'gazette':('Εθνικό Τυπογραφείο','https://search.et.gr/el/listing/'),
 'tax_rules':('ΥΠΕΘΟΟ – φορολογικός οδηγός','https://minfin.gov.gr/forologiki-politiki/forologikos-odigos/forologia-eisodimatos/'),
 'minimum':('Υπουργείο Εργασίας – κατώτατος μισθός','https://ypergasias.gov.gr/se-ischy-apo-simera-o-neos-katotatos-misthos-ofelei-15-ekatommyrio-polites/'),
 'efka_rules':('e-ΕΦΚΑ – εγκύκλιος 4/2026','https://www.e-efka.gov.gr/el/egkyklioi-kai-genika-eggrapha/egkyklios-42026')
}
HEALTH={'app':BASE,'career_js':BASE+'career5.js','occupations':BASE+'data/esco-occupations.json','workable':'https://apply.workable.com/api/v1/widget/accounts/nepa-economic-consulting?details=true','greenhouse':'https://boards-api.greenhouse.io/v1/boards/pricefox/jobs','jobiba':'https://jobiba.com/api/v1/jobs?q=accountant&location=Greece&limit=1','esco':'https://ec.europa.eu/esco/api/search?type=occupation&text=&language=el&limit=1&selectedVersion=v1.2.1'}
def norm(s):
 return ' '.join(''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn').split())
KEYWORDS=re.compile(r'μισθ|εισφορ|ασφαλιστ|τριετι|φορολογ|παρακρατ|εργασια|εργατικ|υπερωρ|απασχολ|αδει|ωραρι|συλλογικ|κατωτατ|συνταξ')
class Parser(HTMLParser):
 def __init__(self):
  super().__init__(convert_charrefs=True); self.skip=0;self.parts=[];self.links=[];self.href=None;self.label=[]
 def handle_starttag(self,tag,attrs):
  if tag in ('script','style','noscript','svg'):self.skip+=1
  if tag=='a' and not self.skip:self.href=dict(attrs).get('href');self.label=[]
 def handle_endtag(self,tag):
  if tag in ('script','style','noscript','svg') and self.skip:self.skip-=1
  if tag=='a' and self.href is not None:
   label=' '.join(' '.join(self.label).split());self.links.append((self.href,label));self.href=None
 def handle_data(self,data):
  if not self.skip:
   if data.strip():self.parts.append(data.strip())
   if self.href is not None:self.label.append(data)
def request(url):
 req=urllib.request.Request(url,headers={'User-Agent':'MisthosAxias/6.0 public-source availability monitor','Accept':'*/*'})
 with urllib.request.urlopen(req,timeout=25) as r:
  if urllib.parse.urlparse(r.geturl()).scheme!='https':raise ValueError('Non-HTTPS redirect')
  b=r.read(8_000_001)
  if len(b)>8_000_000:raise ValueError('Response too large')
  return b,r.headers.get_content_charset() or 'utf-8'
def source(key,old):
 name,url=SOURCES[key];out={'name':name,'url':url,'ok':False}
 try:
  b,enc=request(url);p=Parser();
  if key=='lci':
   j=json.loads(b); times=j.get('dimension',{}).get('time',{}).get('category',{}).get('index',{}); vals=j.get('value',{});
   if not times or not vals:raise ValueError('Empty Eurostat response')
   visible=json.dumps({'periods':times,'values':vals,'status':j.get('status',{})},sort_keys=True)
  else:
   p.feed(b.decode(enc,errors='replace'));visible=' '.join(p.parts)
  if key!='lci' and len(visible)<300:raise ValueError('Insufficient page content')
  if re.search(r'captcha|access denied|verify you are human',visible[:250].lower()):raise ValueError('Blocked page')
  # Hash visible content, not tracking IDs or JS. Changes may be cosmetic.
  digest=hashlib.sha256(norm(visible).encode()).hexdigest()
  links={}
  for href,label in p.links:
   if len(label)<24 or len(label)>300 or not KEYWORDS.search(norm(label)):continue
   u=urllib.parse.urljoin(url,href);a=urllib.parse.urlparse(u)
   if a.scheme=='https' and a.hostname and (a.hostname==urllib.parse.urlparse(url).hostname or a.hostname.removeprefix('www.')==urllib.parse.urlparse(url).hostname.removeprefix('www.')):
    links[u]=label
  seen=set(old.get('links',{}));new=[{'url':u,'title':v} for u,v in links.items() if u not in seen][:15] if old.get('ok') else []
  changed=bool(old.get('hash') and old['hash']!=digest)
  out.update(ok=True,hash=digest,links=dict(list(links.items())[:250]),changed=changed,new_candidates=new)
 except Exception as e:
  out.update(error=type(e).__name__+': '+str(e)[:180],hash=old.get('hash'),links=old.get('links',{}),changed=False,new_candidates=[])
 return out
def health(key,url):
 try:
  b,enc=request(url)
  if key=='app' and 'Μισθός Αξίας' not in b.decode(enc,errors='replace'):raise ValueError('Unexpected page')
  if key=='career_js' and b'fetchJobs5' not in b:raise ValueError('Unexpected script')
  if key=='occupations':
   x=json.loads(b)
   if not isinstance(x,list) or len(x)!=3039 or len({i['id'] for i in x})!=3039:raise ValueError('Incomplete catalog')
  if key in ('workable','greenhouse','jobiba','esco'):
   x=json.loads(b)
   if key=='esco' and not x.get('_embedded',{}).get('results'):raise ValueError('No ESCO sample')
   if key!='esco' and not isinstance(x.get('jobs'),list):raise ValueError('Invalid jobs response')
  return {'ok':True,'url':url}
 except Exception as e:return {'ok':False,'url':url,'error':type(e).__name__+': '+str(e)[:180]}
def main():
 target=Path(sys.argv[1] if len(sys.argv)>1 else 'data/monitor-status.json')
 try: old=json.loads(target.read_text(encoding='utf-8'))
 except (FileNotFoundError,ValueError):old={}
 with cf.ThreadPoolExecutor(max_workers=5) as ex:
  sf={k:ex.submit(source,k,old.get('sources',{}).get(k,{})) for k in SOURCES}
  hf={k:ex.submit(health,k,v) for k,v in HEALTH.items()}
  sources={k:f.result() for k,f in sf.items()};healths={k:f.result() for k,f in hf.items()}
 changes=[k for k,v in sources.items() if v['changed']]
 failures=[k for k,v in {**sources,**healths}.items() if not v['ok']]
 history=list(old.get('history',[]))
 if changes or failures:history.append({'at':NOW,'changed_sources':changes,'failed_checks':failures})
 pending=set(old.get('pending_review',[]));pending.update(changes)
 state={'schema':1,'checked_at':NOW,'sources':sources,'health':healths,'pending_review':sorted(pending),'history':history[-60:],'note':'Detection only; not legal interpretation or approval.'}
 target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'checked_at':NOW,'sources_ok':sum(v['ok'] for v in sources.values()),'health_ok':sum(v['ok'] for v in healths.values()),'changes':changes,'failures':failures,'pending_review':sorted(pending)},ensure_ascii=True))
 return 0
if __name__=='__main__':sys.exit(main())
