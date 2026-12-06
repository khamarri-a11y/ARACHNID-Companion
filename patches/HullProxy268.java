package dev.arachnid;
import java.util.UUID;
import net.minecraft.entity.*;
import net.minecraft.entity.data.*;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.network.packet.Packet;
import net.minecraft.network.listener.ClientPlayPacketListener;
import net.minecraft.network.packet.s2c.play.EntitySpawnS2CPacket;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.*;
import net.minecraft.world.World;
/** Transient hull collision volumes, never inventory-bearing or independently targetable. */
public final class HullProxy268 extends Entity{
 static final TrackedData<Integer> PARENT=DataTracker.registerData(HullProxy268.class,TrackedDataHandlerRegistry.INTEGER);
 static final TrackedData<Integer> INDEX=DataTracker.registerData(HullProxy268.class,TrackedDataHandlerRegistry.INTEGER);
 static final int COUNT=Hull267.SECTIONS.length*2;
 UUID parentId;
 int lost;
 public HullProxy268(EntityType<? extends HullProxy268> type,World w){super(type,w);setNoGravity(true);}
 @Override protected void initDataTracker(){dataTracker.startTracking(PARENT,-1);dataTracker.startTracking(INDEX,-1);}
 MechEntity parent(){if(getWorld() instanceof ServerWorld w)return parentId!=null&&w.getEntity(parentId) instanceof MechEntity m?m:null;return getWorld().getEntityById(dataTracker.get(PARENT)) instanceof MechEntity m?m:null;}
 void link(MechEntity m,int i){parentId=m.getUuid();dataTracker.set(PARENT,m.getId());dataTracker.set(INDEX,i);}
 static Box shape(MechEntity m,int index){
  double[] a=Hull267.SECTIONS[index/2];double z0=index%2==0?a[2]:(a[2]+a[5])*.5,z1=index%2==0?(a[2]+a[5])*.5:a[5];
  double cx=(a[0]+a[3])*.75,cz=(z0+z1)*.75,hx=(a[3]-a[0])*.75,hz=(z1-z0)*.75;
  double angle=Math.toRadians(180-m.getYaw()),c=Math.cos(angle),s=Math.sin(angle);
  Vec3d pos=m.getPos().add(new Vec3d(cx,0,cz).rotateY((float)angle));
  double ex=Math.abs(c)*hx+Math.abs(s)*hz,ez=Math.abs(s)*hx+Math.abs(c)*hz;
  return new Box(pos.x-ex,m.getY()+a[1]*1.5,pos.z-ez,pos.x+ex,m.getY()+a[4]*1.5,pos.z+ez);
 }
 void place(MechEntity m,int i){Box b=shape(m,i);setPosition((b.minX+b.maxX)*.5,b.minY,(b.minZ+b.maxZ)*.5);setBoundingBox(b);}
 @Override public boolean isCollidable(){return !isRemoved()&&parent()!=null;}
 @Override public boolean canHit(){return false;}
 @Override public boolean collidesWith(Entity e){MechEntity m=parent();return m!=null&&e!=m&&!(e instanceof HullProxy268)&&!(e instanceof LegContact250)&&!(e instanceof ServicePod)&&!m.hasPassenger(e)&&super.collidesWith(e);}
 @Override public void tick(){super.tick();MechEntity m=parent();int i=dataTracker.get(INDEX);
  if(m==null||i<0||i>=COUNT){if(!getWorld().isClient&&++lost>20)discard();return;}
  lost=0;if(!m.isAlive()||OrbitalDrop.active(m)||!getWorld().isClient&&m.hull268[i]!=this){if(!getWorld().isClient)discard();return;}place(m,i);
 }
 @Override protected void readCustomDataFromNbt(NbtCompound n){discard();}
 @Override protected void writeCustomDataToNbt(NbtCompound n){}
 @Override public Packet<ClientPlayPacketListener> createSpawnPacket(){return new EntitySpawnS2CPacket(this);}
 static boolean ready(MechEntity m){if(m.getWorld().isClient)return m.motionView250().getBoolean("Hull268");if(m.hull268==null)return false;for(HullProxy268 e:m.hull268)if(e==null||e.isRemoved())return false;return true;}
 static void update(MechEntity m,ServerWorld w){
  if(!m.isAlive()||OrbitalDrop.active(m)){clear(m);return;}
  for(int i=0;i<COUNT;i++){HullProxy268 e=m.hull268[i];if(e==null||e.isRemoved()){e=PilotMod.HULL_CONTACT.create(w);if(e==null)continue;e.link(m,i);e.place(m,i);if(!w.spawnEntity(e))continue;m.hull268[i]=e;}else e.place(m,i);}
 }
 static void clear(MechEntity m){if(m.hull268!=null)for(int i=0;i<COUNT;i++){if(m.hull268[i]!=null)m.hull268[i].discard();m.hull268[i]=null;}}
}
