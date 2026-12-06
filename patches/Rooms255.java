package dev.arachnid;
/** Rear extension and six powered-compartment door locations, in cabin-local units. */
final class Rooms255 {
 static final double REAR=4.62;
 // sign, doorway centre z, half opening
 static final double[][] DOORS={{-1,1.74,.42},{1,1.74,.42},{-1,3.45,.43},{1,2.94,.40},{1,4.08,.40}};
 static final double[][] WALLS={
 {-1.65,2.38,-.56,2.46},{.56,2.38,1.65,2.46},
 {-.61,2.46,-.53,3.02},{-.61,3.88,-.53,4.62},
 {.53,2.46,.61,2.54},{.53,3.34,.61,3.68},{.53,4.48,.61,4.62},
 {.61,3.48,1.65,3.56}
 };
 static final String[] STATIONS={"Crafting table","Smithing table","Stonecutter","Loom","Cartography table","Grindstone","Anvil","Enchanting table","Brewing stand","Furnace","Blast furnace","Smoker","Campfire cooker"};
 static boolean free(double x,double z){for(double[] a:WALLS)if(x+.22>a[0]&&x-.22<a[2]&&z+.22>a[1]&&z-.22<a[3])return false;return true;}
 static boolean through(double x,double z,int[] opening){for(int i=0;i<DOORS.length;i++){double[] a=DOORS[i];if(Math.abs(x-a[0]*.57)<.30&&Math.abs(z-a[1])<a[2]+.22&&opening[i]<8)return false;}return true;}
 static boolean near(double x,double z,int i){double[] a=DOORS[i];return Math.abs(x-a[0]*.57)<.70&&Math.abs(z-a[1])<a[2]+.30;}
 static String room(double x,double z){if(z>2.46&&x<-.65)return "CRAFTING ROOM";if(z>2.46&&x>.65)return z<3.48?"STORAGE ROOM":"MEDICAL ROOM";return null;}
 static int station(double x,double y,double z,double dx,double dy,double dz){
  if(dx>=-.001)return -1;double t=(-1.61-x)/dx;if(t<0||t>1.65)return -1;double yy=y+dy*t,zz=z+dz*t;
  int row=(int)Math.floor((yy-1.68)/.40),col=(int)Math.floor((zz-2.50)/.29);
  if(yy<1.68||zz<2.50||row<0||row>1||col<0||col>=7)return -1;
  int i=row*7+col;return i<STATIONS.length?i:-1;
 }
}
