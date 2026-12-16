const $=s=>document.querySelector(s), main=$('main'), paper=$('article'), layer=$('#layer'), img=$('img')
const ns=layer.namespaceURI, pages=await fetch('nazir22.json').then(r=>r.json()).catch(()=>null)
if(!pages){$('output').textContent='Chargement impossible. Recharge la page.';throw Error('No mapping')}
const all=Object.values(pages).flatMap(p=>p.items)
const keys=all.filter(i=>i.id.startsWith('g')).map(i=>i.anchor)
let side, selected=[], start, zoom=1
function paint(){
 for(const g of layer.children)g.classList.toggle('on',selected.includes(g.dataset.key))
 $('#clear').disabled=!selected.length
 const cross=selected.includes('b1')
 $('#across').hidden=!cross
 $('#across').textContent=side==='a'?'גמרא · כב ע״ב ←':'תוספות · כב ע״א →'
 const url=new URL(location.href)
 url.search='?daf=22'+side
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
 const {width,height,items}=pages[s]
 paper.style.aspectRatio=width+'/'+height
 layer.setAttribute('viewBox',[0,0,width,height].join(' '))
 layer.replaceChildren()
 img.src=s+'.webp'
 img.alt=document.title='נזיר כב ע״'+(s==='a'?'א':'ב')
 $('#pdf').href=s+'.pdf'
 $('#sefaria').href='https://www.sefaria.org/Nazir.22'+s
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
for(const id of 'ab')$('#'+id).onclick=()=>{if(id!==side){selected=[];start=null;show(id)}}
$('#across').onclick=()=>side==='a'?show('b','gb1'):show('a','tb1:1')
$('#copy').onclick=async()=>{
 try{await navigator.clipboard.writeText(location.href);$('#copy').textContent='Lien copié'}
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
const initial=new URLSearchParams(location.search).get('daf')==='22b'?'b':'a'
show(initial,initial==='a'&&start==='b1'?'tb1:1':'g'+start)
