package dev.arachnid;
public final class Test256{
 public static void main(String[] args){
  int n=0;
  for(int crew=0;crew<=6;crew++)for(int integrity=0;integrity<=100;integrity++)for(int air=0;air<=1200;air+=10){
   int need=OxygenRules256.demand(crew,integrity);
   if(need!=crew*(integrity<50?2:1))throw new AssertionError("demand");
   if(OxygenRules256.consume(air,need)!=Math.max(0,air-need))throw new AssertionError("drain");
   if(OxygenRules256.fill(air,300)!=Math.min(1200,air+300))throw new AssertionError("fill");
   if(OxygenRules256.canSupply(air,crew,integrity,10)!=(crew>0&&integrity>0&&air>=need))throw new AssertionError("supply");
   if(OxygenRules256.canSupply(air,crew,integrity,0))throw new AssertionError("unpowered");
   n++;
  }
  for(int crew=1;crew<=6;crew++){int air=1200,time=0;while(OxygenRules256.canSupply(air,crew,100,100)){air=OxygenRules256.consume(air,crew);time++;}if(time!=1200/crew)throw new AssertionError("endurance");n++;}
  if(OxygenRules256.fill(Integer.MAX_VALUE,Integer.MAX_VALUE)!=1200||OxygenRules256.clamp(-1)!=0||OxygenRules256.canSupply(1200,1,100,Double.NaN))throw new AssertionError("bounds");
  System.out.println("V2.5.6: "+(n+3)+" oxygen capacity, demand, leak, refill, energy and endurance checks passed");
 }
}
