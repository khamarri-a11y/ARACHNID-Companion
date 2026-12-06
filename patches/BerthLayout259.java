package dev.arachnid;
import java.util.*;
/** Aft side extensions and shower/equipment access. All coordinates are local to the hull. */
final class BerthLayout259 {
 static boolean bounds(double x,double z){return z>=2.42-.22&&z<=4.62-.22&&((x>=-3.15+.22&&x<=-1.43)||(x>=1.43&&x<=2.85-.22));}
 static boolean free(double x,double z){
  if(z<2.20)return true;
  // The left hangar connects to a berth aisle through its aft bulkhead.
  if(z>=2.42-.22&&z<=2.42+.22&&x<-1.65&&Math.abs(x+2.25)>.24)return false;
  // Solid side walls, except the equipment-room doorway on starboard.
  if(z>=2.42&&x>1.43&&x<1.93&&Math.abs(z-2.94)>.24)return false;
  if(z>=2.42&&x<-1.43&&x>-1.93)return false;
  // Occupied bunk frames; aisle is between two columns.
  if(z>=2.83-.22&&z<=4.04+.22&&x<-1.65&&(x< -2.92+.23+.22||x> -1.88-.23-.22))return false;
  return true;
 }
 static String room(double x,double z){if(z>2.48&&x<-1.93)return "CREW BERTHS";if(z>2.48&&x>1.93)return "EQUIPMENT ROOM";return null;}
}
