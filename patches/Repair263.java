package dev.arachnid;
import net.minecraft.util.math.*;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.entity.*;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.registry.tag.DamageTypeTags;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.damage.DamageTypes;
import net.minecraft.server.network.ServerPlayerEntity;

final class Repair263 {
 final MechEntity m;int routeStall,routeNotice;Vec3d previousRoutePos;
 Repair263(MechEntity m){this.m=m;}
 boolean payDoor(){if(m.life256.canRun()&&m.s.pay(RepairRules263.DOOR_COST))return true;
  if(m.systems257.backup>=RepairRules263.DOOR_COST){m.systems257.backup-=RepairRules263.DOOR_COST;return true;}return false;}
 static boolean electrical(DamageSource src){return src.isOf(DamageTypes.LIGHTNING_BOLT)||src.isIn(TagKeys.ELECTRICAL);}
 static boolean safeBox(MechEntity m,Box box){var w=m.getWorld();if(!w.getWorldBorder().contains(box))return false;
  for(int x=MathHelper.floor(box.minX)>>4;x<=(MathHelper.floor(box.maxX)>>4);x++)for(int z=MathHelper.floor(box.minZ)>>4;z<=(MathHelper.floor(box.maxZ)>>4);z++)if(!w.isChunkLoaded(new BlockPos(x<<4,w.getBottomY(),z<<4)))return false;
  return !w.getBlockCollisions(m,box).iterator().hasNext();}
 static boolean routeClear(MechEntity m,Vec3d dir){
  var w=m.getWorld();for(double d:new double[]{.7,1.4,2.8}){Box b=m.getBoundingBox().offset(dir.x*d,.08,dir.z*d);
   if(!safeBox(m,b))return false;
   if(!m.isTouchingWater()){
    double y=b.minY;double x=(b.minX+b.maxX)*.5,z=(b.minZ+b.maxZ)*.5;
    // Require support at centre and both lateral samples, not a single block at a distant corner.
    for(double side:new double[]{-2.5,0,2.5}){double X=x-dir.z*side,Z=z+dir.x*side;Box foot=new Box(X-.35,y-.85,Z-.35,X+.35,y-.09,Z+.35);if(!w.getBlockCollisions(m,foot).iterator().hasNext())return false;}
   }
  }return true;
 }
 void tick(){
  if(m.auto250==null){routeStall=0;previousRoutePos=null;return;}
  if(m.destroyedLegs262()>=4||!m.systems257.power(SystemsRules257.MOVE)){cancel("Autopilot stopped: propulsion unavailable.");return;}
  if(m.age%20==0){Vec3d now=m.getPos();if(previousRoutePos!=null&&now.squaredDistanceTo(previousRoutePos)<.16)routeStall+=20;else routeStall=0;previousRoutePos=now;
   if(RepairRules263.stale(routeStall))cancel("Autopilot paused: route obstructed. Choose another waypoint.");
  }
 }
 void cancel(String message){m.auto250=null;m.base259.returning=false;m.base259.autoReturn=false;m.getNavigation().stop();m.setVelocity(0,m.getVelocity().y,0);WalkerSystems.crew(m,message);}
 static boolean awakeSafe(MechEntity m){return m.isAlive()&&!m.frozen()&&!OrbitalDrop.active(m)&&m.combatTicks<=0&&m.systems257.flood<70&&(!m.life256.submerged()||m.life256.online);}
}
