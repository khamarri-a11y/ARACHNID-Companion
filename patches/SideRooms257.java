package dev.arachnid;
/** Side compartments fit inside the existing conservative chassis envelope. */
final class SideRooms257 {
 static final double OUTER=2.85,FRONT=-.85,REAR=2.42;
 static final double[][] WALLS={
 {-1.71,-.85,-1.65,-.55},{-1.71,.35,-1.65,2.42},
 {1.65,-.85,1.71,-.55},{1.65,.35,1.71,2.42},
 {-2.85,1.02,-2.61,1.10},{-1.89,1.02,-1.65,1.10},
 {1.65,1.02,1.89,1.10},{2.61,1.02,2.85,1.10},
 {-2.85,-.80,-2.62,.82},{-2.85,1.22,-2.62,2.32}
 };
 // x, z, half-width, axis (0 slides along z; 1 slides along x)
 static final double[][] DOORS={{-1.68,-.10,.45,0},{1.68,-.10,.45,0},{-2.25,1.06,.36,1},{2.25,1.06,.36,1}};
 static boolean free(double x,double z){
  if(Math.abs(x)>1.43){
   if(Math.abs(x)>OUTER-.22||z<FRONT+.22||z>REAR-.22)return false;
  }
  for(double[] a:WALLS)if(x+.22>a[0]&&x-.22<a[2]&&z+.22>a[1]&&z-.22<a[3])return false;
  return true;
 }
 static boolean bounds(double x,double z){return Math.abs(x)<=1.43||Math.abs(x)<=OUTER-.22&&z>=FRONT+.22&&z<=REAR-.22;}
 static String room(double x,double z){if(Math.abs(x)<1.89)return null;return x<0?(z<1.06?"KITCHEN":"DRONE HANGAR"):(z<1.06?"OBSERVATION":"AIRLOCK");}
 static double floor(double x,double z){if(x<-1.85&&z<1.02)return 1.45+Math.min(.16,Math.max(0,Math.floor((-x-1.85)/.15)*.08));return 1.45;}
 static int nearestDoor(double x,double z){int nearest=-1;double min=.75;for(int i=0;i<DOORS.length;i++){double[] a=DOORS[i];double d=Math.hypot(x-a[0],z-a[1]);if(d<min){min=d;nearest=i+5;}}return nearest;}
}
