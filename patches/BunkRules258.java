package dev.arachnid;
/** Mobile bunk occupancy and wake rules. Movement speed is intentionally not a sleep gate. */
final class BunkRules258 {
 static final double X=1.45,Z=1.85,Y=1.91;
 static boolean canSleep(boolean aboard,boolean authorized,boolean livingRoom,boolean occupied,boolean safe){
  return aboard&&authorized&&livingRoom&&!occupied&&safe;
 }
 static boolean canRemain(boolean aboard,boolean authorized,boolean safe,boolean hurt){return aboard&&authorized&&safe&&!hurt;}
 static boolean near(double x,double z){return Double.isFinite(x)&&Double.isFinite(z)&&x>.65&&z>1.22&&z<2.38&&Math.hypot(x-X,z-Z)<.8;}
}
