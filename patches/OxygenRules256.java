package dev.arachnid;
/** Oxygen is measured in crew-seconds. Finite capacity and atomic resource accounting. */
final class OxygenRules256 {
 static final int CAPACITY=1200,CANISTER=300,REFILL=12;
 static int clamp(int air){return Math.max(0,Math.min(CAPACITY,air));}
 static int demand(int crew,int integrity){return Math.max(0,Math.min(6,crew))*(integrity<50?2:1);}
 static double power(int crew){return 2+.5*Math.max(0,Math.min(6,crew));}
 static int consume(int air,int demand){return Math.max(0,clamp(air)-Math.max(0,demand));}
 static int fill(int air,int quantity){return (int)Math.min(CAPACITY,(long)clamp(air)+Math.max(0,quantity));}
 static boolean canSupply(int air,int crew,int integrity,double energy){return crew>0&&integrity>0&&clamp(air)>=demand(crew,integrity)&&Double.isFinite(energy)&&energy>=power(crew);}
}
