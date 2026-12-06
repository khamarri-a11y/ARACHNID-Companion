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
 int backup=240,depth,flood,mode=1,breakers,locks,manual,foam=8,sonarRange=-1,sonarContacts,airlockTicks,ramp,airlockDoor;boolean entering;float lightYaw;final Map<UUID,Integer> camera=new HashMap<>();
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
 static boolean rear(MechEntity m,PlayerEntity p){double[] a=Cabin254.pos(m,p);return a!=null&&"AIRLOCK".equals(CabinLayout254.room(a[0],a[1]));}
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
   if(!m.life256.wet&&depth==0&&!m.isTouchingWater())ballast=false;
   if(backup<240&&!m.life256.wet&&m.life256.canRun()&&m.s.energy>150&&m.s.pay(2))backup=Math.min(240,backup+2);
   if(foam>0&&m.hasPassengers()){for(Entity e:m.getPassengerList())if(e.isOnFire()&&m.s.pay(5)){e.extinguish();foam--;if(foam==0)break;}}
   if(lights&&m.s.pay(2)){Vec3d start=m.getPos().add(0,4,0),dir=PassengerTurrets.worldVector(m,new Vec3d(Math.sin(lightYaw),-.15,-Math.cos(lightYaw)));for(int j=2;j<=16;j+=3){Vec3d q=start.add(dir.multiply(j));w.spawnParticles(ParticleTypes.END_ROD,q.x,q.y,q.z,1,.06,.06,.06,0);}}else if(lights)lights=false;
   if(m.life256.wet&&m.age%100==0&&m.s.pay(3)){Vec3d a=m.getPos().add(0,4,0);var h=w.raycast(new RaycastContext(a,a.add(0,-32,0),RaycastContext.ShapeType.COLLIDER,RaycastContext.FluidHandling.NONE,m));sonarRange=h.getType()==HitResult.Type.MISS?-1:(int)h.getPos().distanceTo(a);sonarContacts=w.getOtherEntities(m,m.getBoundingBox().expand(24),e->e instanceof net.minecraft.entity.LivingEntity&&e.getVehicle()!=m).size();}
  }
  int target=m.hatch>0&&!m.life256.wet?10:0;ramp+=Integer.compare(target,ramp);camera.keySet().removeIf(id->m.getPassengerList().stream().noneMatch(e->e.getUuid().equals(id)));
  if(airlockUser!=null){ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(airlockUser);
   if(p==null||!Cabin254.valid(m,p)||!rear(m,p)||!still()){airlockUser=null;airlockTicks=0;}
   else{airlockTicks++;if(airlockTicks>=40&&(entering?airlockDoor==0:airlockDoor==10)&&m.cabin254.doors[8]==0){
    if(!entering){Vec3d at=m.getPos().add(PassengerTurrets.worldVector(m,new Vec3d(7.9,2.18,2.61)));
     if(!w.isChunkLoaded(BlockPos.ofFloored(at))||w.getBlockCollisions(p,p.getBoundingBox().offset(at.subtract(p.getPos()))).iterator().hasNext())PilotMod.say(p,"Exit blocked; airlock remained sealed.");
     else{p.stopRiding();p.requestTeleport(at.x,at.y,at.z);PilotMod.say(p,"Airlock cycle complete. You are outside.");}}
    else PilotMod.say(p,"Airlock equalised. Enter the cabin.");
    airlockUser=null;airlockTicks=0;
   }}
  }
  int hatchTarget=airlockUser==null||m.cabin254.doors[8]>0?0:entering?(airlockTicks>=10&&airlockTicks<25?10:0):(airlockTicks>=20?10:0);
  airlockDoor+=Integer.compare(hatchTarget,airlockDoor);
  rest.entrySet().removeIf(e->{ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(e.getKey());if(p==null||!Cabin254.valid(m,p)||!still()||!inRoom(m,p,"LIVING ROOM"))return true;if(m.age>=e.getValue()){p.addExhaustion(2);PilotMod.say(p,"Rest completed.");return true;}return false;});
 }
 void openStorage(ServerPlayerEntity p,boolean food){
  if(!Cabin254.valid(m,p)||!(food?inRoom(m,p,"KITCHEN"):inRoom(m,p,"LIVING ROOM")))return;
  if(!food&&!lockers.containsKey(p.getUuid())&&lockers.size()>=32){PilotMod.say(p,"Personal locker limit reached.");return;}
  SimpleInventory stock=food?fridge:lockers.computeIfAbsent(p.getUuid(),k->new SimpleInventory(9));
  Inventory view=new Inventory(){public int size(){return stock.size();}public boolean isEmpty(){return stock.isEmpty();}public ItemStack getStack(int i){return stock.getStack(i);}public ItemStack removeStack(int i,int c){return stock.removeStack(i,c);}public ItemStack removeStack(int i){return stock.removeStack(i);}public void setStack(int i,ItemStack s){stock.setStack(i,s);}public void markDirty(){stock.markDirty();}public boolean canPlayerUse(PlayerEntity p){return p instanceof ServerPlayerEntity sp&&Cabin254.valid(m,sp)&&(food?inRoom(m,p,"KITCHEN"):inRoom(m,p,"LIVING ROOM"));}public void clear(){stock.clear();}public boolean isValid(int i,ItemStack s){return !food||s.isFood();}};
  p.openHandledScreen(new SimpleNamedScreenHandlerFactory((id,inv,pl)->new GenericContainerScreenHandler(ScreenHandlerType.GENERIC_9X1,id,inv,view,1),Text.literal(food?"Food supplies":"Personal locker")));
 }
 static int number(String k,int max){try{int i=Integer.parseInt(k);return i>=0&&i<max?i:-1;}catch(NumberFormatException e){return -1;}}
 static boolean execute(ServerPlayerEntity p,String a,String k){
  if(!a.startsWith("v257_"))return false;MechEntity m=ControlPanelServer.resolve(p);if(m==null||!Cabin254.valid(m,p))return true;Systems257 s=m.systems257;
  switch(a){
   case "v257_locker"->s.openStorage(p,false);
   case "v257_fridge"->s.openStorage(p,true);
   case "v257_rest"->{if(s.still()&&inRoom(m,p,"LIVING ROOM")&&!s.rest.containsKey(p.getUuid())){s.rest.put(p.getUuid(),m.age+200);PilotMod.say(p,"Rest here for 10 seconds.");}}
   case "v257_airlock"->{if(rear(m,p)&&s.still()&&s.airlockUser==null&&s.airlockDoor==0&&!s.doorOccupied(8)&&m.cabin254.walkers.values().stream().filter(pos->"AIRLOCK".equals(CabinLayout254.room(pos[0],pos[1]))).count()==1){s.airlockUser=p.getUuid();s.entering=false;s.airlockTicks=0;PilotMod.say(p,"Airlock exit cycle: remain at aft end for 2 seconds.");}}
   case "v257_door"->{int i=number(k,Rooms255.DOORS.length);double[] pos=Cabin254.pos(m,p);if(i>=0&&pos!=null&&Rooms255.near(pos[0],pos[1],i)&&((s.locks&(1<<i))==0||m.canOperate(p)||s.insideDoor(pos,i))&&!(i==8&&s.airlockUser!=null))s.manual^=1<<i;}
   case "v257_ballast"->{if(s.seatedPilot(p)&&m.isTouchingWater())s.ballast=!s.ballast;}
   case "v257_lights"->{if(s.seatedPilot(p))s.lights=!s.lights;}
   case "v257_aimlight"->{if(s.seatedPilot(p)){Vec3d d=p.getRotationVec(1).rotateY((float)Math.toRadians(m.getYaw()-180));s.lightYaw=(float)Math.atan2(d.x,-d.z);}}
   case "v257_camera"->{if(Cabin254.walking(m,p)||s.seatedPilot(p)){int v=(s.camera.getOrDefault(p.getUuid(),0)+1)%5;s.camera.put(p.getUuid(),v);}}
   case "v257_cook"->{if(inRoom(m,p,"KITCHEN"))m.workshop255.open(p,11);}
   case "v257_hangar"->{if(inRoom(m,p,"DRONE HANGAR"))ControlPanelServer.openCockpit251(p,2,false);}
   case "v257_power"->{if(s.engine(p))s.mode=(s.mode+1)%4;}
   case "v257_breaker"->{int i=number(k,4);if(i>=0&&s.engine(p))s.breakers^=1<<i;}
   case "v257_lock"->{int i=number(k,Rooms255.DOORS.length);if(i>=0&&s.seatedPilot(p))s.locks^=1<<i;}
   case "v257_scrubber"->{if(s.engine(p))s.scrubber=!s.scrubber;}
   case "v257_foam"->{if(s.engine(p)&&s.foam<=4&&PilotMod.count(p,Items.SNOWBALL)>=4){PilotMod.take(p,Items.SNOWBALL,4);s.foam+=4;}}
   case "v257_replace"->{int i=number(k,3);if(i>=0&&s.engine(p)&&s.still()&&inRoom(m,p,"ENGINE ROOM")&&m.s.parts[i]<100&&m.s.energy>=35&&PilotMod.count(p,PilotMod.SPARE)>0&&m.s.pay(35)){PilotMod.take(p,PilotMod.SPARE,1);m.s.parts[i]=100;if(i==2)s.flood=0;}}
   case "v257_drain"->{if(s.engine(p)&&m.s.parts[2]>=50&&m.s.pay(25))s.flood=Math.max(0,s.flood-25);}
   case "v257_mine"->{if(s.seatedPilot(p)&&s.still()&&s.power(SystemsRules257.WORKSHOP)&&m.s.energy>=25&&m.s.energy-25>=SystemsRules257.reserve(s.mode)&&!p.isCreative()){
    var hit=p.raycast(8,1,false);if(hit instanceof net.minecraft.util.hit.BlockHitResult b&&hit.getType()==HitResult.Type.BLOCK){BlockPos pos=b.getBlockPos();var w=p.getServerWorld();var block=w.getBlockState(pos);
     if(w.getWorldBorder().contains(pos)&&w.canPlayerModifyAt(p,pos)&&w.getBlockEntity(pos)==null&&block.getHardness(w,pos)>=0&&p.getMainHandStack().getItem() instanceof PickaxeItem&&p.getMainHandStack().isSuitableFor(block)&&p.interactionManager.tryBreakBlock(pos))m.s.pay(25);
    }
   }}
   case "v257_nav"->{PilotMod.say(p,"Position "+m.getBlockPos().toShortString()+" | seabed depth "+s.depth+" | sonar floor "+s.sonarRange+" | contacts "+s.sonarContacts+(m.auto250==null?" | manual":" | route active"));}
  }m.sync();m.life256.sync();return true;
 }
 boolean insideDoor(double[] p,int i){double[] a=Rooms255.DOORS[i];return i<5?Math.abs(p[0])>.68:i==8?p[1]>1.15:i==7?p[1]>1.15:Math.abs(p[0])>1.8;}
 boolean doorOccupied(int i){double[] a=Rooms255.DOORS[i];for(double[] p:m.cabin254.walkers.values())if(Rooms255.inDoor(p[0],p[1],i))return true;return false;}
 boolean canMove(ServerPlayerEntity p,double[] a,double[] q){if(airlockUser==null)return true;boolean from="AIRLOCK".equals(CabinLayout254.room(a[0],a[1])),to="AIRLOCK".equals(CabinLayout254.room(q[0],q[1]));return from==to&&!Rooms255.inDoor(q[0],q[1],8);}
 boolean doorOpen(int i,boolean near){if(i==8&&(airlockUser!=null||airlockDoor>0))return false;return (manual&(1<<i))!=0||near&&(locks&(1<<i))==0;}
 boolean canBoard(ServerPlayerEntity p){if(!m.life256.wet)return p.squaredDistanceTo(m)<=121;Vec3d pos=WalkerMotion250.local(m,p.getPos());return airlockUser==null&&airlockDoor==0&&pos.x>1.5&&Math.abs(pos.z-1.74)<2.4&&p.squaredDistanceTo(m)<144&&!doorOccupied(8);}
 void boarded(ServerPlayerEntity p){if(!m.life256.wet)return;m.cabin254.walkers.put(p.getUuid(),new double[]{2.25,1.74});entering=true;airlockUser=p.getUuid();airlockTicks=0;m.cabin254.sync();PilotMod.say(p,"Airlock entry: wait for pressure equalisation.");}
 static int aimedDoor(MechEntity m,PlayerEntity p){
  double[] a=Cabin254.pos(m,p);if(a==null)return -1;Vec3d eye=WalkerMotion250.local(m,p.getEyePos()),d=p.getRotationVec(1).rotateY((float)Math.toRadians(m.getYaw()-180));
  int best=-1;double dist=1.65;
  for(int i=0;i<Rooms255.DOORS.length;i++){if(!Rooms255.near(a[0],a[1],i))continue;double[] q=Rooms255.DOORS[i];double x=q[0]*.57,z=q[1];boolean turn=q.length>3&&q[3]==1;
   for(int s:new int[]{-1,1}){Vec3d target=turn?new Vec3d(x+q[2]+.11,2.145,z+s*.105):new Vec3d(x+s*.105,2.145,z+q[2]+.11);Vec3d v=target.subtract(eye);double t=v.dotProduct(d);if(t>0&&t<dist&&v.subtract(d.multiply(t)).lengthSquared()<.018){dist=t;best=i;}}
  }return best;
 }
 void snapshot(NbtCompound n){n.putInt("Backup257",backup);n.putInt("Depth257",depth);n.putInt("Flood257",flood);n.putInt("Mode257",mode);n.putInt("Breakers257",breakers);n.putInt("Locks257",locks);n.putInt("Foam257",foam);n.putInt("Sonar257",sonarRange);n.putInt("Contacts257",sonarContacts);n.putInt("Ramp257",ramp);n.putInt("AirlockDoor257",airlockDoor);n.putFloat("LightYaw257",lightYaw);NbtCompound views=new NbtCompound();for(Entity e:m.getPassengerList())views.putInt(Integer.toString(e.getId()),camera.getOrDefault(e.getUuid(),0));n.put("Cameras257",views);n.putBoolean("Scrubber257",scrubber);n.putBoolean("Ballast257",ballast);n.putBoolean("Lights257",lights);}
 static void snapshot(ServerPlayerEntity p,NbtCompound n){MechEntity m=ControlPanelServer.resolve(p);if(m!=null)m.systems257.snapshot(n);}
 void write(NbtCompound n){snapshot(n);Workshop250.writeInv(n,"Fridge257",fridge);NbtList ls=new NbtList();for(var e:lockers.entrySet()){NbtCompound a=new NbtCompound();a.putUuid("Owner",e.getKey());Workshop250.writeInv(a,"Items",e.getValue());ls.add(a);}n.put("Lockers257",ls);}
 void read(NbtCompound n){backup=n.contains("Backup257")?SystemsRules257.clamp(n.getInt("Backup257"),240):240;flood=SystemsRules257.clamp(n.getInt("Flood257"),100);mode=n.contains("Mode257")?n.getInt("Mode257")&3:1;breakers=n.getInt("Breakers257")&15;locks=n.getInt("Locks257")&511;foam=n.contains("Foam257")?SystemsRules257.clamp(n.getInt("Foam257"),8):8;scrubber=!n.contains("Scrubber257")||n.getBoolean("Scrubber257");ballast=n.getBoolean("Ballast257");lights=n.getBoolean("Lights257");Workshop250.readInv(n,"Fridge257",fridge);lockers.clear();NbtList ls=n.getList("Lockers257",10);for(int i=0;i<Math.min(32,ls.size());i++){NbtCompound a=ls.getCompound(i);if(!a.containsUuid("Owner"))continue;SimpleInventory v=new SimpleInventory(9);Workshop250.readInv(a,"Items",v);lockers.put(a.getUuid("Owner"),v);}}
 void death(){for(SimpleInventory inv:lockers.values())drop(inv);drop(fridge);lockers.clear();}
 void drop(SimpleInventory inv){for(int i=0;i<inv.size();i++)if(!inv.getStack(i).isEmpty())m.dropStack(inv.removeStack(i));}
}
