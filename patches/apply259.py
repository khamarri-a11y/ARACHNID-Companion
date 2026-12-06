from pathlib import Path
import shutil,re,json
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
for name in ('BaseRules259.java','BerthLayout259.java','Bunk259.java','BaseServices259.java','BaseVisual259.java','BaseSmoke259.java'):
 shutil.copyfile('../patches/'+name,root/name)
(root/'Bunk258.java').unlink()
for p in root.rglob('*.java'):
 s=p.read_text();t=s.replace('Bunk258','Bunk259');t=t.replace('Bunk259.feet(this)','Bunk259.feet(this,passenger)').replace('Bunk259.camera(m)','Bunk259.camera(m,e)')
 if t!=s:p.write_text(t)
# Add two aft side compartments without increasing the chassis length.
edit('SideRooms257.java','static boolean free(double x,double z){','static boolean free(double x,double z){if(BerthLayout259.bounds(x,z)&&z>=2.20)return BerthLayout259.free(x,z);')
edit('SideRooms257.java','return Math.abs(x)<=1.43||Math.abs(x)<=OUTER-.22','return BerthLayout259.bounds(x,z)||Math.abs(x)<=1.43||Math.abs(x)<=OUTER-.22')
edit('SideRooms257.java','static String room(double x,double z){','static String room(double x,double z){String room=BerthLayout259.room(x,z);if(room!=null)return room;')
edit('CabinLayout254.java','return Rooms255.free(x,z)&&SideRooms257.free(x,z);','return Rooms255.free(x,z)&&SideRooms257.free(x,z)&&BerthLayout259.free(x,z);')
edit('Rooms255.java','{2.25/.57,1.06,.36,1}};','{2.25/.57,1.06,.36,1},{-2.25/.57,2.42,.46,1},{1.68/.57,2.94,.46,0}};')
edit('Systems257.java','locks=n.getInt("Locks257")&511','locks=n.getInt("Locks257")&2047')
# Independent compartment state and finite oxygen. Remove the two old infinite-air bypasses.
edit('Expansion.java','if(m.hasPassengers()&&m.isSubmergedInWater()&&m.s.parts[2]>=25&&m.s.pay(4))for(Entity e:m.getPassengerList())if(e instanceof LivingEntity l)l.setAir(l.getMaxAir());','')
edit('MechEntity.java','if(s.on("life")&&getFirstPassenger() instanceof LivingEntity l&&s.pay(1))l.addStatusEffect(new StatusEffectInstance(StatusEffects.WATER_BREATHING,40,0,false,false));','')
edit('Systems257.java','flood=SystemsRules257.flood(flood,m.life256.wet,m.s.parts[2]);','// Per-compartment flooding is managed by BaseServices259.')
edit('LifeSupport256.java','||crew==0||m.systems257.flood>=70','||crew==0')
edit('LifeSupport256.java','&&m.systems257.flood<70&&m.systems257.lifeAvailable()','&&m.systems257.lifeAvailable()')
edit('LifeSupport256.java','if(online&&wet)for(Entity e:m.getPassengerList())if(e instanceof ServerPlayerEntity p&&p.isAlive()&&m.authorized(p))','if(online&&wet)for(Entity e:m.getPassengerList())if(e instanceof ServerPlayerEntity p&&p.isAlive()&&m.authorized(p)&&m.base259.roomSafe(p))')
edit('SystemsClient257.java','Systems257.dry(m)&&view(m,c.player)==0','m.oxygenView256().getBoolean("Online")&&dryRoom(m,c.player)&&view(m,c.player)==0')
edit('SystemsClient257.java','public static boolean walking(Entity e){return e!=null&&e.getVehicle() instanceof MechEntity m&&Cabin254.walking(m,e);}','''public static boolean walking(Entity e){return e!=null&&e.getVehicle() instanceof MechEntity m&&Cabin254.walking(m,e)&&!BaseServices259.seated(m,e)&&!Bunk259.sleeping(m,e);}
 static boolean dryRoom(MechEntity m,Entity e){int[] a=m.oxygenView256().getIntArray("Floods259");int i=BaseServices259.room(m,e);return a.length<=i||a[i]<70;}''')
