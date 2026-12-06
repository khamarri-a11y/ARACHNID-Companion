package dev.arachnid;
final class RepairRules263 {
 static final int DOOR_COST=2,WARNING_TIMEOUT=600;
 static int backupAfter(int reserve,int cost){return cost>0&&reserve>=cost?reserve-cost:reserve;}
 static boolean canPay(double balance,double cost){return Double.isFinite(balance)&&Double.isFinite(cost)&&cost>=0&&balance>=cost;}
 static double renewable(boolean kinetic,boolean moving,boolean wet,boolean sky){return (kinetic&&moving?(wet?1:.5):0)+(sky?.15:0);}
 static double fuelValue(int base,boolean processor,boolean generator){return base*(processor?1.25:1)*(generator?1.4:1);}
 static boolean canAdvance(boolean loaded,boolean clear,boolean supported){return loaded&&clear&&supported;}
 static boolean stale(int age){return age>=100;}
}
