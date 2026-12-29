package io.github.hparsian.chapyar;
import android.app.*;
import android.content.*;
import android.net.Uri;
import java.util.*;

final class Feedback {
 private final Activity host;
 private final SharedPreferences prefs;
 private final String build;
 static final List<String> codes=Arrays.asList("WEB","ASYNC","FOLDER","SAVE","PRINT","SHARE");
 Feedback(Activity activity){
  host=activity;
  prefs=activity.getSharedPreferences("feedback",Context.MODE_PRIVATE);
  String version="unknown";
  try{version=activity.getPackageManager().getPackageInfo(activity.getPackageName(),0).versionName;}catch(Exception ignored){}
  build=version;
 }
 void record(String code){
  if(codes.contains(code))prefs.edit().putString(code,build).apply();
 }
 void show(){
  StringBuilder summary=new StringBuilder();
  for(String code:codes){
   String version=prefs.getString(code,null);
   if(version!=null)summary.append(code).append(" / ").append(version).append("\n");
  }
  if(summary.length()==0)summary.append("MANUAL / ").append(build);
  String report=summary.toString();
  new AlertDialog.Builder(host).setTitle("گزارش اشکال")
   .setMessage(report+"\n\nفقط کد خطا و نسخه در گوشی ثبت می‌شود. در گیت‌هاب با حساب خودتان گزارش را بررسی و ثبت کنید. گزارش عمومی است. اطلاعات شخصی اضافه نکنید.")
   .setNegativeButton("بستن",null)
   .setNeutralButton("پاک کردن", (d,w)->prefs.edit().clear().apply())
   .setPositiveButton("پیش‌نمایش در گیت‌هاب",(d,w)->{
    Uri url=Uri.parse("https://github.com/hparsian/ChapYar/issues/new").buildUpon()
     .appendQueryParameter("title","[ChapYar Android] "+report.split("\n")[0])
     .appendQueryParameter("body",report).build();
    try{host.startActivity(new Intent(Intent.ACTION_VIEW,url));}
    catch(ActivityNotFoundException e){android.widget.Toast.makeText(host,"مرورگر در دسترس نیست.",1).show();}
   }).show();
 }
}
