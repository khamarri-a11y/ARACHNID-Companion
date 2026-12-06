from pathlib import Path
import shutil,json,re
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
for name in ('SystemsRules257.java','Systems257.java','SideRooms257.java','SideVisual257.java','SystemsClient257.java'):
 shutil.copyfile('../patches/'+name,root/name)
for name in ('DryCamera257.java','DryOverlay257.java','WalkingModel257.java'):
 shutil.copyfile('../patches/'+name,root/'mixin'/name)
p=Path('src/main/resources/arachnid249.mixins.json');j=json.loads(p.read_text());j['client']+=['DryCamera257','DryOverlay257','WalkingModel257'];p.write_text(json.dumps(j,indent=2))
# Shared floor plan: extend sideways only, preserving all old controls, walkway and bounding envelope.
edit('CabinLayout254.java','Math.abs(x)>WIDTH-R','!SideRooms257.bounds(x,z)')
edit('CabinLayout254.java','return Rooms255.free(x,z);','return Rooms255.free(x,z)&&SideRooms257.free(x,z);')
edit('CabinLayout254.java','String extra=Rooms255.room(x,z);','String side=SideRooms257.room(x,z);if(side!=null)return side;String extra=Rooms255.room(x,z);')
edit('Rooms255.java','{1,4.08,.40}};','{1,4.08,.40},{-1.68/.57,-.10,.45,0},{1.68/.57,-.10,.45,0},{-2.25/.57,1.06,.36,1},{2.25/.57,1.06,.36,1}};')
edit('Rooms255.java','if(Math.abs(x-a[0]*.57)<.30&&Math.abs(z-a[1])<a[2]+.22&&opening[i]<8)','if(inDoor(x,z,i)&&opening[i]<8)')
edit('Rooms255.java','static boolean near(double x,double z,int i){double[] a=DOORS[i];return Math.abs(x-a[0]*.57)<.70&&Math.abs(z-a[1])<a[2]+.30;}','''static boolean inDoor(double x,double z,int i){double[] a=DOORS[i];double dx=Math.abs(x-a[0]*.57),dz=Math.abs(z-a[1]);return a.length>3&&a[3]==1?dz<.30&&dx<a[2]+.22:dx<.30&&dz<a[2]+.22;}
 static boolean near(double x,double z,int i){double[] a=DOORS[i];double dx=Math.abs(x-a[0]*.57),dz=Math.abs(z-a[1]);return a.length>3&&a[3]==1?dz<.70&&dx<a[2]+.30:dx<.70&&dz<a[2]+.30;}''')
edit('Cabin254.java','int next=Math.max(0,Math.min(10,doors[i]+(near?1:-1)));','boolean occupied=m.systems257.doorOccupied(i);int next=SystemsRules257.door(doors[i],m.systems257.doorOpen(i,near),false,occupied);')
# Obstruction protection: never let the door move below passage threshold if a person occupies the aperture.
edit('Cabin254.java','void service(ServerPlayerEntity p){double[] a=walkers.get(p.getUuid());if(a==null)return;String room=','''void service(ServerPlayerEntity p){double[] a=walkers.get(p.getUuid());if(a==null)return;int door=Systems257.aimedDoor(m,p);if(door>=0){Systems257.execute(p,"v257_door",""+door);return;}String room=''')
edit('Cabin254.java','else if(room.equals("MEDICAL ROOM"))m.workshop255.med(p);','''else if(room.equals("MEDICAL ROOM"))m.workshop255.med(p);
  else if(room.equals("KITCHEN"))Systems257.execute(p,"v257_cook","");
  else if(room.equals("DRONE HANGAR"))Systems257.execute(p,"v257_hangar","");
  else if(room.equals("OBSERVATION"))Systems257.execute(p,"v257_nav","");
  else if(room.equals("AIRLOCK"))Systems257.execute(p,"v257_airlock","");''')
