package dev.arachnid;
import net.minecraft.nbt.*;
import net.minecraft.inventory.SimpleInventory;
import java.util.UUID;

/** Destruction recovery is cargo only, not a serialized live entity. The owner ledger
 * is authoritative; snapshots are consumed only after a successful replacement spawn. */
final class CargoRecovery265 {
 static final String KEY="RecoveredCargo265";
 static final String[] FIELDS={"Cargo","CrewStock250","PartsStock250","Jobs250","JobTime250","CabinStorage255","Machine255_0","Machine255_1","Machine255_2","Machine255_3","Machine255_4","Fridge257","Lockers257","Magazine259","Equipment259","Rooms262","Crew","Water259","RawWater259","GenFuel259"};
 static NbtCompound capture(MechEntity m){
  NbtCompound full=new NbtCompound();m.writeCustomDataToNbt(full);
  NbtCompound cargo=new NbtCompound();
  for(String key:FIELDS)if(full.contains(key))cargo.put(key,full.get(key).copy());
  cargo.putBoolean("Cargo1",m.s.owned.contains("cargo1"));cargo.putBoolean("Cargo2",m.s.owned.contains("cargo2"));
  cargo.putInt("CargoAccess",m.cargoSlots());
  return cargo;
 }
 static void clear(MechEntity m){
  m.cargo.clear();m.crew250.clear();m.parts250.clear();m.jobs250.clear();m.jobTime250=0;
  m.workshop255.storage.clear();for(SimpleInventory inv:m.workshop255.machines)inv.clear();
  m.systems257.fridge.clear();for(SimpleInventory inv:m.systems257.lockers.values())inv.clear();m.systems257.lockers.clear();
  m.base259.magazine.clear();m.base259.equipment.clear();m.base259.water=0;m.base259.rawWater=0;m.base259.generatorFuel=0;
 }
 static boolean save(MechEntity m,MechLedger.Entry e){
  if(!"live".equals(e.status)||!m.getUuid().equals(e.id)||e.pilotData.contains(KEY))return false;
  e.pilotData.put(KEY,capture(m));clear(m);return true;
 }
 static boolean restore(MechEntity m,MechLedger.Entry e){
  if(!"destroyed".equals(e.status)||e.id!=null||!e.pilotData.contains(KEY,10))return false;
  NbtCompound n=e.pilotData.getCompound(KEY).copy();
  Workshop250.readInv(n,"Cargo",m.cargo);
  Workshop250.read(m,n);m.workshop255.read(n);
  Workshop250.readInv(n,"Fridge257",m.systems257.fridge);
  m.systems257.lockers.clear();NbtList lockers=n.getList("Lockers257",10);
  for(int i=0;i<Math.min(32,lockers.size());i++){NbtCompound a=lockers.getCompound(i);if(!a.containsUuid("Owner"))continue;SimpleInventory inv=new SimpleInventory(9);Workshop250.readInv(a,"Items",inv);m.systems257.lockers.put(a.getUuid("Owner"),inv);}
  Workshop250.readInv(n,"Magazine259",m.base259.magazine);Workshop250.readInv(n,"Equipment259",m.base259.equipment);
  m.base259.water=BaseRules259.clamp(n.getInt("Water259"),16);m.base259.rawWater=BaseRules259.clamp(n.getInt("RawWater259"),16-m.base259.water);m.base259.generatorFuel=BaseRules259.clamp(n.getInt("GenFuel259"),16);
  m.balance262.rooms=BalanceRules262.loadMask(n.contains("Rooms262"),n.getInt("Rooms262"));
  m.crew.clear();NbtList crew=n.getList("Crew",10);for(int i=0;i<crew.size();i++){NbtCompound a=crew.getCompound(i);if(a.containsUuid("Player"))m.crew.put(a.getUuid("Player"),a.getString("Role"));}
  if(n.getBoolean("Cargo1")||n.getBoolean("Cargo2"))m.s.owned.add("cargo1");if(n.getBoolean("Cargo2"))m.s.owned.add("cargo2");
  for(int i=0;i<m.cargo.size();i++)if(!m.cargo.getStack(i).isEmpty()){if(i>=27)m.s.owned.add("cargo1");if(i>=54)m.s.owned.add("cargo2");}
  m.s.sanitize();return true;
 }
 static void consume(MechLedger.Entry e){e.pilotData.remove(KEY);}
}
