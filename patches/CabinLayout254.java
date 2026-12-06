package dev.arachnid;
/** Shared walkable cabin floor plan. Coordinates are in 1.5-block chassis units. */
final class CabinLayout254 {
 static final double FLOOR=1.45,ROOF=3.08,WIDTH=1.65,FRONT=-2.28,REAR=2.38,R=.22;
 static final double[][] SEATS={{0,.94,-1.50},{-.92,1.45,-.22},{.92,1.45,-.22},{0,1.45,.89},{-.92,1.45,.72},{.92,1.45,.72}};
 static final double[][] ACCESS={{0,-1.30},{-1.10,-.22},{1.10,-.22},{0,.89},{-1.10,.72},{1.10,.72}};
 // Walls and solid furniture; doors are clear gaps in the two room walls.
 static final double[][] WALLS={
 {-1.65,1.07,-.56,1.16},{.56,1.07,1.65,1.16},
 {-.61,1.16,-.53,1.32},{-.61,2.16,-.53,2.38},
 {.53,1.16,.61,1.32},{.53,2.16,.61,2.38},
 {-1.65,1.39,-1.34,2.30},{1.34,1.40,1.65,2.30}
 };
 static boolean free(double x,double z){
  if(!Double.isFinite(x)||!Double.isFinite(z)||Math.abs(x)>WIDTH-R||z<FRONT+R||z>REAR-R)return false;
  if(z<-.90&&Math.abs(x)>.39)return false;
  if(z<-1.69)return false;
  for(double[] a:WALLS)if(x+R>a[0]&&x-R<a[2]&&z+R>a[1]&&z-R<a[3])return false;
  return true;
 }
 static double[] step(double x,double z,double dx,double dz){
  if(!free(x,z)||!Double.isFinite(dx)||!Double.isFinite(dz))return new double[]{x,z};
  double len=Math.hypot(dx,dz);if(len>.055){dx*=.055/len;dz*=.055/len;}
  if(free(x+dx,z))x+=dx;if(free(x,z+dz))z+=dz;return new double[]{x,z};
 }
 static String room(double x,double z){return z<-.90?"COCKPIT":z>1.22&&x<-.65?"ENGINE ROOM":z>1.22&&x>.65?"LIVING ROOM":"CREW WALKWAY";}
 static int nearby(double x,double z){int best=-1;double d=.46*.46;for(int i=0;i<ACCESS.length;i++){double a=x-ACCESS[i][0],b=z-ACCESS[i][1],n=a*a+b*b;if(n<d){d=n;best=i;}}return best;}
}
