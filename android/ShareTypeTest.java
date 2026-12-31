package io.github.hparsian.chapyar;

public final class ShareTypeTest {
 public static void main(String[] args) {
  for(String type:new String[]{"image/png","image/jpeg","image/*","application/pdf","application/octet-stream","*/*"})
   if(!ShareType.accepts(type))throw new AssertionError(type);
  for(String type:new String[]{null,"","text/plain","video/mp4","application/zip","application/pdfx"})
   if(ShareType.accepts(type))throw new AssertionError(type);
 }
}
