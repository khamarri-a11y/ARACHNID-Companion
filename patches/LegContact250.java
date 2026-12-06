package dev.arachnid;
import java.util.UUID;
import net.minecraft.entity.*;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.data.*;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.network.packet.Packet;
import net.minecraft.network.listener.ClientPlayPacketListener;
import net.minecraft.network.packet.s2c.play.EntitySpawnS2CPacket;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

/** Transient outer-leg collision/damage proxy; never a second independent walker. */
public final class LegContact250 extends Entity {
 private static final TrackedData<Integer> PARENT=DataTracker.registerData(LegContact250.class,TrackedDataHandlerRegistry.INTEGER);
 UUID parent;int leg;int lost;
 public LegContact250(EntityType<? extends LegContact250> t,World w){super(t,w);setNoGravity(true);}
 @Override protected void initDataTracker(){dataTracker.startTracking(PARENT,-1);}
 MechEntity parent(){if(getWorld() instanceof ServerWorld w)return parent!=null&&w.getEntity(parent) instanceof MechEntity m?m:null;return getWorld().getEntityById(dataTracker.get(PARENT)) instanceof MechEntity m?m:null;}
 void link(MechEntity m,int i){parent=m.getUuid();leg=i;dataTracker.set(PARENT,m.getId());}
 @Override public boolean isCollidable(){return !isRemoved();}
 @Override public boolean canHit(){return !isRemoved();}
 @Override public boolean canCollideWith(Entity e){MechEntity m=parent();return e!=m&&!(e instanceof LegContact250)&&!(e instanceof ServicePod)&&!(m!=null&&m.hasPassenger(e))&&super.canCollideWith(e);}
 @Override public boolean damage(DamageSource source,float amount){MechEntity m=parent();if(getWorld().isClient||m==null||m.frozen()||!m.isAlive()||OrbitalDrop.active(m)||leg<0||leg>=6||!Float.isFinite(amount)||amount<=0)return false;
  if(source.getAttacker()!=null&&m.friendly(source.getAttacker()))return false;
  boolean hit=m.damage(source,amount*.65f);if(hit){m.s.parts[3+leg]=Math.max(0,m.s.parts[3+leg]-(int)Math.ceil(amount*3));m.sync();}return hit;
 }
 @Override public void tick(){super.tick();if(!(getWorld() instanceof ServerWorld))return;MechEntity m=parent();if(m==null){if(++lost>20)discard();return;}lost=0;if(!m.isAlive()||OrbitalDrop.active(m)||m.s.parts[3+leg]<=0||m.legContacts250[leg]!=this){discard();return;}Vec3d foot=m.motion250.feet[leg];if(foot==null){discard();return;}setPosition(foot.x,foot.y+.06,foot.z);}
 @Override protected void readCustomDataFromNbt(NbtCompound n){discard();}
 @Override protected void writeCustomDataToNbt(NbtCompound n){}
 @Override public Packet<ClientPlayPacketListener> createSpawnPacket(){return new EntitySpawnS2CPacket(this);}
 static void update(MechEntity m,ServerWorld w){
  for(int i=0;i<6;i++){LegContact250 e=m.legContacts250[i];Vec3d foot=m.motion250.feet[i];
   if(foot==null||m.s.parts[3+i]<=0||OrbitalDrop.active(m)){if(e!=null)e.discard();m.legContacts250[i]=null;continue;}
   if(e==null||e.isRemoved()){e=PilotMod.LEG_CONTACT.create(w);if(e==null)continue;e.link(m,i);e.setPosition(foot.x,foot.y+.06,foot.z);if(!w.spawnEntity(e))continue;m.legContacts250[i]=e;}else e.setPosition(foot.x,foot.y+.06,foot.z);
  }
 }
 static void clear(MechEntity m){for(int i=0;i<6;i++){if(m.legContacts250[i]!=null)m.legContacts250[i].discard();m.legContacts250[i]=null;}}
}
