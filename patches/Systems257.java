package dev.arachnid;
import java.util.*;
import net.minecraft.entity.Entity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.inventory.*;
import net.minecraft.item.*;
import net.minecraft.nbt.*;
import net.minecraft.registry.tag.FluidTags;
import net.minecraft.screen.*;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.text.Text;
import net.minecraft.util.math.*;
import net.minecraft.world.RaycastContext;
import net.minecraft.util.hit.HitResult;
import net.minecraft.particle.ParticleTypes;

/** Server-owned life-support, engineering, security and crew service extensions. */
final class Systems257 {
 final MechEntity m;
 int backup=240,depth,flood,mode=1,breakers,locks,manual,foam=8,sonarRange=-1,sonarContacts,sonarStructures,airlockTicks,ramp;
 boolean scrubber=true,ballast,lights,autoBallast=true;
 UUID airlockUser;
 final Map<UUID,SimpleInventory> lockers=new HashMap<>();
 final SimpleInventory fridge=new SimpleInventory(9);
 final Map<UUID,Integer> rest=new HashMap<>();
 Systems257(MechEntity m){this.m=m;}
 boolean seatedPilot(ServerPlayerEntity p){return Cabin254.valid(m,p)&&m.canOperate(p);}
 boolean engine(ServerPlayerEntity p){return Cabin254.valid(m,p)&&m.engineer(p);}
 boolean allowed(int system){return SystemsRules257.permitted(breakers,system);}
 boolean payLife(double cost){
  if(!allowed(SystemsRules257.LIFE))return false;
  int need=(int)Math.ceil(cost);
  if(m.life256.canRun()&&m.s.pay(cost))return true;
  if(backup>=need&&m.s.parts[2]>0){backup-=need;return true;}return false;
 }
 boolean lifeAvailable(){return allowed(SystemsRules257.LIFE)&&!m.frozen()&&!OrbitalDrop.active(m)&&m.s.parts[2]>0&&(m.life256.canRun()||backup>0);}
 boolean power(int system){return allowed(system)&&m.s.energy>SystemsRules257.reserve(mode);}
 boolean still(){return m.getVelocity().horizontalLengthSquared()<.003&&Math.abs(m.getVelocity().y)<.06&&!OrbitalDrop.active(m);}
 static boolean inRoom(MechEntity m,PlayerEntity p,String name){double[] a=Cabin254.pos(m,p);return a!=null&&name.equals(CabinLayout254.room(a[0],a[1]));}
 static boolean rear(MechEntity m,PlayerEntity p){double[] a=Cabin254.pos(m,p);return a!=null&&Math.abs(a[0])<.45&&a[1]>3.95;}
 static boolean dry(MechEntity m){var n=m.oxygenView256();return n.getBoolean("Online")&&n.getInt("Flood257")<70;}
 int measureDepth(){BlockPos b=BlockPos.ofFloored(m.getPos().add(0,4,0));int d=0;while(d<96&&m.getWorld().getFluidState(b.up(d)).isIn(FluidTags.WATER))d++;return d;}
 void tick(ServerWorld w){
  if(m.frozen()||OrbitalDrop.active(m))return;
  if(m.age%20==0){
   depth=m.life256.wet?measureDepth():0;
   int damage=SystemsRules257.depthDamage(depth);
   if(damage>0)m.s.parts[2]=Math.max(0,m.s.parts[2]-damage);
   flood=SystemsRules257.flood(flood,m.life256.wet,m.s.parts[2]);
   if(m.life256.wet&&autoBallast&&m.hasPassengers()&&(m.life256.air<=60||flood>=70||!lifeAvailable()))ballast=true;
   if(!m.life256.wet&&depth==0)ballast=false;
   if(backup<240&&!m.life256.wet&&m.life256.canRun()&&m.s.energy>150&&m.s.pay(2))backup=Math.min(240,backup+2);
   if(foam>0&&m.hasPassengers()){for(Entity e:m.getPassengerList())if(e.isOnFire()&&m.s.pay(5)){e.extinguish();foam--;if(foam==0)break;}}
   if(lights&&m.s.pay(2)){Vec3d start=m.getPos().add(0,4,0),dir=PassengerTurrets.worldVector(m,new Vec3d(0,-.15,-1));for(int j=2;j<=16;j+=3){Vec3d q=start.add(dir.multiply(j));w.spawnParticles(ParticleTypes.END_ROD,q.x,q.y,q.z,1,.06,.06,.06,0);}}else if(lights)lights=false;
   if(m.life256.wet&&m.age%100==0&&m.s.pay(3)){Vec3d a=m.getPos().add(0,4,0);var h=w.raycast(new RaycastContext(a,a.add(0,-32,0),RaycastContext.ShapeType.COLLIDER,RaycastContext.FluidHandling.NONE,m));sonarRange=h.getType()==HitResult.Type.MISS?-1:(int)h.getPos().distanceTo(a);sonarContacts=w.getOtherEntities(m,m.getBoundingBox().expand(24),e->e instanceof net.minecraft.entity.LivingEntity&&e.getVehicle()!=m).size();}
  }
  int target=m.hatch>0&&!m.life256.wet?10:0;ramp+=Integer.compare(target,ramp);
  if(airlockUser!=null){ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(airlockUser);if(p==null||!Cabin254.valid(m,p)||!rear(m,p)||!still()){airlockUser=null;airlockTicks=0;}else if(++airlockTicks>=40){airlockUser=null;airlockTicks=0;p.stopRiding();Vec3d at=m.getPos().add(PassengerTurrets.worldVector(m,new Vec3d(0,1.6,8.5)));if(w.isSpaceEmpty(p,p.getBoundingBox().offset(at.subtract(p.getPos())))){p.requestTeleport(at.x,at.y,at.z);}PilotMod.say(p,"Airlock cycle complete. You are outside.");}}
  rest.entrySet().removeIf(e->{ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(e.getKey());if(p==null||!Cabin254.valid(m,p)||!still()||!inRoom(m,p,"LIVING ROOM"))return true;if(m.age>=e.getValue()){p.heal(2);PilotMod.say(p,"Rest completed.");return true;}return false;});
 }
 void openStorage(ServerPlayerEntity p,boolean food){
  if(!Cabin254.valid(m,p)||!inRoom(m,p,"LIVING ROOM"))return;
  if(!food&&!lockers.containsKey(p.getUuid())&&lockers.size()>=32){PilotMod.say(p,"Personal locker limit reached.");return;}
  SimpleInventory stock=food?fridge:lockers.computeIfAbsent(p.getUuid(),k->new SimpleInventory(9));
  Inventory view=new Inventory(){public int size(){return stock.size();}public boolean isEmpty(){return stock.isEmpty();}public ItemStack getStack(int i){return stock.getStack(i);}public ItemStack removeStack(int i,int c){return stock.removeStack(i,c);}public ItemStack removeStack(int i){return stock.removeStack(i);}public void setStack(int i,ItemStack s){stock.setStack(i,s);}public void markDirty(){stock.markDirty();}public boolean canPlayerUse(PlayerEntity p){return p instanceof ServerPlayerEntity sp&&Cabin254.valid(m,sp)&&inRoom(m,p,"LIVING ROOM");}public void clear(){stock.clear();}public boolean isValid(int i,ItemStack s){return !food||s.isFood();}};
  p.openHandledScreen(new SimpleNamedScreenHandlerFactory((id,inv,pl)->new GenericContainerScreenHandler(ScreenHandlerType.GENERIC_9X1,id,inv,view,1),Text.literal(food?"Food supplies":"Personal locker")));
 }
 static int number(String k,int max){try{int i=Integer.parseInt(k);return i>=0&&i<max?i:-1;}catch(NumberFormatException e){return -1;}}
 static boolean execute(ServerPlayerEntity p,String a,String k){
  if(!a.startsWith("v257_"))return false;MechEntity m=ControlPanelServer.resolve(p);if(m==null||!Cabin254.valid(m,p))return true;Systems257 s=m.systems257;
  switch(a){
   case "v257_locker"->s.openStorage(p,false);
   case "v257_fridge"->s.openStorage(p,true);
   case "v257_rest"->{if(s.still()&&inRoom(m,p,"LIVING ROOM")&&!s.rest.containsKey(p.getUuid())){s.rest.put(p.getUuid(),m.age+200);PilotMod.say(p,"Rest here for 10 seconds.");}}
   case "v257_airlock"->{if(rear(m,p)&&s.still()&&s.airlockUser==null){s.airlockUser=p.getUuid();s.airlockTicks=0;PilotMod.say(p,"Airlock exit cycle: remain at aft end for 2 seconds.");}}
   case "v257_door"->{int i=number(k,Rooms255.DOORS.length);double[] pos=Cabin254.pos(m,p);if(i>=0&&pos!=null&&Rooms255.near(pos[0],pos[1],i)&&((s.locks&(1<<i))==0||m.canOperate(p)))s.manual^=1<<i;}
   case "v257_ballast"->{if(s.seatedPilot(p)&&m.life256.wet)s.ballast=!s.ballast;}
   case "v257_lights"->{if(s.seatedPilot(p))s.lights=!s.lights;}
   case "v257_power"->{if(s.engine(p))s.mode=(s.mode+1)%4;}
   case "v257_breaker"->{int i=number(k,4);if(i>=0&&s.engine(p))s.breakers^=1<<i;}
   case "v257_lock"->{int i=number(k,Rooms255.DOORS.length);if(i>=0&&s.seatedPilot(p))s.locks^=1<<i;}
   case "v257_scrubber"->{if(s.engine(p))s.scrubber=!s.scrubber;}
   case "v257_foam"->{if(s.engine(p)&&s.foam<=4&&PilotMod.count(p,Items.SNOWBALL)>=4){PilotMod.take(p,Items.SNOWBALL,4);s.foam+=4;}}
   case "v257_replace"->{int i=number(k,3);if(i>=0&&s.engine(p)&&s.still()&&inRoom(m,p,"ENGINE ROOM")&&m.s.parts[i]<100&&m.s.energy>=35&&PilotMod.count(p,PilotMod.SPARE)>0&&m.s.pay(35)){PilotMod.take(p,PilotMod.SPARE,1);m.s.parts[i]=100;if(i==2)s.flood=0;}}
   case "v257_drain"->{if(s.engine(p)&&m.s.parts[2]>=50&&m.s.pay(25))s.flood=Math.max(0,s.flood-25);}
   case "v257_nav"->{PilotMod.say(p,"Position "+m.getBlockPos().toShortString()+" | seabed depth "+s.depth+" | sonar floor "+s.sonarRange+" | contacts "+s.sonarContacts+(m.auto250==null?" | manual":" | route active"));}
  }m.sync();m.life256.sync();return true;
 }
 void snapshot(NbtCompound n){n.putInt("Backup257",backup);n.putInt("Depth257",depth);n.putInt("Flood257",flood);n.putInt("Mode257",mode);n.putInt("Breakers257",breakers);n.putInt("Locks257",locks);n.putInt("Foam257",foam);n.putInt("Sonar257",sonarRange);n.putInt("Contacts257",sonarContacts);n.putInt("Ramp257",ramp);n.putBoolean("Scrubber257",scrubber);n.putBoolean("Ballast257",ballast);n.putBoolean("Lights257",lights);}
 static void snapshot(ServerPlayerEntity p,NbtCompound n){MechEntity m=ControlPanelServer.resolve(p);if(m!=null)m.systems257.snapshot(n);}
 void write(NbtCompound n){snapshot(n);Workshop250.writeInv(n,"Fridge257",fridge);NbtList ls=new NbtList();for(var e:lockers.entrySet()){NbtCompound a=new NbtCompound();a.putUuid("Owner",e.getKey());Workshop250.writeInv(a,"Items",e.getValue());ls.add(a);}n.put("Lockers257",ls);}
 void read(NbtCompound n){backup=n.contains("Backup257")?SystemsRules257.clamp(n.getInt("Backup257"),240):240;flood=SystemsRules257.clamp(n.getInt("Flood257"),100);mode=n.contains("Mode257")?n.getInt("Mode257")&3:1;breakers=n.getInt("Breakers257")&15;locks=n.getInt("Locks257")&31;foam=n.contains("Foam257")?SystemsRules257.clamp(n.getInt("Foam257"),8):8;scrubber=!n.contains("Scrubber257")||n.getBoolean("Scrubber257");ballast=n.getBoolean("Ballast257");lights=n.getBoolean("Lights257");Workshop250.readInv(n,"Fridge257",fridge);lockers.clear();NbtList ls=n.getList("Lockers257",10);for(int i=0;i<Math.min(32,ls.size());i++){NbtCompound a=ls.getCompound(i);if(!a.containsUuid("Owner"))continue;SimpleInventory v=new SimpleInventory(9);Workshop250.readInv(a,"Items",v);lockers.put(a.getUuid("Owner"),v);}}
 void death(){for(SimpleInventory inv:lockers.values())drop(inv);drop(fridge);lockers.clear();}
 void drop(SimpleInventory inv){for(int i=0;i<inv.size();i++)if(!inv.getStack(i).isEmpty())m.dropStack(inv.removeStack(i));}
}
