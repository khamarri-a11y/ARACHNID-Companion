package dev.arachnid;
/** Upper accommodation deck. Virtual z preserves the existing two-coordinate network protocol. */
final class Deck260 {
 static final double OFFSET=10,FLOOR=3.30,ROOF=4.98,STAIR_START=2.20,STAIR_END=4.36;
 static boolean upper(double z){return z>=OFFSET;}
 static double physicalZ(double z){return upper(z)?z-OFFSET:z;}
 static boolean stair(double x,double z){return !upper(z)&&x>=-2.62&&x<=-1.88&&z>=STAIR_START&&z<=STAIR_END+.001;}
 static final double[][] WALLS={{-.59,1.38,-.53,2.46},{-.59,3.38,-.53,4.62},{.53,1.38,.59,1.76},{.53,2.62,.59,3.30},{.53,4.22,.59,4.62},{.59,2.88,2.85,2.96}};
 static boolean freeUpper(double x,double z){
  if(!Double.isFinite(x)||!Double.isFinite(z)||Math.abs(x)>2.62||z<1.60||z>4.40)return false;
  if(x< -1.65&&z<4.10)return false; // open stairwell
  if(x< -1.10&&z<4.12)return false; // bunk frames
  if(x>2.10)return false; // cabinets
  for(double[] a:WALLS)if(x+.22>a[0]&&x-.22<a[2]&&z+.22>a[1]&&z-.22<a[3])return false;
  return true;
 }
 static boolean bounds(double x,double z){return upper(z)?freeUpper(x,physicalZ(z)):stair(x,z);}
 static double floor(double x,double z){
  if(upper(z))return FLOOR;
  if(stair(x,z))return 1.45+(FLOOR-1.45)*Math.min(1,Math.max(0,(z-STAIR_START)/(STAIR_END-STAIR_START)));
  return SideRooms257.floor(x,z);
 }
 static String room(double x,double z){
  if(stair(x,z))return "STAIRCASE";
  if(!upper(z))return null;
  double a=physicalZ(z);
  if(x<-.55)return "CREW BERTHS";
  if(x>.65)return a<2.92?"SHOWER ROOM":"EQUIPMENT ROOM";
  return "UPPER WALKWAY";
 }
 static double[] step(double x,double z,double dx,double dz){
  if(!Double.isFinite(dx)||!Double.isFinite(dz))return new double[]{x,z};
  if(upper(z)){
   double a=physicalZ(z);
   // Descend by walking forward from the marked stair landing.
   if(x>=-2.62&&x<=-1.88&&a<=4.38&&dz<0&&a+dz<4.30)return new double[]{x,Math.min(STAIR_END,STAIR_END+dz)};
   double X=x,Z=a;
   if(freeUpper(x+dx,a))X+=dx;if(freeUpper(X,a+dz))Z+=dz;
   return new double[]{X,Z+OFFSET};
  }
  if(stair(x,z)){
   if(z+dz>=STAIR_END)return new double[]{x,OFFSET+STAIR_END};
   if(z+dz<STAIR_START)return new double[]{x,Math.max(2.15,z+dz)};
   double X= Math.max(-2.62,Math.min(-1.88,x+dx));
   return new double[]{X,z+dz};
  }
  return null;
 }
 static boolean bunkNear(int i,double x,double z){
  if(i==0)return !upper(z)&&BunkRules258.near(x,z);
  return upper(z)&&x<-.55&&x>=-1.11&&Math.abs(physicalZ(z)-(BaseRules259.BUNKS[i][2]+.6))<.85;
 }
}
