package dev.arachnid;
import java.util.*;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.entity.*;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.inventory.*;
import net.minecraft.item.*;
import net.minecraft.nbt.*;
import net.minecraft.screen.*;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.*;
import net.minecraft.util.hit.*;
import net.minecraft.util.math.*;

final class Workshop250 {
 static final int JOB_LIMIT=16;
 static void register(){UseBlockCallback.EVENT.register((player,world,hand,hit)->{
  if(hand!=Hand.MAIN_HAND||!world.getBlockState(hit.getBlockPos()).isOf(PilotMod.GARAGE))return ActionResult.PASS;
  if(world.isClient)return ActionResult.PASS;
  if(!(player instanceof ServerPlayerEntity p)||!PilotMod.pilot(p)||p.isSpectator())return ActionResult.PASS;
  MechEntity m=PilotMod.linked(p);if(m!=null&&m.canOperate(p)&&hit.getBlockPos().equals(m.garage)&&Expansion.garageReady(m,p.getServerWorld())){ControlPanelServer.open(p);return ActionResult.SUCCESS;}return ActionResult.PASS;
 });}
 static boolean dock(MechEntity m,ServerPlayerEntity p){return m.canOperate(p)&&WalkerSystems.docked(m,p.getServerWorld())&&p.getBlockPos().isWithinDistance(m.garage,8);}
 static void inventory(MechEntity m,ServerPlayerEntity p,boolean parts){
  if(parts?!dock(m,p):!m.authorized(p)||p.getVehicle()!=m)return;
  SimpleInventory stock=parts?m.parts250:m.crew250;
  Inventory view=new Inventory(){
   public int size(){return stock.size();}public boolean isEmpty(){return stock.isEmpty();}
   public ItemStack getStack(int i){return stock.getStack(i);}public ItemStack removeStack(int i,int count){return stock.removeStack(i,count);}public ItemStack removeStack(int i){return stock.removeStack(i);}
   public void setStack(int i,ItemStack st){stock.setStack(i,st);}public void markDirty(){stock.markDirty();}
   public boolean canPlayerUse(PlayerEntity pl){return m.isAlive()&&pl instanceof ServerPlayerEntity sp&&(parts?dock(m,sp):m.authorized(sp)&&sp.getVehicle()==m);}
   public void clear(){stock.clear();}
  };
  p.openHandledScreen(new SimpleNamedScreenHandlerFactory((id,inv,pl)->parts?GenericContainerScreenHandler.createGeneric9x3(id,inv,view):new GenericContainerScreenHandler(ScreenHandlerType.GENERIC_9X1,id,inv,view,1),Text.literal(parts?"Workshop spare parts":"Crew equipment")));
 }
 static void writeInv(NbtCompound n,String key,SimpleInventory inv){NbtList list=new NbtList();for(int i=0;i<inv.size();i++)if(!inv.getStack(i).isEmpty()){NbtCompound v=inv.getStack(i).writeNbt(new NbtCompound());v.putInt("Slot",i);list.add(v);}n.put(key,list);}
 static void readInv(NbtCompound n,String key,SimpleInventory inv){inv.clear();NbtList list=n.getList(key,10);for(int i=0;i<list.size();i++){NbtCompound v=list.getCompound(i);int slot=v.getInt("Slot");if(slot>=0&&slot<inv.size())inv.setStack(slot,ItemStack.fromNbt(v));}}
 static void write(MechEntity m,NbtCompound n){writeInv(n,"CrewStock250",m.crew250);writeInv(n,"PartsStock250",m.parts250);n.putIntArray("Jobs250",m.jobs250.stream().mapToInt(Integer::intValue).toArray());n.putInt("JobTime250",m.jobTime250);n.putInt("Scars250",m.scars250);}
 static void read(MechEntity m,NbtCompound n){readInv(n,"CrewStock250",m.crew250);readInv(n,"PartsStock250",m.parts250);m.jobs250.clear();for(int j:n.getIntArray("Jobs250"))if(j>=0&&j<=2&&m.jobs250.size()<JOB_LIMIT)m.jobs250.add(j);m.jobTime250=MathHelper.clamp(n.getInt("JobTime250"),0,100);m.scars250=n.getInt("Scars250")&511;}
 static void death(MechEntity m){for(SimpleInventory inv:new SimpleInventory[]{m.crew250,m.parts250})for(int i=0;i<inv.size();i++)if(!inv.getStack(i).isEmpty())m.dropStack(inv.removeStack(i));m.jobs250.clear();}
 static int count(SimpleInventory inv,Item item){int n=0;for(int i=0;i<inv.size();i++)if(inv.getStack(i).isOf(item))n+=inv.getStack(i).getCount();return n;}
 static boolean take(SimpleInventory inv,Map<Item,Integer> cost){if(cost.entrySet().stream().anyMatch(c->count(inv,c.getKey())<c.getValue()))return false;for(var c:cost.entrySet()){int left=c.getValue();for(int i=0;i<inv.size()&&left>0;i++){ItemStack st=inv.getStack(i);if(st.isOf(c.getKey())){int n=Math.min(left,st.getCount());st.decrement(n);left-=n;}}}inv.markDirty();return true;}
 static Map<Item,Integer> recipe(int kind){return kind==0?Map.of(Items.IRON_INGOT,1,Items.GUNPOWDER,1):kind==1?Map.of(Items.COPPER_INGOT,2,Items.GUNPOWDER,1):Map.of(Items.IRON_INGOT,3,Items.REDSTONE,1,Items.COPPER_INGOT,1);}
 static ItemStack product(int j){return j==0?new ItemStack(PilotMod.SHELL,2):j==1?new ItemStack(PilotMod.ROUND):new ItemStack(PilotMod.SPARE);}
 static void enqueue(MechEntity m,ServerPlayerEntity p,int kind){if(m.jobs250.size()>=JOB_LIMIT||!take(m.parts250,recipe(kind))){PilotMod.say(p,"Queue full or missing materials in spare-parts storage.");return;}m.jobs250.add(kind);PilotMod.say(p,"Manufacturing job queued ("+m.jobs250.size()+"/16).");}
 static int space(SimpleInventory inv,ItemStack stack){int n=0;for(int i=0;i<inv.size();i++){ItemStack s=inv.getStack(i);if(s.isEmpty())n+=stack.getMaxCount();else if(ItemStack.canCombine(s,stack))n+=Math.max(0,s.getMaxCount()-s.getCount());}return n;}
 static void tick(MechEntity m,ServerWorld w){
  if(m.jobs250.isEmpty()&&(m.age%20!=0||!Expansion.data(m).getBoolean("auto250")))return;
  if(!WalkerSystems.docked(m,w))return;
  if(!m.jobs250.isEmpty()){
   if(m.jobTime250<100){m.jobTime250++;if(m.jobTime250%20==0){w.spawnParticles(ParticleTypes.ELECTRIC_SPARK,m.getX(),m.getY()+2,m.getZ(),6,.4,.5,.4,.04);m.playSound(SoundEvents.BLOCK_PISTON_EXTEND,.4f,.8f);}}
   if(m.jobTime250>=100&&m.s.energy>=10){ItemStack out=product(m.jobs250.peek());if(space(m.parts250,out)>=out.getCount()&&m.s.pay(10)){m.parts250.addStack(out);m.jobs250.remove();m.jobTime250=0;m.jobAnim250=30;}}
  }
  if(m.age%20==0&&Expansion.data(m).getBoolean("auto250")){
   if(m.s.kits>0&&m.s.repairDelay==0&&(m.s.parts[m.s.weakest()]<100||m.getHealth()<m.getMaxHealth())&&m.s.pay(20)){m.s.kits--;m.s.repair(20);m.heal(6);m.s.repairDelay=300;m.repairCount++;m.jobAnim250=40;}
   for(int i=0;i<m.parts250.size();i++){ItemStack st=m.parts250.getStack(i);if(st.isEmpty())continue;int before=st.getCount();m.loadStack(st);if(st.getCount()!=before){m.parts250.markDirty();break;}}
  }
 }
 static boolean execute(ServerPlayerEntity p,String a,String k){
  if(!a.startsWith("v250_"))return false;MechEntity m=ControlPanelServer.resolve(p);
  if(m==null||!p.isAlive()||p.isSpectator()||m.frozen()||p.getCommandTags().contains("ar18_frozen"))return true;
  if(a.equals("v250_cinematic")){if(m.canOperate(p)&&p.getVehicle()==null&&OrbitalDrop.active(m)&&p.squaredDistanceTo(m)<128*128)PilotAbilities.camera(p,m);return true;}
  if(OrbitalDrop.active(m))return true;
  if(a.equals("v250_crewstock")){inventory(m,p,false);return true;}
  if(a.equals("v250_gunnercam"))return true;
  if(!m.canOperate(p))return true;
  if(a.equals("v250_crouch")&&p.getVehicle()==m&&m.isOnGround()){m.motion250.crouch=!m.motion250.crouch;return true;}
  if(a.equals("v250_leglock")&&p.getVehicle()==m&&m.isOnGround()){m.motion250.lock=!m.motion250.lock;return true;}
  if(a.equals("v250_autopilot")&&p.getVehicle()==m){if(m.auto250!=null){m.auto250=null;PilotMod.say(p,"Manual driving restored.");}else{HitResult h=p.raycast(64,1,false);if(h.getType()==HitResult.Type.BLOCK&&h instanceof BlockHitResult b){m.auto250=Vec3d.ofBottomCenter(b.getBlockPos().up());PilotMod.say(p,"Autopilot: aimed position set. Movement input cancels.");}}return true;}
  if(!dock(m,p)){PilotMod.say(p,"Dock at a complete garage and stand nearby.");return true;}
  switch(a){
   case "v250_parts"->inventory(m,p,true);
   case "v250_queue"->{if(Set.of("shell","round","spare").contains(k))enqueue(m,p,k.equals("shell")?0:k.equals("round")?1:2);}
   case "v250_inspect"->{StringBuilder msg=new StringBuilder("Inspection: reactor "+m.s.parts[0]+"% turret "+m.s.parts[1]+"% cockpit "+m.s.parts[2]+"% | legs");for(int i=0;i<6;i++)msg.append(" ").append(i+1).append(":").append(m.s.parts[3+i]);PilotMod.say(p,msg.toString());m.jobAnim250=30;}
   case "v250_auto"->{NbtCompound d=Expansion.data(m);d.putBoolean("auto250",!d.getBoolean("auto250"));PilotAbilities.dirty(p);}
   case "v250_replaceleg"->{int i;try{i=Integer.parseInt(k);}catch(NumberFormatException e){return true;}if(i<0||i>=6||m.s.parts[i+3]>=100||m.s.energy<30)return true;if(!take(m.parts250,Map.of(PilotMod.SPARE,1,Items.IRON_INGOT,4)))return true;m.s.pay(30);m.s.parts[i+3]=100;m.fractured[i]=0;m.jobAnim250=60;m.scars250&=~(1<<(i+3));}
   case "v250_overhaul"->{if(m.s.parts[0]<100&&m.s.energy>=50&&take(m.parts250,Map.of(PilotMod.SPARE,1,Items.REDSTONE,4))){m.s.pay(50);m.s.parts[0]=100;m.s.shorted=0;m.scars250&=~1;m.jobAnim250=60;}}
  }m.sync();return true;
 }
 static void snapshot(ServerPlayerEntity p,NbtCompound n){MechEntity m=ControlPanelServer.resolve(p);if(m==null)return;n.putInt("jobs250",m.jobs250.size());n.putInt("jobTime250",m.jobTime250);n.putBoolean("auto250",Expansion.data(m).getBoolean("auto250"));n.putBoolean("crouch250",m.motion250.crouch);n.putBoolean("leglock250",m.motion250.lock);n.putBoolean("autopilot250",m.auto250!=null);n.putInt("backup250",m.backup250);}
}
