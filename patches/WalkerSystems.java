package dev.arachnid;

import java.util.*;
import net.fabricmc.fabric.api.networking.v1.*;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.minecraft.entity.*;
import net.minecraft.entity.effect.*;
import net.minecraft.item.*;
import net.minecraft.nbt.*;
import net.minecraft.inventory.Inventory;
import net.minecraft.block.Blocks;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.Identifier;
import net.minecraft.util.hit.*;
import net.minecraft.util.math.*;
import net.minecraft.world.RaycastContext;

/** Server-owned V2.4.9 mechanical services. No client-provided costs, positions or identities. */
final class WalkerSystems {
 static final Identifier INPUT=PilotMod.id("walker_input249");
 static final Map<ServerPlayerEntity,Integer> LAST=new WeakHashMap<>();
 static final int[] PAINT={0x828b50,0x515e68,0xa69a73,0x555853,0x8d5144,0xc5c8bd};
 static final String[] COLOURS={"Olive","Slate","Desert","Charcoal","Rust","Arctic"};
 static final int[] ACCENT={0xd7b44b,0xcc7537,0xc7ccba,0x5d91b8,0x83b88b};
 static void register(){
  ServerPlayNetworking.registerGlobalReceiver(INPUT,(server,p,h,b,s)->{int action;try{action=b.readUnsignedByte();if(b.isReadable()||action>1)return;}catch(RuntimeException ex){return;}server.execute(()->{
   int now=server.getTicks();if(now-LAST.getOrDefault(p,-100)<2)return;LAST.put(p,now);
   if(!p.isAlive()||p.isSpectator()||p.getCommandTags().contains("ar18_frozen")||!(p.getVehicle() instanceof MechEntity m)||!m.authorized(p)||m.frozen()||OrbitalDrop.active(m))return;
   if(action==0){PassengerTurrets.fire(m,p);return;}
   if(m.getControllingPassenger()!=p)return;
   int control=consoleControl(m,p.getEyePos(),p.getRotationVec(1));
   if(control==0)ControlPanelServer.open(p);
   else if(control==1){for(int i=0;i<3;i++)m.s.beginReload(i);PilotMod.say(p,"Cockpit: reload requested.");}
   else if(control==2){if(m.s.mode==0)m.s.mode=1;else m.secure();m.sync();}
  });});
  ServerLivingEntityEvents.ALLOW_DAMAGE.register((entity,source,amount)->{
   if(entity instanceof ServerPlayerEntity p&&p.getVehicle() instanceof MechEntity m&&m.authorized(p)&&m.s.parts[2]>=25&&m.s.armor>=40&&source.getAttacker()!=null&&source.getAttacker()!=m&&!m.frozen()&&m.s.energy>=3&&amount>=2){
    // Finite shielding: intercept one attack per rider every 20 ticks. Falls/fire not intercepted.
    if(source.isIn(net.minecraft.registry.tag.DamageTypeTags.IS_PROJECTILE)&&p.age%1==0&&m.shieldReady.getOrDefault(p.getUuid(),-1)<=m.age&&m.s.pay(3)){
     m.shieldReady.put(p.getUuid(),m.age+20);m.s.armor=Math.max(0,m.s.armor-1);crew(m,"Gunner shield absorbed a projectile.");return false;}
   }return true;
  });
  ServerTickEvents.END_SERVER_TICK.register(server->{if(server.getTicks()%20!=0)return;for(ServerPlayerEntity p:server.getPlayerManager().getPlayerList()){
   if(PilotMod.pilot(p))continue;LAST.remove(p);
   if(p.getVehicle() instanceof MechEntity m&&m.isOwner(p))p.stopRiding();
  }});
 }
 static int consoleControl(MechEntity m,Vec3d start,Vec3d dir){
  // Inverse of the renderer transform; cockpit switches share a horizontal console plane.
  float a=(float)Math.toRadians(m.getYaw()-180);
  Vec3d s=start.subtract(m.getPos()).rotateY(a).multiply(2.0/3),d=dir.rotateY(a);
  if(d.y>=-.001)return -1;
  double t=(1.74-s.y)/d.y;
  if(t<0||t>1.4)return -1;
  Vec3d q=s.add(d.multiply(t));
  if(q.z<-1.94||q.z>-1.61||Math.abs(q.x)>.42)return -1;
  return q.x<-.14?0:q.x>.14?2:1;
 }
 static void crew(MechEntity m,String msg){for(Entity e:m.getPassengerList())if(e instanceof ServerPlayerEntity p)PilotMod.say(p,msg);}
 static boolean ground(MechEntity m){return m.isOnGround()&&!m.hasPassengers()&&!m.frozen()&&!OrbitalDrop.active(m)&&m.combatTicks==0&&m.s.hurtDelay==0&&m.shots.isEmpty();}
 static void write(MechEntity m,NbtCompound n){n.putInt("Paint249",m.paint249());n.putInt("Accent249",m.accent249());n.putInt("Emblem249",m.emblem249());n.putInt("Reactor249",m.s.reactor249);n.putLong("Operating249",m.operating249);n.putLong("Damage249",m.damage249);n.putLong("Deploy249",m.deploy249);n.putInt("Serial249",m.serial249());}
 static void read(MechEntity m,NbtCompound n){m.style249(MathHelper.clamp(n.getInt("Paint249"),0,PAINT.length-1),MathHelper.clamp(n.getInt("Accent249"),0,ACCENT.length-1),MathHelper.clamp(n.getInt("Emblem249"),0,3),MathHelper.clamp(n.getInt("Serial249"),0,9999));m.s.reactor249=MathHelper.clamp(n.getInt("Reactor249"),0,2);m.operating249=Math.max(0,n.getLong("Operating249"));m.damage249=Math.max(0,n.getLong("Damage249"));m.deploy249=Math.max(0,n.getLong("Deploy249"));}
 static void tick(MechEntity m,ServerWorld w){
  if(m.serial249()==0&&m.owner!=null)m.style249(m.paint249(),m.accent249(),m.emblem249(),1+Math.floorMod(m.owner.hashCode(),9999));
  if(m.s.mode!=0)m.operating249++;
  if(m.age%20==0){m.shieldReady.keySet().removeIf(id->m.getPassengerList().stream().noneMatch(e->e.getUuid().equals(id)));if(m.s.mode!=0&&m.s.energy>0){float speed=(float)m.getVelocity().horizontalLength();m.playSound(SoundEvents.BLOCK_PISTON_CONTRACT,.14f,.55f+Math.min(.75f,speed*2));}
   if(m.getHealth()<m.getMaxHealth()*.25f){w.spawnParticles(ParticleTypes.SMOKE,m.getX(),m.getY()+2.8,m.getZ(),10,.7,.5,.7,.02);w.spawnParticles(ParticleTypes.ELECTRIC_SPARK,m.getX(),m.getY()+2.8,m.getZ(),6,.8,.5,.8,.04);crew(m,"CRITICAL HULL — prepare for emergency escape.");}
   if(m.isTouchingWaterOrRain())w.spawnParticles(ParticleTypes.SPLASH,m.getX(),m.getY()+.25,m.getZ(),4,1.5,.1,1.5,.02);
  }
  if(m.isOnGround()&&m.getVelocity().horizontalLengthSquared()>.0009&&m.age%4==0){
   int i=(m.age/4)%6;if((m.legView()&(1<<i))==0){int side=i%2==0?-1:1,row=i/2;Vec3d foot=m.getPos().add(PassengerTurrets.worldVector(m,new Vec3d(side*3.0,0,(row-1)*2.07)));if(w.isChunkLoaded(BlockPos.ofFloored(foot))){HitResult h=w.raycast(new RaycastContext(foot.add(0,1.5,0),foot.add(0,-2,0),RaycastContext.ShapeType.COLLIDER,RaycastContext.FluidHandling.NONE,m));if(h.getType()!=HitResult.Type.MISS){Vec3d q=h.getPos();w.spawnParticles(ParticleTypes.CLOUD,q.x,q.y+.07,q.z,4,.2,.05,.2,.015);w.playSound(null,q.x,q.y,q.z,SoundEvents.BLOCK_IRON_DOOR_CLOSE,net.minecraft.sound.SoundCategory.NEUTRAL,.33f,.65f);}}}
  }
 }
 static void escape(MechEntity m){for(Entity e:new ArrayList<>(m.getPassengerList())){e.stopRiding();if(e instanceof LivingEntity l){l.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOW_FALLING,140,0,false,false));Vec3d outward=e.getPos().subtract(m.getPos()).multiply(1,0,1).normalize();if(outward.lengthSquared()<.01)outward=Vec3d.fromPolar(0,e.getYaw());e.addVelocity(outward.x*.55,.65,outward.z*.55);e.velocityModified=true;}}m.secure();m.hatch=20;}
 static boolean bay(MechEntity m,ServerWorld w){
  if(!Expansion.garageReady(m,w))return false;BlockPos p=m.garage;
  // Station flanked by two iron pylons, with a redstone block at the top of each.
  for(int s:new int[]{-1,1}){BlockPos q=p.add(s*3,0,0);if(!w.isChunkLoaded(q)||!w.getBlockState(q).isOf(Blocks.IRON_BLOCK)||!w.getBlockState(q.up()).isOf(Blocks.IRON_BLOCK)||!w.getBlockState(q.up(2)).isOf(Blocks.REDSTONE_BLOCK))return false;}
  return true;
 }
 static boolean docked(MechEntity m,ServerWorld w){return bay(m,w)&&m.getBlockPos().isWithinDistance(m.garage,6)&&ground(m)&&m.getVelocity().horizontalLengthSquared()<.002;}
 static boolean docking(MechEntity m,ServerWorld w){if(!Expansion.data(m).getBoolean("dock249"))return false;if(!bay(m,w)||m.hasPassengers()||m.frozen()||m.combatTicks>0){m.getNavigation().stop();return true;}if(m.getBlockPos().isWithinDistance(m.garage,5)){m.secure();Expansion.data(m).remove("dock249");MechLedger.get(w.getServer()).markDirty();return true;}BlockPos target=m.garage.south(5);if(w.isChunkLoaded(target))m.getNavigation().startMovingTo(target.getX()+.5,target.getY(),target.getZ()+.5,1);return true;}
 static void garageSecond(MechEntity m,ServerWorld w){
  if(!docked(m,w))return;NbtCompound d=Expansion.data(m);
  if(d.getBoolean("gantry249")&&m.s.kits>0&&m.s.repairDelay==0&&(m.getHealth()<m.getMaxHealth()||m.s.parts[m.s.weakest()]<100)&&m.s.pay(20)){m.s.kits--;m.heal(6);m.s.repair(20);m.s.repairDelay=300;m.repairCount++;w.spawnParticles(ParticleTypes.ELECTRIC_SPARK,m.getX(),m.getY()+2,m.getZ(),25,1,.6,1,.03);m.playSound(SoundEvents.BLOCK_ANVIL_USE,.4f,1.2f);}
  if(d.getBoolean("network249")){
   // Explicit opt-in; only the four adjacent containers to the station, and never unloaded chunks.
   for(Direction side:Direction.Type.HORIZONTAL){BlockPos q=m.garage.offset(side);if(!w.isChunkLoaded(q)||!(w.getBlockEntity(q) instanceof Inventory inv))continue;
    for(int i=0;i<inv.size();i++){ItemStack stack=inv.getStack(i);if(stack.isEmpty())continue;ItemStack copy=stack.copyWithCount(1);if(m.loadStack(copy)&&copy.isEmpty()){stack.decrement(1);inv.markDirty();return;}}
   }
  }
 }
 static boolean execute(ServerPlayerEntity p,String a,String k){
  if(!a.startsWith("v249_"))return false;
  if(!p.isAlive()||p.isSpectator()||p.getCommandTags().contains("ar18_frozen"))return true;
  MechEntity m=ControlPanelServer.resolve(p);boolean pilot=PilotMod.pilot(p),owner=m!=null&&m.canOperate(p);
  if(a.equals("v249_beacon")){if(pilot&&p.getVehicle()==null){HitResult hit=p.raycast(24,1,false);if(hit instanceof BlockHitResult b&&hit.getType()==HitResult.Type.BLOCK){BlockPos q=b.getBlockPos().up();NbtCompound d=PilotAbilities.data(p);d.putLong("landing249",q.asLong());d.putString("landingDim249",p.getWorld().getRegistryKey().getValue().toString());PilotAbilities.dirty(p);PilotMod.say(p,"Landing beacon set. Orbital call checks clearance again.");}}return true;}
  if(a.equals("v249_clearbeacon")){if(pilot){PilotAbilities.data(p).remove("landing249");PilotAbilities.dirty(p);}return true;}
  if(a.equals("v249_escape")){if(m!=null&&m.authorized(p)&&p.getVehicle()==m){p.stopRiding();p.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOW_FALLING,100,0,false,false));p.addVelocity(0,.55,0);p.velocityModified=true;m.hatch=20;}return true;}
  if(a.equals("v249_service")){if(owner)PilotMod.say(p,"Service: "+m.operating249/1200+" min | damage "+m.damage249+" | repairs "+m.repairCount+" | drops "+m.deploy249);return true;}
  if(m==null||m.frozen()||OrbitalDrop.active(m))return true;
  if(a.equals("v249_intercom")){if(p.getVehicle()==m&&m.authorized(p))crew(m,k.equals("hold")?"Crew: hold fire.":k.equals("repair")?"Crew: repair requested.":"Crew: evacuate if needed.");return true;}
  if(a.equals("v249_engineer")){if(m.engineer(p)&&p.getVehicle()==m){if(k.equals("repair"))m.repair(p);else if(k.equals("vent")&&m.vent==0&&m.s.pay(25)){m.s.heat*=.5;m.vent=600;}else if(k.equals("reload"))for(int i=0;i<3;i++)m.s.beginReload(i);}return true;}
  if(!owner)return true;
  if(a.equals("v249_extract")){
   if(p.getVehicle()!=null||!ground(m)||!m.s.pay(100)){PilotMod.say(p,"Extraction requires empty, grounded, out-of-combat mech and 100 energy.");return true;}
   MechLedger l=MechLedger.get(p.getServer());MechLedger.Entry e=l.entry(p.getUuid());if(!"live".equals(e.status)||!m.getUuid().equals(e.id))return true;
   m.secure();NbtCompound n=new NbtCompound();m.writeNbt(n);e.packed=n;e.status="orbital";e.token=null;e.id=null;e.pilotData.remove("remoteOrder");e.pilotData.remove("ai24");e.pilotData.putLong("orbitalReady",p.getServer().getOverworld().getTime()+OrbitalDrop.COOLDOWN);l.markDirty();m.getWorld().playSound(null,m.getBlockPos(),SoundEvents.ENTITY_ENDERMAN_TELEPORT,net.minecraft.sound.SoundCategory.NEUTRAL,1,.7f);m.discard();PilotMod.say(p,"Walker secured in orbital storage; redeploy after 4 minutes.");return true;
  }
  if(a.equals("v249_dock")){if(!m.hasPassengers()&&m.combatTicks==0&&bay(m,p.getServerWorld())){Expansion.data(m).putBoolean("dock249",true);m.s.mode=1;m.s.anchored=false;PilotAbilities.dirty(p);}else PilotMod.say(p,"Empty mech and completed linked garage required.");return true;}
  if(!docked(m,p.getServerWorld())||!p.getBlockPos().isWithinDistance(m.garage,8)){PilotMod.say(p,"Complete garage and park mech within 6 blocks; stand within 8 blocks.");return true;}
  switch(a){
   case "v249_paint"->{m.style249((m.paint249()+1)%PAINT.length,m.accent249(),m.emblem249(),m.serial249());}
   case "v249_accent"->{m.style249(m.paint249(),(m.accent249()+1)%ACCENT.length,m.emblem249(),m.serial249());}
   case "v249_emblem"->{m.style249(m.paint249(),m.accent249(),(m.emblem249()+1)%4,m.serial249());}
   case "v249_reactor"->{int next=(m.s.reactor249+1)%3,old=m.s.reactor249;m.s.reactor249=next;if(m.s.energy>m.s.capEnergy()){m.s.reactor249=old;PilotMod.say(p,"Discharge excess energy before switching reactor.");}}
   case "v249_gantry","v249_network"->{String key=a.equals("v249_gantry")?"gantry249":"network249";NbtCompound d=Expansion.data(m);d.putBoolean(key,!d.getBoolean(key));PilotAbilities.dirty(p);}
   case "v249_manufacture"->{
    Item out=k.equals("shell")?PilotMod.SHELL:k.equals("round")?PilotMod.ROUND:null;if(out==null)return true;
    Item metal=k.equals("shell")?Items.IRON_INGOT:Items.COPPER_INGOT;int count=k.equals("shell")?1:2;
    if(PilotMod.count(p,metal)<count||PilotMod.count(p,Items.GUNPOWDER)<1||m.s.energy<10)return true;
    PilotMod.take(p,metal,count);PilotMod.take(p,Items.GUNPOWDER,1);m.s.pay(10);PilotMod.give(p,new ItemStack(out,k.equals("shell")?2:2));
   }
   default->{}
  }m.sync();return true;
 }
 static void snapshot(ServerPlayerEntity p,NbtCompound n){MechEntity m=ControlPanelServer.resolve(p);if(m!=null){n.putBoolean("bay249",bay(m,p.getServerWorld()));n.putBoolean("docked249",docked(m,p.getServerWorld()));n.putString("paint249",COLOURS[m.paint249()]);n.putInt("accent249",m.accent249());n.putInt("emblem249",m.emblem249());n.putInt("reactor249",m.s.reactor249);n.putInt("serial249",m.serial249());n.putBoolean("gantry249",Expansion.data(m).getBoolean("gantry249"));n.putBoolean("network249",Expansion.data(m).getBoolean("network249"));}}
}
