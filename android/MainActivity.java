package io.github.hparsian.chapyar;

import android.app.*;
import android.provider.DocumentsContract;
import android.provider.DocumentsContract.Document;
import android.content.*;
import android.content.pm.PackageManager;
import android.graphics.*;
import android.graphics.pdf.*;
import android.net.Uri;
import android.os.*;
import android.print.*;
import android.print.pdf.PrintedPdfDocument;
import android.util.Base64;
import android.view.*;
import android.webkit.*;
import android.widget.*;
import java.io.*;
import java.util.*;

public final class MainActivity extends Activity {
 static final String ORIGIN="https://appassets.androidplatform.net";
 WebView web;
 volatile Uri[] incoming;
 boolean ready;
 @Override protected void onNewIntent(Intent intent){
  super.onNewIntent(intent);
  receive(intent);
 }
 void receive(Intent intent){
  if(intent==null)return;
  String action=intent.getAction();
  if(!Intent.ACTION_SEND.equals(action)&&!Intent.ACTION_SEND_MULTIPLE.equals(action))return;
  if(incoming!=null||chooser!=null){msg("ابتدا انتخاب فایل قبلی را تمام کنید و دوباره اشتراک‌گذاری کنید.");return;}
  try{
   String type=intent.getType();
   if(!ShareType.accepts(type))throw new IllegalArgumentException();
   LinkedHashSet<Uri> items=new LinkedHashSet<>();
   if(Intent.ACTION_SEND.equals(action)){
    Uri one=intent.getParcelableExtra(Intent.EXTRA_STREAM);
    if(one!=null)items.add(one);
   }else{
    ArrayList<Uri> many=intent.getParcelableArrayListExtra(Intent.EXTRA_STREAM);
    if(many!=null){
     if(many.size()>100)throw new IllegalArgumentException();
     items.addAll(many);
    }
   }
   ClipData clip=intent.getClipData();
   if(items.isEmpty()&&clip!=null)
    for(int i=0;i<clip.getItemCount()&&i<=100;i++)items.add(clip.getItemAt(i).getUri());
   if(items.isEmpty()||items.size()>100)throw new IllegalArgumentException();
   for(Uri u:items){
    if(u==null||!"content".equals(u.getScheme())||u.getAuthority()==null||
       u.getAuthority().endsWith(getPackageName()+".share")||
       checkUriPermission(u,android.os.Process.myPid(),android.os.Process.myUid(),Intent.FLAG_GRANT_READ_URI_PERMISSION)!=PackageManager.PERMISSION_GRANTED)
     throw new SecurityException();
   }
   incoming=items.toArray(new Uri[0]);
   if(ready)web.evaluateJavascript("window.chapIncoming?.()",null);
  }catch(RuntimeException e){msg("دسترسی به فایل ممکن نشد. تا ۱۰۰ عکس یا PDF را از داخل چاپیار انتخاب کنید.");}
 }
 Feedback feedback;
 ValueCallback<Uri[]> chooser;
 PermissionRequest pending;
 File staged;
 OutputStream sink;
 boolean exporting;
 String mime,title;
 void msg(String s){runOnUiThread(()->Toast.makeText(this,s,Toast.LENGTH_LONG).show());}
 void cancelPick(){if(chooser!=null)chooser.onReceiveValue(null);chooser=null;}
 volatile CancellationSignal search;
 void stopSearch(){
  CancellationSignal old=search;search=null;
  if(old!=null){old.cancel();cancelPick();}
 }
 void listTree(Uri tree){
  final CancellationSignal signal=new CancellationSignal();
  search=signal;
  final ValueCallback<Uri[]> request=chooser;
  msg("در حال جست‌وجوی PDF در پوشه و زیرپوشه‌ها…");
  new Thread(()->{
   ArrayList<Uri> files=new ArrayList<>();
   ArrayDeque<String> folders=new ArrayDeque<>();
   HashSet<String> seen=new HashSet<>();
   boolean incomplete=false;
   try{
    folders.add(DocumentsContract.getTreeDocumentId(tree));
    String[] cols={Document.COLUMN_DOCUMENT_ID,Document.COLUMN_MIME_TYPE,Document.COLUMN_DISPLAY_NAME};
    while(!folders.isEmpty()){
     signal.throwIfCanceled();
     Uri children=DocumentsContract.buildChildDocumentsUriUsingTree(tree,folders.remove());
     try(android.database.Cursor c=getContentResolver().query(children,cols,null,null,null,signal)){
      if(c==null){incomplete=true;continue;}
      while(c.moveToNext()){
       signal.throwIfCanceled();
       String id=c.getString(0),type=c.getString(1),name=c.getString(2);
       if(id==null||!seen.add(id))continue;
       if(Document.MIME_TYPE_DIR.equals(type))folders.add(id);
       else if("application/pdf".equals(type)||(name!=null&&name.toLowerCase(Locale.ROOT).endsWith(".pdf")))
        files.add(DocumentsContract.buildDocumentUriUsingTree(tree,id));
      }
     }catch(RuntimeException denied){incomplete=true;}
    }
   }catch(RuntimeException stopped){incomplete=true;}
   final boolean partial=incomplete;
   runOnUiThread(()->{
    if(signal.isCanceled()||chooser!=request||isDestroyed())return;
    search=null;chooser=null;
    request.onReceiveValue(files.isEmpty()?null:files.toArray(new Uri[0]));
    if(partial){feedback.record("FOLDER");msg("بعضی پوشه‌ها در دسترس نبودند.");}
    else if(files.isEmpty())msg("در این پوشه PDF پیدا نشد.");
   });
  }).start();
 }
 void checkRelease(boolean manual){
  SharedPreferences prefs=getPreferences(MODE_PRIVATE);
  if(!manual&&System.currentTimeMillis()-prefs.getLong("checked",0)<86400000L)return;
  new Thread(()->{
   String base="https://github.com/hparsian/ChapYar/releases/";
   try{
    java.net.HttpURLConnection c=(java.net.HttpURLConnection)new java.net.URL(base+"latest").openConnection();
    c.setInstanceFollowRedirects(false);c.setConnectTimeout(8000);c.setReadTimeout(8000);
    String location;
    try{location=c.getHeaderField("Location");}finally{c.disconnect();}
    String prefix=base+"tag/android-";
    if(location==null||!location.startsWith(prefix))throw new IOException();
    int next=Integer.parseInt(location.substring(prefix.length()));
    prefs.edit().putLong("checked",System.currentTimeMillis()).apply();
    if(next<=getPackageManager().getPackageInfo(getPackageName(),0).versionCode){
     if(manual)msg("آخرین نسخهٔ اندروید نصب است.");return;
    }
    runOnUiThread(()->{
     if(isFinishing()||isDestroyed())return;
     new AlertDialog.Builder(this).setTitle("نسخهٔ جدید چاپیار • "+next)
      .setMessage("پیش از نصب، سند باز را ذخیره کنید. فایل نصب از گیت‌هاب دریافت می‌شود.")
      .setNegativeButton("بعداً",null).setPositiveButton("دریافت",(d,w)->{
       try{startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse( "https://raw.githubusercontent.com/hparsian/ChapYar/android-downloads/"+next+"/ChapYar.apk")));}
       catch(Exception e){msg("مرورگر در دسترس نیست.");}
      }).show();
    });
   }catch(Exception e){if(manual)msg("اتصال به گیت‌هاب برقرار نشد.");}
  }).start();
 }
 @Override public void onCreate(Bundle state){
  super.onCreate(state);
  feedback=new Feedback(this);
  if(state==null)receive(getIntent());
  for(File f:getCacheDir().listFiles()==null?new File[0]:getCacheDir().listFiles())if(f.getName().startsWith("cy-export-")&&System.currentTimeMillis()-f.lastModified()>3600000)f.delete();
  FrameLayout root=new FrameLayout(this);
  root.setBackgroundColor(Color.rgb(16,46,65));
  root.setOnApplyWindowInsetsListener((v,i)->{v.setPadding(i.getSystemWindowInsetLeft(),i.getSystemWindowInsetTop(),i.getSystemWindowInsetRight(),i.getSystemWindowInsetBottom());return i;});
  web=new WebView(this);root.addView(web);setContentView(root);
  WebSettings s=web.getSettings();s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);
  s.setAllowFileAccess(false);s.setAllowContentAccess(false);s.setBlockNetworkLoads(true);
  s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);s.setMediaPlaybackRequiresUserGesture(false);
  web.addJavascriptInterface(new Export(),"ChapYarDevice");
  web.setWebViewClient(new WebViewClient(){
   public void onPageFinished(WebView w,String url){
    if((ORIGIN+"/index.html").equals(url)){ready=true;if(incoming!=null)w.evaluateJavascript("window.chapIncoming?.()",null);}
   }
   public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){return true;}
   public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){
    Uri u=r.getUrl();String path=u.getPath();
    if(ORIGIN.equals(u.getScheme()+"://"+u.getAuthority())&&path!=null&&path.matches("/(index[.]html|192[.]png|512[.]png|app[.]webmanifest|(ocr|ai|studio|fonts)/([a-zA-Z0-9_-]+/)?[a-zA-Z0-9._-]+)")){
     String type=path.endsWith(".css")?"text/css":path.endsWith(".wasm")?"application/wasm":path.endsWith(".ttf")?"font/ttf":path.endsWith(".mjs")||path.endsWith(".js")?"application/javascript":path.endsWith(".html")?"text/html":path.endsWith(".png")?"image/png":path.endsWith(".webmanifest")?"application/manifest+json":"application/octet-stream";
     try{return new WebResourceResponse(type,type.startsWith("text")?"UTF-8":null,getAssets().open(path.substring(1)));}catch(IOException ignored){}
    }
    return new WebResourceResponse("text/plain","UTF-8",404,"Not found",Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));
   }
  });
  web.setWebChromeClient(new WebChromeClient(){
   public void onPermissionRequest(PermissionRequest req){
    if(!"https".equals(req.getOrigin().getScheme())||!"appassets.androidplatform.net".equals(req.getOrigin().getAuthority())||!Arrays.asList(req.getResources()).contains(PermissionRequest.RESOURCE_VIDEO_CAPTURE)||pending!=null){req.deny();return;}
    if(checkSelfPermission(android.Manifest.permission.CAMERA)==PackageManager.PERMISSION_GRANTED)req.grant(new String[]{PermissionRequest.RESOURCE_VIDEO_CAPTURE});
    else{pending=req;requestPermissions(new String[]{android.Manifest.permission.CAMERA},7);}
   }
   public void onPermissionRequestCanceled(PermissionRequest r){if(pending==r)pending=null;}
   public boolean onShowFileChooser(WebView w,ValueCallback<Uri[]> cb,FileChooserParams p){
    if(Arrays.asList(p.getAcceptTypes()).contains("application/x-chapyar-incoming")){
     Uri[] batch=incoming;incoming=null;cb.onReceiveValue(batch);return true;
    }
    stopSearch();cancelPick();chooser=cb;
    if(Arrays.asList(p.getAcceptTypes()).contains("application/x-chapyar-tree")){
     try{startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE)
       .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION),3);}
     catch(Exception e){cancelPick();msg("انتخاب پوشه ممکن نیست. از انتخاب فایل استفاده کنید.");}
     return true;
    }
    Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");
    i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE,p.getMode()==FileChooserParams.MODE_OPEN_MULTIPLE);
    try{startActivityForResult(i,1);}catch(Exception e){cancelPick();msg("انتخاب فایل ممکن نشد.");}return true;
   }
  });
  web.loadUrl(ORIGIN+"/index.html");
  if(Build.VERSION.SDK_INT>=33)getOnBackInvokedDispatcher().registerOnBackInvokedCallback(
   android.window.OnBackInvokedDispatcher.PRIORITY_DEFAULT,this::handleBack);
  checkRelease(false);
 }
 @Override public void onRequestPermissionsResult(int code,String[] names,int[] result){
  super.onRequestPermissionsResult(code,names,result);
  if(code==7&&pending!=null){PermissionRequest r=pending;pending=null;if(result.length>0&&result[0]==PackageManager.PERMISSION_GRANTED)r.grant(new String[]{PermissionRequest.RESOURCE_VIDEO_CAPTURE});else r.deny();}
 }
 @Override public void onActivityResult(int code,int status,Intent data){
  super.onActivityResult(code,status,data);
  if(code==3&&chooser!=null){
   Uri tree=status==RESULT_OK&&data!=null?data.getData():null;
   if(tree!=null&&"content".equals(tree.getScheme())&&DocumentsContract.isTreeUri(tree))listTree(tree);
   else cancelPick();
   return;
  }
  if(code==1&&chooser!=null){
   ArrayList<Uri> uris=new ArrayList<>();
   if(status==RESULT_OK&&data!=null){
    ClipData items=data.getClipData();
    if(items!=null){for(int i=0;i<items.getItemCount();i++)uris.add(items.getItemAt(i).getUri());}
    else if(data.getData()!=null)uris.add(data.getData());
   }
   for(Uri u:uris)if(u==null||!"content".equals(u.getScheme())){cancelPick();return;}
   chooser.onReceiveValue(uris.isEmpty()?null:uris.toArray(new Uri[0]));chooser=null;
  }
  if(code==2&&staged!=null){
   if(status!=RESULT_OK||data==null||data.getData()==null){saved(false);return;}
   Uri out=data.getData();File src=staged;
   new Thread(()->{
    try(InputStream in=new FileInputStream(src);OutputStream dest=getContentResolver().openOutputStream(out,"wt")){
     byte[] buf=new byte[65536];int n;while((n=in.read(buf))!=-1)dest.write(buf,0,n);dest.flush();
    }catch(Exception e){feedback.record("SAVE");msg("ذخیره کامل نشد. فضای مقصد را بررسی کنید.");saved(false);return;}
    saved(true);msg("فایل ذخیره شد.");
   }).start();
  }
 }
 void saved(boolean ok){
  reset();
  runOnUiThread(()->{
   if(!isDestroyed())web.evaluateJavascript("window.chapSaveResult?.("+ok+")",null);
  });
 }
 synchronized void reset(){
  if(sink!=null)try{sink.close();}catch(IOException ignored){}
  if(staged!=null)staged.delete();staged=null;sink=null;exporting=false;
 }
 public final class Export {
  @JavascriptInterface public boolean hasIncoming(){return incoming!=null;}
  @JavascriptInterface public void dismissIncoming(){incoming=null;}
  @JavascriptInterface public void cameraSettings(){runOnUiThread(()->{
   try{startActivity(new Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS,Uri.parse("package:"+getPackageName())));}
   catch(ActivityNotFoundException e){msg("از تنظیمات گوشی، برنامه‌ها و سپس چاپیار را انتخاب کنید.");}
  });}
  @JavascriptInterface public void feedback(){runOnUiThread(()->feedback.show());}
  @JavascriptInterface public void webFailure(boolean async){feedback.record(async?"ASYNC":"WEB");}
  @JavascriptInterface public void stopFolder(){runOnUiThread(()->stopSearch());}
  @JavascriptInterface public void check(){checkRelease(true);}
  @JavascriptInterface public void share(){
   if(sink==null)return;
   final String type=mime;
   if(!"image/png".equals(type)&&!"application/pdf".equals(type)){reset();return;}
   try{sink.close();sink=null;}catch(IOException e){reset();msg("فایل برای ارسال آماده نشد.");return;}
   Uri uri=Uri.parse("content://io.github.hparsian.chapyar.share/"+staged.getName()+("image/png".equals(type)?".png":".pdf"));
   staged=null;reset();
   runOnUiThread(()->{
    Intent send=new Intent(Intent.ACTION_SEND).setType(type).putExtra(Intent.EXTRA_STREAM,uri);
    send.setClipData(ClipData.newRawUri("ChapYar",uri));
    send.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
    try{startActivity(Intent.createChooser(send,"ارسال فایل"));}catch(Exception e){feedback.record("SHARE");msg("ارسال انجام نشد.");}
   });
  }
  @JavascriptInterface public void abort(){if(sink!=null)reset();}
  @JavascriptInterface public boolean isExporting(){
   synchronized(MainActivity.this){return exporting;}
  }
  @JavascriptInterface public boolean start(String name,String type){
   synchronized(MainActivity.this){
    if(exporting||!("text/plain".equals(type)||"image/png".equals(type)||"application/pdf".equals(type)||"application/zip".equals(type)||"application/octet-stream".equals(type)))return false;
    try{exporting=true;mime=type;title=name.replaceAll("[/\\\\\r\n]","_");staged=File.createTempFile("cy-export-",".tmp",getCacheDir());sink=new FileOutputStream(staged);return true;}
    catch(Exception e){reset();return false;}
   }
  }
  @JavascriptInterface public boolean append(String s){
   try{sink.write(Base64.decode(s,Base64.DEFAULT));return true;}catch(Exception e){return false;}
  }
  @JavascriptInterface public void finish(boolean print,boolean landscape,String size){
   try{sink.close();sink=null;}catch(Exception e){if(print)reset();else saved(false);msg("نوشتن فایل کامل نشد.");return;}
   runOnUiThread(()->{
    try{
     if(print){
      PrintAttributes.MediaSize m="A5".equals(size)?PrintAttributes.MediaSize.ISO_A5:"A3".equals(size)?PrintAttributes.MediaSize.ISO_A3:"Letter".equals(size)?PrintAttributes.MediaSize.NA_LETTER:PrintAttributes.MediaSize.ISO_A4;
      if(((PrintManager)getSystemService(PRINT_SERVICE)).print("ChapYar",new Printer(),new PrintAttributes.Builder().setMediaSize(landscape?m.asLandscape():m.asPortrait()).setMinMargins(PrintAttributes.Margins.NO_MARGINS).build())==null)throw new IllegalStateException();
     }else startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType(mime).putExtra(Intent.EXTRA_TITLE,title),2);
    }catch(Exception e){if(print)reset();else saved(false);msg("ذخیره یا چاپ در دسترس نیست.");}
   });
  }
 }
 final class Printer extends PrintDocumentAdapter {
  PrintAttributes attrs;
  public void onLayout(PrintAttributes old,PrintAttributes now,CancellationSignal cancel,LayoutResultCallback cb,Bundle extras){
   attrs=now;
   try(PdfRenderer pdf=new PdfRenderer(ParcelFileDescriptor.open(source,ParcelFileDescriptor.MODE_READ_ONLY))){
    if(cancel.isCanceled()){cb.onLayoutCancelled();return;}
    cb.onLayoutFinished(new PrintDocumentInfo.Builder("ChapYar.pdf").setPageCount(pdf.getPageCount()).setContentType(PrintDocumentInfo.CONTENT_TYPE_DOCUMENT).build(),!now.equals(old));
   }catch(Exception e){cb.onLayoutFailed("خطا در خواندن سند");}
  }
  // Only print the immutable file belonging to this adapter.
  final File source=staged;
  PageRange[] writePages(PageRange[] ranges,PrintAttributes settings,OutputStream stream,CancellationSignal cancel)throws IOException{
   try(PdfRenderer pdf=new PdfRenderer(ParcelFileDescriptor.open(source,ParcelFileDescriptor.MODE_READ_ONLY))){
    PrintedPdfDocument out=new PrintedPdfDocument(MainActivity.this,settings);
    try{
     int count=pdf.getPageCount();
     Rect box=out.getPageContentRect();
     boolean full=box.equals(new Rect(0,0,out.getPageWidth(),out.getPageHeight()));
     boolean all=ranges.length==1 && ranges[0].getStart()==0 && ranges[0].getEnd()>=count-1;
     // makePDF uses one MediaBox for every page. Avoid re-rendering a matching job.
     if(full && all){
      boolean direct;
      try(PdfRenderer.Page first=pdf.openPage(0)){
       direct=PrintTransfer.compatible(first.getWidth(),first.getHeight(),box.width(),box.height(),full,all);
      }
      if(direct){
       try(InputStream in=new FileInputStream(source)){PrintTransfer.copy(in,stream,cancel::isCanceled);}
       return new PageRange[]{PageRange.ALL_PAGES};
      }
     }
     ArrayList<PageRange> done=new ArrayList<>();
     for(int i=0;i<count;i++){
      cancel.throwIfCanceled();
      boolean keep=false;
      for(PageRange r:ranges)if(r.getStart()<=i&&i<=r.getEnd())keep=true;
      if(!keep)continue;
      try(PdfRenderer.Page page=pdf.openPage(i)){
       float k=2400f/Math.max(page.getWidth(),page.getHeight());
       Bitmap bmp=Bitmap.createBitmap(Math.max(1,Math.round(k*page.getWidth())),Math.max(1,Math.round(k*page.getHeight())),Bitmap.Config.ARGB_8888);
       try{
        bmp.eraseColor(Color.WHITE);
        page.render(bmp,null,null,PdfRenderer.Page.RENDER_MODE_FOR_PRINT);
        cancel.throwIfCanceled();
        Matrix transform=new Matrix();
        transform.setRectToRect(new RectF(0,0,bmp.getWidth(),bmp.getHeight()),new RectF(box),Matrix.ScaleToFit.CENTER);
        PdfDocument.Page target=out.startPage(i);
        try{target.getCanvas().drawBitmap(bmp,transform,new Paint(Paint.FILTER_BITMAP_FLAG));}
        finally{out.finishPage(target);}
       }finally{bmp.recycle();}
       done.add(new PageRange(i,i));
      }
     }
     cancel.throwIfCanceled();
     if(done.isEmpty())throw new IOException();
     out.writeTo(stream);
     return done.toArray(new PageRange[0]);
    }finally{out.close();}
   }
  }
  public void onWrite(PageRange[] ranges,ParcelFileDescriptor dest,CancellationSignal cancel,WriteResultCallback cb){
   final PrintAttributes settings=attrs;
   new Thread(()->{
    PageRange[] result;
    try(OutputStream stream=new ParcelFileDescriptor.AutoCloseOutputStream(dest)){
     cancel.throwIfCanceled();
     result=writePages(ranges,settings,stream,cancel);
    }catch(Exception|OutOfMemoryError e){
     if(cancel.isCanceled())cb.onWriteCancelled();
     else {feedback.record("PRINT");cb.onWriteFailed("چاپ کامل نشد. تعداد صفحه‌های کمتری انتخاب کنید.");}
     return;
    }
    if(cancel.isCanceled())cb.onWriteCancelled();
    else cb.onWriteFinished(result);
   }).start();
  }
  public void onFinish(){synchronized(MainActivity.this){if(staged==source)reset();}}

 }
 void handleBack(){
  web.evaluateJavascript("window.chapBack?.()===true",r->{if("false".equals(r))moveTaskToBack(true);});
 }
 @Override public void onBackPressed(){handleBack();}
 @Override protected void onDestroy(){stopSearch();cancelPick();web.destroy();super.onDestroy();}
}
