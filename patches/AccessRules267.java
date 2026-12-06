package dev.arachnid;
final class AccessRules267 {
 static final double INNER=2.25,PORTAL=2.63,PLATFORM=3.55,TIP=6.15,Z=1.74;
 static boolean exterior(double x,double z){return Double.isFinite(x)&&Double.isFinite(z)&&x>PORTAL&&z<8;}
 static boolean surface(double x,double z){
  if(!Double.isFinite(x)||!Double.isFinite(z))return false;
  return x>=INNER&&x<=PLATFORM&&Math.abs(z-Z)<=.25
    ||x>=3.05&&x<=PLATFORM&&z>=-.55&&z<=4.25
    ||x>=PLATFORM&&x<=TIP&&Math.abs(z-Z)<=.25;
 }
 static double floor(double x){return x<=PLATFORM?1.45:Math.max(.04,1.45-1.41*(x-PLATFORM)/(TIP-PLATFORM));}
 static double[] step(double x,double z,double dx,double dz){
  if(!surface(x,z)||!Double.isFinite(dx)||!Double.isFinite(dz))return new double[]{x,z};
  double n=Math.hypot(dx,dz);if(n>.055){dx*=.055/n;dz*=.055/n;}
  if(surface(x+dx,z))x+=dx;if(surface(x,z+dz))z+=dz;return new double[]{x,z};
 }
 static boolean portal(double x,double z){return x>=INNER&&x<=3.05&&Math.abs(z-Z)<=.25;}
 // SAT for an oriented hull rectangle vs an axis-aligned terrain rectangle.
 static boolean intersects(double cx,double cz,double hx,double hz,double angle,double bx,double bz,double ex,double ez){
  double c=Math.cos(angle),s=Math.sin(angle),x=bx-cx,z=bz-cz,ac=Math.abs(c),as=Math.abs(s);
  return Math.abs(x)<hx*ac+hz*as+ex&&Math.abs(z)<hx*as+hz*ac+ez
   &&Math.abs(x*c+z*s)<hx+ex*ac+ez*as&&Math.abs(-x*s+z*c)<hz+ex*as+ez*ac;
 }
}