# Runtime hooks, persistent state, inventory cleanup and all damage paths.
edit('MechEntity.java','final Systems257 systems257=new Systems257(this);','final Systems257 systems257=new Systems257(this);final BaseServices259 base259=new BaseServices259(this);')
edit('MechEntity.java','systems257.tick(w);life256.tick();systems257.bunk.tick(w);','systems257.tick(w);base259.tick(w);life256.tick();systems257.bunk.tick(w);')
edit('MechEntity.java','systems257.write(n);','systems257.write(n);base259.write(n);')
edit('MechEntity.java','systems257.read(n);','systems257.read(n);base259.read(n);')
edit('MechEntity.java','systems257.death();','systems257.death();base259.death();')
edit('MechEntity.java','scars250|=1<<component;','scars250|=1<<component;base259.impact(from,amount);')
edit('Systems257.java','bunk.snapshot(n);','bunk.snapshot(n);m.base259.snapshot(n);')
# Do not change damage, ammo or energy rules. All weapon launches, including automatic counterfire, respect breaker.
edit('MechEntity.java','if(!(getWorld() instanceof ServerWorld world)||weaponBlocked()','if(!systems257.power(SystemsRules257.WEAPON)||!(getWorld() instanceof ServerWorld world)||weaponBlocked()')
edit('MechEntity.java','boolean blocked(){return weaponBlocked()||s.anchored||motion250.lock;}','boolean blocked(){return weaponBlocked()||s.anchored||motion250.lock||base259!=null&&base259.anchor;}')
# Autopilot uses bounded local steering rather than blindly following a straight line.
edit('MechEntity.java','Vec3d v=auto250.subtract(getPos());float yaw=(float)Math.toDegrees(Math.atan2(-v.x,v.z));setYaw(yaw);setBodyYaw(yaw);movement=new Vec3d(0,0,.75);','''Vec3d v=base259.heading(auto250);if(v.lengthSquared()<.001){movement=Vec3d.ZERO;}else{float yaw=(float)Math.toDegrees(Math.atan2(-v.x,v.z));setYaw(yaw);setBodyYaw(yaw);movement=new Vec3d(0,0,BaseRules259.cruise(base259.cruise));}''')
# Player remains mounted when sitting on furniture; no movement/weapon actions from furniture.
edit('MechEntity.java','if(Bunk259.sleeping(this,passenger)){','if(BaseServices259.seated(this,passenger)){Vec3d v=BaseServices259.chairFeet(this,passenger);update.accept(passenger,v.x,v.y,v.z);return;}if(Bunk259.sleeping(this,passenger)){')
edit('Cabin254.java','void toggle(ServerPlayerEntity p){if(Bunk259.sleeping','void toggle(ServerPlayerEntity p){if(BaseServices259.seated(m,p)){m.base259.sit(p);return;}if(Bunk259.sleeping')
edit('Cabin254.java','if(Bunk259.sleeping(m,p))return;','if(Bunk259.sleeping(m,p)||BaseServices259.seated(m,p))return;')
edit('Cabin254.java','void service(ServerPlayerEntity p){if(Bunk259.sleeping','void service(ServerPlayerEntity p){if(BaseServices259.seated(m,p)){m.base259.sit(p);return;}int breaker=BaseServices259.aimedBreaker(m,p);if(breaker>=0){Systems257.execute(p,"v257_breaker",""+breaker);return;}if(Bunk259.sleeping')
edit('Cabin254.java','else if(room.equals("AIRLOCK"))Systems257.execute(p,"v257_airlock","");','''else if(room.equals("AIRLOCK"))Systems257.execute(p,"v257_airlock","");
  else if(room.equals("CREW BERTHS")){if(a[1]>4.05)BaseServices259.execute(p,"v259_shower","");else m.systems257.bunk.toggle(p);}
  else if(room.equals("EQUIPMENT ROOM"))BaseServices259.execute(p,"v259_equipment","");''')
