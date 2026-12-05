package dev.arachnid;
import java.util.*;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.*;
import net.minecraft.entity.*;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.item.Items;
import net.minecraft.nbt.*;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.Identifier;
import net.minecraft.util.hit.HitResult;
import net.minecraft.util.math.*;
import net.minecraft.world.RaycastContext;

/** HUD-only read access, with no client control over authoritative values. */
final class CombatHudData {
 static final Identifier DATA=PilotMod.id("combat_hud_248"), HIT=PilotMod.id("combat_hit_248");
 private static final Set<ServerPlayerEntity> SENT=Collections.newSetFromMap(new WeakHashMap<>());
 private static final Map<MechEntity,Energy> ENERGY=new WeakHashMap<>();
 private record Energy(int age,double value,double rate){}
 static void hit(ServerPlayerEntity p){if(p!=null&&RadarTelemetry.eligible(p)&&ServerPlayNetworking.canSend(p,HIT))ServerPlayNetworking.send(p,HIT,PacketByteBufs.empty());}
 static void hit(MechEntity m,UUID shooter){if(shooter==null||!(m.getWorld() instanceof ServerWorld w))return;ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(shooter);if(p!=null&&p.getWorld()==w&&m.authorized(p)&&ControlPanelServer.resolve(p)==m)hit(p);}
 static void pos(NbtCompound n,String k,Vec3d v){n.putDouble(k+"X",v.x);n.putDouble(k+"Y",v.y);n.putDouble(k+"Z",v.z);n.putBoolean(k,true);}
 static boolean visible(ServerPlayerEntity p,LivingEntity e){return e!=p&&e.isAlive()&&!e.isSpectator()&&!e.isInvisible()&&!e.getCommandTags().contains("ar18_concealed")&&p.canSee(e);}
 static void register(){ServerTickEvents.END_SERVER_TICK.register(server->{
  if(server.getTicks()%5!=0)return;
  for(ServerPlayerEntity p:server.getPlayerManager().getPlayerList()){
   if(!ServerPlayNetworking.canSend(p,DATA))continue;
   if(!RadarTelemetry.eligible(p)){if(SENT.remove(p)){var b=PacketByteBufs.create();b.writeNbt(new NbtCompound());ServerPlayNetworking.send(p,DATA,b);}continue;}
   NbtCompound n=sample(p);var b=PacketByteBufs.create();b.writeNbt(n);ServerPlayNetworking.send(p,DATA,b);SENT.add(p);
  }
 });}
 static NbtCompound sample(ServerPlayerEntity p){
  NbtCompound n=new NbtCompound();n.putBoolean("valid",true);n.putBoolean("pilot",PilotMod.pilot(p));
  MechEntity m=ControlPanelServer.resolve(p);ServerWorld w=p.getServerWorld();boolean mounted=m!=null&&p.getVehicle()==m;
  n.putBoolean("mounted",mounted);n.putBoolean("found",m!=null);n.putBoolean("frozen",p.getCommandTags().contains("ar18_frozen")||m!=null&&m.frozen());
  if(PilotMod.pilot(p)){
   NbtCompound d=PilotAbilities.data(p);n.putInt("orbitalCd",OrbitalDrop.remaining(p));n.putInt("battery",d.getInt("battery24"));n.putInt("batteryCap",PilotAbilities.unlocked(p,"battery2")?400:200);
   n.putInt("arrows",PilotMod.count(p,Items.ARROW));n.putBoolean("goggles",d.getBoolean("goggles"));n.putBoolean("sidearm",PilotAbilities.has(p,PilotAbilities.SIDEARM));n.putBoolean("batteryItem",PilotAbilities.has(p,Expansion.BATTERY));
   DroneEntity dr=Expansion.drone(p);n.putBoolean("drone",dr!=null);n.putBoolean("droneRegistered",d.containsUuid("droneId24"));if(dr!=null){n.putFloat("droneHp",dr.getHealth());n.putInt("droneBattery",dr.battery);n.putString("droneMode",dr.order);}
   MechLedger.Entry entry=MechLedger.get(p.getServer()).entry(p.getUuid());n.putString("mechStatus",entry.status);
   if(m==null&&"live".equals(entry.status)&&entry.dimension.equals(w.getRegistryKey().getValue().toString())){pos(n,"mech",Vec3d.ofCenter(BlockPos.fromLong(entry.pos)));n.putBoolean("lastKnown",true);}
   long[] pts=d.getLongArray("patrol24");if(pts.length>0&&d.getString("patrolDim24").equals(w.getRegistryKey().getValue().toString())){
    NbtList list=new NbtList();for(int i=0;i<Math.min(10,pts.length);i++){NbtCompound q=new NbtCompound();pos(q,"p",Vec3d.ofCenter(BlockPos.fromLong(pts[i])));q.putInt("index",i+1);list.add(q);}n.put("waypoints",list);n.putInt("waypointIndex",Math.floorMod(d.getInt("patrolIndex24"),pts.length)+1);
   }
  }
  if(m==null)return n;
  MechState s=m.s;int seat=PassengerTurrets.slot(m,p);n.putInt("seat",seat+1);n.putInt("weapon",mounted&&seat>=0?6:s.selection);
  n.putFloat("hp",m.getHealth());n.putFloat("maxHp",m.getMaxHealth());n.putInt("armour",s.armor);n.putIntArray("parts",s.parts);n.putInt("energy",(int)s.energy);n.putInt("energyCap",s.capEnergy());n.putInt("fuel",s.fuel);n.putInt("heat",(int)s.heat);n.putInt("heatCap",s.thermalCap());
  Energy old=ENERGY.get(m);if(old==null||m.age-old.age()>=20){old=new Energy(m.age,s.energy,old==null?0:(s.energy-old.value())*20/Math.max(1,m.age-old.age()));ENERGY.put(m,old);}n.putFloat("energyRate",(float)old.rate());
  n.putIntArray("loaded",s.loaded);n.putIntArray("reserve",s.reserve);n.putIntArray("variants",s.variants);n.putIntArray("reload",s.reload);n.putIntArray("reloadMax",new int[]{s.on("reload")?30:40,40,s.on("missreload")?28:40});n.putIntArray("cd",s.cd);
  n.putInt("charge",s.charge);n.putInt("chargeMax",s.on("charge")?40:60);n.putFloat("chargeDamage",s.damage(3,Math.max(0,s.charge),false,false)/2);
  n.putInt("mode",s.mode);n.putBoolean("anchored",s.anchored);n.putBoolean("blocked",m.weaponBlocked());n.putBoolean("shorted",s.shorted>0);n.putBoolean("lock",s.lock);n.putBoolean("maintenance",m.fieldMaintenance);n.putInt("repairCd",s.repairDelay);n.putInt("repairCount",m.repairCount);n.putFloat("speed",(float)(m.getVelocity().horizontalLength()*20));n.putInt("orbit",m.orbitPhase);n.putInt("opening",m.orbitOpening);
  n.putIntArray("crewCd",m.passengerTurretCd);n.putInt("crewCount",m.getPassengerList().size());pos(n,"mech",m.getPos());if(m.orbitPhase!=0)pos(n,"landing",new Vec3d(m.getX(),m.orbitGround,m.getZ()));
  if(m.garage!=null&&m.garageDimension.equals(w.getRegistryKey().getValue().toString()))pos(n,"garage",Vec3d.ofCenter(m.garage));
  if(m.hudDamageFrom!=null&&m.age-m.hudDamageAge<40)pos(n,"damage",m.hudDamageFrom);
  if(n.getBoolean("frozen")||m.orbitPhase!=0||m.weaponBlocked()||s.shorted>0)return n;
  int weapon=n.getInt("weapon"),range=mounted?MechState.RANGE[weapon]:64;Vec3d start=p.getEyePos(),end=start.add(p.getRotationVec(1).multiply(range));HitResult block=w.raycast(new RaycastContext(start,end,RaycastContext.ShapeType.COLLIDER,RaycastContext.FluidHandling.NONE,p));n.putFloat("range",(float)start.distanceTo(block.getPos()));
  LivingEntity t=m.designated==null?null:w.getEntity(m.designated) instanceof LivingEntity l?l:null;
  if(t==null||!visible(p,t)||!m.visible(t,m.muzzle())||t.squaredDistanceTo(p)>range*range)t=PilotAbilities.aimed(p,range,e->e!=m&&!m.hasPassenger(e)&&visible(p,e));
  if(t!=null&&m.visible(t,m.muzzle())){n.putInt("targetId",t.getId());n.putString("targetName",t.getName().getString().substring(0,Math.min(48,t.getName().getString().length())));n.putFloat("targetHp",t.getHealth());n.putFloat("targetMax",t.getMaxHealth());n.putFloat("range",(float)p.distanceTo(t));pos(n,"target",t.getPos().add(0,t.getHeight()*.5,0));}
  if(mounted&&seat<0&&weapon==4){Vec3d a=m.muzzle(),v=p.getRotationVec(1).add(0,.25,0).normalize().multiply(2);double left=150*(s.on("range")?1.25:1)*(m.isTouchingWater()?.6:1);for(int i=0;i<120&&left>0;i++){v=v.add(0,-.055,0);double step=Math.min(left,v.length());Vec3d b=a.add(v.normalize().multiply(step));if(!w.isChunkLoaded(BlockPos.ofFloored(b)))break;HitResult h=w.raycast(new RaycastContext(a,b,RaycastContext.ShapeType.COLLIDER,RaycastContext.FluidHandling.NONE,m));if(h.getType()!=HitResult.Type.MISS){pos(n,"impact",h.getPos());break;}a=b;left-=step;}}
  return n;
 }
}
