package dev.arachnid;
import java.util.*;
import net.minecraft.entity.*;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.nbt.*;
import net.minecraft.util.math.*;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.world.RaycastContext;
import net.minecraft.util.hit.HitResult;
import net.minecraft.block.Blocks;

/** Authoritative six-foot contact solver. Collision probes are deliberately conservative. */
final class WalkerMotion250 {
 static final double SCALE=1.5;
 static final double[][] SEATS={{0,.94,-1.50},{-.92,1.6,.35},{.92,1.6,.35},{0,1.7,1.15},{-1,1.5,1.15},{1,1.5,1.15}};
 final MechEntity mech;
 final UUID[] seats=new UUID[6];
 final Vec3d[] feet=new Vec3d[6];
 final Vec3d[] lastLocal=new Vec3d[6];
 boolean crouch,lock;
 float inputX,inputZ;
 WalkerMotion250(MechEntity m){mech=m;}
 static int slot(MechEntity m,Entity e){if(e==null)return -1;if(m.getWorld().isClient){int[] a=m.motionView250().getIntArray("Seats");for(int i=0;i<a.length&&i<6;i++)if(a[i]==e.getId())return i;return -1;}return m.motion250.assign(e);}
 int assign(Entity e){if(!mech.hasPassenger(e))return -1;for(int i=0;i<6;i++)if(e.getUuid().equals(seats[i]))return i;
  if(e instanceof PlayerEntity p&&mech.canOperate(p)){seats[0]=e.getUuid();return 0;}
  for(int i=1;i<6;i++){UUID id=seats[i];if(id==null||mech.getPassengerList().stream().noneMatch(v->v.getUuid().equals(id))){seats[i]=e.getUuid();return i;}}return -1;
 }
 static Vec3d rotate(MechEntity m,Vec3d v){return PassengerTurrets.worldVector(m,v);}
 static Vec3d local(MechEntity m,Vec3d v){return v.subtract(m.getPos()).rotateY((float)Math.toRadians(m.getYaw()-180)).multiply(1/SCALE);}
 static Vec3d ideal(MechEntity m,int i){return m.getPos().add(rotate(m,new Vec3d((i%2==0?-1:1)*3,0,(i/2-1)*2.07)));}
 static Vec3d contact(MechEntity m,Vec3d p){if(!m.getWorld().isChunkLoaded(BlockPos.ofFloored(p)))return null;
  var hit=m.getWorld().raycast(new RaycastContext(p.add(0,1.6,0),p.add(0,-2,0),RaycastContext.ShapeType.COLLIDER,RaycastContext.FluidHandling.NONE,m));
  if(hit.getType()==HitResult.Type.MISS)return null;Vec3d v=hit.getPos();
  if(!m.getWorld().isSpaceEmpty(m,new Box(v.x-.24,v.y+.05,v.z-.24,v.x+.24,v.y+.55,v.z+.24)))return null;return v;
 }
 Vec3d choose(int i){Vec3d base=ideal(mech,i);Vec3d best=null;double score=Double.MAX_VALUE;int side=i%2==0?-1:1;
  for(double dx:new double[]{0,-.45,.45,-.9,.9})for(double dz:new double[]{0,-.45,.45}){
   Vec3d v=contact(mech,base.add(rotate(mech,new Vec3d(side*dx,0,dz))));if(v==null)continue;double s=dx*dx+dz*dz+Math.abs(v.y-mech.getY())*.18;if(s<score){best=v;score=s;}if(s<.01)return v;
  }return best;
 }
 void tick(ServerWorld w){
  for(int i=0;i<6;i++){UUID id=seats[i];if(id!=null&&mech.getPassengerList().stream().noneMatch(v->v.getUuid().equals(id)))seats[i]=null;}
  for(Entity p:mech.getPassengerList())assign(p);
  int[] ids=new int[6];Arrays.fill(ids,-1);for(Entity p:mech.getPassengerList()){int i=assign(p);if(i>=0)ids[i]=p.getId();}
  boolean active=!OrbitalDrop.active(mech)&&mech.isOnGround()&&!mech.isTouchingWater();
  for(int i=0;i<6;i++){
   Vec3d ideal=ideal(mech,i);boolean broken=mech.s.parts[3+i]<=0;
   if(!active){feet[i]=null;lastLocal[i]=null;continue;}
   if(broken){feet[i]=null;lastLocal[i]=new Vec3d((i%2==0?-1:1)*1.38,.12,(i/2-1)*1.38);continue;}
   if(feet[i]==null||feet[i].squaredDistanceTo(ideal)>1.5||mech.age%10==i){
    Vec3d current=feet[i];boolean replant=current==null||current.squaredDistanceTo(ideal)>1.5||contact(mech,current)==null;
    if(replant&&!lock){Vec3d v=choose(i);feet[i]=v==null?ideal:v;}else if(current==null)feet[i]=ideal;
   }
   lastLocal[i]=local(mech,feet[i]);
  }
  if(mech.age%2==0){NbtCompound n=new NbtCompound();n.putIntArray("Seats",ids);n.putBoolean("Crouch",crouch);n.putBoolean("Lock",lock);int[] coords=new int[18];int mask=0,broken=0;for(int i=0;i<6;i++){if(mech.s.parts[3+i]<=0)broken|=1<<i;if(lastLocal[i]!=null){mask|=1<<i;coords[3*i]=(int)Math.round(lastLocal[i].x*100);coords[3*i+1]=(int)Math.round(lastLocal[i].y*100);coords[3*i+2]=(int)Math.round(lastLocal[i].z*100);}}n.putIntArray("Feet",coords);n.putInt("Mask",mask);n.putInt("Broken",broken);n.putInt("Backup",mech.backup250);mech.motionView250(n);}
 }
 static Vec3d footView(MechEntity m,int i){NbtCompound n=m.motionView250();int[] c=n.getIntArray("Feet");return c.length==18&&(n.getInt("Mask")&(1<<i))!=0?new Vec3d(c[i*3]/100d,c[i*3+1]/100d,c[i*3+2]/100d):null;}
 Vec3d constrain(Vec3d movement){
  if(mech.getWorld().isClient||!mech.isOnGround()||OrbitalDrop.active(mech)||mech.isTouchingWater())return movement;
  if(lock)return new Vec3d(0,movement.y,0);
  if(movement.horizontalLengthSquared()<.00001)return movement;
  // Check outer foot volumes before translation. A blocked step is rejected rather than breaking blocks.
  for(int i=0;i<6;i++)if(mech.s.parts[3+i]>0){Vec3d p=ideal(mech,i).add(movement.x,0,movement.z);if(!mech.getWorld().isChunkLoaded(BlockPos.ofFloored(p)))return new Vec3d(0,movement.y,0);
   if(contact(mech,p)==null){boolean found=false;for(double offset:new double[]{-.45,.45,-.9,.9})if(contact(mech,p.add(rotate(mech,new Vec3d(offset,0,0))))!=null){found=true;break;}if(!found&& !mech.getWorld().isSpaceEmpty(mech,new Box(p.x-.30,p.y+.15,p.z-.30,p.x+.30,p.y+1.4,p.z+.30)))return new Vec3d(0,movement.y,0);}
  }return movement;
 }
 static double terrain(MechEntity m){var b=m.getWorld().getBlockState(m.getBlockPos().down());return b.isOf(Blocks.MUD)||b.isOf(Blocks.SOUL_SAND)?.70:b.isOf(Blocks.SAND)||b.isOf(Blocks.SNOW_BLOCK)?.85:b.isOf(Blocks.ICE)||b.isOf(Blocks.PACKED_ICE)||b.isOf(Blocks.BLUE_ICE)?.8:1;}
 Vec3d input(Vec3d raw,boolean blocked){if(blocked||lock){inputX=inputZ=0;return Vec3d.ZERO;}double f=terrain(mech);float gain=f<.85?.17f:.28f;inputX+=(raw.x*.8f-inputX)*gain;inputZ+=(raw.z-inputZ)*gain;return new Vec3d(inputX*f*(crouch?.55:1),0,inputZ*f*(crouch?.55:1));}
 void write(NbtCompound n){n.putBoolean("Crouch250",crouch);n.putBoolean("LegLock250",lock);n.putInt("Backup250",mech.backup250);}
 void read(NbtCompound n){crouch=n.getBoolean("Crouch250");lock=n.getBoolean("LegLock250");mech.backup250=MathHelper.clamp(n.getInt("Backup250"),0,200);}
}
