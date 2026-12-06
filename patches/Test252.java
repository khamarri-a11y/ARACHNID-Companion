package dev.arachnid;
public final class Test252 {
 public static void main(String[] args){
  int cases=0,levers=0;
  for(int i=0;i<CockpitLayout251.COUNT;i++){
   if(LeverLayout252.lever(i))levers++;
   double x=CockpitLayout251.x(i),z=CockpitLayout251.z(i);
   for(int a=-3;a<=3;a++)for(int b=-3;b<=3;b++){
    if(LeverLayout252.hit(x+a*.009,2.1,z+b*.009,0,-1,0)!=i)throw new AssertionError("vertical hit "+i);cases++;
   }
   if(LeverLayout252.lever(i))for(int a=-3;a<=3;a++)for(int b=-3;b<=3;b++){
    double x0=x+a*.015,z0=z+b*.015;
    double dx=x-x0,dy=1.83-2.05,dz=z-z0,len=Math.sqrt(dx*dx+dy*dy+dz*dz);
    if(LeverLayout252.hit(x0,2.05,z0,dx/len,dy/len,dz/len)!=i)throw new AssertionError("raised handle "+i);cases++;
   }
  }
  if(levers!=11)throw new AssertionError("lever count");cases++;
  for(double bad:new double[]{Double.NaN,Double.POSITIVE_INFINITY,Double.NEGATIVE_INFINITY}){
   if(LeverLayout252.hit(bad,2.1,-1.5,0,-1,0)!=-1||LeverLayout252.hit(0,2.1,-1.5,bad,-1,0)!=-1)throw new AssertionError("invalid ray");cases+=2;
  }
  if(LeverLayout252.hit(0,4,-1.5,0,-1,0)!=-1||LeverLayout252.hit(0,2,-1.5,0,1,0)!=-1)throw new AssertionError("reach");cases+=2;
  System.out.println("V2.5.2: "+cases+" lever classification, raised hit volume and reach checks passed");
 }
}
