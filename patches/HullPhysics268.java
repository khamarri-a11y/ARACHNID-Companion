package dev.arachnid;
import net.minecraft.util.math.*;
import net.minecraft.util.hit.HitResult;
import net.minecraft.world.RaycastContext;
import net.minecraft.entity.MovementType;
import java.util.Arrays;
public final class HullPhysics268{
 private HullPhysics268(){}
 public static boolean active(MechEntity m){return m.motion250!=null&&m.isAlive()&&!OrbitalDrop.active(m);}
 // A central keel and seven independent hull sections; six contact feet share the load.
 static boolean intact(MechEntity m,int i){return m.getWorld().isClient?(m.legView()&(1<<i))==0:m.s.parts[3+i]>0;}
 static boolean clear(MechEntity m,Vec3d at,float yaw){
  if(!Hull267.clear(m,at,yaw))return false;
  if(!Repair263.safeBox(m,new Box(at.x-.52,at.y+.005,at.z-.52,at.x+.52,at.y+1.9,at.z+.52)))return false;
  for(int i=0;i<6;i++)if(intact(m,i)){
   Vec3d foot=foot(m,at,yaw,i);Vec3d contact=ground(m,foot);
   double fy=contact!=null&&Math.abs(contact.y-at.y)<=PhysicsRules268.COMPRESSION?contact.y:at.y;
   if(!Repair263.safeBox(m,new Box(foot.x-.24,fy+.025,foot.z-.24,foot.x+.24,fy+.50,foot.z+.24)))return false;
  }
  return true;
 }
 static Vec3d foot(MechEntity m,Vec3d at,float yaw,int i){return at.add(new Vec3d((i%2==0?-1:1)*5.23,0,(i/2-1)*4.15).rotateY((float)Math.toRadians(180-yaw)));}
 static Vec3d ground(MechEntity m,Vec3d p){if(!m.getWorld().isChunkLoaded(BlockPos.ofFloored(p)))return null;
  var hit=m.getWorld().raycast(new RaycastContext(p.add(0,1.6,0),p.add(0,-1.6,0),RaycastContext.ShapeType.COLLIDER,RaycastContext.FluidHandling.NONE,m));
  return hit.getType()==HitResult.Type.MISS?null:hit.getPos();
 }
 static double support(MechEntity m,Vec3d at,float yaw){
  double[] h=new double[6];Arrays.fill(h,Double.NaN);
  for(int i=0;i<6;i++)if(intact(m,i)){Vec3d v=ground(m,foot(m,at,yaw,i));if(v!=null)h[i]=v.y;}
  return PhysicsRules268.support(h,at.y);
 }
 public static Vec3d resolve(MechEntity m,Vec3d desired){
  if(!active(m)||!Double.isFinite(desired.x)||!Double.isFinite(desired.y)||!Double.isFinite(desired.z))return Vec3d.ZERO;
  if(desired.lengthSquared()<1e-12)return Vec3d.ZERO;
  if(m.access267!=null&&(m.getWorld().isClient?m.oxygenView256().getBoolean("RampOpen267"):m.access267.open))desired=new Vec3d(0,desired.y,0);
  int steps=MotionRules268.steps(desired.x,desired.y,desired.z);if(steps==0)return Vec3d.ZERO;
  Vec3d start=m.getPos(),at=start;
  Vec3d step=desired.multiply(1d/steps);float yaw=m.getYaw();
  for(int n=0;n<steps;n++){
   double dy=step.y;
   if(!m.isTouchingWater()&&dy<0){double floor=support(m,at,yaw);dy=PhysicsRules268.supportedDelta(at.y,dy,floor);}
   Vec3d next=at.add(0,dy,0);if(clear(m,next,yaw))at=next;else if(Math.abs(dy)>1e-6){
    double lo=0,hi=1;for(int j=0;j<6;j++){double mid=(lo+hi)*.5;if(clear(m,at.add(0,dy*mid,0),yaw))lo=mid;else hi=mid;}at=at.add(0,dy*lo,0);
   }
   Vec3d horizontal=at.add(step.x,0,step.z);
   if(step.horizontalLengthSquared()<1e-12)continue;
   if(clear(m,horizontal,yaw))at=horizontal;
   else{
    Vec3d x=at.add(step.x,0,0);if(clear(m,x,yaw))at=x;
    Vec3d z=at.add(0,0,step.z);if(clear(m,z,yaw))at=z;
   }
  }return at.subtract(start);
 }
 static void suspension(MechEntity m){
  if(!active(m)||m.isTouchingWater()||m.frozen()||m.access267.open)return;
  if(!m.isOnGround()&&Math.abs(m.getVelocity().y)>.20)return;
  double floor=support(m,m.getPos(),m.getYaw());if(!Double.isFinite(floor))return;
  double error=floor-m.getY();if(error>.04&&error<=PhysicsRules268.COMPRESSION){
   double dy=Math.min(.12,error);if(clear(m,m.getPos().add(0,dy,0),m.getYaw()))m.move(MovementType.SELF,new Vec3d(0,dy,0));
  }
 }
}
