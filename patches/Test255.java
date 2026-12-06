package dev.arachnid;
import java.util.*;
public final class Test255 {
 static boolean route(double tx,double tz){
  int w=100,h=180;double s=.04;int sx=50,sz=30;boolean[][] seen=new boolean[w][h];ArrayDeque<int[]> q=new ArrayDeque<>();q.add(new int[]{sx,sz});seen[sx][sz]=true;
  while(!q.isEmpty()){int[] a=q.remove();double x=a[0]*s-2,z=a[1]*s-2.5;if(Math.hypot(x-tx,z-tz)<.055)return true;
   for(int[] d:new int[][]{{1,0},{-1,0},{0,1},{0,-1}}){int X=a[0]+d[0],Z=a[1]+d[1];if(X<0||X>=w||Z<0||Z>=h||seen[X][Z]||!CabinLayout254.free(X*s-2,Z*s-2.5))continue;seen[X][Z]=true;q.add(new int[]{X,Z});}
  }return false;
 }
 public static void main(String[] args){int n=0;
  for(double[] p:new double[][]{{-.97,1.74},{.97,1.74},{-1.0,3.45},{1.0,2.94},{1.0,4.08}}){if(!CabinLayout254.free(p[0],p[1])||!route(p[0],p[1]))throw new AssertionError("room access "+Arrays.toString(p));n++;}
  for(int i=0;i<Rooms255.DOORS.length;i++){double[] d=Rooms255.DOORS[i];int[] open=new int[Rooms255.DOORS.length];for(int f=0;f<=10;f++){open[i]=f;if(Rooms255.through(d[0]*.57,d[1],open)!=(f>=8))throw new AssertionError("door state "+i);n++;}}
  for(int i=0;i<Rooms255.STATIONS.length;i++){double z=2.5+(i%7+.5)*.29,y=1.68+(i/7+.5)*.40;for(double off:new double[]{-.04,0,.04}){double x=-.9,dy=y+off-2.5,dx=-1.61-x,dist=Math.hypot(dx,dy);if(Rooms255.station(x,2.5,z,dx/dist,dy/dist,0)!=i)throw new AssertionError("station "+i);n++;}}
  System.out.println("V2.5.5: "+n+" new room connectivity, animated door collision and workstation selection checks passed");
 }
}
