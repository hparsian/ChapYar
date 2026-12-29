package io.github.hparsian.chapyar;
import android.content.*;
import android.database.*;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import java.io.*;
public final class ShareProvider extends ContentProvider {
 public boolean onCreate(){return true;}
 public String getType(Uri uri){return "image/png";}
 private File file(Uri uri){
  String name=uri.getLastPathSegment();
  if(name==null||!name.matches("cy-export-[0-9]+[.]tmp"))throw new SecurityException();
  return new File(getContext().getCacheDir(),name);
 }
 public ParcelFileDescriptor openFile(Uri uri,String mode)throws FileNotFoundException{
  if(!"r".equals(mode))throw new SecurityException();
  return ParcelFileDescriptor.open(file(uri),ParcelFileDescriptor.MODE_READ_ONLY);
 }
 public Cursor query(Uri uri,String[] cols,String s,String[] args,String sort){
  File f=file(uri);
  if(cols==null)cols=new String[]{"_display_name","_size"};
  MatrixCursor c=new MatrixCursor(cols);
  MatrixCursor.RowBuilder row=c.newRow();
  for(String col:cols)row.add("_display_name".equals(col)?"ChapYar.png":"_size".equals(col)?Long.valueOf(f.length()):null);
  return c;
 }
 public int delete(Uri u,String s,String[] a){return 0;}
 public int update(Uri u,ContentValues v,String s,String[] a){return 0;}
 public Uri insert(Uri u,ContentValues v){throw new UnsupportedOperationException();}
}
