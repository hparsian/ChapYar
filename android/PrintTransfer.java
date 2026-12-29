package io.github.hparsian.chapyar;
import java.io.*;
import java.util.function.BooleanSupplier;

final class PrintTransfer {
 static boolean compatible(int width,int height,int paperWidth,int paperHeight,boolean borderless,boolean all){
  return all && borderless && Math.abs(width-paperWidth)<=1 && Math.abs(height-paperHeight)<=1;
 }
 static void copy(InputStream input,OutputStream output,BooleanSupplier cancelled)throws IOException{
  byte[] buffer=new byte[65536];
  while(!cancelled.getAsBoolean()){
   int count=input.read(buffer);
   if(count<0)return;
   if(cancelled.getAsBoolean())return;
   output.write(buffer,0,count);
  }
 }
}
