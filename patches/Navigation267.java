package dev.arachnid;
import net.minecraft.entity.*;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.util.math.*;
import net.minecraft.registry.tag.FluidTags;
import net.minecraft.world.Heightmap;
final class Navigation267 {
 static final int SIDE=9,STEP=4;
 static boolean allowed(MechEntity m,ServerPlayerEntity p){return Cabin254.valid(m,p)&&Systems257.inRoom(m,p,"OBSERVATION")&&m.base259.roomSafe(p);}
 static void snapshot(ServerPlayerEntity p,NbtCompound n){
  MechEntity m=ControlPanelServer.resolve(p);if(m==null||!allowed(m,p))return;
  int[] map=new int[SIDE*SIDE];BlockPos origin=m.getBlockPos();var w=p.getServerWorld();
  for(int z=0;z<SIDE;z++)for(int x=0;x<SIDE;x++){
   int X=origin.getX()+(x-4)*STEP,Z=origin.getZ()+(z-4)*STEP;BlockPos q=new BlockPos(X,origin.getY(),Z);
   if(!w.isChunkLoaded(q)||!w.getWorldBorder().contains(q))continue;
   int top=w.getTopY(Heightmap.Type.MOTION_BLOCKING_NO_LEAVES,X,Z);BlockPos surface=new BlockPos(X,top-1,Z);
   map[z*SIDE+x]=w.getFluidState(surface).isIn(FluidTags.WATER)?2:Math.abs(top-origin.getY())>2?3:1;
  }
  if(m.auto250!=null){int x=(int)Math.round((m.auto250.x-origin.getX())/STEP)+4,z=(int)Math.round((m.auto250.z-origin.getZ())/STEP)+4;if(x>=0&&x<SIDE&&z>=0&&z<SIDE)map[z*SIDE+x]|=4;}
  for(Vec3d q:m.systems266.waypoints){int x=(int)Math.round((q.x-origin.getX())/STEP)+4,z=(int)Math.round((q.z-origin.getZ())/STEP)+4;if(x>=0&&x<SIDE&&z>=0&&z<SIDE)map[z*SIDE+x]|=8;}
  map[40]|=16;n.putIntArray("Map267",map);n.putInt("MapX267",origin.getX());n.putInt("MapZ267",origin.getZ());n.putInt("MapContacts267",m.systems257.sonarContacts);
 }
 static boolean execute(ServerPlayerEntity p,String a,String k){
  if(!a.equals("v267_waypoint"))return false;
  MechEntity m=ControlPanelServer.resolve(p);if(m==null||!m.isOwner(p)||!allowed(m,p)||m.access267.open||!m.systems257.power(SystemsRules257.MOVE)||m.life256.wet)return true;
  String[] parts=k.split(",",-1);if(parts.length!=2)return true;
  try{int x=Integer.parseInt(parts[0]),z=Integer.parseInt(parts[1]);Vec3d q=new Vec3d(x+.5,m.getY(),z+.5);BlockPos pos=BlockPos.ofFloored(q);
   if(q.squaredDistanceTo(m.getPos())>24*24||!p.getServerWorld().isChunkLoaded(pos)||!Hull267.clear(m,q,m.getYaw()))return true;
   m.auto250=q;m.base259.returning=false;PilotMod.say(p,"Navigation waypoint set.");
  }catch(NumberFormatException ignored){}return true;
 }
}
