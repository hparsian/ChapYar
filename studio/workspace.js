import {compareSheets} from './differences.js';
import {editHistory} from './history.js';

export function mount(api){
 const {get,pages,render,repaint,flush,format,blocked}=api;
 const main=document.querySelector('main'),grid=get('grid'),header=document.querySelector('header');
 const nav=main.querySelector('nav');
 document.documentElement.classList.add('studioV2');
 document.title='استودیو | چاپیار';
 header.querySelector('small').textContent='استودیو ۲';
 header.insertAdjacentHTML('beforeend','<a class="classic" href="./" target="_blank" rel="noopener">نمای کلاسیک</a>');
 const bar=document.createElement('div');
 bar.id='workBar';
 bar.innerHTML='<div id="origin"></div><div class="history"><button id="backEdit" title="Ctrl + Z" disabled>↶ واگرد</button><button id="nextEdit" title="Ctrl + Y" disabled>↷ از نو</button></div><div id="outputs"></div>';
 main.insertBefore(bar,main.firstChild);
 const launcher=main.querySelector('.launch');
 const more=document.createElement('button');
 more.id='documentSettings';more.textContent='تنظیمات سند';more.setAttribute('aria-expanded','false');
 more.onclick=()=>more.setAttribute('aria-expanded',String(main.classList.toggle('expanded')));
 bar.after(more);
 const shelf=document.createElement('div');shelf.id='shelf';
 grid.before(shelf);
 shelf.innerHTML='<div id="film"><div class="filmTitle">صفحه‌ها <span id="filmCount"></span></div><div id="thumbs"></div></div>';
 shelf.append(grid);
 const thumbs=get('thumbs');
 let active=null,layout=false,dragged=null,pending=0;
 const prefs=[get('mode'),get('edges'),get('shadow')];
 const history=editHistory({
  pages,settings:()=>[prefs[0].selectedIndex,prefs[1].checked,prefs[2].checked],
  apply:values=>{
   [prefs[0].selectedIndex,prefs[1].checked,prefs[2].checked]=values;
   pages.forEach(repaint);render()
  },
  changed:(undo,redo)=>{get('backEdit').disabled=!undo;get('nextEdit').disabled=!redo}
 });
 function move(step){
  if(blocked())return;
  flush();history.record();history.move(step)
 }
 get('backEdit').onclick=()=>move(-1);
 get('nextEdit').onclick=()=>move(1);
 window.addEventListener('keydown',e=>{
  if(blocked()||e.target.closest?.('input,select,textarea,[contenteditable]')||e.altKey)return;
  if(e.ctrlKey||e.metaKey){
   if(['KeyZ','KeyY'].includes(e.code)){
    e.preventDefault();move(e.shiftKey||e.code==='KeyY'?1:-1)
   }
  }else if(active&&['PageUp','PageDown'].includes(e.key)){
   e.preventDefault();select(pages.indexOf(active)+(e.key==='PageUp'?-1:1),true)
  }
 });
 function select(i,scroll=false){
  if(!pages[i])return;
  active=pages[i];
  Array.from(grid.children).forEach((el,j)=>el.hidden=j!==i);
  Array.from(thumbs.children).forEach((el,j)=>el.setAttribute('aria-current',String(i===j)));
  if(scroll){
   thumbs.children[i]?.scrollIntoView({block:'nearest',inline:'nearest'});
   grid.children[i]?.focus({preventScroll:true})
  }
 }
 function reorder(from,to){
  if(blocked()||from===to||!pages[from]||!pages[to])return;
  flush();active=pages[from];pages.splice(to,0,...pages.splice(from,1));render();select(to,true)
 }
 function refresh(){
  cancelAnimationFrame(pending);
  const loaded=pages.length>0;
  if(layout!==loaded){
   layout=loaded;main.classList.toggle('editing',loaded);
   if(loaded){
    get('origin').append(get('drop'),get('cam'));
    get('outputs').append(get('save'),get('send'))
   }else{
    launcher.append(get('cam'),get('drop'));nav.append(get('save'),get('send'))
   }
  }
  if(!api.busy())history.record();
  bar.inert=shelf.inert=api.busy();
  if(!loaded){active=null;thumbs.replaceChildren();return}
  get('filmCount').textContent=format(pages.length);
  const focused=thumbs.contains(document.activeElement);
  const x=thumbs.scrollLeft,y=thumbs.scrollTop;
  thumbs.replaceChildren();
  pages.forEach((page,i)=>{
   const b=document.createElement('button'),c=document.createElement('canvas');
   const scale=140/Math.max(page.c.width,page.c.height);
   c.width=Math.max(1,Math.round(page.c.width*scale));c.height=Math.max(1,Math.round(page.c.height*scale));
   c.getContext('2d').drawImage(page.c,0,0,c.width,c.height);
   b.type='button';b.draggable=true;b.title=page.name;
   b.setAttribute('aria-label','صفحهٔ '+format(i+1)+'، '+page.name);
   b.append(c,format(i+1));b.onclick=()=>select(i,true);
   b.ondragstart=e=>{dragged=page;e.dataTransfer.setData('text/plain',String(i+1));e.dataTransfer.effectAllowed='move'};
   b.ondragend=()=>dragged=null;
   b.ondragover=e=>{if(dragged){e.preventDefault();e.dataTransfer.dropEffect='move'}};
   b.ondrop=e=>{
    if(!dragged)return;
    e.preventDefault();e.stopPropagation();const from=pages.indexOf(dragged);dragged=null;reorder(from,i)
   };
   thumbs.append(b)
  });
  const index=Math.max(0,pages.indexOf(active));
  select(index);thumbs.scrollLeft=x;thumbs.scrollTop=y;
  if(focused)thumbs.children[index].focus({preventScroll:true})
 }
 refresh();
 return {refresh,select,activeIndex:()=>Math.max(0,pages.indexOf(active)),reset:history.reset,compare(i,j){compareSheets(pages[i].c,pages[j].c,i,j,format)},queue(){
  cancelAnimationFrame(pending);pending=requestAnimationFrame(refresh)
 }}
}