edit('Cabin254.java','if(!Rooms255.through(q[0],q[1],doors))return;','if(!Rooms255.through(q[0],q[1],doors)||!m.systems257.canMove(p,a,q))return;')
# Keep pilot movement and turret seat assignments; side room floor adds two shallow stair treads.
edit('MechEntity.java','final LifeSupport256 life256=new LifeSupport256(this);','final LifeSupport256 life256=new LifeSupport256(this);final Systems257 systems257=new Systems257(this);')
edit('MechEntity.java','CabinLayout254.FLOOR*1.5','SideRooms257.floor(walk[0],walk[1])*1.5')
edit('MechEntity.java','p.squaredDistanceTo(this)>36||!authorized(p)','!systems257.canBoard(p)||!authorized(p)')
edit('MechEntity.java','if(p.startRiding(this)){motion250.assign(p);hatch=20;s.mode=1;}','if(p.startRiding(this)){motion250.assign(p);hatch=20;s.mode=1;systems257.boarded(p);}')
edit('MechEntity.java','life256.tick();','systems257.tick(w);life256.tick();')
edit('MechEntity.java','life256.write(n);','life256.write(n);systems257.write(n);')
edit('MechEntity.java','life256.read(n);','life256.read(n);systems257.read(n);')
edit('MechEntity.java','workshop255.death();','workshop255.death();systems257.death();')
edit('MechEntity.java','void fire(ServerPlayerEntity p,int w){if(Cabin254.walking(this,p))return;','void fire(ServerPlayerEntity p,int w){if(Cabin254.walking(this,p)||!systems257.power(SystemsRules257.WEAPON))return;')
edit('PassengerTurrets.java','if(!allowed(m,p)||!(m.getWorld() instanceof ServerWorld w))return;','if(!allowed(m,p)||!m.systems257.power(SystemsRules257.WEAPON)||!(m.getWorld() instanceof ServerWorld w))return;')
# Ascent overrides ballast only, not collision. Freeze/orbital and empty-vehicle protections remain.
edit('MechEntity.java','Vec3d v=getVelocity();setVelocity(v.x,Math.max(-.30,Math.min(-.06,v.y-.06)),v.z);','''Vec3d v=getVelocity();boolean rise=getWorld().isClient?oxygenView256().getBoolean("Ballast257"):systems257.ballast;
   if(rise&&!frozen()&&!OrbitalDrop.active(this)&&hasPassengers()){boolean wet=getWorld().isClient?oxygenView256().getBoolean("Wet"):life256.wet;setVelocity(v.x,wet?Math.min(.30,Math.max(.12,v.y+.065)):0,v.z);}
   else setVelocity(v.x,Math.max(-.30,Math.min(-.06,v.y-.06)),v.z);''')
# Emergency crawling and movement power breaker apply to normal controlled movement.
edit('WalkerMotion250.java','if(blocked||lock){inputX=inputZ=0;return Vec3d.ZERO;}double f=terrain(mech);','''int broken=mech.getWorld().isClient?mech.motionView250().getInt("Broken"):0;if(!mech.getWorld().isClient)for(int i=0;i<6;i++)if(mech.s.parts[i+3]<=0)broken|=1<<i;
  boolean supply=mech.getWorld().isClient?(mech.oxygenView256().getInt("Breakers257")&SystemsRules257.MOVE)==0:mech.systems257.power(SystemsRules257.MOVE);
  if(blocked||lock||!supply){inputX=inputZ=0;return Vec3d.ZERO;}double f=terrain(mech)*SystemsRules257.crawl(6-Integer.bitCount(broken&63));''')
