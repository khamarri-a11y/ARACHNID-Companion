package dev.arachnid;
public final class Test269{
 static void check(boolean b,String s){if(!b)throw new AssertionError(s);}
 public static void main(String[] args){
  int n=0;double[] a=new double[6];
  for(int mask=0;mask<64;mask++){for(int i=0;i<6;i++)a[i]=(mask&(1<<i))==0?Double.NaN:100+.1*i;double h=PhysicsRules268.support(a,100);check(Double.isFinite(h)==(Integer.bitCount(mask)>=3),"support contacts");n++;}
  check(PhysicsRules268.supportedDelta(100.1,-.3,100)==100-100.1,"ground stop");
  check(PhysicsRules268.supportedDelta(101,-.3,100)==-.3,"free fall");
  for(int level=0;level<16;level++)for(int existing=0;existing<16;existing++){int light=PhysicsRules268.light(0xa00000|(existing<<4),level);check(((light>>4)&15)==Math.max(level,existing)&&(light&0xf00000)==0xa00000,"lightmap");n++;}
  check(PhysicsRules268.room(-1.5,4,0)==7,"upper kitchen");check(PhysicsRules268.room(1.5,4,-.8)==9,"observation");check(PhysicsRules268.room(1.5,4,.7)==8,"drone hangar");check(PhysicsRules268.room(1.5,4,2)==13,"shower");check(PhysicsRules268.room(-1,4,3)==11,"berths");check(PhysicsRules268.room(1.5,4,4)==12,"equipment");check(PhysicsRules268.room(2.2,2,1.74)==10,"airlock");check(PhysicsRules268.room(4,2,1)==-1,"exterior");check(PhysicsRules268.room(0,1,0)==-1,"underbody");
  System.out.println("V2.6.9: "+(n+11)+" suspension, mask and lighting checks passed.");
 }
}
