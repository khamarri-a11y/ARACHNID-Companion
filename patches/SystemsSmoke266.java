package dev.arachnid;
import net.minecraft.nbt.*;
import net.minecraft.server.MinecraftServer;
import net.minecraft.item.*;
import net.minecraft.util.math.*;
import java.util.UUID;
final class SystemsSmoke266 {
 static void check(boolean b,String why){if(!b)throw new IllegalStateException("V2.6.6 assertion: "+why);}
 static void run(MinecraftServer server){
  var w=server.getOverworld();MechEntity a=PilotMod.MECH.create(w),b=PilotMod.MECH.create(w);
  check(a!=null&&b!=null,"construction");a.owner=UUID.randomUUID();a.s.starter();a.balance262.rooms=63;
  a.systems266.oxygen[4]=36;a.systems266.temperature[4]=19;a.systems266.setting[4]=4;a.systems266.climate=1<<4;a.systems266.ventilation&=~(1<<4);a.systems266.emergency=true;
  a.cargo.setStack(0,new ItemStack(Items.DIAMOND,11));a.base259.equipment.setStack(0,new ItemStack(Items.IRON_PICKAXE));
  NbtCompound save=new NbtCompound();a.writeCustomDataToNbt(save);b.readCustomDataFromNbt(save.copy());
  check(b.systems266.oxygen[4]==36&&b.systems266.temperature[4]==19&&b.systems266.setting[4]==4&&b.systems266.climate==(1<<4)&&!b.systems266.ventilated(4)&&b.systems266.emergency,"room controls serialized");
  check(b.cargo.getStack(0).getCount()==11&&b.base259.equipment.getStack(0).isOf(Items.IRON_PICKAXE)&&b.balance262.rooms==63,"existing cargo and progression");
  check(Systems266.recoveredStacks(CargoRecovery265.capture(a))==2,"recovery terminal stack count");
  NbtCompound bad=save.copy();bad.putIntArray("RoomOxygen266",new int[]{-100,1000});bad.putIntArray("RoomTemp266",new int[]{-1000,1000});bad.putIntArray("RoomSet266",new int[]{-100,100});bad.putInt("VentMask266",-1);b.readCustomDataFromNbt(bad);
  check(b.systems266.oxygen[0]==0&&b.systems266.oxygen[1]==100&&b.systems266.temperature[0]==-20&&b.systems266.temperature[1]==60&&b.systems266.setting[0]==0&&b.systems266.setting[1]==4,"malformed values clamped");
  check(!Repair263.safeBox(b,new Box(29999999,80,29999999,30000001,90,30000001)),"world border guard");
  MechLedger l=new MechLedger();var own=l.entry(a.owner);own.id=a.getUuid();own.status="live";var other=l.entry(UUID.randomUUID());check(CargoRecovery265.save(a,own)&&!other.pilotData.contains(CargoRecovery265.KEY),"owner-only snapshot");check(!CargoRecovery265.restore(b,other),"different owner record cannot restore");
  System.out.println("ARACHNID_V266_RUNTIME_PASS: environment persistence, recovery isolation, cargo count and malformed state.");
 }
}