edit('Cabin254.java','else if(room.equals("DRONE HANGAR"))Systems257.execute(p,"v257_hangar","");','else if(room.equals("DRONE HANGAR"))BaseServices259.execute(p,"v259_drone","");')
edit('CabinClient254.java','case "DRONE HANGAR"->"Right-click: remote systems";','case "DRONE HANGAR"->"Right-click: deploy / dock drone";case "CREW BERTHS"->Bunk259.sleeping(m,c.player)?"Sleeping":a[1]>4.05?"Right-click: powered shower":"Right-click: select bunk";case "EQUIPMENT ROOM"->"Right-click: equipment · G: magazine";')
edit('CabinClient254.java','int door=Systems257.aimedDoor(m,c.player);','int breaker=BaseServices259.aimedBreaker(m,c.player);if(breaker>=0)prompt="Right-click: breaker "+(breaker+1);if(BaseServices259.seated(m,c.player))prompt="Space: leave chair";int door=Systems257.aimedDoor(m,c.player);')
edit('CabinClient254.java','"DRONE HANGAR","OBSERVATION","AIRLOCK").contains(room)','"DRONE HANGAR","OBSERVATION","AIRLOCK","CREW BERTHS","EQUIPMENT ROOM").contains(room)')
edit('CabinClient254.java','&& !Bunk259.sleeping','&&!Bunk259.sleeping') if False else None
edit('CabinClient254.java','&&!Bunk259.sleeping(m,c.player)){int mask=','&&!Bunk259.sleeping(m,c.player)&&!BaseServices259.seated(m,c.player)){int mask=')
# Respawn and night-skipping integrate with the server lifecycle, never force-load an offline vehicle.
edit('PilotMod.java','Cabin254.register();','Cabin254.register();net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents.AFTER_RESPAWN.register((old,p,alive)->{if(!alive)Bunk259.respawn(p);});net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents.END_WORLD_TICK.register(Bunk259::night);if(Boolean.getBoolean("arachnid.test259"))net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents.SERVER_STARTED.register(BaseSmoke259::run);')
# Mobile respawn also verifies the live authoritative ownership ledger.
edit('Bunk259.java','if(p.startRiding(m)){','if(m.owner==null||!Rules250.live(MechLedger.get(p.getServer()).entry(m.owner).status,MechLedger.get(p.getServer()).entry(m.owner).id,m.getUuid()))return;\n  if(p.startRiding(m)){')
# Local dock spawning uses existing finite drone item and owner ledger. Keep vanilla outdoor deployment intact.
edit('Expansion.java','dr.refreshPositionAndAngles(p.getX(),p.getY()+2.5,p.getZ(),p.getYaw(),0);','''Vec3d launch=p.getPos().add(0,2.5,0);
 if(p.getVehicle() instanceof MechEntity craft&&Systems257.inRoom(craft,p,"DRONE HANGAR"))launch=craft.getPos().add(PassengerTurrets.worldVector(craft,new Vec3d(-8.2,3.2,2.6)));
 if(!p.getWorld().isChunkLoaded(BlockPos.ofFloored(launch)))return false;dr.refreshPositionAndAngles(launch.x,launch.y,launch.z,p.getYaw(),0);''')
