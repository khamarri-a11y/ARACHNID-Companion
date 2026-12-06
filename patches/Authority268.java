package dev.arachnid;
import net.minecraft.server.world.ServerWorld;
final class Authority268{
 static boolean live(MechEntity m){
  if(m==null||!m.isAlive()||m.owner==null||!(m.getWorld() instanceof ServerWorld w))return false;
  MechLedger.Entry e=MechLedger.get(w.getServer()).records.get(m.owner);
  return e!=null&&"live".equals(e.status)&&m.getUuid().equals(e.id);
 }
}
