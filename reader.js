const $=s=>document.querySelector(s), main=$('main'), paper=$('article'), layer=$('#layer'), img=$('img')
const ns=layer.namespaceURI
const getMap=name=>fetch(name+'.json'+(name==='kiddushin19'?'?v=2':'')).then(r=>r.json())
const query=new URLSearchParams(location.search)
const titles={"Temurah.12": "תמורה יב", "Kiddushin.24": "קידושין כד", "Temurah.11": "תמורה יא", "Temurah.10": "תמורה י", "Kiddushin.23": "קידושין כג", "Temurah.9": "תמורה ט", "Temurah.8": "תמורה ח", "Kiddushin.19": "קידושין יט", "Temurah.6": "תמורה ו", "Arakhin.33": "ערכין לג", "Arakhin.34": "ערכין לד", "Kiddushin.20": "קידושין כ", "Nazir.23": "נזיר כג", "Temurah.7": "תמורה ז", "Kiddushin.21": "קידושין כא", "Kiddushin.22": "קידושין כב", "Nazir.24": "נזיר כד"}
const requested=query.get('daf')||'Temurah.7a'
const prefix=requested.slice(0,-1)
const key=prefix==='22'?'Nazir.22':prefix
if(!["Temurah.12b", "Temurah.12a", "Kiddushin.24a", "Temurah.11b", "Temurah.11a", "Kiddushin.23b", "Temurah.10b", "Temurah.10a", "Kiddushin.23a", "Temurah.9b", "Temurah.9a", "Kiddushin.22b", "Temurah.8b", "Temurah.8a", "Kiddushin.21b", "Kiddushin.22a", "Nazir.24a", "Nazir.24b", "Temurah.7a", "Temurah.7b", "Arakhin.34a", "Kiddushin.20a", "Arakhin.33a", "Arakhin.33b", "Nazir.23a", "Nazir.23b", "Kiddushin.19b", "Temurah.6a", "Temurah.6b", "Kiddushin.19a"].includes(requested)||!Object.hasOwn(titles,key)||!/[ab]$/.test(requested)){
 document.documentElement.lang='fr'
 document.title='Page expirée · ש״ס'
 const notice=document.createElement('p'),home=document.createElement('a')
 notice.style.cssText='margin:3rem auto;padding:1.5rem;max-width:30rem;background:white'
 notice.textContent='Cette page a expiré ou n’est pas disponible. '
 home.style.cssText='display:block;margin-top:1em;min-height:32px'
 home.href='./'
 home.textContent='Retour au lecteur'
 notice.append(home)
 document.body.replaceChildren(notice)
 throw new Error('Page indisponible')
}
const [book,daf]=key.split('.')
const standard=key==='Nazir.22'
const stem=book.toLowerCase()+daf
const [clean,vilna,local]=standard?await Promise.all(['clean','nazir22','local'].map(getMap)):[await getMap(stem)]
const pages=clean, sources={clean,vilna,local}, files={}
const initial=pages[requested.at(-1)]?requested.at(-1):Object.keys(pages)[0]
const single=Object.keys(pages).length===1
$('strong').textContent=titles[key]+(single?' ע״'+(initial==='a'?'א':'ב'):'')
if(single)$('.pair').style.display='none'
if(!standard){
 for(const el of [$('#edition').parentNode,$('.import'),$('#info'),$('#pdf'),$('#dafyomi'),$('a[href*="archive.org"]')])el.style.display='none'
}
const nav=$('#other')
for(const [id,part] of [["Temurah.12", "b"], ["Temurah.12", "a"], ["Kiddushin.24", "a"], ["Temurah.11", "b"], ["Temurah.11", "a"], ["Kiddushin.23", "b"], ["Temurah.10", "b"], ["Temurah.10", "a"], ["Kiddushin.23", "a"], ["Temurah.9", "b"], ["Temurah.9", "a"], ["Kiddushin.22", "b"], ["Temurah.8", "b"], ["Temurah.8", "a"], ["Kiddushin.21", "b"], ["Kiddushin.22", "a"], ["Nazir.24", "a"], ["Nazir.24", "b"], ["Temurah.7", "a"], ["Temurah.7", "b"], ["Arakhin.34", "a"], ["Kiddushin.20", "a"], ["Arakhin.33", "a"], ["Arakhin.33", "b"], ["Nazir.23", "a"], ["Nazir.23", "b"], ["Kiddushin.19", "b"], ["Temurah.6", "a"], ["Temurah.6", "b"], ["Kiddushin.19", "a"]]){
 if(id===key)continue
 const link=document.createElement('a')
 link.dir='rtl'
 link.href='?daf='+(id==='Nazir.22'?'22':id)+part
 link.textContent=titles[id]+' ע״'+(part==='a'?'א':'ב')
 nav.before(link)
}
const first=nav.parentNode.querySelector('a')
nav.remove()
first.id='other'
let mode=standard&&query.get('edition')==='vilna'?'vilna':'clean'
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
 url.search='?daf='+(standard?'22':key)+side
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
 img.src=!standard?stem+s+".webp":edition==='local'?files[s]:(edition==='clean'?'clean-':'')+s+'.webp'
 $('#dafyomi').href='https://www.daf-yomi.com/DafYomi_Page.aspx?vt=1&id='+(s==='a'?2265:2266)
 $('#source').href='https://talmud.dev/?tractate='+book+'&page='+daf+s+'&lang=fr#daf'
 img.alt=document.title=titles[key]+' ע״'+(s==='a'?'א':'ב')
 $('#pdf').href=s+'.pdf'
 $('#sefaria').href='https://www.sefaria.org/'+key+s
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

const reopen=standard&&initial==='a'&&start==='b1'
show(reopen&&mode==='clean'?'b':initial,reopen&&mode!=='clean'?'tb1:1':'g'+start)
