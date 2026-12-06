package dev.arachnid;
import java.util.*;
public final class Test260 {
 static void check(boolean b,String s){if(!b)throw new AssertionError(s);}
 static double[] walk(double[] p,double x,double z,int count){for(int i=0;i<count;i++){double[] n=CabinLayout254.step(p[0],p[1],x,z);check(CabinLayout254.free(n[0],n[1]),"walk bounds "+Arrays.toString(n));p=n;}return p;}
 static boolean route(double sx,double sz,double tx,double tz){
  double h=.04;int w=160,he=100;boolean[][] seen=new boolean[w][he];ArrayDeque<int[]> q=new ArrayDeque<>();
  int x=(int)Math.round((sx+3)/h),z=(int)Math.round((sz-11.4)/h);seen[x][z]=true;q.add(new int[]{x,z});
  while(!q.isEmpty()){int[] a=q.remove();double X=a[0]*h-3,Z=a[1]*h+11.4;if(Math.hypot(X-tx,Z-tz)<.06)return true;
   for(int[] d:new int[][]{{1,0},{-1,0},{0,1},{0,-1}}){int i=a[0]+d[0],j=a[1]+d[1];if(i<0||i>=w||j<0||j>=he||seen[i][j]||!CabinLayout254.free(i*h-3,j*h+11.4))continue;seen[i][j]=true;q.add(new int[]{i,j});}}
  return false;
 }
 public static void main(String[] args){
  double[] p={-2.25,2.15};int n=0;
  check(CabinLayout254.free(p[0],p[1]),"hangar stair approach");
  p=walk(p,0,.055,41);check(Deck260.upper(p[1]),"walk up");
  check(Math.abs(Deck260.floor(p[0],p[1])-3.30)<.001,"upper floor");
  for(double[] dst:new double[][]{{-.95,12.91},{1.45,12.19},{1.45,13.76}}){check(route(p[0],p[1],dst[0],dst[1]),"upper room route "+Arrays.toString(dst));n++;}
  for(int i=1;i<6;i++){double[] b=BaseRules259.BUNKS[i];check(b[1]>Deck260.FLOOR&&b[1]<Deck260.ROOF,"bunk elevation");check(Deck260.bunkNear(i,-.95,10+b[2]+.60),"bunk access");n+=2;}
  p=walk(p,0,-.055,44);check(!Deck260.upper(p[1])&&p[1]<2.20,"walk down");
  for(double x=-2.6;x<=2.6;x+=.05)for(double z=11.6;z<=14.4;z+=.05){if(CabinLayout254.free(x,z)){check(Deck260.floor(x,z)==3.30,"upper height");check(!CabinLayout254.free(x,z+100),"no invalid deck");n+=2;}}
  check(!CabinLayout254.free(2.25,3.5),"old side rooms removed");check(!CabinLayout254.free(-2.25,12.7),"stairwell drop blocked");
  System.out.println("V2.6.0: "+(n+6)+" two-deck movement, staircase, bunk height and access checks passed.");
 }
}
