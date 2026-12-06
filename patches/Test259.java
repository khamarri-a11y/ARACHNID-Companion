package dev.arachnid;
import java.util.*;
public final class Test259{
 static boolean route(double tx,double tz){int w=190,h=190;double s=.04;int sx=85,sz=30;boolean[][] seen=new boolean[w][h];ArrayDeque<int[]> q=new ArrayDeque<>();q.add(new int[]{sx,sz});seen[sx][sz]=true;
  while(!q.isEmpty()){int[] a=q.remove();double x=a[0]*s-3.4,z=a[1]*s-2.5;if(Math.hypot(x-tx,z-tz)<.049)return true;
   for(int[] d:new int[][]{{1,0},{-1,0},{0,1},{0,-1}}){int X=a[0]+d[0],Z=a[1]+d[1];if(X<0||X>=w||Z<0||Z>=h||seen[X][Z]||!CabinLayout254.free(X*s-3.4,Z*s-2.5))continue;seen[X][Z]=true;q.add(new int[]{X,Z});}}
  return false;
 }
 public static void main(String[] args){int checks=0;
  for(double[] p:new double[][]{{-2.4,3.45},{-2.4,4.27},{2.2,3.45},{.93,1.6},{-.97,1.74},{-1,3.45},{1,2.94},{1,4.08}}){if(!CabinLayout254.free(p[0],p[1])||!route(p[0],p[1]))throw new AssertionError("access "+Arrays.toString(p));checks++;}
  for(int bits=0;bits<64;bits++){boolean[] occupied=new boolean[6];for(int i=0;i<6;i++)occupied[i]=(bits&(1<<i))!=0;int i=BaseRules259.firstFree(occupied,0,6);if(i!=-1&&occupied[i]||i==-1&&bits!=63)throw new AssertionError("occupancy");checks++;}
  for(int i=0;i<6;i++){for(int j=i+1;j<6;j++)if(Arrays.equals(BaseRules259.BUNKS[i],BaseRules259.BUNKS[j]))throw new AssertionError("duplicate berth");checks++;}
  for(int old=-5;old<=25;old++)for(int delta=-40;delta<=40;delta++){int v=BaseRules259.water(old,delta);if(v<0||v>16)throw new AssertionError("water");checks++;}
  for(int f=0;f<=100;f++)for(int s=0;s<=100;s++)for(int mask=0;mask<4;mask++){boolean wet=(mask&1)!=0,pump=(mask&2)!=0;int n=BaseRules259.flood(f,s,wet,pump);if(n<0||n>100||!wet&&n>f||wet&&s<50&&n<f||wet&&s>=50&&pump&&n>f)throw new AssertionError("compartment flood");checks++;}
  for(int i=0;i<=240;i++)for(int fuel=0;fuel<=16;fuel++){int use=BaseRules259.batteryFuel(i,fuel);if(use<0||use>fuel||use>0&&i+80>240)throw new AssertionError("fuel");checks++;}
  for(int i=0;i<Rooms255.DOORS.length;i++){double[] d=Rooms255.DOORS[i];int[] a=new int[Rooms255.DOORS.length];Arrays.fill(a,10);a[i]=0;if(Rooms255.through(d[0]*.57,d[1],a))throw new AssertionError("door closed "+i);checks++;}
  System.out.println("V2.5.9: "+checks+" berth, room, fuel, water and flooding rule checks passed.");
 }
}
