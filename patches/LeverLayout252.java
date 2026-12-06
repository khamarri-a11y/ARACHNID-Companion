package dev.arachnid;

/** Physical switch classification and shared ray intersection for raised lever handles. */
final class LeverLayout252 {
 static boolean lever(int i){return switch(i){case 6,7,8,12,13,14,15,16,17,26,35->true;default->false;};}
 static final double BASE=1.74, TOP=1.845;
 // A lever's complete swept volume remains inside its own console cell.
 static double intersect(double x,double y,double z,double dx,double dy,double dz,double minX,double minY,double minZ,double maxX,double maxY,double maxZ){
  double lo=0,hi=1.65;
  double[] p={x,y,z},d={dx,dy,dz},mn={minX,minY,minZ},mx={maxX,maxY,maxZ};
  for(int k=0;k<3;k++){
   if(!Double.isFinite(p[k])||!Double.isFinite(d[k]))return Double.POSITIVE_INFINITY;
   if(Math.abs(d[k])<1e-9){if(p[k]<mn[k]||p[k]>mx[k])return Double.POSITIVE_INFINITY;continue;}
   double a=(mn[k]-p[k])/d[k],b=(mx[k]-p[k])/d[k];lo=Math.max(lo,Math.min(a,b));hi=Math.min(hi,Math.max(a,b));if(lo>hi)return Double.POSITIVE_INFINITY;
  }
  return lo;
 }
 static int hit(double x,double y,double z,double dx,double dy,double dz){
  if(!Double.isFinite(dy)||dy>=-.001)return -1;
  int selected=CockpitLayout251.ray(x,y,z,dx,dy,dz);
  double best=selected<0?Double.POSITIVE_INFINITY:(BASE-y)/dy;
  for(int i=0;i<CockpitLayout251.COUNT;i++)if(lever(i)){
   double cx=CockpitLayout251.x(i),cz=CockpitLayout251.z(i);
   double t=intersect(x,y,z,dx,dy,dz,cx-.041,BASE,cz-.045,cx+.041,TOP,cz+.045);
   if(t<best){best=t;selected=i;}
  }
  return selected;
 }
}