# Oxygen scrubber alternates fractional crew-second drain for a single crew member. Backup supplies life support only.
edit('LifeSupport256.java','if(!canRun()||!wet||crew==0)online=false;','if(!m.systems257.lifeAvailable()||!wet||crew==0||m.systems257.flood>=70)online=false;')
edit('LifeSupport256.java','int need=OxygenRules256.demand(crew,m.s.parts[2]);','int raw=OxygenRules256.demand(crew,m.s.parts[2]);int need=m.systems257.scrubber?(raw+(clock/20&1))/2:raw;')
edit('LifeSupport256.java','online=canRun()&&OxygenRules256.canSupply(air,crew,m.s.parts[2],m.s.energy)&&m.s.pay(OxygenRules256.power(crew));','online=crew>0&&air>0&&air>=need&&m.systems257.flood<70&&m.systems257.lifeAvailable()&&m.systems257.payLife(OxygenRules256.power(crew)+(m.systems257.scrubber?.5:0));')
edit('LifeSupport256.java','p.setAir(p.getMaxAir());','{p.setAir(p.getMaxAir());p.setSwimming(false);}')
edit('LifeSupport256.java','m.oxygenView256(n);','m.systems257.snapshot(n);m.oxygenView256(n);')
# Workshop breaker and reserve also protect per-recipe payment. Kitchen shares existing smoker/campfire inventories.
edit('PoweredWorkshop255.java','return !m.frozen()&&!OrbitalDrop.active(m)&&m.s.shorted==0&&m.s.parts[0]>0&&m.s.energy>0;','return !m.frozen()&&!OrbitalDrop.active(m)&&m.s.shorted==0&&m.s.parts[0]>0&&m.systems257.power(SystemsRules257.WORKSHOP);')
edit('PoweredWorkshop255.java','return a!=null&&room.equals(CabinLayout254.room(a[0],a[1]));','return a!=null&&(room.equals(CabinLayout254.room(a[0],a[1]))||room.equals("CRAFTING ROOM")&&"KITCHEN".equals(CabinLayout254.room(a[0],a[1])));')
edit('PoweredWorkshop255.java','if(i<0||i>=Rooms255.STATIONS.length||!allowed(p,"CRAFTING ROOM"))return;','if(i<0||i>=Rooms255.STATIONS.length||!allowed(p,"CRAFTING ROOM")||Systems257.inRoom(m,p,"KITCHEN")&&i!=11&&i!=12)return;')
edit('PoweredWorkshop255.java','if(!power()||!m.s.pay(5))','if(!power()||m.s.energy-5<SystemsRules257.reserve(m.systems257.mode)||!m.s.pay(5))')
edit('PoweredWorkshop255.java','if(progress[i]<duration[i]||!m.s.pay(cost))return;','if(progress[i]<duration[i]||m.s.energy-cost<SystemsRules257.reserve(m.systems257.mode)||!m.s.pay(cost))return;')
edit('PoweredWorkshop255.java','if(progress[4]<400||!m.s.pay(24))return;','if(progress[4]<400||m.s.energy-24<SystemsRules257.reserve(m.systems257.mode)||!m.s.pay(24))return;')
# Server-side interaction and existing terminal pages, no added mandatory keybind.
edit('ControlPanelServer.java','if(LifeSupport256.execute(p,a,k)||','if(Systems257.execute(p,a,k)||LifeSupport256.execute(p,a,k)||')
edit('ControlPanelServer.java','LifeSupport256.snapshot(p,n);','Systems257.snapshot(p,n);LifeSupport256.snapshot(p,n);')
edit('ControlPanelScreen.java','if(tab==1&&mounted()){e.add(entry(()->"Oxygen "','''if(tab==0&&mounted()){
  e.add(entry(()->"Ballast ascent: "+on(b("Ballast257")),"v257_ballast","",this::owner));
  e.add(entry(()->"Searchlight: "+on(b("Lights257")),"v257_lights","",this::owner));
  e.add(entry("Aim searchlight at current view","v257_aimlight","",this::owner));
  e.add(entry("Cycle exterior camera","v257_camera","",this::mounted));
  e.add(entry("Navigation / sonar report","v257_nav","",this::mounted));
  e.add(entry("Mine aimed block (25 energy)","v257_mine","",this::owner));
  for(int i=0;i<Rooms255.DOORS.length;i++){final int q=i;e.add(entry(()->"Door "+(q+1)+" lockdown: "+on((n("Locks257")&(1<<q))!=0),"v257_lock",""+q,this::owner));}
 }
 if(tab==1&&mounted()){
  e.add(entry(()->"Pressure depth "+n("Depth257")+" | Flood "+n("Flood257")+"%","v257_nav","",this::mounted));
  e.add(entry(()->"Backup "+n("Backup257")+"/240 | Reserve mode "+n("Mode257"),"v257_power","",this::engineer));
  e.add(entry(()->"Scrubber: "+on(b("Scrubber257")),"v257_scrubber","",this::engineer));
  e.add(entry("Pump out flooding (25 energy)","v257_drain","",this::engineer));
  e.add(entry(()->"Suppressant "+n("Foam257")+"/8 (4 snowballs refill)","v257_foam","",this::engineer));
  for(int i=0;i<4;i++){final int q=i;String name=new String[]{"Life support","Movement","Weapons","Workshop"}[i];e.add(entry(()->name+" breaker: "+on((n("Breakers257")&(1<<q))==0),"v257_breaker",""+q,this::engineer));}
  for(int i=0;i<3;i++){final int q=i;e.add(entry("Replace "+new String[]{"reactor","turret","seal"}[i]+" (spare +35 energy)","v257_replace",""+q,this::engineer));}
 }
 if(tab==3&&mounted()){
  e.add(entry("Personal locker (living room)","v257_locker","",this::mounted));
  e.add(entry("Rest in living room","v257_rest","",this::mounted));
  e.add(entry("Kitchen food storage","v257_fridge","",this::mounted));
  e.add(entry("Cycle airlock (airlock room)","v257_airlock","",this::mounted));
 }
 if(tab==1&&mounted()){e.add(entry(()->"Oxygen "''')
