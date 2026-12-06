package dev.arachnid;

/** Aircraft console geometry in unscaled chassis coordinates. Shared by server and renderer. */
final class JetLayout253 {
 record V(double x,double y,double z){
  V add(V b){return new V(x+b.x,y+b.y,z+b.z);}
  V sub(V b){return new V(x-b.x,y-b.y,z-b.z);}
  V mul(double k){return new V(x*k,y*k,z*k);}
  double dot(V b){return x*b.x+y*b.y+z*b.z;}
  boolean finite(){return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z);}
  V unit(){return mul(1/Math.sqrt(dot(this)));}
 }
 static final double REACH=1.65;
 static final class Panel {
  final String name;final V origin,u,n,v;final float pitch,roll;final int cols,rows;final double dx,dz;final int[] controls;
  Panel(String name,double x,double y,double z,float pitch,float roll,int cols,int rows,double dx,double dz,int... ids){
   this.name=name;origin=new V(x,y,z);this.pitch=pitch;this.roll=roll;this.cols=cols;this.rows=rows;this.dx=dx;this.dz=dz;controls=ids;
   double a=Math.toRadians(pitch),b=Math.toRadians(roll),c=Math.cos(a),s=Math.sin(a),C=Math.cos(b),S=Math.sin(b);
   // Rz(roll)*Rx(pitch), identical to the renderer's matrix order.
   u=new V(C,S,0);n=new V(-S*c,C*c,s);v=new V(S*s,-C*s,c);
  }
  V world(double x,double y,double z){return origin.add(u.mul(x)).add(n.mul(y)).add(v.mul(z));}
  V local(V p){V q=p.sub(origin);return direction(q);}
  V direction(V p){return new V(p.dot(u),p.dot(n),p.dot(v));}
  double x(int slot){return (slot%cols-(cols-1)*.5)*dx;}
  double z(int slot){return (slot/cols-(rows-1)*.5)*dz;}
  double width(){return cols*dx*.5+.025;}
  double depth(){return rows*dz*.5+.025;}
 }
 static final Panel[] PANELS={
  new Panel("FRONT / WEAPONS",0,1.83,-2.05,24,0,6,2,.16,.13,0,1,2,3,4,5,-1,-1,18,-1,-1,-1),
  new Panel("LEFT / MOVEMENT",-.64,1.73,-1.48,0,-20,2,4,.165,.15,12,13,15,16,17,26,23,-1),
  new Panel("RIGHT / COMBAT",.64,1.73,-1.48,0,20,2,5,.165,.136,6,7,8,14,35,9,10,11,33,34),
  new Panel("OVERHEAD / SUPPORT",0,2.56,-1.62,180,0,3,1,.205,.17,19,20,27),
  new Panel("REAR LEFT / UTILITY",-.64,2.09,-.97,-90,-12,2,2,.17,.15,21,22,24,25),
  new Panel("REAR RIGHT / SERVICE",.64,2.09,-.97,-90,12,2,2,.17,.15,28,30,31,32),
  new Panel("EMERGENCY",0,1.53,-1.75,10,0,1,1,.23,.16,29)
 };
 static double slab(V p,V d,double x0,double y0,double z0,double x1,double y1,double z1){
  return LeverLayout252.intersect(p.x,p.y,p.z,d.x,d.y,d.z,x0,y0,z0,x1,y1,z1);
 }
 static double height(int id){return LeverLayout252.lever(id)?.105:.034;}
 static int hit(double x,double y,double z,double dx,double dy,double dz){
  V eye=new V(x,y,z),dir=new V(dx,dy,dz);
  if(!eye.finite()||!dir.finite()||Math.abs(dir.dot(dir)-1)>.005)return -1;
  double nearest=Double.POSITIVE_INFINITY;int selected=-1;
  for(Panel p:PANELS){
   V o=p.local(eye),d=p.direction(dir);
   // Solid panel backing occludes other controls, including when viewed from behind.
   double base=slab(o,d,-p.width(),-.095,-p.depth(),p.width(),0,p.depth());
   if(base<nearest){nearest=base;selected=-1;}
   if(d.y>=-.001||o.y<0)continue;
   for(int j=0;j<p.controls.length;j++){
    int id=p.controls[j];if(id<0)continue;double cx=p.x(j),cz=p.z(j),hw=p.dx*.42,hz=p.dz*.39;
    double t=slab(o,d,cx-hw,0,cz-hz,cx+hw,height(id),cz+hz);
    if(t<nearest){nearest=t;selected=id;}
   }
  }return selected;
 }
 static boolean blocked(V eye,V dir){
  if(!eye.finite()||!dir.finite())return true;
  for(Panel p:PANELS){V o=p.local(eye),d=p.direction(dir);
   if(Double.isFinite(slab(o,d,-p.width(),-.095,-p.depth(),p.width(),.105,p.depth())))return true;
  }
  return false;
 }
 static boolean fireArc(V eye,V dir){
  // Direct mouse fire only through the forward windshield, never into the surrounding controls.
  return dir.finite()&&dir.z<-.30&&Math.abs(dir.x)<-dir.z*1.45&&dir.y>-.82&&!blocked(eye,dir);
 }
}
