'use strict';
(function(){
const $6=id=>document.getElementById(id),add=(p,t,s,c)=>{const e=document.createElement(t);if(s!=null)e.textContent=s;if(c)e.className=c;p.appendChild(e);return e;};
const RULES='Κανόνες υπολογισμού: 2026 · τελευταίος καταγεγραμμένος έλεγχος παραμέτρων 28/11/2026. Οι υπολογισμοί είναι ενδεικτικοί, όχι εκκαθάριση μισθοδοσίας.';
const banners=[];
for(const id of ['home','payroll','rights']){const el=$6(id);if(!el)continue;const b=document.createElement('div');b.className='notice';b.style.marginBottom='12px';b.textContent=RULES;el.prepend(b);banners.push(b);}
const labels={app:'Δημόσια εφαρμογή',career_js:'Κώδικας αγγελιών',occupations:'Κατάλογος ESCO',workable:'Workable (δοκιμαστικός εργοδότης)',greenhouse:'Greenhouse (δοκιμαστικός εργοδότης)',jobiba:'Jobiba',esco:'ESCO API'};
const stamp=s=>{const d=new Date(s);return Number.isFinite(d.getTime())?d.toLocaleString('el-GR',{timeZone:'Europe/Athens'}):'Άγνωστη';};
async function monitor(){
 const p=$6('monitor60');try{
 const r=await fetch('https://raw.githubusercontent.com/BIGBOY87/misthos-axias/monitor-status/data/monitor-status.json',{cache:'no-store',credentials:'omit',signal:AbortSignal.timeout(10000)});
 if(!r.ok)throw Error('HTTP');const s=await r.json();if(s.schema!==1||!s.sources||!s.health||!Array.isArray(s.pending_review)||!Number.isFinite(Date.parse(s.checked_at)))throw Error('invalid state');
 const age=Date.now()-Date.parse(s.checked_at),stale=age>48*3600000||age<-3600000,failed=Object.values({...s.sources,...s.health}).filter(x=>!x.ok).length,pending=s.pending_review.length;
 p.replaceChildren();add(p,'p','Τελευταία αυτόματη τεχνική σάρωση: '+stamp(s.checked_at),'small');
 add(p,'p',stale?'Ο έλεγχος έχει καθυστερήσει.':pending?'Εντοπίστηκαν μεταβολές σε '+pending+' πηγές που χρειάζονται ανθρώπινο έλεγχο.':failed?'Ορισμένοι έλεγχοι δεν ολοκληρώθηκαν.':'Δεν έχουν καταγραφεί νέες μεταβολές προς εξέταση από το αρχικό σημείο αναφοράς.',stale||pending||failed?'warning':'notice');
 for(const v of Object.values(s.sources)){const line=add(p,'div',null,'listrow');const a=add(line,'a',String(v.name));try{const u=new URL(v.url);if(u.protocol==='https:')a.href=u.href;}catch{}a.target='_blank';a.rel='noopener noreferrer';add(line,'span',!v.ok?'Μη διαθέσιμη':s.pending_review.some(k=>s.sources[k]===v)?'Προς έλεγχο':'Προσβάσιμη');}
 for(const [k,v] of Object.entries(s.health)){const line=add(p,'div',null,'listrow');add(line,'span',labels[k]||k);add(line,'span',v.ok?'Προσβάσιμη':'Αποτυχία ελέγχου');}
 add(p,'h4','Ιστορικό εντοπισμένων μεταβολών και προβλημάτων');
 if(!s.history?.length)add(p,'p','Δεν έχουν καταγραφεί μεταβολές ή αποτυχίες από την έναρξη παρακολούθησης.','small');
 else for(const x of s.history.slice(-10).reverse())add(p,'p',stamp(x.at)+' · Μεταβολές: '+(x.changed_sources||[]).map(k=>s.sources[k]?.name||k).join(', ')+' · Προβλήματα: '+(x.failed_checks||[]).join(', '),'small');
 add(p,'p','Η τεχνική σάρωση δεν πιστοποιεί ότι οι κανόνες είναι επίκαιροι ή ότι καλύπτονται όλα τα ΦΕΚ.','small');
 const extra=stale||failed||pending?' Προσοχή: υπάρχει εκκρεμότητα τεχνικού ή νομοθετικού ελέγχου.':' Τελευταία τεχνική σάρωση: '+stamp(s.checked_at)+'.';
 banners.forEach(b=>{b.textContent=RULES+extra;if(stale||failed||pending)b.className='warning';});
 }catch{p.textContent='Η δημόσια κατάσταση ελέγχου δεν είναι διαθέσιμη. Μην εκλάβεις την απουσία ενημέρωσης ως επιβεβαίωση νομοθεσίας.';banners.forEach(b=>{b.textContent=RULES+' Η αυτόματη κατάσταση ελέγχου δεν είναι διαθέσιμη.';b.className='warning';});}}
monitor();
const target=$6('liveStatus5');if(!target)return;
const block=document.createElement('div');block.className='panel spaced';target.parentElement.insertBefore(block,target);
add(block,'h3','Αυτόματη ανανέωση και νέες αγγελίες');
const cb=document.createElement('input');cb.type='checkbox';cb.checked=true;try{cb.checked=localStorage.getItem('ma.jobs.autoRefresh')!=='off';}catch{}cb.style.width='auto';const l=add(block,'label');l.append(cb,document.createTextNode(' Ανανέωση ανά 10 λεπτά όσο η ενότητα αγγελιών είναι ανοιχτή'));
add(block,'p','Δεν εκτελείται όταν κλείσει η εφαρμογή ή η καρτέλα. Δεν αποθηκεύονται προφίλ σε διακομιστή. Η Jobiba συμμετέχει μόνο εφόσον επιλέξεις διευρυμένη αναζήτηση.','small');
const status=add(block,'p',cb.checked?'Αυτόματη ανανέωση ενεργή όσο η ενότητα είναι ανοιχτή.':'Αυτόματη ανανέωση: ανενεργή.','small');status.setAttribute('role','status');
const nb=add(block,'button','Ενεργοποίηση ειδοποιήσεων συσκευής','btn mini');nb.type='button';
let notify=false,busy=false,initialized=false,lastKey='',previous=new Set(),expanded=false,lastAt=0;
const sig=()=>JSON.stringify([P.occupationTitle,P.region,P.selectedSkills,P.customSkills]);
const orig=fetchJobs5;
fetchJobs5=async function(includeJobiba=false){
 if(busy)return;busy=true;const signature=sig();if(signature!==lastKey){previous=new Set();initialized=false;expanded=false;lastKey=signature;}
 if(includeJobiba)expanded=true;
 try{await orig(includeJobiba);if(signature!==sig())return;const good=target.textContent.match(/Πηγές που απάντησαν (\d+)\//);if(!good||+good[1]===0)return;const items=live5.filter(j=>liveRank5(j).relevant),next=new Set(items.map(j=>j.url));
 const added=initialized?items.filter(j=>!previous.has(j.url)):[];next.forEach(u=>previous.add(u));initialized=true;lastAt=Date.now();
 status.textContent='Τελευταία αναζήτηση: '+stamp(lastAt)+(cb.checked?' · Αυτόματη ανανέωση ενεργή.':'')+(added.length?' · '+added.length+' νέες συναφείς θέσεις από την προηγούμενη αναζήτηση.':'');
 if(added.length&&notify&&window.Notification?.permission==='granted')try{new Notification('Μισθός Αξίας',{body:added.length+' νέες συναφείς θέσεις. Δες την ενότητα αγγελιών.'});}catch{}
 }finally{busy=false;}
};
nb.onclick=async()=>{if(!('Notification'in window)){status.textContent='Ο browser δεν υποστηρίζει ειδοποιήσεις. Η ένδειξη νέων θέσεων παραμένει διαθέσιμη.';return;}try{notify=(await Notification.requestPermission())==='granted';status.textContent=notify?'Ειδοποιήσεις ενεργές όσο η εφαρμογή παραμένει ανοιχτή.':'Δεν δόθηκε άδεια ειδοποιήσεων.';if(notify){cb.checked=true;nb.textContent='Ειδοποιήσεις ενεργές';}}catch{status.textContent='Οι ειδοποιήσεις δεν είναι διαθέσιμες.';}};
cb.onchange=()=>{try{localStorage.setItem('ma.jobs.autoRefresh',cb.checked?'on':'off');}catch{}status.textContent=cb.checked?'Αυτόματη ανανέωση ενεργή όσο η ενότητα είναι ανοιχτή.':'Αυτόματη ανανέωση ανενεργή.';if(cb.checked&&document.visibilityState==='visible'&&section==='jobs')fetchJobs5(expanded);};
setInterval(()=>{if(cb.checked&&!busy&&section==='jobs'&&document.visibilityState==='visible'&&Date.now()-lastAt>=600000)fetchJobs5(expanded);},30000);
})();