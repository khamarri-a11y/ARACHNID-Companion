package dev.arachnid;

import java.util.*;
import net.minecraft.entity.*;
import net.minecraft.entity.data.*;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.*;
import net.minecraft.nbt.*;
import net.minecraft.network.packet.Packet;
import net.minecraft.network.listener.ClientPlayPacketListener;
import net.minecraft.network.packet.s2c.play.EntitySpawnS2CPacket;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.*;
import net.minecraft.util.math.*;
import net.minecraft.world.World;

/** Persistent pod with server-owned payload; a carrier shell follows the one registered walker. */
public final class ServicePod extends Entity {
 static final int CARRIER=0,SUPPLY=1,EVAC=2;
 private static final TrackedData<Integer> KIND=DataTracker.registerData(ServicePod.class,TrackedDataHandlerRegistry.INTEGER), OPEN=DataTracker.registerData(ServicePod.class,TrackedDataHandlerRegistry.INTEGER);
 UUID pilot,walker; double ground; int blocked,missing; boolean claimed;
 public ServicePod(EntityType<? extends ServicePod> type,World w){super(type,w);setNoGravity(true);}
 @Override protected void initDataTracker(){dataTracker.startTracking(KIND,CARRIER);dataTracker.startTracking(OPEN,0);}
 int kind(){return dataTracker.get(KIND);}int opening(){return dataTracker.get(OPEN);}void kind(int k){dataTracker.set(KIND,k);}
 @Override public boolean isCollidable(){return kind()!=CARRIER&&opening()==40&&!claimed;}
 @Override public boolean canHit(){return kind()!=CARRIER&&!claimed;}
 @Override public boolean damage(net.minecraft.entity.damage.DamageSource source,float amount){return false;}
 @Override public Packet<ClientPlayPacketListener> createSpawnPacket(){return new EntitySpawnS2CPacket(this);}
 @Override protected void writeCustomDataToNbt(NbtCompound n){if(pilot!=null)n.putUuid("Pilot",pilot);if(walker!=null)n.putUuid("Walker",walker);n.putInt("Kind",kind());n.putInt("Opening",opening());n.putDouble("Ground",ground);n.putBoolean("Claimed",claimed);}
 @Override protected void readCustomDataFromNbt(NbtCompound n){pilot=n.containsUuid("Pilot")?n.getUuid("Pilot"):null;walker=n.containsUuid("Walker")?n.getUuid("Walker"):null;kind(MathHelper.clamp(n.getInt("Kind"),0,2));dataTracker.set(OPEN,MathHelper.clamp(n.getInt("Opening"),0,40));ground=n.getDouble("Ground");claimed=n.getBoolean("Claimed");setNoGravity(true);}
 static void carrier(MechEntity m){
  if(!(m.getWorld() instanceof ServerWorld w)||!OrbitalDrop.active(m)||m.owner==null)return;
  ServicePod pod=null;if(m.pod249!=null&&w.getEntity(m.pod249) instanceof ServicePod p&&m.getUuid().equals(p.walker)&&p.kind()==CARRIER)pod=p;
  if(pod==null){if(!w.isChunkLoaded(m.getBlockPos()))return;pod=PilotMod.SERVICE_POD.create(w);if(pod==null)return;pod.pilot=m.owner;pod.walker=m.getUuid();pod.kind(CARRIER);pod.setPosition(m.getX(),m.getY(),m.getZ());if(!w.spawnEntity(pod))return;m.pod249=pod.getUuid();}
  pod.setPosition(m.getX(),m.getY(),m.getZ());pod.dataTracker.set(OPEN,m.orbitPhase==2?MathHelper.clamp(40-m.orbitOpening,0,40):0);m.podView249(pod.getId());
 }
 static void cleanup(MechEntity m){if(m.getWorld() instanceof ServerWorld w&&m.pod249!=null&&w.getEntity(m.pod249) instanceof ServicePod pod&&m.getUuid().equals(pod.walker))pod.discard();m.pod249=null;m.podView249(-1);}
 @Override public void tick(){
  super.tick();if(!(getWorld() instanceof ServerWorld w))return;
  if(pilot==null||claimed||!Double.isFinite(ground)){discard();return;}
  MechLedger.Entry e=MechLedger.get(w.getServer()).entry(pilot);
  if(kind()==CARRIER){
   if(walker==null||!walker.equals(e.id)||!"live".equals(e.status)){discard();return;}
   if(w.getEntity(walker) instanceof MechEntity m){if(!OrbitalDrop.active(m)||!getUuid().equals(m.pod249)){discard();return;}missing=0;setPosition(m.getX(),m.getY(),m.getZ());dataTracker.set(OPEN,m.orbitPhase==2?MathHelper.clamp(40-m.orbitOpening,0,40):0);}
   else if(++missing>200)discard();
   return;
  }
  if(!e.pilotData.containsUuid("servicePod249")||!e.pilotData.getUuid("servicePod249").equals(getUuid())){discard();return;}
  if(opening()==40)return;
  double gap=Math.max(0,getY()-ground);
  if(gap>.001){double step=Math.min(gap,Math.min(.8,.12+gap*.05));Vec3d next=getPos().add(0,-step,0);Box box=new Box(next.x-1,next.y+.02,next.z-1,next.x+1,next.y+2.3,next.z+1);
   if(!w.isChunkLoaded(BlockPos.ofFloored(next))||!w.isSpaceEmpty(this,box)||!w.getOtherEntities(this,box,a->a instanceof LivingEntity&&a.isAlive()).isEmpty()){if(++blocked%40==0)notify(w,"Service pod hovering: clear the landing area.");return;}
   blocked=0;setPosition(next.x,next.y,next.z);w.spawnParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE,getX(),getY()+.1,getZ(),3,.5,.08,.5,.01);w.spawnParticles(ParticleTypes.FLAME,getX(),getY()+.05,getZ(),3,.4,.07,.4,.015);
   if(gap<=step+.001)playSound(SoundEvents.BLOCK_ANVIL_LAND,.75f,.8f);return;
  }
  dataTracker.set(OPEN,Math.min(40,opening()+1));if(opening()==40)notify(w,"Service pod ready. Right-click to "+(kind()==SUPPLY?"collect supplies.":"evacuate to garage."));
 }
 void notify(ServerWorld w,String text){ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(pilot);if(p!=null)PilotMod.say(p,text);}
 static boolean free(ServerWorld w,Entity exclude,Vec3d pos,double height){BlockPos b=BlockPos.ofFloored(pos);if(!w.isChunkLoaded(b)||!w.getWorldBorder().contains(b)||!w.getBlockState(b.down()).isSolidBlock(w,b.down())||!w.getFluidState(b).isEmpty()||!w.getFluidState(b.down()).isEmpty())return false;
  Box box=new Box(pos.x-1,pos.y+.02,pos.z-1,pos.x+1,pos.y+height,pos.z+1);
  return w.isSpaceEmpty(exclude,box)&&w.getOtherEntities(exclude,new Box(pos.x-1,pos.y+.02,pos.z-1,pos.x+1,pos.y+2.3,pos.z+1),x->x instanceof LivingEntity&&x.isAlive()).isEmpty();
 }
 static Vec3d safeGarage(ServerPlayerEntity p){MechEntity m=PilotMod.linked(p);if(m==null||!Expansion.garageReady(m,p.getServerWorld()))return null;ServerWorld w=p.getServerWorld();
  for(int r:new int[]{4,6,8})for(int i=0;i<8;i++){double a=i*Math.PI/4;BlockPos b=m.garage.add((int)Math.round(Math.sin(a)*r),0,(int)Math.round(Math.cos(a)*r));for(int dy:new int[]{0,1,-1}){Vec3d v=Vec3d.ofBottomCenter(b.up(dy));if(free(w,p,v,2.3))return v;}}return null;
 }
 static void request(ServerPlayerEntity p,int type){
  if(!PilotAbilities.outside(p))return;NbtCompound d=PilotAbilities.data(p);long now=p.getServer().getOverworld().getTime();
  if(d.containsUuid("servicePod249")){PilotMod.say(p,"Collect or cancel the existing service pod first.");return;}
  if(now<d.getLong("serviceReady249")){PilotMod.say(p,"Service pod cooldown: "+(d.getLong("serviceReady249")-now+19)/20+"s.");return;}
  Map<Item,Integer> costs=Map.of(Items.IRON_INGOT,4,Items.COPPER_INGOT,4,Items.GUNPOWDER,3,Items.REDSTONE,1,Items.COAL,4);
  if(type==SUPPLY&&costs.entrySet().stream().anyMatch(c->PilotMod.count(p,c.getKey())<c.getValue())){PilotMod.say(p,"Supply pod needs 4 iron, 4 copper, 3 gunpowder, redstone and 4 coal.");return;}
  if(type==EVAC&&(safeGarage(p)==null||d.getInt("battery24")<100||!PilotAbilities.has(p,Expansion.BATTERY))){PilotMod.say(p,"Evacuation needs 100 portable energy and a loaded, clear linked garage in this dimension.");return;}
  ServerWorld w=p.getServerWorld();Vec3d landing=null;for(int r:new int[]{5,7,9}){for(int i=0;i<8;i++){double a=Math.toRadians(p.getYaw()+i*45);BlockPos at=BlockPos.ofFloored(p.getPos().add(-Math.sin(a)*r,0,Math.cos(a)*r));for(int dy:new int[]{0,1,-1,2,-2}){Vec3d v=Vec3d.ofBottomCenter(at.up(dy));if(v.y+28<w.getTopY()&&free(w,p,v,28)){landing=v;break;}}if(landing!=null)break;}if(landing!=null)break;}
  if(landing==null){PilotMod.say(p,"No safe open-sky service pod landing zone.");return;}
  ServicePod pod=PilotMod.SERVICE_POD.create(w);if(pod==null)return;pod.pilot=p.getUuid();pod.kind(type);pod.ground=landing.y;pod.setPosition(landing.x,landing.y+24,landing.z);if(!w.spawnEntity(pod))return;
  if(type==SUPPLY)for(var c:costs.entrySet())PilotMod.take(p,c.getKey(),c.getValue());else d.putInt("battery24",d.getInt("battery24")-100);
  d.putUuid("servicePod249",pod.getUuid());d.putLong("serviceReady249",now+4800);PilotAbilities.dirty(p);PilotMod.say(p,"Service pod inbound at "+BlockPos.ofFloored(landing).toShortString()+".");
 }
 static void cancel(ServerPlayerEntity p){if(!PilotAbilities.outside(p))return;NbtCompound d=PilotAbilities.data(p);if(!d.containsUuid("servicePod249"))return;UUID id=d.getUuid("servicePod249");for(ServerWorld w:p.getServer().getWorlds())if(w.getEntity(id) instanceof ServicePod pod&&p.getUuid().equals(pod.pilot)&&pod.kind()!=CARRIER)pod.discard();d.remove("servicePod249");PilotAbilities.dirty(p);PilotMod.say(p,"Service pod cancelled; used materials/energy are not refunded.");}
 @Override public ActionResult interact(PlayerEntity player,Hand hand){
  if(getWorld().isClient)return kind()!=CARRIER?ActionResult.SUCCESS:ActionResult.PASS;
  if(!(player instanceof ServerPlayerEntity p)||hand!=Hand.MAIN_HAND||kind()==CARRIER||opening()!=40||claimed||!p.getUuid().equals(pilot)||!PilotAbilities.outside(p)||p.squaredDistanceTo(this)>16)return ActionResult.FAIL;
  NbtCompound d=PilotAbilities.data(p);if(!d.containsUuid("servicePod249")||!d.getUuid("servicePod249").equals(getUuid()))return ActionResult.FAIL;
  Vec3d dest=kind()==EVAC?safeGarage(p):null;if(kind()==EVAC&&dest==null){PilotMod.say(p,"Garage landing zone unavailable; pod remains ready.");return ActionResult.FAIL;}
  claimed=true;d.remove("servicePod249");PilotAbilities.dirty(p);
  if(kind()==SUPPLY){PilotMod.give(p,new ItemStack(PilotMod.SHELL,4));PilotMod.give(p,new ItemStack(PilotMod.ROUND));PilotMod.give(p,new ItemStack(PilotMod.KIT));PilotMod.give(p,new ItemStack(Items.COAL,4));}
  else {p.teleport(p.getServerWorld(),dest.x,dest.y,dest.z,p.getYaw(),p.getPitch());p.fallDistance=0;}
  discard();return ActionResult.CONSUME;
 }
}
