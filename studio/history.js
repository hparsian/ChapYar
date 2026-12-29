// Keep geometry by reference. Edits replace source canvases, never mutate them.
// Don't duplicate rendered pixels. Discard history across imports and new documents.
export function editHistory({pages, settings, apply, changed, maxSteps=25, maxPixels=14000000}){
 const fields=['src','q','proposal','turn','fine','filter','light','contrast','lastAssist','manualFrame'];
 let states=[],cursor=-1;
 const snapshot=()=>({prefs:settings(),rows:pages.map(page=>({page,values:fields.map(k=>page[k])}))});
 const equal=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]);
 const same=(a,b)=>equal(a.prefs,b.prefs)&&a.rows.length===b.rows.length&&
  a.rows.every(({page,values},i)=>page===b.rows[i].page&&equal(values,b.rows[i].values));
 function trim(){
  const held=new Set(pages.flatMap(p=>[p.raw,p.c,p.src]));
  let cost=0;
  for(let i=states.length-1;i>=0;i--){
   for(const {page,values} of states[i].rows){
    for(const canvas of [page.raw,page.c,page.src,values[0]]){
     if(!held.has(canvas)){held.add(canvas);cost+=canvas.width*canvas.height}
    }
   }
   if(cost>maxPixels||states.length-i>maxSteps+1){
    states.splice(0,i+1);break
   }
  }
 }
 function update(){changed(cursor>0,cursor+1<states.length)}
 function record(){
  const next=snapshot(),prev=states[cursor];
  if(prev&&same(next,prev))return;
  if(!prev||next.rows.some(r=>!prev.rows.some(t=>t.page===r.page)))states=[];
  else states.splice(cursor+1);
  states.push(next);trim();cursor=states.length-1;update()
 }
 function move(step){
  const next=states[cursor+step];if(!next)return;
  cursor+=step;
  pages.splice(0,pages.length,...next.rows.map(({page,values})=>{
   fields.forEach((key,i)=>page[key]=values[i]);return page
  }));
  apply(next.prefs);update()
 }
 return {record,move,reset(){states=[];cursor=-1;update()}}
}
