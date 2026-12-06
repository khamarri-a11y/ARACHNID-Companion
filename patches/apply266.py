from pathlib import Path
import shutil,re
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
for name in ('RouteRules266.java','Systems266.java','SystemsSmoke266.java','EngineeringVisual266.java'):
 shutil.copyfile('../patches/'+name,root/name)
edit('MechEntity.java','final Repair263 repair263=new Repair263(this);','final Repair263 repair263=new Repair263(this);final Systems266 systems266=new Systems266(this);')
edit('MechEntity.java','balance262.tick();repair263.tick();systems257.bunk.tick(w);','balance262.tick();systems266.tick(w);repair263.tick();systems257.bunk.tick(w);')
edit('MechEntity.java','balance262.snapshot(n);','balance262.snapshot(n);systems266.write(n);')
edit('MechEntity.java','balance262.read(n);','balance262.read(n);systems266.read(n);')
# Local compartment air quality augments existing finite shared oxygen tank.
edit('LifeSupport256.java','&&m.base259.roomSafe(p))p.setAir','&&m.base259.roomSafe(p)&&m.systems266.oxygenSafe(p))p.setAir')
# Replace only heading selection, preserving existing manual override, turn limit, and blocked-motion checks.
p=root/'BaseServices259.java';s=p.read_text();a=s.index(' Vec3d heading(Vec3d target)');b=s.index(' void stock(',a)
s=s[:a]+''' Vec3d heading(Vec3d target){return m.systems266.heading(target);}
'''+s[b:];p.write_text(s)
# Prevent false foot contacts when no solid ground exists. Keep original conservative
# hull collision box until actual multipart collision and player stepping are verified.
edit('WalkerMotion250.java','feet[i]=v==null?ideal:v;','feet[i]=v;')
edit('WalkerMotion250.java','else if(current==null)feet[i]=ideal;','else if(current==null)feet[i]=choose(i);')
edit('WalkerMotion250.java','lastLocal[i]=local(mech,feet[i]);','lastLocal[i]=feet[i]==null?null:local(mech,feet[i]);')
# Stagger foot updates and avoid repeating raycasts every tick on already-supported legs.
edit('WalkerMotion250.java','feet[i]==null||feet[i].squaredDistanceTo(ideal)>1.5||mech.age%10==i','feet[i]==null&&mech.age%6==i||feet[i]!=null&&(feet[i].squaredDistanceTo(ideal)>1.5||mech.age%10==i)')
# Seat uniqueness: re-check the owner slot before assigning. Preserve six seats and all crew abilities.
edit('WalkerMotion250.java','if(e instanceof PlayerEntity p&&mech.canOperate(p)){seats[0]=e.getUuid();return 0;}','if(e instanceof PlayerEntity p&&mech.canOperate(p)){UUID driver=seats[0];if(driver!=null&&!driver.equals(e.getUuid())&&mech.getPassengerList().stream().anyMatch(v->v.getUuid().equals(driver)))return -1;seats[0]=e.getUuid();return 0;}')
# Read-only owner recovery information works when no walker is loaded.
edit('ControlPanelServer.java','if(Balance262.execute(p,a,k)||','if(Systems266.execute(p,a,k)||Balance262.execute(p,a,k)||')
edit('ControlPanelServer.java','WalkerSystems.snapshot(p,n);n.putString("note",note);','WalkerSystems.snapshot(p,n);Systems266.snapshot(p,n);n.putString("note",note);')
edit('ControlPanelScreen.java','private List<Entry> entries(){List<Entry> e=new ArrayList<>();','''private List<Entry> entries(){List<Entry> e=new ArrayList<>();
 if(!mounted()&&tab==0)e.add(entry(()->b("Recovery266")?"Secured cargo: "+n("RecoveryStacks266")+" occupied slots":"Cargo recovery status","v266_recovery","",this::human));
 if(mounted()&&tab==0){e.add(entry(()->"Emergency garage return: "+on(b("Emergency266")),"v266_emergency","",this::owner));e.add(entry(()->"Route: "+state.getString("Route266")+" / "+n("RouteNodes266")+" steps","v266_nav","",this::mounted));}
 if(mounted()&&tab==1){
 e.add(entry(()->"Room "+n("Room266")+": air "+n("Oxygen266")+"% · "+n("Temp266")+" C","v266_nav","",this::mounted));
 e.add(entry(()->"Ventilation: "+on(b("Vent266")),"v266_vent","",this::engineer));
 e.add(entry(()->"Climate: "+on(b("Climate266")),"v266_climate","",this::engineer));
 e.add(entry(()->"Set temperature: "+n("TargetTemp266")+" C","v266_temp","",this::engineer));
 e.add(entry(()->"Pressure: "+n("Pressure266")+" kPa","v266_nav","",this::mounted));}
''')
edit('Cabin254.java','else if(room.equals("OBSERVATION"))Systems257.execute(p,"v257_nav","");','else if(room.equals("OBSERVATION"))Systems266.execute(p,"v266_nav","");')
# Smooth camera offset in mech-relative coordinates only, not absolute world coordinates.
# No delay on mount changes, no stale view across dimensions.
p=root/'SystemsClient257.java';s=p.read_text()
s=s.replace(' private SystemsClient257(){}',''' private SystemsClient257(){}
 private static Entity previousMount;private static int previousView=-1;private static Vec3d filteredOffset;
 private static Vec3d smooth(MechEntity m,int view,Vec3d offset){
  if(previousMount!=m||previousView!=view||filteredOffset==null||filteredOffset.squaredDistanceTo(offset)>25){previousMount=m;previousView=view;filteredOffset=offset;}else filteredOffset=filteredOffset.lerp(offset,.35);
  float t=MinecraftClient.getInstance().getTickDelta();return m.getLerpedPos(t).add(filteredOffset.rotateY((float)Math.toRadians(180-net.minecraft.util.math.MathHelper.lerpAngleDegrees(t,m.prevYaw,m.getYaw()))));
 }''')
