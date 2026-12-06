package dev.arachnid;
public final class Test258 {
 public static void main(String[] args){
  int n=0;
  for(int mask=0;mask<32;mask++){boolean a=(mask&1)!=0,b=(mask&2)!=0,c=(mask&4)!=0,d=(mask&8)!=0,e=(mask&16)!=0;
   if(BunkRules258.canSleep(a,b,c,d,e)!=(a&&b&&c&&!d&&e))throw new AssertionError("occupancy");n++;}
  for(int mask=0;mask<16;mask++){boolean a=(mask&1)!=0,b=(mask&2)!=0,c=(mask&4)!=0,d=(mask&8)!=0;
   if(BunkRules258.canRemain(a,b,c,d)!=(a&&b&&c&&!d))throw new AssertionError("wake");n++;}
  for(double z=1.45;z<=2.10;z+=.05){if(!CabinLayout254.free(.95,z)||!BunkRules258.near(.95,z))throw new AssertionError("bunk access");n++;}
  if(BunkRules258.near(0,0)||BunkRules258.near(Double.NaN,1.8)||BunkRules258.near(1.4,4))throw new AssertionError("invalid location");
  System.out.println("V2.5.8: "+(n+3)+" bunk access, occupancy and safe-wake rule checks passed.");
 }
}
