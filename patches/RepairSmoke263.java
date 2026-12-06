package dev.arachnid;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.server.MinecraftServer;
import net.minecraft.item.Items;
import net.minecraft.item.ItemStack;
/** Opt-in tests against actual Fabric-loaded entities, no persistent fixtures. */
final class RepairSmoke263 {
 static void check(boolean b,String why){if(!b)throw new IllegalStateException("V2.6.3 assertion: "+why);}
 static void run(MinecraftServer server){
  MechEntity m=PilotMod.MECH.create(server.getOverworld());
  check(m!=null,"mech construction");m.s.starter();m.s.parts[0]=0;m.s.energy=100;m.systems257.backup=10;
  check(!m.s.pay(1)&&m.s.energy==100,"destroyed reactor denies payments");
  check(m.repair263.payDoor()&&m.systems257.backup==8&&m.s.energy==100,"backup door debit");
  m.systems257.backup=1;check(!m.repair263.payDoor()&&m.systems257.backup==1,"no partial debit");
  m.s.loaded[1]=0;m.s.reserve[1]=32;m.s.reload[1]=0;
  m.s.beginReload(1);m.s.finishReload(1);check(m.s.loaded[1]==0&&m.s.reserve[1]==32&&m.s.reload[1]==0,"disabled reload");
  m.s.parts[0]=100;m.s.shorted=0;check(m.repair263.payDoor()&&m.s.energy==98&&m.systems257.backup==1,"main supply first");
  m.s.beginReload(1);m.s.finishReload(1);check(m.s.loaded[1]==32&&m.s.reserve[1]==0,"reload conservation");
  m.balance262.rooms=17;m.balance262.damageLock=1200;
  m.base259.equipment.setStack(2,new ItemStack(Items.IRON_PICKAXE));m.workshop255.storage.setStack(0,new ItemStack(Items.IRON_INGOT,8));
  NbtCompound n=new NbtCompound();m.writeCustomDataToNbt(n);
  MechEntity b=PilotMod.MECH.create(server.getOverworld());check(b!=null,"reload entity");b.readCustomDataFromNbt(n.copy());
  check(b.balance262.rooms==17&&b.balance262.damageLock==1200&&b.systems257.backup==1,"saved progression and reserve");
  check(b.base259.equipment.getStack(2).isOf(Items.IRON_PICKAXE)&&b.workshop255.storage.getStack(0).getCount()==8,"cargo conservation");
  check(b.balance262.room("KITCHEN")&&!b.balance262.room("DRONE HANGAR"),"room access");
  check(!b.s.pay(Double.NaN)&&!b.s.pay(Double.POSITIVE_INFINITY),"invalid payment rejected");
  System.out.println("ARACHNID_V263_RUNTIME_PASS: reactor, backup door payments, reload conservation, room access and actual entity serialization.");
 }
}
