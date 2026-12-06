from pathlib import Path
import shutil
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
for name in ('AccessRules267.java','Access267.java','Hull267.java','AccessVisual267.java','Navigation267.java','NavigationScreen267.java','AccessSmoke267.java'):
 shutil.copyfile('../patches/'+name,root/name)
edit('MechEntity.java','final Systems266 systems266=new Systems266(this);','final Systems266 systems266=new Systems266(this);final Access267 access267=new Access267(this);')
edit('MechEntity.java','systems266.tick(w);repair263.tick();','systems266.tick(w);access267.tick(w);repair263.tick();')
edit('MechEntity.java','super.move(type,motion250==null?movement:motion250.constrain(movement));','Vec3d v=motion250==null?movement:motion250.constrain(movement);super.move(type,Hull267.constrain(this,v));')
edit('MechEntity.java','||destroyedLegs262()>=4;}','||destroyedLegs262()>=4||access267!=null&&access267.open;}')
# Exterior access uses same passenger-local coordinate protocol; do not change
# the legacy interior floorplan tests or reduce ordinary melee targeting volume.
edit('MechEntity.java','Deck260.floor(walk[0],walk[1])*1.5','(AccessRules267.exterior(walk[0],walk[1])?AccessRules267.floor(walk[0]):Deck260.floor(walk[0],walk[1]))*1.5')
edit('CabinLayout254.java','static String room(double x,double z){','static String room(double x,double z){if(AccessRules267.exterior(x,z))return "EXTERIOR WALKWAY";')
p=root/'Cabin254.java';s=p.read_text()
a=s.index('double[] q=CabinLayout254.step(a[0],a[1],');b=s.index(';',a)+1
s=s[:a]+'''double dx=(forward.x*f-forward.z*r)*.055,dz=(forward.z*f+forward.x*r)*.055;
  double[] q=m.access267.step(p,a,dx,dz);if(q==null)q=CabinLayout254.step(a[0],a[1],dx,dz);'''+s[b:]
s=s.replace('void service(ServerPlayerEntity p){','void service(ServerPlayerEntity p){if(m.access267.service(p))return;',1)
p.write_text(s)
# Dry hatch and ramp stay deployed for deliberate exterior access. Wet airlock
# logic stays intact; movement is interlocked until ramp and crew are clear.
edit('Systems257.java','int target=m.hatch>0&&!m.life256.wet?10:0;','int target=m.access267.open&&!m.life256.wet?10:0;')
edit('Systems257.java','airlockDoor+=Integer.compare(hatchTarget,airlockDoor);','if(m.access267.open&&!m.life256.wet&&airlockUser==null)hatchTarget=10;airlockDoor+=Integer.compare(hatchTarget,airlockDoor);')
edit('Systems257.java','m.systems266.visualSnapshot(n);','m.systems266.visualSnapshot(n);m.access267.snapshot(n);')
edit('Systems257.java','case "v257_replace"->{','case "v257_replace"->{')
p=root/'Systems257.java';s=p.read_text();a=s.index('case "v257_replace"');b=s.index('case "v257_drain"',a);s=s[:a]+'''case "v257_replace"->{int i=number(k,3);if(i>=0)m.access267.startRepair(p,i);}
   '''+s[b:];p.write_text(s)
# Opening the ramp must not grant access to locked storage or oxygen benefits outside.
edit('BaseServices259.java','boolean roomSafe(Entity p){','boolean roomSafe(Entity p){double[] a=Cabin254.pos(m,p);if(a!=null&&AccessRules267.exterior(a[0],a[1]))return false;')
edit('SystemsClient257.java','static boolean dryRoom(MechEntity m,Entity e){','static boolean dryRoom(MechEntity m,Entity e){double[] pos=Cabin254.pos(m,e);if(pos!=null&&AccessRules267.exterior(pos[0],pos[1]))return false;')
edit('CabinClient254.java','"EQUIPMENT ROOM","SHOWER ROOM").contains(room)','"EQUIPMENT ROOM","SHOWER ROOM","EXTERIOR WALKWAY").contains(room)')
edit('CabinClient254.java','case "SHOWER ROOM"->','case "EXTERIOR WALKWAY"->"Right-click: maintenance or leave at ramp foot";case "SHOWER ROOM"->')
edit('CabinVisual254.java','SideVisual257.ramp(p,m,b,l);','AccessVisual267.draw(p,m,b,l);')
# Validate terrain on manual and autonomous routes with orientation-aware
# sectional clearance as well as the retained conservative vanilla collision.
edit('Repair263.java','if(!safeBox(m,b))return false;','if(!safeBox(m,b)||!Hull267.clear(m,m.getPos().add(dir.multiply(d)),m.getYaw()))return false;')
edit('ControlPanelServer.java','if(Systems266.execute(p,a,k)||','if(Navigation267.execute(p,a,k)||Access267.execute(p,a,k)||Systems266.execute(p,a,k)||')
edit('ControlPanelServer.java','Systems266.snapshot(p,n);','Systems266.snapshot(p,n);Navigation267.snapshot(p,n);MechEntity accessMech=resolve(p);if(accessMech!=null&&accessMech.authorized(p))accessMech.access267.snapshot(n);')
edit('ControlPanelScreen.java','private List<Entry> entries(){List<Entry> e=new ArrayList<>();','''private List<Entry> entries(){List<Entry> e=new ArrayList<>();
 if(tab==0){e.add(entry(()->b("RampOpen267")?"Close access ramp":"Deploy access ramp","v267_ramp","",this::owner));
 if(!mounted())e.add(entry("Board at ramp foot","v267_board","",this::human));
 if(mounted())e.add(entry("Observation terrain map","v267_map","",()->state.getIntArray("Map267").length==81));}
''')
edit('ControlPanelScreen.java','private void send(String action,String arg){','private void send(String action,String arg){if(action.equals("v267_map")){if(client!=null&&state.getIntArray("Map267").length==81)client.setScreen(new NavigationScreen267(this,state.copy()));return;}')
# Reset ramp state on save/reload by keeping the access state transient.
edit('PilotMod.java','SERVER_STARTED.register(SystemsSmoke266::run);','SERVER_STARTED.register(SystemsSmoke266::run);if(Boolean.getBoolean("arachnid.test267"))net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents.SERVER_STARTED.register(AccessSmoke267::run);')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.6-preview','2.6.7-preview'))
print('V2.6.7 exterior access, sectional clearance, staged repairs and map integrated.')
