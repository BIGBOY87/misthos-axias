'use strict';
(function(){
const guide=document.getElementById('installGuide61'),details=document.getElementById('installDetails61'),native=document.getElementById('nativeInstall61'),box=document.getElementById('install61');
if(!guide||!details||!native||!box)return;
guide.addEventListener('click',()=>{details.open=true;details.scrollIntoView({behavior:'smooth',block:'nearest'});});
let prompt=null;window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();prompt=e;native.hidden=false;});
native.addEventListener('click',async()=>{if(!prompt)return;try{await prompt.prompt();await prompt.userChoice;}catch{}finally{prompt=null;native.hidden=true;}});
window.addEventListener('appinstalled',()=>{native.hidden=true;prompt=null;});
const ios=/iPad|iPhone|iPod/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
if(ios){guide.classList.add('primary');document.getElementById('androidDownload61').classList.remove('primary');}
if(window.matchMedia('(display-mode: standalone)').matches||navigator.standalone===true){box.hidden=true;}
})();