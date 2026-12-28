// Compare aligned previews in small tiles. Changed pixels can also be scan noise.
export function compareSheets(first,second,a,b,fa){
 const dlg=document.createElement('dialog');
 dlg.id='differences';dlg.setAttribute('aria-label','مقایسهٔ صفحه‌های مشابه');
 dlg.innerHTML='<div class="row"><strong>مقایسهٔ دو صفحه</strong><button>بستن</button></div><p role="status"></p><div class="duo"></div><div class="hotspots"></div><small>قاب نارنجی اختلاف تصویری است. جابه‌جایی کاغذ یا تغییر نور هم می‌تواند باعث اختلاف شود.</small>';
 const duo=dlg.querySelector('.duo'),buttons=dlg.querySelector('.hotspots');
 const ratio=Math.min(1,1400/Math.max(first.width,first.height));
 const w=Math.max(1,Math.round(first.width*ratio)),h=Math.max(1,Math.round(first.height*ratio));
 const sources=[first,second].map((src,i)=>{
  const panel=document.createElement('div'),c=document.createElement('canvas');
  panel.append('صفحهٔ '+fa((i?b:a)+1),c);duo.append(panel);
  c.width=w;c.height=h;
  const g=c.getContext('2d',{willReadFrequently:true});
  g.drawImage(src,0,0,w,h);
  return {src,c,g,data:g.getImageData(0,0,w,h).data}
 });
 const [x,y]=sources.map(s=>s.data),tile=Math.max(16,Math.ceil(Math.max(w,h)/32));
 const cols=Math.ceil(w/tile),votes=new Uint32Array(cols*Math.ceil(h/tile));
 for(let j=0;j<h;j++)for(let i=0;i<w;i++){
  const p=(j*w+i)*4;
  if(Math.max(Math.abs(x[p]-y[p]),Math.abs(x[p+1]-y[p+1]),Math.abs(x[p+2]-y[p+2]))>38)
   votes[Math.floor(j/tile)*cols+Math.floor(i/tile)]++
 }
 const regions=[];
 votes.forEach((v,i)=>{if(v>=4)regions.push({x:i%cols*tile,y:Math.floor(i/cols)*tile,v})});
 regions.sort((a,b)=>b.v-a.v);
 dlg.querySelector('p').textContent=regions.length?'برای دیدن جزئیات، یک ناحیه را انتخاب کنید.':'در این مقیاس اختلاف محسوسی پیدا نشد. پیش از حذف، اصل دو صفحه را بررسی کنید.';
 function view(region){
  const sw=region?Math.min(w,tile*6):w,sh=region?Math.min(h,tile*4):h;
  const left=region?Math.min(w-sw,Math.max(0,region.x-2*tile)):0;
  const top=region?Math.min(h-sh,Math.max(0,region.y-tile)):0;
  for(const {src,c,g} of sources){
   c.width=region?sw*3:w;c.height=region?sh*3:h;
   g.drawImage(src,left*src.width/w,top*src.height/h,sw*src.width/w,sh*src.height/h,0,0,c.width,c.height);
   if(!region){
    g.strokeStyle='#e26413';g.lineWidth=Math.max(2,w/340);
    for(const z of regions)g.strokeRect(z.x,z.y,tile,tile)
   }
  }
 }
 const targets=[];
 for(const z of regions){
  if(!targets.some(t=>Math.abs(t.x-z.x)<=tile*2&&Math.abs(t.y-z.y)<=tile))targets.push(z);
  if(targets.length===8)break
 }
 for(const [i,z] of [null,...targets].entries()){
  const button=document.createElement('button');button.textContent=i?'ناحیهٔ '+fa(i):'کل صفحه';
  button.onclick=()=>{
   for(const el of buttons.children)el.setAttribute('aria-pressed',String(el===button));
   view(z)
  };
  buttons.append(button)
 }
 dlg.querySelector('button').onclick=()=>dlg.close();
 dlg.onclose=()=>dlg.remove();document.body.append(dlg);buttons.firstChild.click();dlg.showModal()
}
