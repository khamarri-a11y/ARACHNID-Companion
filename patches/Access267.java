package dev.arachnid;
import net.minecraft.entity.*;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.*;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.item.ItemStack;
import java.util.*;

final class Access267 {
 final MechEntity m;boolean open;int repairTicks,repairPart=-1;UUID repairer;
 Access267(MechEntity m){this.m=m;}
 boolean occupied(){for(double[] p:m.cabin254.walkers.values())if(AccessRules267.exterior(p[0],p[1]))return true;return false;}
 boolean available(){return !m.life256.wet&&!m.isTouchingWater()&&m.systems257.still()&&m.isOnGround()&&!m.frozen()&&m.combatTicks<=0&&m.systems257.airlockUser==null&&m.auto250==null;}
 boolean deployed(){return open&&m.systems257.ramp>=10&&m.systems257.airlockDoor>=10&&available();}
 Vec3d world(double x,double y,double z){return m.getPos().add(PassengerTurrets.worldVector(m,new Vec3d(x*1.5,y*1.5,z*1.5)));}
 boolean safe(ServerPlayerEntity p,double x,double z){Vec3d dest=world(x,AccessRules267.floor(x),z);Box b=p.getBoundingBox().offset(dest.subtract(p.getPos()));return Repair263.safeBox(m,b);}
 boolean clearRamp(){for(double x=2.85;x<=AccessRules267.TIP+.01;x+=.25){Vec3d dest=world(x,AccessRules267.floor(x),AccessRules267.Z);if(!Repair263.safeBox(m,new Box(dest.x-.30,dest.y+.03,dest.z-.30,dest.x+.30,dest.y+1.84,dest.z+.30)))return false;}return true;}
 void tick(ServerWorld w){
  if(open&&!available()){open=false;for(Entity e:m.getPassengerList())if(e instanceof ServerPlayerEntity p){double[] a=Cabin254.pos(m,p);if(a!=null&&AccessRules267.exterior(a[0],a[1])){m.cabin254.walkers.put(p.getUuid(),new double[]{2.25,1.74});PilotMod.say(p,"Emergency exterior recall: access sealed.");}}m.cabin254.sync();}
  if(deployed()&&m.age%5==0){
   Vec3d foot=world(AccessRules267.TIP,AccessRules267.floor(AccessRules267.TIP),AccessRules267.Z);
   for(ServerPlayerEntity p:w.getPlayers())if(p.isAlive()&&!p.isSpectator()&&p.getVehicle()==null&&p.isSneaking()&&m.authorized(p)&&p.getPos().squaredDistanceTo(foot)<.65*.65&&safe(p,AccessRules267.TIP,AccessRules267.Z)&&p.startRiding(m)){
    m.cabin254.walkers.put(p.getUuid(),new double[]{AccessRules267.TIP,AccessRules267.Z});m.cabin254.sync();PilotMod.say(p,"Ramp boarded. WASD to walk up; right-click at the foot to leave.");break;
   }
  }
  if(repairTicks>0){ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(repairer);
   if(p==null||!Cabin254.valid(m,p)||!m.engineer(p)||!m.balance262.stationary()||m.combatTicks>0||!repairNear(p,repairPart)){repairTicks=0;repairPart=-1;repairer=null;return;}
   if(--repairTicks==0){if(m.s.parts[repairPart]<100&&PilotMod.count(p,PilotMod.SPARE)>0&&m.s.pay(35)){PilotMod.take(p,PilotMod.SPARE,1);m.s.parts[repairPart]=100;m.sync();PilotMod.say(p,"Replacement component installed.");}repairPart=-1;repairer=null;}
  }
 }
 double[] step(ServerPlayerEntity p,double[] a,double dx,double dz){
  if(!AccessRules267.surface(a[0],a[1]))return null;
  if(!deployed())return AccessRules267.exterior(a[0],a[1])?a.clone():null;
  if(!AccessRules267.exterior(a[0],a[1])&&dx<=0)return null;
  double[] q=AccessRules267.step(a[0],a[1],dx,dz);
  return safe(p,q[0],q[1])?q:a.clone();
 }
 boolean repairNear(ServerPlayerEntity p,int part){
  double[] a=Cabin254.pos(m,p);if(a==null)return false;
  if(part<3)return "ENGINE ROOM".equals(CabinLayout254.room(a[0],a[1]));
  // Starboard exterior maintenance access for the three right-side legs.
  return deployed()&&AccessRules267.exterior(a[0],a[1])&&a[0]<=AccessRules267.PLATFORM&&part%2==0&&Math.abs(a[1]-((part-3)/2)*1.7)<.65;
 }
 void startRepair(ServerPlayerEntity p,int part){
  if(part<0||part>=9||repairTicks>0||!Cabin254.valid(m,p)||!m.engineer(p)||!m.balance262.stationary()||m.combatTicks>0||!repairNear(p,part)||m.s.parts[part]>=100||m.s.energy<35||PilotMod.count(p,PilotMod.SPARE)<1)return;
  repairTicks=40;repairer=p.getUuid();repairPart=part;PilotMod.say(p,"Component replacement: remain at the maintenance panel for 2 seconds.");
 }
 boolean service(ServerPlayerEntity p){
  double[] a=Cabin254.pos(m,p);if(a==null||!AccessRules267.exterior(a[0],a[1]))return false;
  if(a[0]>AccessRules267.TIP-.25&&Math.abs(a[1]-AccessRules267.Z)<.25&&deployed()){
   Vec3d dest=world(AccessRules267.TIP+.60,.04,AccessRules267.Z);
   if(Repair263.safeBox(m,p.getBoundingBox().offset(dest.subtract(p.getPos())))){p.stopRiding();p.teleport(dest.x,dest.y,dest.z);m.cabin254.walkers.remove(p.getUuid());m.cabin254.sync();}
  }else if(m.engineer(p)&&a[0]<=AccessRules267.PLATFORM){int part=4+2*MathHelper.clamp((int)Math.round(a[1]/1.7),0,2);startRepair(p,part);}
  return true;
 }
 static boolean execute(ServerPlayerEntity p,String a,String k){
  if(!a.startsWith("v267_"))return false;MechEntity m=ControlPanelServer.resolve(p);if(m==null||!m.authorized(p))return true;
  Access267 s=m.access267;
  if(a.equals("v267_ramp")&&m.isOwner(p)&&p.getWorld()==m.getWorld()&&p.squaredDistanceTo(m)<=144){
   if(s.open){if(!s.occupied())s.open=false;else PilotMod.say(p,"Ramp occupied — clear exterior before closing.");}
   else if(s.available()&&s.clearRamp()){s.open=true;m.getNavigation().stop();m.setVelocity(Vec3d.ZERO);}
   else PilotMod.say(p,"Ramp requires a stationary, dry, out-of-combat walker and clear access.");
   m.life256.sync();
  }return true;
 }
 void snapshot(NbtCompound n){n.putBoolean("RampOpen267",open);n.putInt("RepairPart267",repairPart);n.putInt("RepairTicks267",repairTicks);}
}
