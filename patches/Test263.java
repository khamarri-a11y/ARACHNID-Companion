package dev.arachnid;
public final class Test263{
 static void check(boolean b,String s){if(!b)throw new AssertionError(s);}
 public static void main(String[] args){int n=0;
  for(int reserve=0;reserve<=240;reserve++)for(int cost=1;cost<=16;cost++){check(RepairRules263.backupAfter(reserve,cost)==(reserve>=cost?reserve-cost:reserve),"finite debit");n++;}
  for(int flags=0;flags<16;flags++){boolean k=(flags&1)!=0,m=(flags&2)!=0,w=(flags&4)!=0,s=(flags&8)!=0;double regen=RepairRules263.renewable(k,m,w,s);
   check(regen<20*BalanceRules262.drain(true,m,w),"renewable below drain");n++;}
  for(int i=0;i<8;i++){check(RepairRules263.canAdvance((i&1)!=0,(i&2)!=0,(i&4)!=0)==(i==7),"route gate");n++;}
  for(int i=0;i<=200;i++){check(RepairRules263.stale(i)==(i>=100),"stall");n++;}
  check(!RepairRules263.canPay(Double.NaN,1)&&!RepairRules263.canPay(10,Double.NaN)&&!RepairRules263.canPay(10,-1),"invalid payment");
  System.out.println("V2.6.3: "+(n+3)+" reliability rule checks passed.");
 }
}
