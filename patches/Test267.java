package dev.arachnid;
public final class Test267{
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 public static void main(String[] args){
  double x=AccessRules267.TIP,z=AccessRules267.Z;int n=0;
  double last=AccessRules267.floor(x);
  while(x>AccessRules267.INNER+.06&&n<100){double[] q=AccessRules267.step(x,z,-.055,0);check(q[0]<x&&q[1]==z,"ramp traversal");check(AccessRules267.floor(q[0])>=last,"ascending ramp");last=AccessRules267.floor(q[0]);x=q[0];n++;}
  check(x<2.4&&n<100,"reach airlock");
  x=3.3;z=1.74;for(int i=0;i<30;i++){double[] q=AccessRules267.step(x,z,0,.055);z=q[1];}check(z>3&&z<4.25,"walkway");
  check(!AccessRules267.surface(4,3)&&!AccessRules267.surface(6.2,1.74)&&!AccessRules267.surface(Double.NaN,1.74),"guardrails");
  for(int i=0;i<360;i++){double angle=Math.toRadians(i);check(AccessRules267.intersects(0,0,2,1,angle,0,0,.1,.1),"center inside");check(!AccessRules267.intersects(0,0,2,1,angle,20,20,.5,.5),"far outside");n+=2;}
  check(!AccessRules267.intersects(0,0,2,1,Math.PI/4,2,2,.1,.1),"corner rejected");
  System.out.println("V2.6.7: "+n+" ramp and sectional clearance checks passed.");
 }
}
