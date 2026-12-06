package dev.arachnid;
import java.util.*;
/** Shared accommodation geometry, bounded tank accounting and routing decisions. */
final class BaseRules259 {
 static final int WATER_CAP=16,FUEL_CAP=16,ROOMS=13;
 static final String[] NAMES={"COCKPIT","CREW WALKWAY","ENGINE ROOM","LIVING ROOM","CRAFTING ROOM","STORAGE ROOM","MEDICAL ROOM","KITCHEN","DRONE HANGAR","OBSERVATION","AIRLOCK","CREW BERTHS","EQUIPMENT ROOM"};
 // Existing living bunk plus five stacked berths in a port-side sleeping compartment.
 static final double[][] BUNKS={{1.45,1.91,1.17},{-2.92,1.62,2.83},{-2.92,2.08,2.83},{-2.92,2.54,2.83},{-1.88,1.62,2.83},{-1.88,2.08,2.83}};
 static final double[][] FURNITURE={{.93,1.45,1.52},{-2.31,1.61,.65},{2.25,1.45,.70}};
 static int room(String name){for(int i=0;i<NAMES.length;i++)if(NAMES[i].equals(name))return i;return 1;}
 static int clamp(int v,int cap){return Math.max(0,Math.min(cap,v));}
 static int firstFree(boolean[] occupied,int start,int end){for(int i=start;i<end&&i<occupied.length;i++)if(!occupied[i])return i;return -1;}
 static boolean bunkNear(int i,double x,double z){if(i<0||i>=BUNKS.length||!Double.isFinite(x)||!Double.isFinite(z))return false;if(i==0)return BunkRules258.near(x,z);return x<-2.08&&z>2.46&&z<4.40&&Math.abs(z-(BUNKS[i][2]+.6))<.9;}
 static int water(int old,int delta){return clamp(clamp(old,WATER_CAP)+Math.max(-WATER_CAP,Math.min(WATER_CAP,delta)),WATER_CAP);}
 static int flood(int current,int seal,boolean wet,boolean pump){int step=!wet?-2:seal<25?3:seal<50?1:pump?-3:0;return clamp(current+step,100);}
 static boolean canPump(int seal,int flood){return seal>=50&&flood>0;}
 static int batteryFuel(int reserve,int fuel){return fuel>0&&reserve<=160?1:0;}
 static double cruise(int level){return new double[]{.35,.55,.75,1}[clamp(level,3)];}
 static int targetRoom(double x,double z){return room(CabinLayout254.room(x,z));}
 static boolean safeRoute(boolean clear,boolean loaded,boolean ground){return clear&&loaded&&ground;}
}
