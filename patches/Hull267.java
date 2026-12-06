package dev.arachnid;
import net.minecraft.util.math.*;
import net.minecraft.util.shape.VoxelShape;
final class Hull267 {
 // Core shell, rear core, side compartments, stair tower, upper deck, roof weapons.
 static final double[][] SECTIONS={{-1.71,1.30,-2.34,1.71,3.18,2.44},{-1.71,1.30,2.44,1.71,3.18,4.68},{-2.91,1.30,-.91,-1.71,3.18,2.48},{1.71,1.30,-.91,2.91,3.18,2.48},{-2.91,1.30,2.42,-1.65,3.30,4.68},{-2.91,3.18,-1.38,2.91,5.08,4.68},{-1.8,5.08,-1.7,1.8,6.15,4.55}};
 static boolean clear(MechEntity m,Vec3d at,float yaw){
  double angle=Math.toRadians(yaw-180),c=Math.cos(angle),s=Math.sin(angle);
  for(double[] a:SECTIONS){
   double x=(a[0]+a[3])*.75,z=(a[2]+a[5])*.75,hx=(a[3]-a[0])*.75,hz=(a[5]-a[2])*.75;
   double cx=at.x+x*c-z*s,cz=at.z+x*s+z*c,ex=hx*Math.abs(c)+hz*Math.abs(s),ez=hx*Math.abs(s)+hz*Math.abs(c);
   Box b=new Box(cx-ex,at.y+a[1]*1.5+.01,cz-ez,cx+ex,at.y+a[4]*1.5-.01,cz+ez);
   if(!m.getWorld().getWorldBorder().contains(b))return false;
   for(int i=MathHelper.floor(b.minX)>>4;i<=MathHelper.floor(b.maxX)>>4;i++)for(int j=MathHelper.floor(b.minZ)>>4;j<=MathHelper.floor(b.maxZ)>>4;j++)if(!m.getWorld().isChunkLoaded(new BlockPos(i<<4,m.getWorld().getBottomY(),j<<4)))return false;
   for(VoxelShape shape:m.getWorld().getBlockCollisions(m,b))for(Box v:shape.getBoundingBoxes())if(v.maxY>b.minY&&v.minY<b.maxY&&AccessRules267.intersects(cx,cz,hx,hz,angle,(v.minX+v.maxX)*.5,(v.minZ+v.maxZ)*.5,(v.maxX-v.minX)*.5,(v.maxZ-v.minZ)*.5))return false;
  }return true;
 }
 static Vec3d constrain(MechEntity m,Vec3d v){
  if(m.getWorld().isClient||OrbitalDrop.active(m)||v.horizontalLengthSquared()<.000001)return v;
  Vec3d at=m.getPos();if(clear(m,at.add(v),m.getYaw()))return v;
  // Keep vertical vanilla collision intact. Try a single sliding axis, never clip the shell.
  Vec3d x=new Vec3d(v.x,v.y,0),z=new Vec3d(0,v.y,v.z);
  if(Math.abs(v.x)>=Math.abs(v.z)){if(clear(m,at.add(x),m.getYaw()))return x;if(clear(m,at.add(z),m.getYaw()))return z;}
  else{if(clear(m,at.add(z),m.getYaw()))return z;if(clear(m,at.add(x),m.getYaw()))return x;}
  return new Vec3d(0,v.y,0);
 }
}
