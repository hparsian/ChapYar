// The Android build replaces the browser download helper with this bridge.
let pendingSave=null;
window.chapSaveResult=ok=>{
 const resolve=pendingSave;
 pendingSave=null;
 resolve?.(ok)
};
async function downloadFile(blob,name,print=false,shareNative=false){
 let started=false;
 try{
  const type=blob.type.split(';')[0];
  if(pendingSave||!device.start(name,type))throw Error();
  started=true;
  for(let i=0;i<blob.size;i+=98304){
   const bytes=new Uint8Array(await blob.slice(i,i+98304).arrayBuffer());
   let text='';
   for(let j=0;j<bytes.length;j+=8192)text+=String.fromCharCode(...bytes.subarray(j,j+8192));
   if(!device.append(btoa(text)))throw Error();
  }
  if(shareNative)device.share();
  else if(print)device.finish(true,W>H,$('size').value);
  else{
   const result=new Promise(resolve=>{pendingSave=resolve});
   device.finish(false,false,'');
   return result
  }
 }catch{
  if(started){device.abort();window.chapSaveResult(false)}
  alert('صدور فایل انجام نشد. عملیات قبلی و فضای خالی دستگاه را بررسی کنید.');
  return false
 }
}
window.chapBack=()=>{
 const dialogs=document.querySelectorAll('dialog[open]');
 const dialog=document.activeElement?.closest('dialog[open]')||dialogs[dialogs.length-1];
 if(!dialog)return false;
 if(dialog.dispatchEvent(new Event('cancel',{cancelable:true})))dialog.close();
 return true
};