s=s.replace('if(i==0)return null;','if(i==0){previousMount=null;filteredOffset=null;return null;}')
s=s.replace('m.getPos().add(PassengerTurrets.worldVector(m,offset));var hit=','smooth(m,i,offset);var hit=')
s=s.replace('new Vec3d(0,4.9,-3.7)','new Vec3d(0,8.3,-3.7)').replace('new Vec3d(0,4.9,7.3)','new Vec3d(0,8.3,7.3)').replace('new Vec3d(0,5.7,.5)','new Vec3d(0,8.7,.5)')
p.write_text(s)
# Existing protected excavation now drives a delayed mining arm instead of instantaneous breaking.
p=root/'Systems257.java';s=p.read_text();a=s.index('   case "v257_mine"');b=s.index('   case "v257_nav"',a);s=s[:a]+'   case "v257_mine"->m.systems266.beginMine(p);\n'+s[b:];p.write_text(s)
edit('Systems257.java','m.balance262.snapshot(n);','m.balance262.snapshot(n);m.systems266.visualSnapshot(n);')
edit('CabinVisual254.java','DeckVisual260.shell(p,m,b,l);','DeckVisual260.shell(p,m,b,l);EngineeringVisual266.arm(p,m,b,l);')
# Close a real security gap: kitchen screen access requires an unlocked, safe room.
# Additional power guard for the old direct repair actions.
p=root/'ControlPanelServer.java';s=p.read_text()
s=s.replace('if(engineer&&m.s.armor<100&&m.s.energy>=20&&PilotMod.take(p,Items.IRON_BLOCK,1))','if(engineer&&m.balance262.stationary()&&m.s.parts[0]>0&&m.s.armor<100&&m.s.energy>=20&&PilotMod.take(p,Items.IRON_BLOCK,1))')
s=s.replace('if(engineer&&m.s.parts[m.s.weakest()]<=25&&PilotMod.take(p,PilotMod.SPARE,1))','if(engineer&&m.balance262.stationary()&&m.s.parts[m.s.weakest()]<=25&&PilotMod.take(p,PilotMod.SPARE,1))')
p.write_text(s)
edit('PilotMod.java','SERVER_STARTED.register(CargoSmoke265::run);','SERVER_STARTED.register(CargoSmoke265::run);if(Boolean.getBoolean("arachnid.test266"))net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents.SERVER_STARTED.register(SystemsSmoke266::run);')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.5-preview','2.6.6-preview'))
print('V2.6.6 route, room environment, cargo terminal, terrain contacts and camera improvements integrated.')
