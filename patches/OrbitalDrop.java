package dev.arachnid;
import java.util.*;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.entity.Entity;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.server.world.ChunkTicketType;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.math.*;
import net.minecraft.registry.tag.FluidTags;

/** Server-authoritative delivery of the actual registered walker, never a free replacement. */
final class OrbitalDrop {
 static final int COST=100,COOLDOWN=4800;
 private static final ChunkTicketType<UUID> TICKET=ChunkTicketType.create("arachnid_orbital",Comparator.<UUID>naturalOrder(),240);
 private record Request(ServerWorld world,ChunkPos chunk,int expiry){}
 private static final Map<UUID,Request> requests=new HashMap<>();
 private static MinecraftServer current;
 static boolean active(MechEntity m){return m.orbitPhase!=0;}
 static void register(){ServerTickEvents.END_SERVER_TICK.register(server->{
  if(current!=server){requests.clear();current=server;}if(server.getTicks()%10!=0)return;
  for(var it=requests.entrySet().iterator();it.hasNext();){
   var en=it.next();UUID id=en.getKey();Request r=en.getValue();ServerPlayerEntity p=server.getPlayerManager().getPlayer(id);
   MechEntity m=p==null?null:PilotMod.find(p);
   if(p==null||!PilotAbilities.outside(p)||p.getWorld()!=r.world||server.getTicks()>=r.expiry||m!=null){
    r.world.getChunkManager().removeTicket(TICKET,r.chunk,2,id);it.remove();
    if(p!=null){if(m!=null&&PilotAbilities.outside(p)&&p.getWorld()==r.world)launch(p,m);else PilotMod.say(p,"Orbital recovery cancelled or source chunk timed out.");}
   }
  }
 });}
 static boolean allowed(ServerPlayerEntity p){return PilotAbilities.outside(p)&&p.getServer()!=null;}
 static int remaining(ServerPlayerEntity p){NbtCompound n=PilotAbilities.data(p);MechLedger.Entry e=MechLedger.get(p.getServer()).entry(p.getUuid());long now=p.getServer().getOverworld().getTime(),ready=n.getLong("orbitalReady");if("destroyed".equals(e.status)){if(!n.contains("orbitalDestroyedReady")){n.putLong("orbitalDestroyedReady",now+COOLDOWN);PilotAbilities.dirty(p);}ready=Math.max(ready,n.getLong("orbitalDestroyedReady"));}return (int)Math.min(Integer.MAX_VALUE,Math.max(0,ready-now));}
 static void destroyed(MechEntity m,ServerWorld w,MechLedger.Entry e){e.pilotData.putLong("orbitalDestroyedReady",w.getServer().getOverworld().getTime()+COOLDOWN);MechLedger.get(w.getServer()).markDirty();}
 static void respawn(ServerPlayerEntity p,MechLedger.Entry e){
  if(!allowed(p)||!"destroyed".equals(e.status)||e.id!=null||!e.issued||remaining(p)>0)return;
  MechEntity m=PilotMod.MECH.create(p.getServerWorld());if(m==null)return;
  Site target=site(p,m);if(target==null){PilotMod.say(p,"No safe open-sky 8x8 landing zone nearby. Move outside.");return;}
  m.owner=p.getUuid();m.s.energy=250;m.setHealth(m.getMaxHealth());
  m.secure();m.s.pay(COST);m.orbitPhase=1;m.orbitGround=target.base.y;m.orbitOpening=0;m.orbitBlocked=0;
  m.setNoGravity(true);m.setVelocity(Vec3d.ZERO);m.refreshPositionAndAngles(target.base.x,target.base.y+target.height,target.base.z,p.getYaw(),0);
  if(!p.getServerWorld().spawnEntity(m)){PilotMod.say(p,"Orbital replacement could not be spawned.");return;}
  e.id=m.getUuid();e.status="live";e.token=null;e.packed=null;e.pilotData.remove("orbitalDestroyedReady");finish(p,m,target);
  PilotMod.say(p,"Replacement pod inbound. Fresh chassis; lost cargo, supplies and modules are not restored.");
 }
 static void request(ServerPlayerEntity p){
  if(!allowed(p)){PilotMod.say(p,"Only an authorised pilot on foot can request orbital delivery.");return;}
  if(remaining(p)>0){PilotMod.say(p,"Orbital cooldown: "+(remaining(p)+19)/20+"s");return;}
  if(current!=p.getServer()){requests.clear();current=p.getServer();}
  if(requests.containsKey(p.getUuid())){PilotMod.say(p,"Orbital recovery already pending.");return;}
  MechLedger.Entry e=MechLedger.get(p.getServer()).entry(p.getUuid());
  if("destroyed".equals(e.status)){respawn(p,e);return;}if("orbital".equals(e.status)){restore(p,e);return;}
  if(!"live".equals(e.status)||e.id==null){PilotMod.say(p,"No active mech. Deploy its capsule first.");return;}
  MechEntity m=PilotMod.find(p);
  if(m!=null){launch(p,m);return;}
  if(!p.getServerWorld().getRegistryKey().getValue().toString().equals(e.dimension)){PilotMod.say(p,"Use cross-dimensional recall first.");return;}
  if(requests.size()>=8){PilotMod.say(p,"Orbital recovery network busy.");return;}
  ChunkPos chunk=new ChunkPos(BlockPos.fromLong(e.pos));ServerWorld w=p.getServerWorld();
  w.getChunkManager().addTicket(TICKET,chunk,2,p.getUuid());
  requests.put(p.getUuid(),new Request(w,chunk,p.getServer().getTicks()+200));
  PilotMod.say(p,"Acquiring your existing walker for orbital delivery...");
 }
 private static void restore(ServerPlayerEntity p,MechLedger.Entry e){
  if(e.packed==null||e.id!=null||remaining(p)>0)return;
  MechEntity m=PilotMod.MECH.create(p.getServerWorld());if(m==null)return;
  m.readNbt(e.packed.copy());m.setUuid(UUID.randomUUID());m.owner=p.getUuid();Site target=site(p,m);if(target==null){PilotMod.say(p,"Stored walker retained: no clear landing site.");return;}
  if(!m.s.pay(COST)){PilotMod.say(p,"Stored walker needs 100 energy; extraction reserve unavailable.");return;}
  m.secure();m.orbitPhase=1;m.orbitGround=target.base.y;m.orbitOpening=0;m.orbitBlocked=0;m.setNoGravity(true);m.setVelocity(Vec3d.ZERO);m.refreshPositionAndAngles(target.base.x,target.base.y+target.height,target.base.z,p.getYaw(),0);
  if(!p.getServerWorld().spawnEntity(m))return;e.id=m.getUuid();e.status="live";e.token=null;e.packed=null;finish(p,m,target);
 }
 private record Site(Vec3d base,double height){}
 private static boolean loaded(ServerWorld w,Box box){
  for(int x=MathHelper.floor(box.minX)>>4;x<=(MathHelper.floor(box.maxX)>>4);x++)
   for(int z=MathHelper.floor(box.minZ)>>4;z<=(MathHelper.floor(box.maxZ)>>4);z++)
    if(!w.isChunkLoaded(new BlockPos(x*16,w.getBottomY(),z*16)))return false;
  return true;
 }
 private static Box shell(Vec3d v,double height){return new Box(v.x-4.0,v.y+.02,v.z-4.0,v.x+4.0,v.y+height,v.z+4.0);}
 private static boolean solidFloor(ServerWorld w,BlockPos center){
  for(int x=-2;x<=2;x+=2)for(int z=-2;z<=2;z+=2){BlockPos b=center.add(x,-1,z);
   if(!w.getBlockState(b).isSolidBlock(w,b)||w.getFluidState(b).isIn(FluidTags.LAVA)||!w.getFluidState(b.up()).isEmpty())return false;}
  return true;
 }
 private static Site site(ServerPlayerEntity p,MechEntity m){
  ServerWorld w=p.getServerWorld();
  NbtCompound d=PilotAbilities.data(p);if(d.contains("landing249")&&d.getString("landingDim249").equals(w.getRegistryKey().getValue().toString())){
   BlockPos floor=BlockPos.fromLong(d.getLong("landing249"));Vec3d v=new Vec3d(floor.getX()+.5,floor.getY(),floor.getZ()+.5);double h=Math.min(64,w.getTopY()-8-floor.getY());Box column=shell(v,h+6.5);
   if(h>=20&&p.squaredDistanceTo(v.x,v.y,v.z)<=64*64&&w.getWorldBorder().contains(floor)&&loaded(w,column)&&solidFloor(w,floor)&&w.isSpaceEmpty(m,column)&&w.getOtherEntities(m,shell(v,6.5),e->e.isAlive()).isEmpty())return new Site(v,h);
   return null;
  }
  for(int radius:new int[]{10,14,18})for(int a=0;a<8;a++){
   double angle=Math.toRadians(p.getYaw()+a*45);
   int x=MathHelper.floor(p.getX()-Math.sin(angle)*radius),z=MathHelper.floor(p.getZ()+Math.cos(angle)*radius);
   for(int dy:new int[]{0,1,-1,2,-2,3,-3}){
    int y=p.getBlockY()+dy;BlockPos floor=new BlockPos(x,y,z);
    double h=Math.min(64,w.getTopY()-8-y);
    if(y<w.getBottomY()+1||h<20)continue;
    Vec3d v=new Vec3d(x+.5,y,z+.5);Box column=shell(v,h+6.5);
    if(!w.getWorldBorder().contains(floor)||!loaded(w,column)||!solidFloor(w,floor))continue;
    if(!w.isSpaceEmpty(m,column))continue;
    if(!w.getOtherEntities(m,shell(v,6.5),e->e.isAlive()).isEmpty())continue;
    return new Site(v,h);
   }
  }return null;
 }
 private static void launch(ServerPlayerEntity p,MechEntity m){
  if(!allowed(p)||!m.isOwner(p)||m.getWorld()!=p.getWorld()||active(m)||m.hasPassengers()||m.frozen()||m.combatTicks>0||m.s.hurtDelay>0||!m.shots.isEmpty()||m.s.energy<COST||remaining(p)>0){
   PilotMod.say(p,"Orbital delivery requires an empty, out-of-combat mech in this dimension, 100 energy and a ready cooldown.");return;}
  Site site=site(p,m);if(site==null){PilotMod.say(p,"No safe open-sky 8x8 landing zone nearby. Move outside.");return;}
  m.secure();m.s.pay(COST);m.orbitPhase=1;m.orbitGround=site.base.y;m.orbitOpening=0;m.orbitBlocked=0;
  m.setNoGravity(true);m.fallDistance=0;m.setVelocity(Vec3d.ZERO);
  m.refreshPositionAndAngles(site.base.x,site.base.y+site.height,site.base.z,p.getYaw(),0);
  finish(p,m,site);
 }
 private static void finish(ServerPlayerEntity p,MechEntity m,Site site){
  NbtCompound d=PilotAbilities.data(p);d.remove("remoteOrder");d.remove("ai24");d.remove("orbitalDestroyedReady");d.putLong("orbitalReady",p.getServer().getOverworld().getTime()+COOLDOWN);PilotAbilities.dirty(p);
  m.deploy249++;m.locate();m.sync();
  p.getServerWorld().spawnParticles(ParticleTypes.END_ROD,site.base.x,site.base.y+.2,site.base.z,45,2,.15,2,.03);
  PilotMod.say(p,"Orbital pod inbound. Landing zone "+BlockPos.ofFloored(site.base).toShortString()+". Stand clear.");
 }
 static boolean tick(MechEntity m){
  if(!active(m)||!(m.getWorld() instanceof ServerWorld w))return false;
  MechLedger l=MechLedger.get(w.getServer());if(m.owner==null){m.discard();return true;}MechLedger.Entry e=l.entry(m.owner);
  if(!"live".equals(e.status)||!m.getUuid().equals(e.id)){m.discard();return true;}
  m.getNavigation().stop();m.setVelocity(Vec3d.ZERO);m.fallDistance=0;
  if(m.frozen()){m.sync();return true;}
  if(m.orbitPhase==1){
   m.setNoGravity(true);
   double gap=Math.max(0,m.getY()-m.orbitGround),step=Math.min(gap,Math.min(1.1,.20+gap*.045));
   Vec3d next=m.getPos().add(0,-step,0);Box envelope=shell(next,6.5);
   if(!loaded(w,envelope)){m.sync();return true;}
   if(!w.isSpaceEmpty(m,envelope)||!w.getOtherEntities(m,envelope,a->a.isAlive()).isEmpty()){
    if(++m.orbitBlocked<100){if(m.orbitBlocked%20==0)notify(m,w,"Landing zone obstructed. Pod hovering.");m.sync();return true;}
    m.orbitPhase=0;m.setNoGravity(false);m.secure();m.sync();notify(m,w,"Landing aborted: obstruction. Walker released at its current position.");return true;
   }
   m.orbitBlocked=0;m.setPosition(next.x,next.y,next.z);
   w.spawnParticles(ParticleTypes.FLAME,m.getX(),m.getY()+.15,m.getZ(),(int)(8+Math.min(30, gap*.5)),1.7,.15,1.7,.04);
   w.spawnParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE,m.getX(),m.getY()+.1,m.getZ(),(int)(4+Math.min(15,gap*.25)),1.4,.1,1.4,.02);
   if(gap>25&&m.orbitBlocked==0)w.spawnParticles(ParticleTypes.FLAME,m.getX(),m.getY()+5.9,m.getZ(),8,2,.4,2,.035);
   if(gap<=step+.001){m.orbitPhase=2;m.orbitOpening=40;m.playSound(SoundEvents.BLOCK_ANVIL_LAND,1f,.65f);w.spawnParticles(ParticleTypes.CLOUD,m.getX(),m.getY()+.2,m.getZ(),65,3,.25,3,.07);notify(m,w,"Pod landed. Opening armour doors.");}
  }else if(--m.orbitOpening<=0){
   m.orbitPhase=0;m.setNoGravity(false);m.s.mode=0;m.hatch=20;notify(m,w,"A.R.A.C.H.N.I.D. ready to board.");
  }
  m.locate();m.sync();return true;
 }
 static void notify(MechEntity m,ServerWorld w,String msg){ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(m.owner);if(p!=null)PilotMod.say(p,msg);}
 static void write(MechEntity m,NbtCompound n){n.putInt("OrbitPhase",m.orbitPhase);n.putInt("OrbitOpening",m.orbitOpening);n.putDouble("OrbitGround",m.orbitGround);}
 static void read(MechEntity m,NbtCompound n){m.orbitPhase=MathHelper.clamp(n.getInt("OrbitPhase"),0,2);m.orbitOpening=MathHelper.clamp(n.getInt("OrbitOpening"),0,40);m.orbitGround=n.getDouble("OrbitGround");if(active(m)&&Double.isFinite(m.orbitGround))m.setNoGravity(true);else if(active(m)){m.orbitPhase=0;m.setNoGravity(false);}}
}