edit('DroneEntity.java','m.getPos().add(0,3.2,0)','m.getPos().add(PassengerTurrets.worldVector(m,new Vec3d(-8.2,3.2,2.6)))')
edit('DroneEntity.java','m.squaredDistanceTo(this)<25','squaredDistanceTo(m.getPos().add(PassengerTurrets.worldVector(m,new Vec3d(-8.2,3.2,2.6))))<9')
# New terminal options. Existing physical control mapping is unchanged.
edit('ControlPanelServer.java','if(Systems257.execute(p,a,k)||','if(BaseServices259.execute(p,a,k)||Systems257.execute(p,a,k)||')
edit('ControlPanelScreen.java','if(tab==3&&mounted()){\n  e.add(entry("Personal locker (living room)"','''if(tab==0&&mounted()){
  e.add(entry(()->"Seabed anchor: "+on(b("Anchor259")),"v259_anchor","",this::owner));
  e.add(entry(()->"Cruise: "+new String[]{"slow","medium","normal","fast"}[Math.min(3,n("Cruise259"))],"v259_cruise","",this::owner));
  e.add(entry(()->"Automatic return: "+on(b("Return259")),"v259_return","",this::owner));
  e.add(entry("Measure base-services tick time","v259_profile","",this::owner));
 }
 if(tab==1&&mounted()){
  e.add(entry(()->"Water "+n("Water259")+"/16 · raw "+n("RawWater259"),"v259_waterload","",this::engineer));
  e.add(entry("Intake underwater (8 energy)","v259_intake","",this::engineer));e.add(entry("Purify water (5 energy)","v259_purify","",this::engineer));e.add(entry("Draw water bucket","v259_draw","",this::engineer));
  e.add(entry("Use water coolant (5 energy)","v259_coolant","",this::engineer));
  e.add(entry(()->"Backup fuel "+n("GenFuel259")+"/16 (add coal)","v259_genfuel","",this::engineer));e.add(entry("Manual backup generator (1 coal)","v259_gen","",this::engineer));
  e.add(entry(()->"Automatic pumps: "+on(b("Pumps259")),"v259_pumps","",this::engineer));e.add(entry("Repair current room seal (spare +25 energy)","v259_repairroom","",this::engineer));
  e.add(entry(()->"Ammo auto-feed: "+on(b("Feed259")),"v259_feed","",this::engineer));e.add(entry(()->"Supply automation: "+on(b("Supply259")),"v259_supply","",this::engineer));e.add(entry(()->"Reactor automation: "+on(b("Reactor259")),"v259_reactor","",this::engineer));
  e.add(entry("Toggle current room lighting","v259_roomlight","",this::engineer));e.add(entry("Recycle leather boots (10 energy)","v259_recycle","",this::engineer));
 }
 if(tab==3&&mounted()){
  e.add(entry("Bind respawn to walker (while in bunk)","v259_spawn","",this::mounted));e.add(entry("Clear mobile respawn","v259_unspawn","",this::mounted));e.add(entry("Sit / stand near chair","v259_chair","",this::mounted));
  e.add(entry("Powered shower (1 water +20 energy)","v259_shower","",this::mounted));e.add(entry("Equipment compartment","v259_equipment","",this::mounted));e.add(entry("Ammunition magazine","v259_magazine","",this::mounted));
 }
 if(tab==3&&mounted()){
  e.add(entry("Personal locker (living room)"''')
# Visual geometry: actual wall apertures match shared movement bounds. Preserve old rooms.
edit('SideVisual257.java','box(m,b,l,color,x,1.45,.35,X,3.08,rear);','''if(x>0){box(m,b,l,color,x,1.45,.35,X,3.08,2.48);box(m,b,l,color,x,1.45,3.40,X,3.08,rear);box(m,b,l,color,x,2.91,2.48,X,3.08,3.40);}
  else box(m,b,l,color,x,1.45,.35,X,3.08,rear);''')
edit('SideVisual257.java','box(m,b,l,c,x,1.45,2.42,X,3.08,2.48);','if(s>0)box(m,b,l,c,x,1.45,2.42,X,3.08,2.48);')
edit('CabinVisual254.java','SideVisual257.shell(p,m,b,l,false);','SideVisual257.shell(p,m,b,l,false);BaseVisual259.shell(p,m,b,l,false);')
edit('CabinVisual254.java','SideVisual257.inside(p,m,b,l);','SideVisual257.inside(p,m,b,l);BaseVisual259.interior(p,m,b,l);')
edit('CabinVisual254.java','SideVisual257.labels(m,consumers);','BaseVisual259.labels(m,consumers);SideVisual257.labels(m,consumers);')
# Move supply cabinet meshes away from the new starboard doorway.
p=root/'RoomsVisual255.java';s=p.read_text();s=s.replace('for(int i=0;i<3;i++){double z=2.57+i*.27;','for(int i=0;i<1;i++){double z=3.41+i*.27;');p.write_text(s)
# Keep the exterior level with the server cabin transform; fold the visible legs during orbital opening.
edit('MechRenderer.java','Vec3d foot=feet[i];','Vec3d foot=feet[i];if((p.stateView()&16)!=0)foot=foot.lerp(new Vec3d(side*1.3,1.22,(row-1)*1.38),1-pose.podOpen);')
edit('MechRenderer.java','m.multiply(RotationAxis.POSITIVE_Z.rotation(roll+pose.recoil*.1f));m.multiply(RotationAxis.POSITIVE_X.rotation(pitch));','m.multiply(RotationAxis.POSITIVE_Z.rotation(pose.recoil*.025f));')
# Previous tests still validate original reach and capacity; new tests cover added berth geometry.
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.5.8-preview','2.5.9-preview'))
print('V2.5.9 extended accommodation and resource systems integrated.')
