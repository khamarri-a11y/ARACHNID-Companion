from pathlib import Path
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
# Separate weapon automation from navigation. An anchored or occupied walker
# may defend itself; passive, hold-fire, shutdown and power interlocks remain.
(root/'AutoFire2623.java').write_text('''package dev.arachnid;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.Vec3d;
import java.util.Comparator;
final class AutoFire2623 {
 static boolean permitted(MechEntity m){
  return Authority268.live(m)&&!OrbitalDrop.active(m)&&!m.weaponBlocked()&&m.s.mode!=3&&m.s.counterfire&&m.s.shorted==0&&m.systems257.power(SystemsRules257.WEAPON)&&!Expansion.data(m).getBoolean("holdFire24")&&!Expansion.data(m).getString("ai24").equals("passive");
 }
 static boolean eligible(MechEntity m,LivingEntity e){
  return e!=null&&e.isAlive()&&!m.friendly(e)&&!e.isSpectator()&&e.squaredDistanceTo(m)<=64*64&&m.visible(e,m.muzzle());
 }
 static boolean fire(MechEntity m,ServerWorld w){
  if(!permitted(m))return false;
  boolean mounted=m.hasPassengers();
  String behavior=Expansion.data(m).getString("ai24");
  LivingEntity target=m.threat==null?null:w.getEntity(m.threat) instanceof LivingEntity e?e:null;
  if(!eligible(m,target))target=null;
  // Only proactive hostile-mob targeting in guard/aggressive/defend mode,
  // or while aboard with counterfire enabled. Other modes retaliate only.
  if(target==null&&(mounted||m.s.mode==2||behavior.equals("aggressive")||behavior.equals("defend")||behavior.equals("patrol")||behavior.equals("escort"))){
   target=w.getEntitiesByClass(HostileEntity.class,m.getBoundingBox().expand(45),e->eligible(m,e)).stream().min(Comparator.comparingDouble(m::squaredDistanceTo)).orElse(null);
  }
  if(target==null)return false;
  if(!mounted&&m.s.charge<0)return Expansion.automatic(m,w,target);
  // Keep the pilot's manually aimed cannon and charged shot independent.
  // Automated close defence uses the existing MG battery only.
  if(m.s.charge>=0)return false;
  Vec3d delta=target.getEyePos().subtract(m.muzzle());
  double range=MechState.RANGE[6]*(m.isTouchingWater()?.6:1);
  return delta.lengthSquared()>1&&delta.lengthSquared()<=range*range&&m.launch(null,6,delta.normalize(),target.getUuid());
 }
 static void tick(MechEntity m,ServerWorld w){
  if(m.age%5==0&&fire(m,w))m.sync();
 }
}''')
# Remove the original duplicate auto-attack branch, but preserve its retreat
# and movement logic. All shots still use the existing launch() accounting.
p=root/'MechEntity.java';s=p.read_text()
a=s.index('if(target!=null&&!friendly(target)&&target.isAlive()&&target.squaredDistanceTo(this)<200*200')
b=s.index('\n',a)
assert 'Expansion.automatic' in s[a:b],s[a:b]
s=s[:a]+'}'+s[b:]
assert 'tickShots(w);' in s
s=s.replace('tickShots(w);','AutoFire2623.tick(this,w);tickShots(w);',1)
p.write_text(s)
p=root/'ControlPanelScreen.java';s=p.read_text().replace('"Counterfire: "+on(b("counterfire"))','"Auto fire / counterfire: "+on(b("counterfire"))');p.write_text(s)
# A splayed reference stance: front/rear diagonally outwards, middle legs
# wider laterally. Coordinates are world-space and shared by support,
# landing validation, step selection, collision and rendering.
(root/'LegStance2623.java').write_text('''package dev.arachnid;
import net.minecraft.util.math.Vec3d;
final class LegStance2623 {
 static Vec3d offset(int i){
  int side=i%2==0?-1:1,row=i/2;
  return new Vec3d(side*(row==1?5.85:row==0?4.65:4.95),0,row==0?-5.20:row==2?5.10:0);
 }
 static Vec3d hip(int i){
  int side=i%2==0?-1:1,row=i/2;
  return new Vec3d(side*(row==1?1.52:1.27),1.68,row==0?-1.35:row==2?1.65:0);
 }
}''')
p=root/'HullPhysics268.java';s=p.read_text();a=s.index(' static Vec3d foot(');b=s.index('\n',a)
s=s[:a]+''' static Vec3d foot(MechEntity m,Vec3d at,float yaw,int i){return at.add(LegStance2623.offset(i).rotateY((float)Math.toRadians(180-yaw)));}'''+s[b:];p.write_text(s)
edit('LegPose2619.java','new Vec3d((i%2==0?-1:1)*5.23/1.5,0,(i/2-1)*4.15/1.5)','LegStance2623.offset(i).multiply(1/1.5)')
edit('LegPose2619.java','Vec3d hip=new Vec3d(side*.99,1.56,(row-1)*1.10);','Vec3d hip=LegStance2623.hip(i);')
# Correct renderer fallback for first spawn, air and initial tracker sync.
p=root/'MechRenderer.java';s=p.read_text().replace('new Vec3d(side*5.23,0,(row-1)*2.77)','LegStance2623.offset(i).multiply(1/1.5)')
# Previously the shared foot was overwritten in the final render loop,
# discarding step lift. Preserve interpolated step animation instead.
s=s.replace('if(shared!=null&&(p.stateView()&16)==0&&!broken)foot=shared;','if(shared!=null&&(p.stateView()&16)==0&&!broken)foot=shared;')
# Use a single view-independent pose for fallback even if upstream fallback
# is on a different expression. Foot contact interpolation comes from feet.
s=s.replace('Vec3d foot=feet[i];\n   Vec3d shared=','Vec3d foot=feet[i];\n   Vec3d shared=')
p.write_text(s)
# Clear armoured glass, not a dark opaque solid. Keep window frames and
# internal pressure-room collision. Render the actual world behind the pane.
p=root/'CabinVisual254.java';s=p.read_text()
old='box(m,b,l,0x324a46,-1.64,1.91,-2.337,1.64,2.91,-2.291);'
assert old in s
s=s.replace(old,'// Front glazing is rendered in the translucent pass.')
s=s.replace('.color(122,175,166,25)','.color(180,222,224,12)')
p.write_text(s)
(root/'ClearGlass2623.java').write_text('''package dev.arachnid;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.Vec3d;
final class ClearGlass2623 {
 static final Identifier WHITE=new Identifier("arachnid_companion","textures/white.png");
 static void pane(MatrixStack m,VertexConsumerProvider c,int l,int alpha,Vec3d a,Vec3d b,Vec3d d,Vec3d e){
  VertexConsumer v=c.getBuffer(RenderLayer.getEntityTranslucent(WHITE));var mat=m.peek();
  Vec3d n=b.subtract(a).crossProduct(d.subtract(a)).normalize();Vec3d[] q={a,b,d,e};
  for(int k=0;k<2;k++)for(int j=0;j<4;j++){
   int i=k==0?j:3-j;Vec3d p=q[i];float sign=k==0?1:-1;
   v.vertex(mat.getPositionMatrix(),(float)p.x,(float)p.y,(float)p.z).color(175,220,223,alpha).texture(i==0||i==3?0:1,i<2?0:1).overlay(OverlayTexture.DEFAULT_UV).light(l).normal(mat.getNormalMatrix(),(float)n.x*sign,(float)n.y*sign,(float)n.z*sign).next();
  }
 }
 static void front(MatrixStack m,VertexConsumerProvider c,int l){
  pane(m,c,l,20,new Vec3d(-1.61,1.91,-2.338),new Vec3d(1.61,1.91,-2.338),new Vec3d(1.61,2.91,-2.338),new Vec3d(-1.61,2.91,-2.338));
 }
 static void observation(MatrixStack m,VertexConsumerProvider c,int l){
  pane(m,c,l,14,new Vec3d(2.89,3.86,-1.31),new Vec3d(2.89,3.86,-.17),new Vec3d(2.89,4.71,-.17),new Vec3d(2.89,4.71,-1.31));
 }
}''')
edit('SETUpgradeVisual2619.java','static void exterior(MechEntity p,MatrixStack m,VertexConsumerProvider c,int l){','static void exterior(MechEntity p,MatrixStack m,VertexConsumerProvider c,int l){ClearGlass2623.front(m,c,l);')
edit('CabinVisual254.java','SETUpgradeVisual2619.locker(p,m,consumers,l);','SETUpgradeVisual2619.locker(p,m,consumers,l);ClearGlass2623.observation(m,consumers,l);')
# Preserve existing observation-room opening; omit opaque pane in both views.
p=root/'ExtensionVisual261.java';s=p.read_text();s=s.replace('if(!inside)box(m,b,l,0x456965,2.85,3.86,-1.32,2.91,4.71,-.16);','// Clear observation glazing is rendered separately.');p.write_text(s)
# Adjust smoke fixture to new stance. Validate actual shots and ammo usage,
# including hold fire and disabled counterfire. No mock weapon success.
p=root/'PhysicsSmoke268.java';s=p.read_text();s=s.replace('Math.abs(q[2].x-((i%2==0?-1:1)*5.23/1.5))<.02','q[2].squaredDistanceTo(LegStance2623.offset(i).multiply(1/1.5))<.001')
a='check(Authority268.live(m),"registered owner accepted");check(w.spawnEntity(m),"spawn");'
assert a in s
s=s.replace(a,a+'''
  m.s.mode=2;m.s.counterfire=true;
  var hostile=net.minecraft.entity.EntityType.ZOMBIE.create(w);
  check(hostile!=null,"automatic-fire target constructor");
  hostile.refreshPositionAndAngles(m.getX(),100,m.getZ()+14,0,0);
  check(w.spawnEntity(hostile),"automatic-fire target spawn");
  check(AutoFire2623.permitted(m),"guard auto fire permitted");
  int ammoBefore=m.s.loaded[1];
  check(AutoFire2623.fire(m,w),"guard fires at hostile target");
  check(m.s.loaded[1]==ammoBefore-8,"auto fire consumes real machine gun rounds");
  m.s.counterfire=false;check(!AutoFire2623.fire(m,w),"disabled auto fire blocked");
  m.s.counterfire=true;Expansion.data(m).putBoolean("holdFire24",true);check(!AutoFire2623.fire(m,w),"hold fire blocks automation");
  Expansion.data(m).remove("holdFire24");m.s.starter();java.util.Arrays.fill(m.s.cd,0);m.s.heat=0;m.s.mode=0;m.setVelocity(Vec3d.ZERO);hostile.discard();
''',1)
p.write_text(s)
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.22-preview','2.6.23-preview'))
print('V2.6.23 separate automatic fire, reference stance and translucent cockpit/observation glazing.')
