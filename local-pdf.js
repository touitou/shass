// Only the two verified single-page PDF files can use these coordinates.
export async function openLocal(file,maps){
 const data=await file.arrayBuffer()
 const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),b=>b.toString(16).padStart(2,'0')).join('')
 const side=Object.keys(maps).find(key=>maps[key].digest===digest)
 if(!side)throw Error('Sélectionne le PDF original HebrewBooks de Nazir 22a ou 22b (36100_41 ou 36100_42).')
 const pdf=await import('./vendor/pdf.mjs')
 pdf.GlobalWorkerOptions.workerSrc=new URL('./vendor/worker.mjs',import.meta.url).href
 const doc=await pdf.getDocument({data,isEvalSupported:false,useSystemFonts:false}).promise
 try{
  const page=await doc.getPage(1)
  const viewport=page.getViewport({scale:4})
  const canvas=document.createElement('canvas')
  canvas.width=Math.round(viewport.width)
  canvas.height=Math.round(viewport.height)
  await page.render({canvasContext:canvas.getContext('2d'),viewport}).promise
  const blob=await new Promise(resolve=>canvas.toBlob(resolve))
  if(!blob)throw Error('Mémoire insuffisante')
  return {side,src:URL.createObjectURL(blob)}
 }finally{await doc.destroy()}
}
