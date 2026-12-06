package dev.arachnid;
import net.minecraft.server.MinecraftServer;
import net.minecraft.entity.MovementType;
import net.minecraft.util.math.*;
import net.minecraft.block.Blocks;
import net.minecraft.nbt.NbtCompound;
import java.util.UUID;
final class PhysicsSmoke268{
 static void check(boolean b,String s){if(!b)throw new IllegalStateException("V2.6.9 physics: "+s);}
 static void run(MinecraftServer server){
  var w=server.getOverworld();MechEntity m=PilotMod.MECH.create(w);check(m!=null,"constructor");
  m.owner=UUID.randomUUID();m.s.starter();m.refreshPositionAndAngles(.5,100,.5,180,0);
  // Disposable smoke world: create a supporting floor and a hull-height obstacle.
  for(int x=-10;x<=10;x++)for(int z=-10;z<=10;z++)w.setBlockState(new BlockPos(x,99,z),Blocks.STONE.getDefaultState());
  check(HullPhysics268.clear(m,m.getPos(),180),"clear sectional hull on fixture floor");
  check(Math.abs(HullPhysics268.support(m,m.getPos(),180)-100)<.01,"six feet on support");
  Vec3d resolved=HullPhysics268.resolve(m,new Vec3d(0,-.3,0));check(Math.abs(resolved.y)<.02,"floor supports chassis");
  BlockPos obstacle=new BlockPos(0,103,-5);w.setBlockState(obstacle,Blocks.STONE.getDefaultState());
  check(!Hull267.clear(m,m.getPos().add(0,0,-2),180),"forward hull collision");
  check(HullPhysics268.resolve(m,new Vec3d(0,0,-2)).z> -1.99,"section sweep stops at wall");
  w.setBlockState(obstacle,Blocks.AIR.getDefaultState());
  check(!Authority268.live(m),"unregistered mech rejected");
  var l=MechLedger.get(server);var e=l.entry(m.owner);e.id=m.getUuid();e.status="live";e.issued=true;l.markDirty();
  check(Authority268.live(m),"registered owner accepted");check(w.spawnEntity(m),"spawn");
  HullProxy268.update(m,w);check(HullProxy268.ready(m)&&!m.isCollidable(),"section proxies replace broad body collision");
  check(HullProxy268.shape(m,0).minY>=101.9,"body clearance above feet");
  NbtCompound n=new NbtCompound();m.writeCustomDataToNbt(n);MechEntity copy=PilotMod.MECH.create(w);check(copy!=null,"copy");copy.readCustomDataFromNbt(n);
  check(!Authority268.live(copy)&&!HullProxy268.ready(copy),"stale copy rejected, proxies not persistent");
  HullProxy268.clear(m);check(!HullProxy268.ready(m),"proxy cleanup");m.discard();l.records.remove(m.owner);l.markDirty();
  System.out.println("ARACHNID_V269_RUNTIME_PASS: real block collision, load support, section proxy registration, stale-entity and cleanup checks.");
 }
}