# Camera and private HUD. Room/door service clicks are consumed before weapon input.
edit('WalkerVisual250.java','if(third||!(e.getVehicle() instanceof MechEntity m)||Cabin254.walking(m,e))return null;','Vec3d external=SystemsClient257.camera(e,third);if(external!=null)return external;if(third||!(e.getVehicle() instanceof MechEntity m)||Cabin254.walking(m,e))return null;')
edit('CabinClient254.java','int time=air/(crew*Math.max(1,o.getInt("Leak")));','int time=air*(o.getBoolean("Scrubber257")?2:1)/(crew*Math.max(1,o.getInt("Leak")));')
edit('CabinClient254.java','d.drawCenteredTextWithShadow(c.textRenderer,label,x,y-25,wet&&(!on||air<120)?0xffff795d:0xffa2dcdf);','''d.drawCenteredTextWithShadow(c.textRenderer,label,x,y-25,wet&&(!on||air<120)?0xffff795d:0xffa2dcdf);
    if(wet)d.drawCenteredTextWithShadow(c.textRenderer,"Depth "+o.getInt("Depth257")+" | Flood "+o.getInt("Flood257")+"% | Backup "+o.getInt("Backup257")+(o.getBoolean("Ballast257")?" | ASCENDING":""),x,y-37,0xffc3dfe3);
   ''')
edit('CabinClient254.java','case "MEDICAL ROOM"->"Right-click: treatment (40 energy + kit)";','case "MEDICAL ROOM"->"Right-click: treatment (40 energy + kit)";case "KITCHEN"->"Right-click: powered cooker · G: food storage";case "DRONE HANGAR"->"Right-click: remote systems";case "OBSERVATION"->"Right-click: sonar/navigation";case "AIRLOCK"->"Right-click: cycle airlock";')
edit('CabinClient254.java','if(!prompt.isEmpty())d.drawCenteredTextWithShadow','int door=Systems257.aimedDoor(m,c.player);if(door>=0)prompt="Right-click: door "+(door+1)+" manual release";if(!prompt.isEmpty())d.drawCenteredTextWithShadow')
edit('CabinClient254.java','if(!java.util.Set.of("ENGINE ROOM","LIVING ROOM","CRAFTING ROOM","STORAGE ROOM","MEDICAL ROOM").contains(room))return false;','if(Systems257.aimedDoor(m,c.player)<0&&!java.util.Set.of("ENGINE ROOM","LIVING ROOM","CRAFTING ROOM","STORAGE ROOM","MEDICAL ROOM","KITCHEN","DRONE HANGAR","OBSERVATION","AIRLOCK").contains(room))return false;')
# Geometry: old core walls gain doorway openings; additional side pods share the same hull frame.
p=root/'CabinVisual254.java';s=p.read_text()
for color,end in [('metal','4.68'),('metal','4.62')]:
 start='-2.34' if end=='4.68' else '-2.28'
 for x,X in [('-1.71','-1.65'),('1.65','1.71')]:
  old=f'box(m,b,l,{color},{x},1.45,{start},{X},3.08,{end});'
  new=f'SideVisual257.coreWall(m,b,l,{color},{x},{X},{start},{end});'
  assert old in s,old;s=s.replace(old,new,1)
# External shell mounts and visual ramp
s=s.replace('  // Engine radiator vents on the enlarged aft hull.','  SideVisual257.shell(p,m,b,l,false);SideVisual257.ramp(p,m,b,l);\n  // Engine radiator vents on the enlarged aft hull.')
s=s.replace('RoomsVisual255.render(p,m,b,l);','SideVisual257.inside(p,m,b,l);RoomsVisual255.render(p,m,b,l);')
s=s.replace('RoomsVisual255.labels(m,consumers);','SideVisual257.labels(m,consumers);RoomsVisual255.labels(m,consumers);')
p.write_text(s)
p=root/'RoomsVisual255.java';s=p.read_text();a=s.index('   box(m,b,light,0x3e5044,x-.09');b=s.index('  // Thirteen separate workstation',a);s=s[:a]+'''   SideVisual257.door(p,m,b,light,i,a,f);
  }
'''+s[b:];p.write_text(s)
# Existing tests must account for the new accessible side compartments.
p=Path('Test254.java');p.write_text(p.read_text().replace('CabinLayout254.free(2,0)','CabinLayout254.free(3,0)'))
# Report oxygen reserve after all subsystem payments and bound persistent storage.
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.5.6-preview','2.5.7-preview'))
print('V2.5.7 compartment, pressure, life-support, security, power and camera systems integrated.')
