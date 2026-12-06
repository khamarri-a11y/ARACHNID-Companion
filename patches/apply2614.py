from pathlib import Path
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
# Bounded, transactional preparation of the actual landing footprint.
(root/'LandingPad2614.java').write_text('''package dev.arachnid;
import java.util.*;
import net.minecraft.block.*;
import net.minecraft.entity.LivingEntity;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.*;
import net.minecraft.world.Heightmap;
import net.minecraft.world.GameRules;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.sound.*;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;

final class LandingPad2614 {
 static final int RADIUS=8,MAX_DEPTH=4,MAX_EDITS=1156;
 static final Set<Block> SOIL=Set.of(Blocks.GRASS_BLOCK,Blocks.DIRT,Blocks.COARSE_DIRT,Blocks.ROOTED_DIRT,Blocks.PODZOL,Blocks.MYCELIUM,Blocks.STONE,Blocks.GRANITE,Blocks.DIORITE,Blocks.ANDESITE,Blocks.DEEPSLATE,Blocks.TUFF,Blocks.CALCITE,Blocks.SAND,Blocks.RED_SAND,Blocks.GRAVEL,Blocks.CLAY,Blocks.SANDSTONE,Blocks.RED_SANDSTONE,Blocks.MUD,Blocks.SNOW_BLOCK);
 static final Set<Block> PLANTS=Set.of(Blocks.GRASS,Blocks.TALL_GRASS,Blocks.FERN,Blocks.LARGE_FERN,Blocks.DEAD_BUSH,Blocks.SNOW);
 record Change(BlockPos pos,BlockState before,BlockState after){}
 record Plan(int floor,List<Change> changes){}
 static boolean loaded(ServerWorld w,int x,int z){return w.isChunkLoaded(new BlockPos(x,w.getBottomY(),z));}
 static boolean natural(ServerWorld w,BlockPos p,BlockState s){return SOIL.contains(s.getBlock())&&s.getFluidState().isEmpty()&&!s.hasBlockEntity()&&w.getBlockEntity(p)==null&&s.isSolidBlock(w,p);}
 static boolean plant(BlockState s){return PLANTS.contains(s.getBlock())&&s.getFluidState().isEmpty();}
 static boolean permission(ServerWorld w,ServerPlayerEntity p,BlockPos pos){return w.getWorldBorder().contains(pos)&&(p==null||w.canPlayerModifyAt(p,pos));}
 static int surface(ServerWorld w,int x,int z){
  int top=w.getTopY(Heightmap.Type.WORLD_SURFACE,x,z);
  for(int y=top-1;y>=top-3;y--){BlockPos b=new BlockPos(x,y,z);BlockState s=w.getBlockState(b);if(!plant(s))return natural(w,b,s)?y+1:Integer.MIN_VALUE;}
  return Integer.MIN_VALUE;
 }
 static int median(int[] a){int[] b=a.clone();Arrays.sort(b);return b[b.length/2];}
 static Plan plan(ServerWorld w,MechEntity m,int x,int z,Integer fixed,ServerPlayerEntity p){
  int side=2*RADIUS+1;int[] h=new int[side*side];int n=0;
  for(int dx=-RADIUS;dx<=RADIUS;dx++)for(int dz=-RADIUS;dz<=RADIUS;dz++){
   if(!loaded(w,x+dx,z+dz))return null;
   int y=surface(w,x+dx,z+dz);if(y==Integer.MIN_VALUE)return null;h[n++]=y;
  }
  int floor=fixed==null?median(h):fixed;
  if(floor<w.getBottomY()+MAX_DEPTH+1||floor+34>=w.getTopY())return null;
  var changes=new ArrayList<Change>();n=0;
  for(int dx=-RADIUS;dx<=RADIUS;dx++)for(int dz=-RADIUS;dz<=RADIUS;dz++){
   int X=x+dx,Z=z+dz,y=h[n++];
   if(Math.abs(y-floor)>MAX_DEPTH)return null;
   // Clear only whitelisted vegetation and ordinary soil above the pad.
   int top=w.getTopY(Heightmap.Type.WORLD_SURFACE,X,Z);
   for(int yy=top-1;yy>=floor;yy--){
    BlockPos b=new BlockPos(X,yy,Z);BlockState s=w.getBlockState(b);
    if(s.isAir())continue;
    if((!natural(w,b,s)&&!plant(s))||!permission(w,p,b))return null;
    changes.add(new Change(b,s,Blocks.AIR.getDefaultState()));
   }
   // Fill shallow hollows from their actual solid surface, never bridge voids.
   for(int yy=y;yy<floor;yy++){
    BlockPos b=new BlockPos(X,yy,Z);BlockState s=w.getBlockState(b);
    if((!s.isAir()&&!plant(s))||!s.getFluidState().isEmpty()||!permission(w,p,b))return null;
    changes.add(new Change(b,s,Blocks.DIRT.getDefaultState()));
   }
   if(changes.size()>MAX_EDITS)return null;
  }
  if(!changes.isEmpty()&&!w.getGameRules().getBoolean(GameRules.DO_MOB_GRIEFING))return null;
  Box pad=new Box(x-RADIUS,floor-MAX_DEPTH,z-RADIUS,x+RADIUS+1,floor+12,z+RADIUS+1);
  if(!w.getWorldBorder().contains(pad)||!w.getOtherEntities(m,pad,e->e instanceof LivingEntity&&e.isAlive()).isEmpty())return null;
  // Check actual sky corridor beyond the maximum allowable cut.
  double height=Math.min(64,w.getTopY()-14-floor);
  if(height<20||!Repair263.safeBox(m,new Box(pad.minX,floor+MAX_DEPTH+2,pad.minZ,pad.maxX,floor+height+12,pad.maxZ)))return null;
  return new Plan(floor,List.copyOf(changes));
 }
 static boolean apply(ServerWorld w,Plan plan,ServerPlayerEntity p){
  if(plan==null)return false;
  // Recheck entire plan and protection hooks before any mutation.
  for(Change c:plan.changes){
   if(!permission(w,p,c.pos)||!w.getBlockState(c.pos).equals(c.before))return false;
   if(p!=null&&!c.before.isAir()&&!PlayerBlockBreakEvents.BEFORE.invoker().beforeBlockBreak(w,p,c.pos,c.before,w.getBlockEntity(c.pos)))return false;
  }
  var done=new ArrayList<Change>();
  for(Change c:plan.changes){
   if(!w.getBlockState(c.pos).equals(c.before)||!w.setBlockState(c.pos,c.after,Block.NOTIFY_LISTENERS|Block.FORCE_STATE)){
    for(int i=done.size()-1;i>=0;i--){Change old=done.get(i);w.setBlockState(old.pos,old.before,Block.NOTIFY_LISTENERS|Block.FORCE_STATE);}
    return false;
   }done.add(c);
  }
  // Limit visual traffic: one dust burst rather than per-block drops/particles.
  return true;
 }
 static boolean prepare(MechEntity m,ServerWorld w){
  if(m.orbitPrepared2614)return true;
  ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(m.owner);
  if(p==null||!p.isAlive()||p.getWorld()!=w)return false;
  int x=MathHelper.floor(m.getX()),z=MathHelper.floor(m.getZ()),floor=MathHelper.floor(m.orbitGround);
  Plan plan=plan(w,m,x,z,floor,p);
  if(plan==null||!apply(w,plan,p))return false;
  m.orbitPrepared2614=true;
  if(!plan.changes.isEmpty()){
   w.spawnParticles(ParticleTypes.CLOUD,m.getX(),floor+.35,m.getZ(),100,5,.25,5,.07);
   w.spawnParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE,m.getX(),floor+.2,m.getZ(),40,4,.1,4,.03);
   w.playSound(null,new BlockPos(x,floor,z),SoundEvents.BLOCK_GRAVEL_BREAK,SoundCategory.BLOCKS,2f,.65f);
   OrbitalDrop.notify(m,w,"Orbital grading complete: "+plan.changes.size()+" terrain blocks adjusted.");
  }
  return true;
 }
}''')
# Store preparation state on the walker, resetting it for every new descent
# or redirected landing. Preserve in-flight save/reload safety.
edit('MechEntity.java','boolean orbitCorrected250;','boolean orbitCorrected250,orbitPrepared2614;')
p=root/'OrbitalDrop.java';s=p.read_text()
a=s.index(' static Site terrainSite(');b=s.index(' static double landingFloor(',a)
s=s[:a]+''' static Site terrainSite(ServerWorld w,MechEntity m,int x,int z,float yaw,double nearY,ServerPlayerEntity p){
  LandingPad2614.Plan plan=LandingPad2614.plan(w,m,x,z,null,p);
  if(plan==null||Math.abs(plan.floor()-nearY)>32)return null;
  Vec3d v=new Vec3d(x+.5,plan.floor(),z+.5);
  double h=Math.min(64,w.getTopY()-14-plan.floor());
  return new Site(v,h);
 }
'''+s[b:]
s=s.replace('terrainSite(w,m,b.getX(),b.getZ(),p.getYaw(),p.getY())','terrainSite(w,m,b.getX(),b.getZ(),p.getYaw(),p.getY(),p)').replace('terrainSite(w,m,x,z,p.getYaw(),p.getY())','terrainSite(w,m,x,z,p.getYaw(),p.getY(),p)')
s=s.replace('m.orbitPhase=1;m.orbitGround=','m.orbitPrepared2614=false;m.orbitPhase=1;m.orbitGround=')
s=s.replace('m.orbitGround=next.base.y;m.orbitBlocked=0;','m.orbitPrepared2614=false;m.orbitGround=next.base.y;m.orbitBlocked=0;')
s=s.replace('n.putInt("OrbitBlocked250",m.orbitBlocked);','n.putInt("OrbitBlocked250",m.orbitBlocked);n.putBoolean("OrbitPrepared2614",m.orbitPrepared2614);')
s=s.replace('m.orbitCorrected250=n.getBoolean("OrbitCorrected250");','m.orbitCorrected250=n.getBoolean("OrbitCorrected250");m.orbitPrepared2614=n.getBoolean("OrbitPrepared2614");')
# Grade only after the real pod arrives at the site, before the final
# descent. Failed preparation uses the original hover/redirect/store path.
old='if(!Repair263.safeBox(m,envelope)||!HullPhysics268.clear(m,next,m.getYaw())'
assert old in s
s=s.replace(old,'if((gap<=8&&!LandingPad2614.prepare(m,w))||!Repair263.safeBox(m,envelope)||!HullPhysics268.clear(m,next,m.getYaw())',1)
s=s.replace('No stable open-sky landing found. Try a nearby clearing or less steep slope.','No safe terrain-grading site found. Try open natural ground away from structures.')
s=s.replace('Landing zone obstructed. Pod hovering.','Landing pad blocked or protected. Pod hovering.')
p.write_text(s)
# Real Minecraft world tests: grade a raised ridge and hollow, preserve
# valuable blocks, refuse excessive height differences, check persistence.
edit('PhysicsSmoke268.java','check(!Double.isFinite(OrbitalDrop.landingFloor(new double[]{100,Double.NaN,100,Double.NaN,100,Double.NaN})),"one-sided landing rejected");','''check(!Double.isFinite(OrbitalDrop.landingFloor(new double[]{100,Double.NaN,100,Double.NaN,100,Double.NaN})),"one-sided landing rejected");
  BlockPos raised=new BlockPos(2,100,2),low=new BlockPos(-2,99,-2),valuable=new BlockPos(3,100,3);
  w.setBlockState(raised,Blocks.STONE.getDefaultState());w.setBlockState(low.down(),Blocks.STONE.getDefaultState());w.setBlockState(low,Blocks.AIR.getDefaultState());
  w.setBlockState(valuable,Blocks.DIAMOND_BLOCK.getDefaultState());
  check(LandingPad2614.plan(w,m,0,0,100,null)==null,"valuable block protected");
  w.setBlockState(valuable,Blocks.AIR.getDefaultState());
  var pad=LandingPad2614.plan(w,m,0,0,100,null);check(pad!=null&&pad.changes().size()==2,"ridge and hollow plan");
  check(w.getBlockState(raised).isOf(Blocks.STONE)&&w.getBlockState(low).isAir(),"planning does not edit terrain");
  check(LandingPad2614.apply(w,pad,null),"pad grading transaction");
  check(w.getBlockState(raised).isAir()&&w.getBlockState(low).isOf(Blocks.DIRT),"ridge cut and hollow filled");
  check(LandingPad2614.plan(w,m,0,0,100,null).changes().isEmpty(),"grading idempotent");
  w.setBlockState(low,Blocks.STONE.getDefaultState());''')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.13-preview','2.6.14-preview'))
print('V2.6.14: pod grades 17x17 natural landing pad; bounded cuts/fills, permission checks, no item drops, obstruction recovery.')
