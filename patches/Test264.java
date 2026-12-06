package dev.arachnid;
public final class Test264{
 public static void main(String[] args){
  int checks=0;
  for(double x=-2.25;x<=.01;x+=.025){
   if(!CabinLayout254.free(x,14.36))throw new AssertionError("blocked stair landing "+x);
   if(BalanceRules262.room(CabinLayout254.room(x,14.36))>=0)throw new AssertionError("locked public landing "+x);
   checks+=2;
  }
  if(!BalanceRules262.unlocked(0,BalanceRules262.room("UPPER WALKWAY")))throw new AssertionError("public corridor");
  System.out.println("V2.6.4: "+(checks+1)+" public landing and room progression checks passed.");
 }
}
