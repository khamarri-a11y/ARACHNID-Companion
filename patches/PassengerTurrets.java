package dev.arachnid;

import net.minecraft.entity.Entity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.hit.HitResult;
import net.minecraft.util.math.*;
import net.minecraft.world.RaycastContext;

/** Five independently aimed, outward-facing crew weapon stations. */
final class PassengerTurrets {
 static final int COUNT=5, ROUNDS=4, COOLDOWN=40, RANGE=45;
 static final double SCALE=1.5;
 // Matching native rider order: two sides, then three rear positions.
 static final double[][] PIVOTS={{-1.23,1.98,.35},{1.23,1.98,.35},{0,2.02,1.52},{-.96,1.97,1.42},{.96,1.97,1.42}};
 static final Vec3d[] OUT={new Vec3d(-1,0,0),new Vec3d(1,0,0),new Vec3d(0,0,1),new Vec3d(-.45,0,1).normalize(),new Vec3d(.45,0,1).normalize()};
 static int slot(MechEntity m,Entity p){int i=m.getPassengerList().indexOf(p)-1;return i>=0&&i<COUNT?i:-1;}
 static Vec3d worldVector(MechEntity m,Vec3d v){return v.rotateY((float)Math.toRadians(180-m.getYaw()));}
 static Vec3d pivot(int i){double[] a=PIVOTS[i];return new Vec3d(a[0],a[1],a[2]);}
 static Vec3d outward(MechEntity m,int i){return worldVector(m,OUT[i]);}
 static Vec3d aim(MechEntity m,int i,Entity rider){
  Vec3d out=outward(m,i);if(rider==null)return out;
  Vec3d view=rider.getRotationVec(1);
  double yaw=Math.atan2(-view.x,view.z),center=Math.atan2(-out.x,out.z);
  double off=MathHelper.clamp(MathHelper.wrapDegrees(Math.toDegrees(yaw-center)),-75,75);
  double a=center+Math.toRadians(off),pitch=Math.toRadians(MathHelper.clamp(rider.getPitch(),-65,15));
  return new Vec3d(-Math.sin(a)*Math.cos(pitch),-Math.sin(pitch),Math.cos(a)*Math.cos(pitch));
 }
 // Local aiming angles and a 10-bit burst sequence fit into one tracked int per station.
 static float localYaw(int i){Vec3d d=OUT[i];return (float)Math.toDegrees(Math.atan2(-d.x,-d.z));}
 static int pack(float yaw,float pitch,int seq){int y=Math.round(MathHelper.clamp(MathHelper.wrapDegrees(yaw),-180,180)*2)+360;int p=Math.round(MathHelper.clamp(pitch,-65,15)*2)+130;return (y&1023)|((p&255)<<10)|((seq&1023)<<18);}
 static float yaw(int word){return ((word&1023)-360)*.5f;}
 static float pitch(int word){return (((word>>>10)&255)-130)*.5f;}
 static int sequence(int word){return (word>>>18)&1023;}
 static int initial(int i){return pack(localYaw(i),0,0);}
 static Vec3d direction(MechEntity m,int i){int word=m.crewPose(i);double a=Math.toRadians(yaw(word)),p=Math.toRadians(pitch(word));return worldVector(m,new Vec3d(-Math.sin(a)*Math.cos(p),-Math.sin(p),-Math.cos(a)*Math.cos(p)));}
 static void updateAim(MechEntity m,int i){
  Entity rider=m.getPassengerList().size()>i+1?m.getPassengerList().get(i+1):null;
  Vec3d local=aim(m,i,rider).rotateY((float)Math.toRadians(m.getYaw()-180));
  float targetYaw=(float)Math.toDegrees(Math.atan2(-local.x,-local.z)),targetPitch=(float)-Math.toDegrees(Math.asin(MathHelper.clamp(local.y,-1,1)));
  int old=m.crewPose(i);
  float y=MathHelper.wrapDegrees(yaw(old)+MathHelper.clamp(MathHelper.wrapDegrees(targetYaw-yaw(old)),-12f,12f));
  float p=pitch(old)+MathHelper.clamp(targetPitch-pitch(old),-8f,8f);
  m.crewPose(i,pack(y,p,sequence(old)));
 }
 static boolean allowed(MechEntity m,ServerPlayerEntity p){return p.isAlive()&&!p.isSpectator()&&p.getVehicle()==m&&m.authorized(p)&&slot(m,p)>=0&&!p.getCommandTags().contains("ar18_frozen");}
 static void fire(MechEntity m,ServerPlayerEntity p){
  int i=slot(m,p);if(!allowed(m,p)||!(m.getWorld() instanceof ServerWorld w))return;
  if(m.weaponBlocked()||m.s.shorted>0||m.s.parts[1]<=25||m.s.heat+4>m.s.thermalCap()||m.passengerTurretCd[i]>0||m.shots.size()+ROUNDS>64){PilotMod.say(p,"Passenger turret unavailable: cooldown, heat, damage or reactor shutdown.");return;}
  Vec3d out=outward(m,i),view=p.getRotationVec(1);Vec3d flat=new Vec3d(view.x,0,view.z).normalize();
  if(flat.dotProduct(out)<Math.cos(Math.toRadians(75))||p.getPitch()<-65||p.getPitch()>15){PilotMod.say(p,"Aim outward within the turret's firing arc.");return;}
  Vec3d dir=direction(m,i);if(dir.dotProduct(aim(m,i,p))<Math.cos(Math.toRadians(4))){PilotMod.say(p,"Passenger turret aligning with your aim.");return;}Vec3d start=m.getPos().add(worldVector(m,pivot(i).multiply(SCALE))),muzzle=start.add(dir.multiply(1.35));
  if(!w.isChunkLoaded(BlockPos.ofFloored(muzzle))||w.raycast(new RaycastContext(start,muzzle.add(dir.multiply(.3)),RaycastContext.ShapeType.COLLIDER,RaycastContext.FluidHandling.NONE,m)).getType()!=HitResult.Type.MISS){PilotMod.say(p,"Passenger turret muzzle obstructed.");return;}
  if(m.s.reload[1]>0||m.s.loaded[1]<ROUNDS){m.s.beginReload(1);PilotMod.say(p,"Passenger turret: reloading shared magazine.");return;}
  if(m.s.on("reserve")&&m.s.total(1)-ROUNDS<16){PilotMod.say(p,"Ammunition reserved for defensive interception.");return;}
  if(!m.s.pay(Math.ceil(6*(m.s.on("wire")?.85:1)))){PilotMod.say(p,"Insufficient reactor energy.");return;}
  m.s.loaded[1]-=ROUNDS;m.s.heat+=4;m.passengerTurretCd[i]=COOLDOWN;m.combatTicks=100;int pose=m.crewPose(i);m.crewPose(i,pack(yaw(pose),pitch(pose),sequence(pose)+1));
  int range=m.isTouchingWater()?RANGE*3/5:RANGE;
  for(int j=0;j<ROUNDS;j++)m.shots.add(new MechEntity.Shot(muzzle,dir.multiply(3),range,1f,6,null,j*3,m.getPos()));
  w.spawnParticles(ParticleTypes.CRIT,muzzle.x,muzzle.y,muzzle.z,8,.12,.12,.12,.02);
  m.playSound(SoundEvents.ENTITY_GENERIC_EXPLODE,.5f,1.7f);m.sync();
 }
 static void tick(MechEntity m){for(int i=0;i<COUNT;i++){if(m.passengerTurretCd[i]>0)m.passengerTurretCd[i]--;updateAim(m,i);}}
 static void write(MechEntity m,NbtCompound n){n.putIntArray("PassengerTurretCooldown",m.passengerTurretCd);}
 static void read(MechEntity m,NbtCompound n){int[] a=n.getIntArray("PassengerTurretCooldown");for(int i=0;i<COUNT;i++)m.passengerTurretCd[i]=i<a.length?MathHelper.clamp(a[i],0,COOLDOWN):0;}
}
