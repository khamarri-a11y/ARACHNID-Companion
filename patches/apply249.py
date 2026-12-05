from pathlib import Path
import shutil,json,re
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
    p=root/file
    s=p.read_text()
    assert old in s,(file,old)
    p.write_text(s.replace(old,new,1))
for name in ('WalkerSystems.java','WalkerClient.java'):
    shutil.copyfile('../patches/'+name,root/name)
(root/'mixin').mkdir(exist_ok=True)
for name in ('WalkerInputMixin.java','WalkerCameraMixin.java'):
    shutil.copyfile('../patches/'+name,root/'mixin'/name)
res=Path('src/main/resources')
(res/'arachnid249.mixins.json').write_text(json.dumps({"required":True,"minVersion":"0.8","package":"dev.arachnid.mixin","compatibilityLevel":"JAVA_17","client":["WalkerInputMixin","WalkerCameraMixin"],"injectors":{"defaultRequire":1}},indent=2))
p=res/'fabric.mod.json';j=json.loads(p.read_text());j['mixins']=['arachnid249.mixins.json'];j['version']='2.4.9-preview';p.write_text(json.dumps(j,indent=2))
p=Path('build.gradle');p.write_text(p.read_text().replace('2.4.8-preview','2.4.9-preview'))
edit('PilotMod.java','CombatHudData.register();CommandRegistrationCallback','CombatHudData.register();WalkerSystems.register();CommandRegistrationCallback')
edit('PilotClient.java','CombatHud.register();var terminal=','CombatHud.register();WalkerClient.register();var terminal=')
edit('MechEntity.java','Vec3d hudDamageFrom; int hudDamageAge;','Vec3d hudDamageFrom; int hudDamageAge; long operating249,damage249,deploy249; final Map<UUID,Integer> shieldReady=new HashMap<>();')
edit('MechEntity.java','private static final List<TrackedData<Integer>> CREW_POSES=','private static final TrackedData<Integer> STYLE249=DataTracker.registerData(MechEntity.class,TrackedDataHandlerRegistry.INTEGER), MODULES249=DataTracker.registerData(MechEntity.class,TrackedDataHandlerRegistry.INTEGER);\n int paint249(){return dataTracker.get(STYLE249)&7;}int accent249(){return (dataTracker.get(STYLE249)>>>3)&7;}int emblem249(){return (dataTracker.get(STYLE249)>>>6)&3;}int serial249(){return (dataTracker.get(STYLE249)>>>8)&16383;}int modules249(){return dataTracker.get(MODULES249);}\n void style249(int p,int a,int e,int serial){dataTracker.set(STYLE249,p|(a<<3)|(e<<6)|(serial<<8));}\n private static final List<TrackedData<Integer>> CREW_POSES=')
edit('MechEntity.java','dataTracker.startTracking(AIM_PITCH,0f);','dataTracker.startTracking(AIM_PITCH,0f);dataTracker.startTracking(STYLE249,0);dataTracker.startTracking(MODULES249,0);')
edit('MechEntity.java','PassengerTurrets.tick(this);if(s.energy<=0)','PassengerTurrets.tick(this);WalkerSystems.tick(this,w);if(s.energy<=0)')
edit('MechEntity.java','Expansion.second(this,w);','Expansion.second(this,w);WalkerSystems.garageSecond(this,w);')
edit('MechEntity.java','boolean special=Expansion.behavior(this,w,p);','if(WalkerSystems.docking(this,w))return;boolean special=Expansion.behavior(this,w,p);')
edit('MechEntity.java','if(hit&&!getWorld().isClient){hudDamageFrom=from;','if(hit&&!getWorld().isClient){damage249+=Math.max(0,Math.round(amount));hudDamageFrom=from;')
edit('MechEntity.java','void evacuate(){for(Entity e:new ArrayList<>(getPassengerList())){e.stopRiding();if(e instanceof LivingEntity l)l.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOW_FALLING,s.on("eject")?200:100,0,false,false));}secure();}','void evacuate(){WalkerSystems.escape(this);}')
edit('MechEntity.java','void sync(){int legs=0;','void sync(){dataTracker.set(MODULES249,(s.on("base_reactor")||s.on("react2")||s.on("react3")?1:0)|(s.on("base_armor")||s.on("titan")?2:0)|(s.on("barrel")||s.on("barrel2")?4:0));int legs=0;')
edit('MechEntity.java','PassengerTurrets.write(this,n);','PassengerTurrets.write(this,n);WalkerSystems.write(this,n);')
edit('MechEntity.java','PassengerTurrets.read(this,n);','PassengerTurrets.read(this,n);WalkerSystems.read(this,n);')
edit('MechEntity.java','double regen=(s.on("gen")?7:5)','double regen=(s.on("gen")?7:5)*(s.reactor249==2?1.2:1)')
edit('MechState.java','public double energy=1000, heat=0;','public int reactor249;public double energy=1000, heat=0;')
edit('MechState.java','return on("react3")?2000:on("react2")?1500:on("base_reactor")?1250:1000;','return (on("react3")?2000:on("react2")?1500:on("base_reactor")?1250:1000)+(reactor249==1?250:0);')
edit('MechState.java','public boolean pay(double cost){','public boolean pay(double cost){if(reactor249==3)cost*=.9;')
edit('WalkerSystems.java','n.getInt("Reactor249"),0,2','n.getInt("Reactor249"),0,3')
edit('WalkerSystems.java','(m.s.reactor249+1)%3','(m.s.reactor249+1)%4')
edit('WalkerSystems.java','||!m.s.pay(100)){','||m.s.energy<200||!m.s.pay(100)){')
edit('WalkerSystems.java','and 100 energy.','and 200 energy (100 reserved for redeployment).')
edit('WalkerSystems.java','&&p.age%1==0','')
edit('ControlPanelServer.java','if(Expansion.execute(p,a,k)||PilotAbilities.execute(p,a,k))return;','if(WalkerSystems.execute(p,a,k)||Expansion.execute(p,a,k)||PilotAbilities.execute(p,a,k))return;')
edit('ControlPanelServer.java','Set.of("live","destroyed").contains','Set.of("live","destroyed","orbital").contains')
edit('ControlPanelServer.java','n.putString("note",note);','WalkerSystems.snapshot(p,n);n.putString("note",note);')
edit('ControlPanelScreen.java','if(tab==0)e.add(entry("HUD settings","hud_settings","",()->true));','''if(tab==0)e.add(entry("HUD settings","hud_settings","",()->true));
 if(tab==0&&!mounted()){e.add(entry("Set aimed orbital landing beacon","v249_beacon","",this::human));e.add(entry("Clear landing beacon","v249_clearbeacon","",this::human));e.add(entry("Extract mech into orbital storage","v249_extract","",this::owner));}
 if(tab==0&&mounted())e.add(entry("Emergency eject","v249_escape","",this::mounted));
 if(tab==3&&mounted()){for(String k:new String[]{"hold","repair","escape"})e.add(entry("Intercom: "+k,"v249_intercom",k,this::mounted));}
 if(tab==1&&mounted()){for(String k:new String[]{"repair","vent","reload"})e.add(entry("Engineer station: "+k,"v249_engineer",k,this::engineer));}
 if(!mounted()&&tab==8){e.add(entry("Auto dock at linked bay","v249_dock","",this::owner));e.add(entry(()->"Paint: "+state.getString("paint249"),"v249_paint","",()->owner()&&b("docked249")));e.add(entry("Cycle accent colour","v249_accent","",()->owner()&&b("docked249")));e.add(entry("Cycle chassis emblem","v249_emblem","",()->owner()&&b("docked249")));e.add(entry(()->"Reactor: "+new String[]{"standard","capacity","output","efficiency"}[Math.min(3,n("reactor249"))],"v249_reactor","",()->owner()&&b("docked249")));e.add(entry(()->"Gantry repair: "+on(b("gantry249")),"v249_gantry","",()->owner()&&b("docked249")));e.add(entry(()->"Adjacent container network: "+on(b("network249")),"v249_network","",()->owner()&&b("docked249")));e.add(entry("Manufacture shells from materials","v249_manufacture","shell",()->owner()&&b("docked249")));e.add(entry("Manufacture MG bundles","v249_manufacture","round",()->owner()&&b("docked249")));e.add(entry(()->"Service history / serial "+n("serial249"),"v249_service","",this::owner));}
 ''')
