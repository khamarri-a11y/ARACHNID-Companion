package dev.arachnid;
import java.util.*;
public final class Test254 {
 static void route(double[] start,double[] end){
  // Grid flood fill proves every station and both room interiors are reachable via the aisle.
  int N=100;double h=.04;int sx=(int)Math.round((start[0]+2)/h),sz=(int)Math.round((start[1]+2.5)/h);
  int tx=(int)Math.round((end[0]+2)/h),tz=(int)Math.round((end[1]+2.5)/h);
  boolean[][] seen=new boolean[N][140];ArrayDeque<int[]> q=new ArrayDeque<>();q.add(new int[]{sx,sz});seen[sx][sz]=true;
  while(!q.isEmpty()){int[] a=q.remove();if(a[0]==tx&&a[1]==tz)return;for(int[] d:new int[][]{{1,0},{-1,0},{0,1},{0,-1}}){int x=a[0]+d[0],z=a[1]+d[1];if(x<0||x>=N||z<0||z>=140||seen[x][z])continue;if(CabinLayout254.free(x*h-2,z*h-2.5)){seen[x][z]=true;q.add(new int[]{x,z});}}}
  throw new AssertionError("unreachable "+Arrays.toString(end));
 }
 public static void main(String[] args){
  int n=0;for(double[] a:CabinLayout254.ACCESS){if(!CabinLayout254.free(a[0],a[1]))throw new AssertionError("seat exit blocked");route(CabinLayout254.ACCESS[0],a);n++;}
  route(CabinLayout254.ACCESS[0],new double[]{-.97,1.77});route(CabinLayout254.ACCESS[0],new double[]{.97,1.77});n+=2;
  Random r=new Random(254);for(int i=0;i<10000;i++){double x=(r.nextDouble()-.5)*2.8,z=r.nextDouble()*4-1.7;if(!CabinLayout254.free(x,z))continue;double[] a=CabinLayout254.step(x,z,r.nextGaussian()*2,r.nextGaussian()*2);if(!CabinLayout254.free(a[0],a[1])||Math.hypot(a[0]-x,a[1]-z)>.055001)throw new AssertionError("wall/speed");n++;}
  if(CabinLayout254.free(2,0)||CabinLayout254.free(0,3)||CabinLayout254.free(Double.NaN,0))throw new AssertionError("bounds");
  if(!CabinLayout254.room(-.97,1.77).equals("ENGINE ROOM")||!CabinLayout254.room(.97,1.77).equals("LIVING ROOM"))throw new AssertionError("separate rooms");n+=5;
  System.out.println("V2.5.4: "+n+" cabin room connectivity, station reach, walking bounds and collision checks passed");
 }
}
