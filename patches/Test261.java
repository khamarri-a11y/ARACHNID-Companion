package dev.arachnid;
import java.util.*;
public final class Test261{
 static void check(boolean b,String s){if(!b)throw new AssertionError(s);}
 static boolean route(double tx,double tz){
  double h=.04;int w=160,d=155;boolean[][] seen=new boolean[w][d];ArrayDeque<int[]> q=new ArrayDeque<>();
  int sx=(int)Math.round((-2.25+3)/h),sz=(int)Math.round((14.36-8.8)/h);seen[sx][sz]=true;q.add(new int[]{sx,sz});
  while(!q.isEmpty()){int[] a=q.remove();double x=a[0]*h-3,z=a[1]*h+8.8;if(Math.hypot(x-tx,z-tz)<.06)return true;
   for(int[] v:new int[][]{{1,0},{-1,0},{0,1},{0,-1}}){int X=a[0]+v[0],Z=a[1]+v[1];if(X<0||X>=w||Z<0||Z>=d||seen[X][Z]||!CabinLayout254.free(X*h-3,Z*h+8.8))continue;seen[X][Z]=true;q.add(new int[]{X,Z});}}
  return false;
 }
 public static void main(String[] args){
  int checks=0;
  String[] names={"KITCHEN","OBSERVATION","DRONE HANGAR","CREW BERTHS","SHOWER ROOM","EQUIPMENT ROOM"};
  double[][] positions={{-1.55,9.8},{1.48,9.24},{1.48,10.64},{-.95,12.92},{1.48,12.19},{1.48,13.76}};
  for(int i=0;i<names.length;i++){double x=positions[i][0],z=positions[i][1];
   check(CabinLayout254.free(x,z)&&route(x,z),"room route "+names[i]);
   check(names[i].equals(CabinLayout254.room(x,z)),"room identity "+names[i]);
   check(Deck260.floor(x,z)==3.30&&Deck260.upper(z),"upper floor "+names[i]);checks+=3;
  }
  for(double x=-2.6;x<=2.6;x+=.05)for(double z=-.6;z<=4.4;z+=.05){
   if(!CabinLayout254.free(x,z))continue;String room=CabinLayout254.room(x,z);check(!Arrays.asList(names).contains(room),"extension downstairs: "+room);checks++;
  }
  check("AIRLOCK".equals(CabinLayout254.room(2.25,1.74)),"lower pressure chamber");
  for(int i=12;i<15;i++){double[] a=Rooms255.DOORS[i];int[] doors=new int[Rooms255.DOORS.length];Arrays.fill(doors,10);check(Rooms255.through(a[0]*.57,a[1],doors),"door open");doors[i]=0;check(!Rooms255.through(a[0]*.57,a[1],doors),"door closed");checks+=2;}
  System.out.println("V2.6.1: "+(checks+1)+" relocated-room, floor separation, doorway and route checks passed.");
 }
}
