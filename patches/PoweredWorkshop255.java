package dev.arachnid;
import java.util.*;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.inventory.*;
import net.minecraft.item.*;
import net.minecraft.nbt.*;
import net.minecraft.recipe.*;
import net.minecraft.screen.*;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.text.Text;
import net.minecraft.util.math.Vec3d;

/** Powered mobile workshop. Server owns all recipe inputs, outputs and power payments. */
final class PoweredWorkshop255 {
 final MechEntity m;
 final SimpleInventory storage=new SimpleInventory(27);
 final SimpleInventory[] machines={new SimpleInventory(3),new SimpleInventory(3),new SimpleInventory(3),new SimpleInventory(3),new SimpleInventory(5)};
 final int[] progress=new int[5],duration={200,100,100,600,400};
 final String[] recipe=new String[5];
 final Map<UUID,Integer> users=new HashMap<>();
 final Map<UUID,ScreenHandler> screens=new HashMap<>();
 int medicalCd;
 PoweredWorkshop255(MechEntity m){this.m=m;}
 boolean allowed(PlayerEntity p,String room){if(!(p instanceof ServerPlayerEntity sp)||!m.isAlive()||!Cabin254.valid(m,sp))return false;double[] a=Cabin254.pos(m,p);return a!=null&&room.equals(CabinLayout254.room(a[0],a[1]));}
 boolean power(){return !m.frozen()&&!OrbitalDrop.active(m)&&m.s.shorted==0&&m.s.parts[0]>0&&m.s.energy>0;}
 static int aimed(MechEntity m,PlayerEntity p){Vec3d a=WalkerMotion250.local(m,p.getEyePos()),d=p.getRotationVec(1).rotateY((float)Math.toRadians(m.getYaw()-180));return Rooms255.station(a.x,a.y,a.z,d.x,d.y,d.z);}
 void open(ServerPlayerEntity p,int i){
  if(i<0||i>=Rooms255.STATIONS.length||!allowed(p,"CRAFTING ROOM"))return;
  if(!power()||!m.s.pay(5)){PilotMod.say(p,"Workshop needs 5 reactor energy to activate.");return;}
  ScreenHandlerContext ctx=ScreenHandlerContext.create(p.getWorld(),m.getBlockPos());
  p.openHandledScreen(new SimpleNamedScreenHandlerFactory((id,inv,player)->switch(i){
   case 0->new CraftingScreenHandler(id,inv,ctx){@Override public boolean canUse(PlayerEntity p){return allowed(p,"CRAFTING ROOM")&&power();}};
   case 1->new SmithingScreenHandler(id,inv,ctx){@Override public boolean canUse(PlayerEntity p){return allowed(p,"CRAFTING ROOM")&&power();}};
   case 2->new StonecutterScreenHandler(id,inv,ctx){@Override public boolean canUse(PlayerEntity p){return allowed(p,"CRAFTING ROOM")&&power();}};
   case 3->new LoomScreenHandler(id,inv,ctx){@Override public boolean canUse(PlayerEntity p){return allowed(p,"CRAFTING ROOM")&&power();}};
   case 4->new CartographyTableScreenHandler(id,inv,ctx){@Override public boolean canUse(PlayerEntity p){return allowed(p,"CRAFTING ROOM")&&power();}};
   case 5->new GrindstoneScreenHandler(id,inv,ctx){@Override public boolean canUse(PlayerEntity p){return allowed(p,"CRAFTING ROOM")&&power();}};
   case 6->new AnvilScreenHandler(id,inv,ctx){@Override public boolean canUse(PlayerEntity p){return allowed(p,"CRAFTING ROOM")&&power();}};
   case 7->new EnchantmentScreenHandler(id,inv,ctx){@Override public boolean canUse(PlayerEntity p){return allowed(p,"CRAFTING ROOM")&&power();}};
   case 8->new BrewingStandScreenHandler(id,inv,machines[4],properties(4)){@Override public boolean canUse(PlayerEntity p){return allowed(p,"CRAFTING ROOM");}};
   case 9,12->new FurnaceScreenHandler(id,inv,machines[i==9?0:3],properties(i==9?0:3)){@Override public boolean canUse(PlayerEntity p){return allowed(p,"CRAFTING ROOM");}};
   case 10->new BlastFurnaceScreenHandler(id,inv,machines[1],properties(1)){@Override public boolean canUse(PlayerEntity p){return allowed(p,"CRAFTING ROOM");}};
   default->new SmokerScreenHandler(id,inv,machines[2],properties(2)){@Override public boolean canUse(PlayerEntity p){return allowed(p,"CRAFTING ROOM");}};
  },Text.literal("Powered "+Rooms255.STATIONS[i])));
  if(i<8){users.put(p.getUuid(),i);screens.put(p.getUuid(),p.currentScreenHandler);}
 }
 PropertyDelegate properties(int i){return new PropertyDelegate(){public int get(int k){if(i==4)return k==0?Math.max(0,400-progress[4])*(progress[4]>0?1:0):power()?20:0;return switch(k){case 0->power()&&progress[i]>0?20:0;case 1->20;case 2->progress[i];case 3->duration[i];default->0;};}public void set(int k,int v){}public int size(){return i==4?2:4;}};}
 void store(ServerPlayerEntity p){if(!allowed(p,"STORAGE ROOM"))return;
  Inventory view=new Inventory(){public int size(){return storage.size();}public boolean isEmpty(){return storage.isEmpty();}public ItemStack getStack(int i){return storage.getStack(i);}public ItemStack removeStack(int i,int c){return storage.removeStack(i,c);}public ItemStack removeStack(int i){return storage.removeStack(i);}public void setStack(int i,ItemStack s){storage.setStack(i,s);}public void markDirty(){storage.markDirty();}public boolean canPlayerUse(PlayerEntity p){return allowed(p,"STORAGE ROOM");}public void clear(){storage.clear();}};
  p.openHandledScreen(new SimpleNamedScreenHandlerFactory((id,inv,pl)->GenericContainerScreenHandler.createGeneric9x3(id,inv,view),Text.literal("Cabin supply storage")));
 }
 void med(ServerPlayerEntity p){if(!allowed(p,"MEDICAL ROOM")||medicalCd>0||p.getHealth()>=p.getMaxHealth())return;if(m.s.kits<1||!power()||!m.s.pay(40)){PilotMod.say(p,"Medical station needs one repair kit and 40 reactor energy.");return;}m.s.kits--;p.heal(6);medicalCd=400;m.sync();PilotMod.say(p,"Medical station: restored up to 3 hearts.");}
 void tick(ServerWorld w){
  if(medicalCd>0)medicalCd--;
  if(m.age%20==0){for(var it=users.entrySet().iterator();it.hasNext();){var u=it.next();ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(u.getKey());if(p==null||p.currentScreenHandler!=screens.get(u.getKey())){screens.remove(u.getKey());it.remove();continue;}if(!allowed(p,"CRAFTING ROOM")||!power()||!m.s.pay(1)){p.closeHandledScreen();screens.remove(u.getKey());it.remove();}}}
  if(!power())return;
  cook(w,0,RecipeType.SMELTING,12);cook(w,1,RecipeType.BLASTING,16);cook(w,2,RecipeType.SMOKING,8);cook(w,3,RecipeType.CAMPFIRE_COOKING,6);brew();
 }
 <T extends AbstractCookingRecipe> void cook(ServerWorld w,int i,RecipeType<T> type,int cost){
  SimpleInventory inv=machines[i];ItemStack in=inv.getStack(0);if(in.isEmpty()){progress[i]=0;recipe[i]=null;return;}
  var found=w.getRecipeManager().getFirstMatch(type,inv,w);if(found.isEmpty()){progress[i]=0;recipe[i]=null;return;}
  T r=found.get();String key=r.getId().toString()+"/"+in.getItem().toString()+"/"+in.getNbt();if(!key.equals(recipe[i])){progress[i]=0;recipe[i]=key;}
  ItemStack out=r.craft(inv,w.getRegistryManager()),slot=inv.getStack(2);
  if(out.isEmpty()||!slot.isEmpty()&&(!ItemStack.canCombine(slot,out)||slot.getCount()+out.getCount()>slot.getMaxCount()))return;
  duration[i]=Math.max(1,r.getCookTime());if(progress[i]<duration[i])progress[i]++;
  if(progress[i]<duration[i]||!m.s.pay(cost))return;
  in.decrement(1);if(slot.isEmpty())inv.setStack(2,out.copy());else slot.increment(out.getCount());progress[i]=0;inv.markDirty();
 }
 void brew(){SimpleInventory inv=machines[4];ItemStack ingredient=inv.getStack(3);boolean any=false;String key=ingredient.getItem().toString()+"/"+ingredient.getNbt();
  for(int i=0;i<3;i++){ItemStack bottle=inv.getStack(i);any|=!ingredient.isEmpty()&&BrewingRecipeRegistry.hasRecipe(bottle,ingredient);key+="/"+bottle.getItem()+"/"+bottle.getNbt();}
  if(!any){progress[4]=0;recipe[4]=null;return;}if(!key.equals(recipe[4])){progress[4]=0;recipe[4]=key;}
  if(progress[4]<400)progress[4]++;if(progress[4]<400||!m.s.pay(24))return;
  for(int i=0;i<3;i++)if(BrewingRecipeRegistry.hasRecipe(inv.getStack(i),ingredient))inv.setStack(i,BrewingRecipeRegistry.craft(ingredient,inv.getStack(i)));
  ItemStack remainder=ingredient.getItem().hasRecipeRemainder()?new ItemStack(ingredient.getItem().getRecipeRemainder()):ItemStack.EMPTY;ingredient.decrement(1);if(!remainder.isEmpty()){if(ingredient.isEmpty())inv.setStack(3,remainder);else m.dropStack(remainder);}progress[4]=0;inv.markDirty();
 }
 void write(NbtCompound n){Workshop250.writeInv(n,"CabinStorage255",storage);for(int i=0;i<5;i++)Workshop250.writeInv(n,"Machine255_"+i,machines[i]);n.putInt("Medical255",medicalCd);}
 void read(NbtCompound n){Workshop250.readInv(n,"CabinStorage255",storage);for(int i=0;i<5;i++)Workshop250.readInv(n,"Machine255_"+i,machines[i]);medicalCd=Math.max(0,Math.min(400,n.getInt("Medical255")));}
 void death(){for(SimpleInventory inv:machines)for(int i=0;i<inv.size();i++)if(!inv.getStack(i).isEmpty())m.dropStack(inv.removeStack(i));for(int i=0;i<storage.size();i++)if(!storage.getStack(i).isEmpty())m.dropStack(storage.removeStack(i));}
}
