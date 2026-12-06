package dev.arachnid;
import java.util.UUID;
import net.minecraft.inventory.SimpleInventory;
import net.minecraft.item.*;
import net.minecraft.nbt.*;
import net.minecraft.server.MinecraftServer;
final class CargoSmoke265 {
 static void check(boolean b,String label){if(!b)throw new IllegalStateException("V2.6.5 cargo assertion: "+label);}
 static void run(MinecraftServer server){
  var w=server.getOverworld();MechEntity old=PilotMod.MECH.create(w),next=PilotMod.MECH.create(w);check(old!=null&&next!=null,"construct");
  UUID owner=UUID.randomUUID(),crew=UUID.randomUUID();old.owner=owner;old.s.starter();old.s.owned.add("cargo1");old.s.owned.add("cargo2");old.s.owned.add("titan");old.balance262.rooms=63;
  old.cargo.setStack(80,new ItemStack(Items.DIAMOND,7));old.crew250.setStack(2,new ItemStack(Items.COAL,9));old.parts250.setStack(4,new ItemStack(PilotMod.SPARE,3));
  old.workshop255.storage.setStack(5,new ItemStack(Items.IRON_INGOT,13));old.workshop255.machines[0].setStack(0,new ItemStack(Items.RAW_IRON,11));old.workshop255.machines[0].setStack(2,new ItemStack(Items.IRON_INGOT,4));
  old.systems257.fridge.setStack(0,new ItemStack(Items.COOKED_BEEF,4));SimpleInventory locker=new SimpleInventory(9);ItemStack named=new ItemStack(Items.DIAMOND_PICKAXE);named.setDamage(17);named.setCustomName(net.minecraft.text.Text.literal("Crew tool"));locker.setStack(1,named);old.systems257.lockers.put(crew,locker);old.crew.put(crew,"engineer");
  old.base259.magazine.setStack(3,new ItemStack(PilotMod.ROUND,5));old.base259.equipment.setStack(2,new ItemStack(Items.IRON_CHESTPLATE));old.base259.water=6;old.base259.rawWater=2;old.base259.generatorFuel=4;old.jobs250.add(0);old.jobTime250=37;
  MechLedger ledger=new MechLedger();MechLedger.Entry e=ledger.entry(owner);e.id=old.getUuid();e.status="live";e.issued=true;
  check(CargoRecovery265.save(old,e),"authoritative capture");check(old.cargo.isEmpty()&&old.crew250.isEmpty()&&old.parts250.isEmpty()&&old.workshop255.storage.isEmpty()&&old.workshop255.machines[0].isEmpty()&&old.systems257.fridge.isEmpty()&&old.systems257.lockers.isEmpty()&&old.base259.magazine.isEmpty()&&old.base259.equipment.isEmpty()&&old.jobs250.isEmpty(),"no retained item remains to drop");
  check(!CargoRecovery265.save(old,e),"duplicate deposit refused");check(!CargoRecovery265.restore(next,e),"cannot restore while live");
  e.status="destroyed";e.id=null;NbtCompound saved=ledger.writeNbt(new NbtCompound());MechLedger.Entry persisted=MechLedger.read(saved).entry(owner);
  check(CargoRecovery265.restore(next,persisted),"restore after serialized ledger reload");
  check(next.cargo.getStack(80).getCount()==7&&next.cargoSlots()==81,"expanded cargo");check(next.crew250.getStack(2).getCount()==9&&next.parts250.getStack(4).getCount()==3,"crew and parts");
  check(next.workshop255.storage.getStack(5).getCount()==13&&next.workshop255.machines[0].getStack(0).getCount()==11&&next.workshop255.machines[0].getStack(2).getCount()==4,"workshop");
  check(next.systems257.fridge.getStack(0).getCount()==4&&ItemStack.areEqual(next.systems257.lockers.get(crew).getStack(1),named),"private locker item NBT");
  check(next.base259.magazine.getStack(3).getCount()==5&&next.base259.equipment.getStack(2).isOf(Items.IRON_CHESTPLATE),"upper stores");
  check(next.base259.water==6&&next.base259.rawWater==2&&next.base259.generatorFuel==4&&next.jobs250.size()==1&&next.jobTime250==37,"resources and paid queue");
  check(next.balance262.rooms==63&&"engineer".equals(next.crew.get(crew))&&!next.s.owned.contains("titan")&&next.s.total(0)==0,"access retained, combat modules and loaded ammo excluded");
  check(persisted.pilotData.contains(CargoRecovery265.KEY),"staged replacement retains snapshot until spawn succeeds");
  persisted.status="live";persisted.id=next.getUuid();CargoRecovery265.consume(persisted);
  check(!persisted.pilotData.contains(CargoRecovery265.KEY)&&!CargoRecovery265.restore(old,persisted),"one-time recovery");
  System.out.println("ARACHNID_V265_RUNTIME_PASS: cargo conservation, private NBT, ledger reload, one-time recovery and access.");
 }
}
