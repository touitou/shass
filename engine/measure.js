() => {
 const root=document.querySelector('.daf-root'),base=root.getBoundingClientRect()
 const boxes=[...root.querySelectorAll('.daf-word')].map(w=>{
   const c=w.closest('.daf-comm-piece')
   const id=c?c.dataset.comm[0]+c.dataset.pieceKey:w.dataset.seg?'g'+(+w.dataset.seg+1):'?'
   const {left,top,width,height}=w.getBoundingClientRect()
   return [id,w.innerText,left-base.x,top-base.y,width,height]
 })
 return {width:base.width,height:base.height,boxes,bg:getComputedStyle(document.body).backgroundColor}
}