edit('MechRenderer.java','if(c.player!=null&&c.player.getVehicle()==p&&c.options.getPerspective().isFirstPerson())return;','if(c.player!=null&&c.player.getVehicle()==p&&c.options.getPerspective().isFirstPerson()){WalkerClient.cockpit(p,yaw,m,consumers,light,WHITE);return;}')
edit('MechRenderer.java','MechDetail.body(m,b,light,p);','MechDetail.body(m,b,light,p);WalkerClient.hull(p,m,b,light);')
# Simplified distant model: keep functional silhouettes, skip nonessential details beyond 48 blocks.
edit('MechRenderer.java','Pose pose=poses.computeIfAbsent','boolean detailed=c.player==null||c.player.squaredDistanceTo(p)<48*48;Pose pose=poses.computeIfAbsent')
for call in ['MechDetail.body(m,b,light,p);','MechDetail.hatch(m,b,light);','MechDetail.turret(m,b,light,p);','MechDetail.cannon(m,b,light);','MechDetail.leg(m,b,light,hip,knee,foot,side,row,(p.legView()&(1<<i))!=0);']:
    edit('MechRenderer.java',call,'if(detailed)'+call)
# Capture the actual world render projection; no estimated FOV projection.
p=root/'CombatHud.java';s=p.read_text();start=s.index('static int[] project(');end=s.index(' static String nav(',start);s=s[:start]+'static int[] project(MinecraftClient c,Vec3d p,int w,int h){return WalkerClient.project(p,w,h);}\n'+s[end:];p.write_text(s)
# Clamp/sanitize loaded stocks without silently destroying legacy cargo; reject invalid active module records.
edit('MechState.java','active.removeIf(k->!owned.contains(k)||!Modules.major(k));','active.removeIf(k->!owned.contains(k)||!Modules.major(k));reactor249=Math.max(0,Math.min(3,reactor249));')
# Avoid hostile scanning and HUD while stored or disconnected; existing session/permission checks remain.
edit('PilotMod.java','PilotAbilities.data(p).remove("repair24");','PilotAbilities.data(p).remove("repair24");PilotAbilities.data(p).remove("dock249");PilotAbilities.data(p).remove("landing249");')
# Projected landing beacon also visible before launch.
edit('CombatHudData.java','n.putInt("orbitalCd",OrbitalDrop.remaining(p));','n.putInt("orbitalCd",OrbitalDrop.remaining(p));if(d.contains("landing249")&&d.getString("landingDim249").equals(w.getRegistryKey().getValue().toString()))pos(n,"landing",Vec3d.ofCenter(BlockPos.fromLong(d.getLong("landing249"))));')
print('V2.4.9 mechanical systems integrated; source assertions passed.')
