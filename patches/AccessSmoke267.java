package dev.arachnid;
import net.minecraft.server.MinecraftServer;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.util.math.Vec3d;
final class AccessSmoke267{
 static void check(boolean b,String s){if(!b)throw new IllegalStateException("V2.6.7 "+s);}
 static void run(MinecraftServer server){
  MechEntity m=PilotMod.MECH.create(server.getOverworld());check(m!=null,"constructor");
  m.s.starter();m.access267.open=true;NbtCompound n=new NbtCompound();m.access267.snapshot(n);
  check(n.getBoolean("RampOpen267")&&!m.access267.occupied()&&m.blocked(),"access movement interlock");
  check(!Hull267.clear(m,new Vec3d(30000001,100,30000001),0),"world border guard");
  NbtCompound save=new NbtCompound();m.writeCustomDataToNbt(save);MechEntity b=PilotMod.MECH.create(server.getOverworld());check(b!=null,"replacement constructor");b.readCustomDataFromNbt(save);
  check(!b.access267.open&&b.access267.repairTicks==0,"transient access not retained");
  System.out.println("ARACHNID_V267_RUNTIME_PASS: access interlock, world border and transient state.");
 }
}
