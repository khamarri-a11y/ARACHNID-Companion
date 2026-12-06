package dev.arachnid;
public final class Test253 {
 public static void main(String[] args){
  int count=0;boolean[] seen=new boolean[36];int levers=0;
  for(var panel:JetLayout253.PANELS){
   if(panel.controls.length!=panel.rows*panel.cols)throw new AssertionError("panel shape");
   if(Math.abs(panel.u.dot(panel.n))>1e-9||Math.abs(panel.u.dot(panel.v))>1e-9||Math.abs(panel.n.dot(panel.v))>1e-9)throw new AssertionError("basis");
   for(int j=0;j<panel.controls.length;j++){
    int id=panel.controls[j];if(id<0)continue;
    if(id>=36||seen[id])throw new AssertionError("duplicate "+id);seen[id]=true;levers+=LeverLayout252.lever(id)?1:0;
    double h=LeverLayout252.lever(id)?.065:.020;
    for(double y:new double[]{1.85,1.97,2.02,2.07}){
     var eye=new JetLayout253.V(0,y,-1.5);
     var target=panel.world(panel.x(j),h,panel.z(j));var d=target.sub(eye).unit();
     if(JetLayout253.hit(eye.x(),eye.y(),eye.z(),d.x(),d.y(),d.z())!=id)throw new AssertionError("pilot reach "+id+" at "+y);
     if(JetLayout253.fireArc(eye,d))throw new AssertionError("unsafe console firing "+id);
     count+=2;
    }
    for(int a=-2;a<=2;a++)for(int b=-2;b<=2;b++){
     var target=panel.world(panel.x(j)+a*.009,h,panel.z(j)+b*.009);
     var eye=target.add(panel.n.mul(.28));var d=panel.n.mul(-1);
     if(JetLayout253.hit(eye.x(),eye.y(),eye.z(),d.x(),d.y(),d.z())!=id)throw new AssertionError("face hit "+id);
     count++;
     var local=panel.local(target);
     if(Math.abs(local.y()-h)>1e-9)throw new AssertionError("transform");
     count++;
    }
   }
  }
  for(int i=0;i<36;i++){if(!seen[i])throw new AssertionError("missing "+i);count++;}
  if(levers!=11)throw new AssertionError("lever count");
  var eye=new JetLayout253.V(0,2.02,-1.5);
  if(!JetLayout253.fireArc(eye,new JetLayout253.V(0,0,-1)))throw new AssertionError("forward firing");
  for(var d:new JetLayout253.V[]{new JetLayout253.V(0,1,0),new JetLayout253.V(0,-1,0),new JetLayout253.V(0,0,1),new JetLayout253.V(1,0,0),new JetLayout253.V(-1,0,0)}){if(JetLayout253.fireArc(eye,d))throw new AssertionError("interior arc");count++;}
  for(double x:new double[]{Double.NaN,Double.POSITIVE_INFINITY,Double.NEGATIVE_INFINITY}){
   if(JetLayout253.hit(x,2,-1.5,0,0,-1)!=-1||JetLayout253.hit(0,2,-1.5,x,0,-1)!=-1)throw new AssertionError("invalid");count+=2;}
  if(JetLayout253.hit(0,20,-1.5,0,-1,0)!=-1||JetLayout253.hit(0,2.02,-1.5,0,0,0)!=-1)throw new AssertionError("range/direction");
  System.out.println("V2.5.3: "+(count+4)+" shared cockpit layout, reach, transform and fire-arc checks passed");
 }
}
