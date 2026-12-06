package dev.arachnid;
public final class Test262{
 static void check(boolean b,String s){if(!b)throw new AssertionError(s);}
 public static void main(String[] args){
  int n=0;
  for(int mask=0;mask<=63;mask++)for(int i=-1;i<6;i++){check(BalanceRules262.unlocked(mask,i)==(i<0||(mask&(1<<i))!=0),"room");n++;}
  for(int i=0;i<6;i++){check(BalanceRules262.IRON[i]>0&&BalanceRules262.COPPER[i]>0,"build cost");n++;}
  for(int i=9;i<15;i++){int r=BalanceRules262.doorRoom(i);check(r>=0&&r<6&&!BalanceRules262.unlocked(0,r)&&BalanceRules262.unlocked(63,r),"door");n++;}
  check(BalanceRules262.loadMask(false,0)==63&&BalanceRules262.loadMask(true,0)==0&&BalanceRules262.loadMask(true,127)==63,"migration");n++;
  for(int i=0;i<=6;i++){check(BalanceRules262.movement(i)==Math.max(0,1-.25*i),"legs");n++;}
  for(int i=0;i<8;i++){boolean on=(i&1)!=0,moving=(i&2)!=0,wet=(i&4)!=0;check(Math.abs(BalanceRules262.drain(on,moving,wet)*20-(on?(moving?(wet?4:2):.5):0))<1e-8,"drain");n++;}
  for(int i=0;i<=125;i++)for(int j=0;j<=20;j++)for(int cap:new int[]{100,125}){check(BalanceRules262.heat(i,j,cap)==(i+j<=cap),"heat");n++;}
  for(int i=-360;i<=360;i++){check(Math.abs(BalanceRules262.turn(i,4.5f))<=4.5f,"turn");n++;}
  for(int i=0;i<=64;i++){check(BalanceRules262.range(i)==(i>=16),"muzzle");n++;}
  for(int i=0;i<8;i++){check(BalanceRules262.safeSleep((i&1)!=0?100:0,(i&2)!=0?1200:0,(i&4)!=0)==(i==4),"sleep");n++;}
  check(BalanceRules262.WARNING==40&&BalanceRules262.COMBAT_LOCK==1200,"timings");
  System.out.println("V2.6.2: "+(n+1)+" balance, room migration, heat, mobility, energy and combat timing checks passed.");
 }
}
