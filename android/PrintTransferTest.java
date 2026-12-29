package io.github.hparsian.chapyar;
import java.io.*;
import java.util.*;
public class PrintTransferTest {
 public static void main(String[] args)throws Exception{
  if(!PrintTransfer.compatible(419,595,420,595,true,true)
   ||PrintTransfer.compatible(595,419,419,595,true,true)
   ||PrintTransfer.compatible(419,595,419,595,false,true)
   ||PrintTransfer.compatible(419,595,419,595,true,false))throw new AssertionError();
  byte[] bytes=new byte[8000001];new Random(67).nextBytes(bytes);
  ByteArrayOutputStream out=new ByteArrayOutputStream();
  PrintTransfer.copy(new ByteArrayInputStream(bytes),out,()->out.size()>0);
  if(out.size()!=65536)throw new AssertionError();
  out.reset();
  PrintTransfer.copy(new ByteArrayInputStream(bytes),out,()->true);
  if(out.size()!=0)throw new AssertionError();
  try{
   PrintTransfer.copy(new ByteArrayInputStream(bytes),new OutputStream(){
    public void write(int b)throws IOException{throw new IOException();}
   },()->false);
   throw new AssertionError();
  }catch(IOException expected){}
  PrintTransfer.copy(new ByteArrayInputStream(bytes),out,()->false);
  if(!Arrays.equals(out.toByteArray(),bytes))throw new AssertionError();
 }
}
