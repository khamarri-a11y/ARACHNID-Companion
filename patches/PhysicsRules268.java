package dev.arachnid;
import java.util.Arrays;
final class PhysicsRules268{
 static final double REACH=1.6,COMPRESSION=1.25;
 static double support(double[] heights,double current){
  double[] a=Arrays.stream(heights).filter(Double::isFinite).filter(h->Math.abs(h-current)<=REACH).sorted().toArray();
  if(a.length<3)return Double.NaN;
  // Three supporting contacts, with a level body and individually compliant legs.
  return a[a.length-3];
 }
 static double supportedDelta(double y,double dy,double floor){
  if(!Double.isFinite(floor))return dy;
  if(dy<0&&y>=floor&&y+dy<floor)return floor-y;
  return dy;
 }
 static boolean stable(double[] h,double current){return Double.isFinite(support(h,current));}
 static int room(double x,double y,double z){
  if(!Double.isFinite(x)||!Double.isFinite(y)||!Double.isFinite(z))return -1;
  if(y>3.30&&y<4.98&&Math.abs(x)<2.85&&z>-1.32&&z<4.62){
   if(x<-1.65&&z>=2.20&&z<4.34)return 1;
   if(x<-.55)return z>=4.10?14:z<1.18?7:11;
   if(x>.65)return z<-.06?9:z<1.36?8:z<2.92?13:12;
   return 14;
  }
  if(y<=1.45||y>=3.08)return -1;
  if(Math.abs(x)<1.65&&z>-2.28&&z<4.62){
   if(z<-.90)return 0;
   if(z>2.46&&x<-.65)return 4;
   if(z>2.46&&x>.65)return z<3.48?5:6;
   if(z>1.22&&x<-.65)return 2;
   if(z>1.22&&x>.65)return 3;
   return 1;
  }
  if(Math.abs(x)<2.85&&z>-.85&&z<2.42)return x>1.65&&z>=1.06?10:1;
  if(x>-2.85&&x<-1.65&&z>=2.42&&z<4.62)return 1;
  return -1;
 }
 static int light(int packed,int level){int b=(packed>>4)&15;return (packed&~0xf0)|(Math.max(b,Math.min(15,Math.max(0,level)))<<4);}
}
