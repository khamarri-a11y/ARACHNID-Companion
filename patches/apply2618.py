from pathlib import Path
import json
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
# The oversized entity box is a tracking/damage envelope only. Never allow
# it to become an invisible wall, even during client sync or proxy recovery.
edit('MechEntity.java','public boolean isCollidable(){return isAlive()&&!HullProxy268.ready(this);}','public boolean isCollidable(){return false;}')
# Keep real movement obstruction in the sectional solver. Entity pushes on
# the broad targeting volume must not push an approaching player away.
p=root/'mixin/WalkerApproach2618.java'
p.write_text('''package dev.arachnid.mixin;
import dev.arachnid.MechEntity;
import net.minecraft.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
@Mixin(Entity.class)
public abstract class WalkerApproach2618 {
 @Inject(method="collidesWith",at=@At("HEAD"),cancellable=true)
 private void set$ignoreTrackingEnvelope(Entity other,CallbackInfoReturnable<Boolean> ci){
  if(other instanceof MechEntity)ci.setReturnValue(false);
 }
 @Inject(method="pushAwayFrom",at=@At("HEAD"),cancellable=true)
 private void set$ignoreBroadPush(Entity other,CallbackInfo ci){
  if(other instanceof MechEntity||(Object)this instanceof MechEntity)ci.cancel();
 }
}''')
p=Path('src/main/resources/arachnid249.mixins.json');j=json.loads(p.read_text());j['mixins'].append('WalkerApproach2618');p.write_text(json.dumps(j,indent=2))
# Match the compact 2.6.17 exterior, not the uncompressed cabin. Split the
# starboard side around the actual doorway. Final index is a movable door.
p=root/'Hull267.java';s=p.read_text();a=s.index(' static final double[][] SECTIONS=');b=s.index(';',a)+1
s=s[:a]+''' static final double[][] SECTIONS={
  {-1.71,1.30,-2.34,1.71,3.18,2.44},
  {-1.71,1.30,2.44,1.71,3.18,4.68},
  {-2.91,1.30,-.91,-1.71,3.18,2.48},
  {1.71,1.30,-.91,2.91,3.18,1.35},
  {-2.91,1.30,2.42,-1.65,3.30,4.68},
  {-2.91,3.08,-1.38,2.91,3.25,4.68},
  {-2.78,3.25,-1.23,2.78,3.66,4.50},
  {-2.38,3.66,-.94,2.38,3.96,4.18},
  {-1.98,3.96,-.59,1.98,4.13,3.85},
  {-.67,4.13,-.67,.67,6.15,.67},
  {1.71,1.30,2.13,2.91,3.18,2.48},
  {1.71,1.30,1.35,2.91,1.45,2.13},
  {1.71,2.91,1.35,2.91,3.18,2.13},
  {2.85,1.45,1.35,2.91,2.91,2.13}
 };
 static final int DOOR=SECTIONS.length-1;'''+s[b:];p.write_text(s)
# No invisible airlock wall while open. The same state is used on both client
# and server. Unlinked/stale contacts are never collidable.
edit('HullProxy268.java','@Override public boolean isCollidable(){return !isRemoved()&&parent()!=null;}','''static boolean enabled(MechEntity m,int index){
  if(m==null||!m.isAlive()||OrbitalDrop.active(m)||index<0||index>=COUNT)return false;
  if(index/2==Hull267.DOOR)return m.getWorld().isClient?m.oxygenView256().getInt("AirlockDoor257")<10:m.systems257.airlockDoor<10;
  return true;
 }
 @Override public boolean isCollidable(){return !isRemoved()&&enabled(parent(),dataTracker.get(INDEX));}''')
edit('LegContact250.java','public boolean isCollidable(){return !isRemoved();}','public boolean isCollidable(){MechEntity m=parent();return !isRemoved()&&m!=null&&m.isAlive()&&!OrbitalDrop.active(m);}')
# Player-access checks test actual blocks only, not the walker's own hitbox.
# Widen the tiny ramp foot trigger to accommodate the enlarged model and
# keep both the walk-up and terminal boarding paths available.
edit('Access267.java','p.getPos().squaredDistanceTo(foot)<1.2*1.2','p.getPos().squaredDistanceTo(foot)<2.25*2.25')
# Regression: real server collision queries with and without registered
# proxies, at all four cardinal angles, and an actual open door.
edit('PhysicsSmoke268.java','check(HullProxy268.ready(m)&&!m.isCollidable(),"section proxies replace broad body collision");','''check(HullProxy268.ready(m)&&!m.isCollidable(),"section proxies replace broad body collision");
  var visitor=net.minecraft.entity.EntityType.PIG.create(w);check(visitor!=null,"collision probe");
  for(float yaw:new float[]{0,45,90,180,270}){
   m.setYaw(yaw);HullProxy268.update(m,w);
   // Underbody must be walkable from the sides, even at oblique headings.
   Box below=new Box(m.getX()-.3,m.getY()+.01,m.getZ()-.3,m.getX()+.3,m.getY()+1.81,m.getZ()+.3);
   check(w.getEntityCollisions(visitor,below).isEmpty(),"underbody clear at "+yaw);
   check(w.getEntityCollisions(visitor,new Box(m.getX()-.2,m.getY()+2.3,m.getZ()-.2,m.getX()+.2,m.getY()+2.8,m.getZ()+.2)).size()>0,"real hull remains solid");
  }
  m.setYaw(180);HullProxy268.update(m,w);
  m.systems257.airlockDoor=10;check(!HullProxy268.enabled(m,Hull267.DOOR*2),"open hatch has no collider");
  m.systems257.airlockDoor=0;check(HullProxy268.enabled(m,Hull267.DOOR*2),"closed hatch remains solid");
  HullProxy268.clear(m);check(!m.isCollidable()&&w.getEntityCollisions(visitor,new Box(m.getX()-.3,m.getY()+.01,m.getZ()-.3,m.getX()+.3,m.getY()+1.81,m.getZ()+.3)).isEmpty(),"no oversized fallback before proxy sync");
  HullProxy268.update(m,w);visitor.discard();''')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.17-preview','2.6.18-preview'))
print('V2.6.18: tracking envelope is nonphysical, compact hull collision, open hatch clearance and approach tests.')
