package dev.arachnid;
import java.util.*;
import net.minecraft.entity.Entity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.inventory.*;
import net.minecraft.item.*;
import net.minecraft.nbt.*;
import net.minecraft.screen.*;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.math.*;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.recipe.RecipeType;

/** Resource transfers, compartment state and conservative navigation. */
final class BaseServices259 {
 final MechEntity m;
 final SimpleInventory magazine=new SimpleInventory(27),equipment=new SimpleInventory(27);
 final int[] seals=new int[BaseRules259.ROOMS],flood=new int[BaseRules259.ROOMS];
 final Map<UUID,Integer> chairs=new HashMap<>();
 int water,rawWater,generatorFuel,cruise=2,lights=(1<<BaseRules259.ROOMS)-1,alarm,routeDelay;
 boolean pumps=true,feed=true,supply,autoReturn,autoReactor=true,anchor,returning;
 long tickNanos;int samples;
 BaseServices259(MechEntity m){this.m=m;Arrays.fill(seals,100);}
 static boolean seated(MechEntity m,Entity e){return chair(m,e)>=0;}
 static int chair(MechEntity m,Entity e){
  if(m.getWorld().isClient)return m.oxygenView256().getCompound("Chairs259").contains(Integer.toString(e.getId()))?m.oxygenView256().getCompound("Chairs259").getInt(Integer.toString(e.getId())):-1;
  return m.base259.chairs.getOrDefault(e.getUuid(),-1);
 }
 static Vec3d chairFeet(MechEntity m,Entity e){double[] a=BaseRules259.FURNITURE[Math.max(0,chair(m,e))];return m.getPos().add(PassengerTurrets.worldVector(m,new Vec3d(a[0]*1.5,(a[1]-.18)*1.5,a[2]*1.5)));}
 static int room(MechEntity m,Entity p){double[] a=Cabin254.pos(m,p);return a==null?(WalkerMotion250.slot(m,p)==0?0:1):BaseRules259.targetRoom(a[0],a[1]);}
 boolean roomSafe(Entity p){return flood[room(m,p)]<70;}
 void impact(Vec3d from,float damage){if(!Float.isFinite(damage)||damage<2)return;int i=2;
  if(from!=null){Vec3d v=WalkerMotion250.local(m,from);i=BaseRules259.targetRoom(MathHelper.clamp(v.x,-3,2.6),MathHelper.clamp(v.z,-2.0,4.35));}
  seals[i]=Math.max(0,seals[i]-(int)Math.ceil(damage*2));alarm=80;
 }
 void tick(ServerWorld w){
  long begin=System.nanoTime();
  chairs.keySet().removeIf(id->m.getPassengerList().stream().noneMatch(e->e.getUuid().equals(id)));
  if(m.frozen()||OrbitalDrop.active(m))return;
  if(alarm>0)alarm--;
  if(m.age%20==0){
   if(anchor&&m.systems257.ballast)anchor=false;
   if(anchor)m.setVelocity(0,m.getVelocity().y,0);
   if(m.systems257.backup<=160&&generatorFuel>0&&autoReactor){generatorFuel--;m.systems257.backup=Math.min(240,m.systems257.backup+80);}
   if(autoReactor&&m.life256.wet&&m.life256.air<180)m.systems257.mode=1;
   boolean wet=m.life256.wet;int worst=0;
   for(int i=0;i<flood.length;i++){
    if(wet&&m.systems257.depth>40&&i!=1)seals[i]=Math.max(0,seals[i]-SystemsRules257.depthDamage(m.systems257.depth));
    boolean pump=pumps&&BaseRules259.canPump(seals[i],flood[i])&&m.s.pay(1);
    flood[i]=BaseRules259.flood(flood[i],seals[i],wet,pump);
    worst=Math.max(worst,flood[i]);
   }
   // Separate local flood states feed the existing emergency warning and oxygen system.
   m.systems257.flood=worst;
   if(feed&&m.systems257.power(SystemsRules257.WEAPON)){
    for(int i=0;i<magazine.size();i++){ItemStack stack=magazine.getStack(i);if(!ammo(stack))continue;int count=stack.getCount();m.loadStack(stack);if(count!=stack.getCount()){magazine.markDirty();break;}}
    for(int i=0;i<3;i++)if(m.s.loaded[i]<m.s.mag(i))m.s.beginReload(i);
   }
   if(supply&&m.systems257.power(SystemsRules257.WORKSHOP))supply(w);
   if(autoReturn&&!returning&&m.hasPassengers()&&m.garage!=null&&m.garageDimension.equals(w.getRegistryKey().getValue().toString())&&!m.life256.wet&&(m.s.energy<150||m.s.fuel==0&&m.s.energy<300||m.s.total(0)+m.s.total(1)+m.s.total(2)==0)){
    Vec3d target=Vec3d.ofBottomCenter(m.garage.south(10));if(target.squaredDistanceTo(m.getPos())<=128*128&&w.isChunkLoaded(BlockPos.ofFloored(target))){m.auto250=target;returning=true;WalkerSystems.crew(m,"Automatic return to linked garage.");}
   }
   if(returning&&m.auto250==null){returning=false;autoReturn=false;}
   for(Entity e:m.getPassengerList())if(e instanceof ServerPlayerEntity p){
    if(wet&&flood[room(m,p)]>=70&&p.isAlive())p.setAir(Math.min(p.getAir(),40));
    if(m.age%80==0&&m.systems257.depth>40)p.playSound(SoundEvents.BLOCK_IRON_DOOR_CLOSE,.25f,.45f);
    if(m.age%40==0&&(m.life256.wet&&!m.life256.online||worst>=70||m.s.shorted>0))p.playSound(SoundEvents.BLOCK_NOTE_BLOCK_PLING.value(),.55f,m.life256.wet&&!m.life256.online?1.7f:worst>=70?.65f:1.1f);
    else if(m.age%40==0&&m.s.energy>0)p.playSound(SoundEvents.BLOCK_PISTON_CONTRACT,.10f,.55f);
   }
  }
  if(m.age%10==0&&alarm>0){Vec3d q=m.getPos().add(0,3,0);w.spawnParticles(ParticleTypes.SMOKE,q.x,q.y,q.z,3,.3,.15,.3,.01);}
  tickNanos+=System.nanoTime()-begin;samples++;
  if(samples>1000){tickNanos/=2;samples/=2;}
 }
 static boolean ammo(ItemStack s){return s.isOf(PilotMod.SHELL)||s.isOf(PilotMod.ROUND)||s.isOf(PilotMod.MISSILE)||s.isOf(PilotMod.HE)||s.isOf(PilotMod.INC)||s.isOf(PilotMod.ART)||s.isOf(PilotMod.PREC);}
 void supply(ServerWorld w){
  SimpleInventory stock=m.workshop255.storage;
  // Transfer only valid smelting inputs; never move a stack without removing exactly the amount accepted.
  if(m.workshop255.machines[0].getStack(0).isEmpty()){
   for(int i=0;i<stock.size();i++){ItemStack s=stock.getStack(i);if(s.isEmpty())continue;SimpleInventory test=new SimpleInventory(s.copy());if(w.getRecipeManager().getFirstMatch(RecipeType.SMELTING,test,w).isEmpty())continue;
    m.workshop255.machines[0].setStack(0,stock.removeStack(i,1));break;}
  }
  for(int i=0;i<4;i++){SimpleInventory inv=m.workshop255.machines[i];ItemStack out=inv.getStack(2);if(out.isEmpty())continue;ItemStack left=stock.addStack(out.copy());inv.setStack(2,left);}
 }
 static boolean routeClear(MechEntity m,Vec3d d){
  var w=m.getWorld();Vec3d q=m.getPos().add(d.multiply(1.4));if(!w.isChunkLoaded(BlockPos.ofFloored(q)))return false;
  Box box=m.getBoundingBox().offset(d.x*1.4,.08,d.z*1.4);
  if(w.getBlockCollisions(m,box).iterator().hasNext())return false;
  return m.isTouchingWater()||w.getBlockCollisions(m,box.offset(0,-.7,0)).iterator().hasNext();
 }
 Vec3d heading(Vec3d target){
  Vec3d d=target.subtract(m.getPos()).multiply(1,0,1).normalize();if(d.lengthSquared()<.001)return Vec3d.ZERO;
  for(double a:new double[]{0,30,-30,60,-60,90,-90}){Vec3d v=d.rotateY((float)Math.toRadians(a));if(routeClear(m,v))return v;}
  if(m.age%20==0)WalkerSystems.crew(m,"Autopilot paused: no clear local path.");return Vec3d.ZERO;
 }
 void stock(ServerPlayerEntity p,boolean ammunition){
  if(!Cabin254.valid(m,p)||!Systems257.inRoom(m,p,"EQUIPMENT ROOM"))return;
  SimpleInventory inv=ammunition?magazine:equipment;
  Inventory view=new Inventory(){public int size(){return inv.size();}public boolean isEmpty(){return inv.isEmpty();}public ItemStack getStack(int i){return inv.getStack(i);}public ItemStack removeStack(int i,int c){return inv.removeStack(i,c);}public ItemStack removeStack(int i){return inv.removeStack(i);}public void setStack(int i,ItemStack s){inv.setStack(i,s);}public void markDirty(){inv.markDirty();}public void clear(){inv.clear();}public boolean canPlayerUse(PlayerEntity p){return p instanceof ServerPlayerEntity sp&&Cabin254.valid(m,sp)&&Systems257.inRoom(m,p,"EQUIPMENT ROOM");}public boolean isValid(int i,ItemStack s){return !ammunition||ammo(s);}};
  p.openHandledScreen(new SimpleNamedScreenHandlerFactory((id,pi,pl)->GenericContainerScreenHandler.createGeneric9x3(id,pi,view),Text.literal(ammunition?"Ammunition magazine":"Crew equipment room")));
 }
 void sit(ServerPlayerEntity p){
  if(chairs.remove(p.getUuid())!=null){m.life256.sync();return;}
  double[] a=Cabin254.pos(m,p);if(a==null||Bunk259.sleeping(m,p))return;
  for(int i=0;i<BaseRules259.FURNITURE.length;i++){double[] b=BaseRules259.FURNITURE[i];if(Math.hypot(a[0]-b[0],a[1]-b[2])<.45&&!chairs.containsValue(i)){chairs.put(p.getUuid(),i);m.life256.sync();return;}}
  PilotMod.say(p,"Approach an unoccupied chair.");
 }
 static void give(ServerPlayerEntity p,ItemStack item){if(!p.getInventory().insertStack(item)&&!item.isEmpty())p.dropItem(item,false);}
 static int aimedBreaker(MechEntity m,PlayerEntity p){
  double[] a=Cabin254.pos(m,p);if(a==null||!"ENGINE ROOM".equals(CabinLayout254.room(a[0],a[1])))return -1;
  Vec3d eye=WalkerMotion250.local(m,p.getEyePos()),d=p.getRotationVec(1).rotateY((float)Math.toRadians(m.getYaw()-180));int best=-1;double near=Double.POSITIVE_INFINITY;
  for(int i=0;i<4;i++){double z=1.42+i*.20;double t=LeverLayout252.intersect(eye.x,eye.y,eye.z,d.x,d.y,d.z,-1.29,2.59,z-.078,-1.20,2.78,z+.078);if(t<near){near=t;best=i;}}
  return best;
 }
 static boolean execute(ServerPlayerEntity p,String action,String arg){
  if(!action.startsWith("v259_"))return false;MechEntity m=ControlPanelServer.resolve(p);if(m==null||!Cabin254.valid(m,p))return true;BaseServices259 b=m.base259;boolean engineer=m.engineer(p),owner=m.canOperate(p);
  if(action.equals("v259_spawn")){Bunk259.bind(m,p);return true;}
  if(action.equals("v259_unspawn")){NbtCompound d=PilotAbilities.data(p);d.remove("BunkMech259");d.remove("BunkWorld259");PilotAbilities.dirty(p);return true;}
  if(Bunk259.sleeping(m,p))return true;
  switch(action){
   case "v259_chair"->b.sit(p);
   case "v259_magazine"->b.stock(p,true);
   case "v259_equipment"->b.stock(p,false);
   case "v259_waterload"->{if(engineer&&b.water+b.rawWater<16&&PilotMod.count(p,Items.WATER_BUCKET)>0){PilotMod.take(p,Items.WATER_BUCKET,1);b.water++;give(p,new ItemStack(Items.BUCKET));}}
   case "v259_intake"->{if(engineer&&m.life256.wet&&b.water+b.rawWater<16&&m.s.pay(8))b.rawWater++;}
   case "v259_purify"->{if(engineer&&b.rawWater>0&&m.s.pay(5)){b.rawWater--;b.water++;}}
   case "v259_draw"->{if(engineer&&b.water>0&&PilotMod.count(p,Items.BUCKET)>0){PilotMod.take(p,Items.BUCKET,1);b.water--;give(p,new ItemStack(Items.WATER_BUCKET));}}
   case "v259_shower"->{double[] a=Cabin254.pos(m,p);if(a!=null&&a[1]>4.05&&Systems257.inRoom(m,p,"CREW BERTHS")&&b.water>0&&(p.hasStatusEffect(StatusEffects.POISON)||p.hasStatusEffect(StatusEffects.SLOWNESS)||p.hasStatusEffect(StatusEffects.BLINDNESS))&&m.s.pay(20)){b.water--;p.removeStatusEffect(StatusEffects.POISON);p.removeStatusEffect(StatusEffects.SLOWNESS);p.removeStatusEffect(StatusEffects.BLINDNESS);}}
   case "v259_genfuel"->{if(engineer&&b.generatorFuel<16&&PilotMod.count(p,Items.COAL)>0){PilotMod.take(p,Items.COAL,1);b.generatorFuel++;}}
   case "v259_gen"->{if(engineer&&b.generatorFuel>0&&m.systems257.backup<=160){b.generatorFuel--;m.systems257.backup+=80;}}
   case "v259_anchor"->{if(owner&&m.isTouchingWater()&&m.isOnGround()){b.anchor=!b.anchor;m.auto250=null;}}
   case "v259_cruise"->{if(owner)b.cruise=(b.cruise+1)%4;}
   case "v259_pumps"->{if(engineer)b.pumps=!b.pumps;}
   case "v259_feed"->{if(engineer)b.feed=!b.feed;}
   case "v259_supply"->{if(engineer)b.supply=!b.supply;}
   case "v259_return"->{if(owner)b.autoReturn=!b.autoReturn;}
   case "v259_reactor"->{if(engineer)b.autoReactor=!b.autoReactor;}
   case "v259_coolant"->{if(engineer&&b.water>0&&m.s.heat>0&&m.s.pay(5)){b.water--;m.s.heat=Math.max(0,m.s.heat-20);}}
   case "v259_roomlight"->{if(engineer)b.lights^=1<<room(m,p);}
   case "v259_repairroom"->{int i=room(m,p);if(engineer&&b.seals[i]<100&&PilotMod.count(p,PilotMod.SPARE)>0&&m.s.pay(25)){PilotMod.take(p,PilotMod.SPARE,1);b.seals[i]=100;}}
   case "v259_recycle"->{if(engineer&&PilotMod.count(p,Items.LEATHER_BOOTS)>0&&m.s.pay(10)){PilotMod.take(p,Items.LEATHER_BOOTS,1);give(p,new ItemStack(Items.LEATHER,1));}}
   case "v259_drone"->{if(owner&&Systems257.inRoom(m,p,"DRONE HANGAR")&&m.systems257.still()){DroneEntity drone=Expansion.drone(p);if(drone==null){if(!PilotAbilities.cooldown(p,"droneCd")&&Expansion.deployDrone(p)){PilotAbilities.cd(p,"droneCd",1200);b.alarm=20;}}else{drone.order="dock";b.alarm=20;}}}
   case "v259_profile"->{if(owner)PilotMod.say(p,"Base services mean "+(b.samples==0?0:b.tickNanos/b.samples/1000)+" microseconds/tick; "+b.samples+" samples.");}
  }
  m.sync();m.life256.sync();return true;
 }
 void snapshot(NbtCompound n){n.putInt("Water259",water);n.putInt("RawWater259",rawWater);n.putInt("GenFuel259",generatorFuel);n.putIntArray("Seals259",seals);n.putIntArray("Floods259",flood);n.putInt("Cruise259",cruise);n.putInt("Lights259",lights);n.putInt("Alarm259",alarm);n.putBoolean("Pumps259",pumps);n.putBoolean("Feed259",feed);n.putBoolean("Supply259",supply);n.putBoolean("Return259",autoReturn);n.putBoolean("Reactor259",autoReactor);n.putBoolean("Anchor259",anchor);NbtCompound c=new NbtCompound();for(Entity e:m.getPassengerList()){int i=chair(m,e);if(i>=0)c.putInt(Integer.toString(e.getId()),i);}n.put("Chairs259",c);}
 void write(NbtCompound n){snapshot(n);Workshop250.writeInv(n,"Magazine259",magazine);Workshop250.writeInv(n,"Equipment259",equipment);}
 void read(NbtCompound n){water=BaseRules259.clamp(n.getInt("Water259"),16);rawWater=BaseRules259.clamp(n.getInt("RawWater259"),16-water);generatorFuel=BaseRules259.clamp(n.getInt("GenFuel259"),16);int[] a=n.getIntArray("Seals259"),f=n.getIntArray("Floods259");for(int i=0;i<seals.length;i++){seals[i]=i<a.length?BaseRules259.clamp(a[i],100):100;flood[i]=i<f.length?BaseRules259.clamp(f[i],100):0;}cruise=n.contains("Cruise259")?BaseRules259.clamp(n.getInt("Cruise259"),3):2;lights=n.contains("Lights259")?n.getInt("Lights259")&((1<<BaseRules259.ROOMS)-1):(1<<BaseRules259.ROOMS)-1;pumps=!n.contains("Pumps259")||n.getBoolean("Pumps259");feed=!n.contains("Feed259")||n.getBoolean("Feed259");supply=n.getBoolean("Supply259");autoReturn=n.getBoolean("Return259");autoReactor=!n.contains("Reactor259")||n.getBoolean("Reactor259");anchor=n.getBoolean("Anchor259");Workshop250.readInv(n,"Magazine259",magazine);Workshop250.readInv(n,"Equipment259",equipment);}
 void death(){m.systems257.drop(magazine);m.systems257.drop(equipment);}
}
