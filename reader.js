const $=s=>document.querySelector(s), main=$('main'), paper=$('article'), layer=$('#layer'), img=$('img')
const ns=layer.namespaceURI
const getMap=name=>fetch(name+'.json').then(r=>r.json())
const query=new URLSearchParams(location.search)
const kiddushin=query.get('daf')==='Kiddushin.18b'
if(kiddushin){
 $('strong').textContent='קידושין יח ע״ב'
 $('.pair').style.display='none'
 $('#other').href='?daf=22a'
 $('#other').textContent='נזיר כב'
 for(const el of [$('#edition').parentNode,$('.import'),$('#info'),$('#pdf'),$('#dafyomi'),$('a[href*="archive.org"]')])el.style.display='none'
}
const [clean,vilna,local]=kiddushin?[await getMap('kiddushin18')]:await Promise.all(['clean','nazir22','local'].map(getMap))
const pages=clean, sources={clean,vilna,local}, files={}
let mode=!kiddushin&&query.get('edition')==='vilna'?'vilna':'clean'
const current=s=>mode==='local'&&!files[s]?'vilna':mode
$('#edition').value=mode
try{$('#alpha').value=localStorage.getItem('shass-opacity')||24}catch{}
function intensity(){
 layer.style.setProperty('--alpha',$('#alpha').value/100)
}
intensity()
$('#alpha').oninput=()=>{
 intensity()
 try{localStorage.setItem('shass-opacity',$('#alpha').value)}catch{}
}
$('#edition').onchange=e=>{
 mode=e.target.value
 $('#menu').hidePopover()
 if(mode==='clean'&&side==='a'&&start==='b1')side='b'
 show(side,start?'g'+start:null)
}
$('#files').onchange=async e=>{
 const input=e.target
 $('#info').textContent='Ouverture…'
 try{
  const {openLocal}=await import('./local-pdf.js')
  let first
  for(const f of input.files){
   const {side:s,src}=await openLocal(f,local)
   first??=s
   if(files[s])URL.revokeObjectURL(files[s])
   files[s]=src
   $('#edition option[value="local"]').disabled=false
  }
  if(!first)return
  mode=$('#edition').value='local'
  $('#info').textContent='PDF locaux · '+Object.keys(files).map(s=>'22'+s).join(', ')+(Object.keys(files).length===1?' · autre face en Vilna':'')
  $('#menu').hidePopover()
  selected=[];start=null;show(first)
 }catch(err){$('#info').textContent=err.message}
 finally{input.value=''}
}
if(!pages){$('output').textContent='Chargement impossible. Recharge la page.';throw Error('No mapping')}
const all=Object.values(pages).flatMap(p=>p.items)
const keys=all.filter(i=>i.id.startsWith('g')).map(i=>i.anchor)
let side, selected=[], start, zoom=1
function paint(){
 for(const g of layer.children)g.classList.toggle('on',selected.includes(g.dataset.key))
 $('#clear').disabled=!selected.length
 const cross=mode!=='clean'&&selected.includes('b1')
 $('#across').hidden=!cross
 $('#across').textContent=side==='a'?'גמרא · כב ע״ב ←':'תוספות · כב ע״א →'
 const url=new URL(location.href)
 url.search=kiddushin?'?daf=Kiddushin.18b':'?daf=22'+side
 if(mode!=='clean')url.searchParams.set('edition','vilna')
 url.hash=selected.join(',')
 history.replaceState(null,'',url)
}
function select(key,extend){
 if(key&&(extend||$('#range').checked)&&start){
  const [l,r]=[keys.indexOf(start),keys.indexOf(key)].sort((a,b)=>a-b)
  selected=keys.slice(l,r+1)
 }else{
  selected=key?[key]:[]
  start=key
 }
 paint()
}
function focusItem(id){
 const g=document.getElementById(id)
 if(g)g.scrollIntoView({block:'center',inline:'center'})
}
function show(s,focus){
 side=s
 const edition=current(s)
 const {width,height,items}=sources[edition][s]
 paper.style.aspectRatio=width+'/'+height
 layer.setAttribute('viewBox',[0,0,width,height].join(' '))
 layer.replaceChildren()
 img.src=kiddushin?"kiddushin18b.webp":edition==='local'?files[s]:(edition==='clean'?'clean-':'')+s+'.webp'
 $('#dafyomi').href='https://www.daf-yomi.com/DafYomi_Page.aspx?vt=1&id='+(s==='a'?2265:2266)
 $('#source').href='https://talmud.dev/?tractate='+(kiddushin?'Kiddushin&page=18b':'Nazir&page=22'+s)+'&lang=fr#daf'
 img.alt=document.title=kiddushin?'קידושין יח ע״ב':'נזיר כב ע״'+(s==='a'?'א':'ב')
 $('#pdf').href=s+'.pdf'
 $('#sefaria').href='https://www.sefaria.org/'+(kiddushin?'Kiddushin.18b':'Nazir.22'+s)
 for(const id of 'ab')$('#'+id).setAttribute('aria-pressed',id===s)
 for(const {id,anchor,lines,ref} of items){
  const g=document.createElementNS(ns,'g')
  g.id=id;g.dataset.key=anchor;g.classList.add(id[0])
  g.setAttribute('tabindex','0');g.setAttribute('role','button');g.setAttribute('aria-label',ref)
  for(const [x,y,w,h] of lines){
   const rect=document.createElementNS(ns,'rect')
   for(const [k,v] of Object.entries({x:x*width,y:y*height,width:w*width,height:h*height}))rect.setAttribute(k,v)
   g.append(rect)
  }
  g.onclick=e=>select(anchor,e.shiftKey)
  g.onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();select(anchor,e.shiftKey)}}
  layer.append(g)
 }
 paint()
 main.scrollTo((main.scrollWidth-main.clientWidth)/2,0)
 if(focus)focusItem(focus)
}
function resize(n){
 const old=paper.getBoundingClientRect(), x=innerWidth/2, y=main.clientHeight/2+55
 zoom=Math.max(.6,Math.min(5,n))
 paper.style.width=Math.round(Math.min(1030,main.clientWidth)*zoom)+'px'
 $('#fit').textContent=Math.round(zoom*100)+'%'
 const box=paper.getBoundingClientRect()
 main.scrollBy(box.left+(x-old.left)*box.width/old.width-x,box.top+(y-old.top)*box.height/old.height-y)
}
$('#plus').onclick=()=>resize(zoom*1.25)
$('#minus').onclick=()=>resize(zoom/1.25)
$('#fit').onclick=()=>resize(1)
$('#clear').onclick=()=>select(null,false)
for(const id of 'ab')$('#'+id).onclick=()=>{if(pages[id]&&id!==side){selected=[];start=null;show(id)}}
$('#across').onclick=()=>side==='a'?show('b','gb1'):show('a','tb1:1')
$('#copy').onclick=async()=>{
 try{await navigator.clipboard.writeText(location.href);$('#copy').textContent=mode==='local'?'Lien Vilna copié':'Lien copié'}
 catch{prompt('Lien',location.href)}
 setTimeout(()=>$('#copy').textContent='Copier le lien',1800)
}
window.onkeydown=e=>{
 if(e.ctrlKey||e.metaKey||$('#menu').matches(':popover-open'))return
 const id={ArrowLeft:'b',ArrowRight:'a','+':'plus','=':'plus','-':'minus',Escape:'clear'}[e.key]
 if(id){e.preventDefault();$('#'+id).click()}
}
window.onresize=()=>resize(zoom)
img.onerror=()=>{$('output').textContent='Scan indisponible';layer.replaceChildren()}
img.onload=()=>{$('output').textContent=''}
selected=location.hash.slice(1).split(',').map(k=>k.replace(/^g/,'')).filter(k=>keys.includes(k))
start=selected[0]
const initial=kiddushin||query.get('daf')==='22b'?'b':'a'
const reopen=initial==='a'&&start==='b1'
show(reopen&&mode==='clean'?'b':initial,reopen&&mode!=='clean'?'tb1:1':'g'+start)
