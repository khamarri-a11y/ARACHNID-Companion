package dev.arachnid;
public final class Test251 {
 public static void main(String[] args){
  int tests=0;
  if(CockpitLayout251.LABEL.length!=36||CockpitLayout251.COLOR.length!=36)throw new AssertionError("layout count");
  for(int i=0;i<36;i++){
   double x=CockpitLayout251.x(i),z=CockpitLayout251.z(i);
   if(CockpitLayout251.at(x,z)!=i)throw new AssertionError("centre "+i);
   for(int a=-4;a<=4;a++)for(int b=-4;b<=4;b++){
    double xx=x+a*CockpitLayout251.DX*.1,zz=z+b*CockpitLayout251.DZ*.09;
    if(CockpitLayout251.at(xx,zz)!=i)throw new AssertionError("region "+i);
    double dx=xx,dy=CockpitLayout251.Y-2.03,dz=zz+1.5,len=Math.sqrt(dx*dx+dy*dy+dz*dz);
    if(CockpitLayout251.ray(0,2.03,-1.5,dx/len,dy/len,dz/len)!=i)throw new AssertionError("ray "+i);tests+=2;
   }
   if(CockpitLayout251.at(x+CockpitLayout251.DX*.48,z)!=-1)throw new AssertionError("horizontal gap");
   if(CockpitLayout251.at(x,z+CockpitLayout251.DZ*.46)!=-1)throw new AssertionError("vertical gap");tests+=3;
  }
  for(int a=-256;a<=256;a++)for(boolean extra:new boolean[]{true,false}){if(CockpitLayout251.validInput(a,extra)!=(a>=0&&a<=3&&!extra))throw new AssertionError("input "+a);tests++;}
  for(double v:new double[]{Double.NaN,Double.POSITIVE_INFINITY,Double.NEGATIVE_INFINITY,-1e9,1e9}){if(CockpitLayout251.at(v,-1.5)!=-1||CockpitLayout251.at(0,v)!=-1)throw new AssertionError("invalid coords");tests+=2;}
  if(CockpitLayout251.ray(0,2.03,-1.5,0,1,0)!=-1||CockpitLayout251.ray(0,4,-1.5,0,-1,0)!=-1)throw new AssertionError("ray bounds");tests+=2;
  System.out.println("V2.5.1: "+tests+" cockpit button, raycast, gap and packet validation cases passed");
 }
}
