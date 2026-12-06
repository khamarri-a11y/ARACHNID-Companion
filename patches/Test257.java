package dev.arachnid;
import java.util.*;
public final class Test257{
 static boolean route(double tx,double tz){
  int w=180,h=180;double s=.04;int sx=75,sz=30;boolean[][] seen=new boolean[w][h];ArrayDeque<int[]> q=new ArrayDeque<>();q.add(new int[]{sx,sz});seen[sx][sz]=true;
  while(!q.isEmpty()){int[] a=q.remove();double x=a[0]*s-3,z=a[1]*s-2.5;if(Math.hypot(x-tx,z-tz)<.055)return true;
   for(int[] d:new int[][]{{1,0},{-1,0},{0,1},{0,-1}}){int X=a[0]+d[0],Z=a[1]+d[1];if(X<0||X>=w||Z<0||Z>=h||seen[X][Z]||!CabinLayout254.free(X*s-3,Z*s-2.5))continue;seen[X][Z]=true;q.add(new int[]{X,Z});}
  }return false;
 }
 public static void main(String[] args){
  int n=0;
  for(double[] p:new double[][]{{-2.22,0},{-2.25,1.74},{2.22,0},{2.25,1.74},{-.97,1.74},{.97,1.74},{-1,3.45},{1,2.94},{1,4.08}}){if(!CabinLayout254.free(p[0],p[1])||!route(p[0],p[1]))throw new AssertionError("room inaccessible "+Arrays.toString(p));n++;}
  for(int d=0;d<100;d++)for(int i=0;i<=100;i++)for(int f=0;f<=100;f++){
   int next=SystemsRules257.flood(f,d>0,i);if(next<0||next>100||d==0&&next>f||d>0&&i<50&&next<f)throw new AssertionError("flood");
   if(SystemsRules257.depthDamage(d)<0||d<=40&&SystemsRules257.depthDamage(d)!=0)throw new AssertionError("pressure");n++;
  }
  for(int x=0;x<16;x++)for(int b:new int[]{1,2,4,8}){if(SystemsRules257.permitted(x,b)!=((x&b)==0))throw new AssertionError("breaker");n++;}
  for(int f=0;f<=10;f++)for(int a=0;a<8;a++){boolean near=(a&1)!=0,locked=(a&2)!=0,obstructed=(a&4)!=0;int next=SystemsRules257.door(f,near,locked,obstructed);if(next<0||next>10||obstructed&&next<f||locked&&!obstructed&&next>f)throw new AssertionError("door");n++;}
  for(int i=0;i<6;i++)for(int depth=0;depth<100;depth++){int a=SystemsRules257.demand(i,depth,true),b=SystemsRules257.demand(i,depth,false);if(a>b||a<0)throw new AssertionError("scrubber");n++;}
  for(int t=0;t<80;t++)for(int a=0;a<4;a++){if(SystemsRules257.airlockExit(t,(a&1)!=0,(a&2)!=0)!=(t>=40&&a==3))throw new AssertionError("airlock");n++;}
  for(int i=0;i<=6;i++){if(SystemsRules257.crawl(i)<0||SystemsRules257.crawl(i)>1)throw new AssertionError("crawl");n++;}
  if(SideRooms257.floor(-2.25,0)<=1.45||SideRooms257.floor(0,0)!=1.45)throw new AssertionError("steps");
  System.out.println("V2.5.7: "+(n+2)+" rule, compartment access, pressure, flood, breaker, door and endurance checks passed.");
 }
}
