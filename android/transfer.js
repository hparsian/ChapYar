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

window.addEventListener('load',()=>{
 const browser=$('pdfBrowser'),folder=$('pdfFolder');
 // Use a multiple file input so WebView can return SAF content URIs.
 folder.removeAttribute('webkitdirectory');
 folder.accept='application/x-chapyar-tree';
 browser.querySelector('p').textContent='برای یافتن PDFها، یک پوشه را انتخاب و دسترسی را تأیید کنید. زیرپوشه‌ها هم بررسی می‌شوند. فایل‌ها روی دستگاه می‌مانند. برای پوشه‌های محدود، فایل‌ها را جداگانه انتخاب کنید.';
 browser.addEventListener('close',()=>device.stopFolder?.());
 const open=$('devicePDF').onclick;
 $('devicePDF').onclick=()=>{open();$('chooseFolder').hidden=false};
 try{
  const key='chapyar.pdfPrompt.1';
  if(!device.hasIncoming?.()&&!localStorage.getItem(key)&&!document.querySelector('dialog[open]')&&!pages.length){
   $('devicePDF').click();
   if(browser.open)localStorage.setItem(key,'1')
  }
 }catch{}
});

window.addEventListener('error',()=>device.webFailure?.(false));
window.addEventListener('unhandledrejection',()=>device.webFailure?.(true));
const feedbackButton=document.createElement('button');
feedbackButton.textContent='گزارش اشکال';
feedbackButton.onclick=()=>device.feedback();
$('diagnose').after(feedbackButton);
const cameraSettingsButton=document.createElement('button');
cameraSettingsButton.id='cameraSettings';
cameraSettingsButton.hidden=true;
cameraSettingsButton.textContent='تنظیمات مجوز چاپیار';
cameraSettingsButton.onclick=()=>device.cameraSettings();
$('reconnect').after(cameraSettingsButton);

window.chapIncoming=()=>{
 if(!device.hasIncoming?.()||$('incomingShare'))return;
 const panel=document.createElement('dialog'),pick=document.createElement('input');
 panel.id='incomingShare';
 pick.type='file';pick.multiple=true;pick.hidden=true;
 pick.accept='application/x-chapyar-incoming';
 const accept=document.createElement('button'),cancel=document.createElement('button');
 accept.textContent='افزودن فایل اشتراکی';
 cancel.textContent='انصراف';
 panel.append(accept,cancel,pick);document.body.append(panel);
 const dismiss=()=>{device.dismissIncoming();panel.remove()};
 cancel.onclick=dismiss;panel.oncancel=dismiss;
 accept.onclick=()=>{
  if(busy||live.open)return
  pick.click()
 };
 const failed=()=>{
  panel.remove();
  $('msg').textContent='فایل اشتراکی دریافت نشد. دوباره اشتراک‌گذاری کنید یا فایل را از داخل چاپیار انتخاب کنید.'
 };
 pick.oncancel=e=>{e.stopPropagation();failed()};
 pick.onchange=()=>{
  const files=Array.from(pick.files);
  if(!files.length){failed();return}
  if(busy||live.open){
   // WebView consumed this batch. A later native share belongs to a new request.
   panel.close();
   pick.remove();
   pick.onchange=pick.oncancel=null;
   const finish=addFiles=>{
    if(!panel.isConnected)return;
    panel.remove();
    if(addFiles)load(files);
    window.chapIncoming()
   };
   cancel.onclick=panel.oncancel=()=>finish(false);
   accept.textContent='افزودن فایل‌های منتظر به سند فعلی';
   accept.onclick=()=>{
    if(busy||live.open){panel.close();present();return}
    finish(true)
   };
   present();
   return
  }
  panel.remove();
  load(files)
 };
 const present=()=>{
  if(!panel.isConnected)return;
  if(busy||live.open||document.querySelector("dialog[open]")){setTimeout(present,400);return}
  panel.showModal()
 };
 present()
};
