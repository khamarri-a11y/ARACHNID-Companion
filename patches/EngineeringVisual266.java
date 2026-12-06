package dev.arachnid;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.math.Vec3d;
import org.joml.Quaternionf;
final class EngineeringVisual266{
 static void segment(MatrixStack m,VertexConsumer b,int l,Vec3d a,Vec3d end,double radius,int color){
  Vec3d d=end.subtract(a);double len=d.length();if(len<.001)return;
  m.push();m.translate(a.x,a.y,a.z);m.multiply(new Quaternionf().rotationTo(0,1,0,(float)(d.x/len),(float)(d.y/len),(float)(d.z/len)));
  CabinVisual254.box(m,b,l,color,-radius,0,-radius,radius,len,radius);m.pop();
 }
 static void arm(MechEntity p,MatrixStack m,VertexConsumer b,int l){
  int[] a=p.oxygenView256().getIntArray("Arm266");if(a.length!=5)return;
  double f=a[3]>0?Math.max(0,Math.min(1,(20-a[3])/14d)):Math.max(0,Math.min(1,a[4]/10d));
  Vec3d root=new Vec3d(1.48,1.36,-2.2),rest=new Vec3d(1.48,.55,-2.65),target=new Vec3d(a[0]/1000d,a[1]/1000d,a[2]/1000d);
  if(root.squaredDistanceTo(target)>100)return;
  Vec3d tip=rest.lerp(target,f),elbow=root.lerp(tip,.47).add(0,.45*f,0);
  segment(m,b,l,root,elbow,.12,0x657562);segment(m,b,l,elbow,tip,.085,0xa3aaa0);
  CabinVisual254.box(m,b,l,0x526057,tip.x-.14,tip.y-.13,tip.z-.14,tip.x+.14,tip.y+.13,tip.z+.14);
 }
}
