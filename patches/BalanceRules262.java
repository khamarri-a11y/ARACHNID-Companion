package dev.arachnid;
final class BalanceRules262 {
 static final int COMBAT_LOCK=1200,WARNING=40,ALL=63;
 static final String[] ROOMS={"KITCHEN","DRONE HANGAR","OBSERVATION","CREW BERTHS","SHOWER ROOM","EQUIPMENT ROOM"};
 static final int[] IRON={16,24,16,24,12,24},COPPER={8,8,8,4,12,4};
 static int room(String name){for(int i=0;i<ROOMS.length;i++)if(ROOMS[i].equals(name))return i;return -1;}
 static boolean unlocked(int mask,int room){return room<0||room<6&&(mask&(1<<room))!=0;}
 static int doorRoom(int door){return switch(door){case 9->3;case 10->4;case 11->5;case 12->0;case 13->2;case 14->1;default->-1;};}
 static int loadMask(boolean present,int mask){return present?mask&ALL:ALL;}
 static double movement(int destroyed){return Math.max(0,1-Math.max(0,destroyed)*.25);}
 static double drain(boolean powered,boolean moving,boolean wet){return !powered?0:moving?(wet?.20:.10):.025;}
 static boolean heat(double current,double added,double cap){return Double.isFinite(current)&&Double.isFinite(added)&&added>=0&&current+added<=cap;}
 static float turn(float delta,float max){return Math.max(-max,Math.min(max,delta));}
 static boolean range(double squared){return Double.isFinite(squared)&&squared>=16;}
 static boolean safeSleep(int combat,int damageLock,boolean safe){return combat<=0&&damageLock<=0&&safe;}
}
