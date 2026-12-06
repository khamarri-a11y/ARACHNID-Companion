package dev.arachnid;
import java.util.UUID;
import net.minecraft.item.*;
import net.minecraft.nbt.*;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.world.ServerWorld;
/** Opt-in CI only; never creates persistent world entities or items. */
final class BaseSmoke259 {
 static void check(boolean good,String label){if(!good)throw new IllegalStateException("V2.5.9 runtime assertion: "+label);}
 static void run(MinecraftServer server){
  ServerWorld w=server.getOverworld();MechEntity a=PilotMod.MECH.create(w),b=PilotMod.MECH.create(w);
  check(a!=null&&b!=null,"entity construction");
  a.owner=UUID.randomUUID();a.s.starter();a.s.energy=750;a.life256.air=619;a.base259.water=7;a.base259.rawWater=3;a.base259.generatorFuel=6;a.systems257.backup=111;a.base259.seals[4]=38;a.base259.flood[4]=59;
  a.base259.magazine.setStack(0,new ItemStack(PilotMod.ROUND,3));a.base259.equipment.setStack(4,new ItemStack(Items.IRON_CHESTPLATE));a.workshop255.storage.setStack(2,new ItemStack(Items.RAW_IRON,4));a.workshop255.machines[0].setStack(2,new ItemStack(Items.IRON_INGOT,5));
  NbtCompound n=new NbtCompound();a.writeCustomDataToNbt(n);b.readCustomDataFromNbt(n.copy());
  check(b.life256.air==619&&b.base259.water==7&&b.base259.rawWater==3&&b.base259.generatorFuel==6&&b.systems257.backup==111,"resource NBT");
  check(b.base259.seals[4]==38&&b.base259.flood[4]==59&&b.base259.flood[0]==0,"independent compartment NBT");
  check(b.base259.magazine.getStack(0).getCount()==3&&b.base259.equipment.getStack(4).isOf(Items.IRON_CHESTPLATE),"new inventory NBT");
  check(b.workshop255.storage.getStack(2).getCount()==4&&b.workshop255.machines[0].getStack(2).getCount()==5,"previous workshop NBT");
  int total=b.s.total(1);b.age=20;b.base259.tick(w);
  check(b.s.total(1)==total+16&&b.base259.magazine.getStack(0).getCount()==2,"one round bundle transferred exactly once");
  b.base259.supply(w);check(b.workshop255.storage.getStack(2).getCount()==3&&b.workshop255.machines[0].getStack(0).getCount()==1&&b.workshop255.machines[0].getStack(2).isEmpty(),"one valid input and output transfer");
  int iron=0;for(int i=0;i<b.workshop255.storage.size();i++){ItemStack s=b.workshop255.storage.getStack(i);if(s.isOf(Items.IRON_INGOT))iron+=s.getCount();}check(iron==5,"output conservation");
  NbtCompound malformed=n.copy();malformed.putInt("Water259",9999);malformed.putInt("RawWater259",9999);malformed.putInt("GenFuel259",-4);b.readCustomDataFromNbt(malformed);
  check(b.base259.water==16&&b.base259.rawWater==0&&b.base259.generatorFuel==0,"malformed resource clamp");
  System.out.println("ARACHNID_V259_RUNTIME_PASS: entity NBT resource/inventory round-trip, magazine conservation, workshop transfers and invalid data clamps.");
 }
}
