from pathlib import Path
import shutil,json
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
for name in ('BunkRules258.java','Bunk258.java','SleepVisual258.java'):
 shutil.copyfile('../patches/'+name,root/name)
shutil.copyfile('../patches/SleepRenderer258.java',root/'mixin/SleepRenderer258.java')
p=Path('src/main/resources/arachnid249.mixins.json');j=json.loads(p.read_text());j['client'].append('SleepRenderer258');p.write_text(json.dumps(j,indent=2))
# Replace old stationary rest timer with a real vehicle-local bunk state.
edit('Systems257.java','final Map<UUID,Integer> rest=new HashMap<>();','final Bunk258 bunk;')
edit('Systems257.java','Systems257(MechEntity m){this.m=m;}','Systems257(MechEntity m){this.m=m;this.bunk=new Bunk258(m);}')
p=root/'Systems257.java';s=p.read_text();a=s.index('  rest.entrySet().removeIf(');b=s.index('\n',a);s=s[:a]+s[b:]
a=s.index('   case "v257_rest"->');b=s.index('\n',a);s=s[:a]+'   case "v257_rest"->s.bunk.toggle(p);'+s[b:];p.write_text(s)
edit('Systems257.java','Systems257 s=m.systems257;\n  switch(a)','Systems257 s=m.systems257;\n  if(Bunk258.sleeping(m,p)&&!a.equals("v257_rest"))return true;\n  switch(a)')
edit('Systems257.java','void snapshot(NbtCompound n){','void snapshot(NbtCompound n){bunk.snapshot(n);n.putBoolean("Auto258",m.auto250!=null);')
edit('MechEntity.java','systems257.tick(w);life256.tick();','systems257.tick(w);life256.tick();systems257.bunk.tick(w);')
edit('MechEntity.java','double[] walk=Cabin254.pos(this,passenger);','if(Bunk258.sleeping(this,passenger)){Vec3d v=Bunk258.feet(this);update.accept(passenger,v.x,v.y,v.z);return;}double[] walk=Cabin254.pos(this,passenger);')
edit('Cabin254.java','void toggle(ServerPlayerEntity p){','void toggle(ServerPlayerEntity p){if(Bunk258.sleeping(m,p)){m.systems257.bunk.wake(p,"Awake.");return;}')
edit('Cabin254.java','void move(ServerPlayerEntity p,int mask){','void move(ServerPlayerEntity p,int mask){if(Bunk258.sleeping(m,p))return;')
edit('Cabin254.java','void service(ServerPlayerEntity p){','void service(ServerPlayerEntity p){if(Bunk258.sleeping(m,p)||Bunk258.aimed(m,p)){m.systems257.bunk.toggle(p);return;}')
# Preserve an already-set route, but never begin an unattended trip implicitly.
edit('Cabin254.java','if(seat==0){m.auto250=null;m.getNavigation().stop();m.setVelocity(Vec3d.ZERO);','if(seat==0){if(m.auto250==null){m.getNavigation().stop();m.setVelocity(Vec3d.ZERO);}')
edit('MechEntity.java','if(Cabin254.walking(this,p)){motion250.inputX=motion250.inputZ=0;return Vec3d.ZERO;}boolean stop=','if(Cabin254.walking(this,p)){movement=Vec3d.ZERO;if(auto250==null){motion250.inputX=motion250.inputZ=0;return Vec3d.ZERO;}}boolean stop=')
edit('MechEntity.java','if(Cabin254.walking(this,p)){setVelocity(0,getVelocity().y,0);setPitch(0);return;}','if(Cabin254.walking(this,p)&&(getWorld().isClient?!oxygenView256().getBoolean("Auto258"):auto250==null)){setVelocity(0,getVelocity().y,0);setPitch(0);return;}')
# Extend the bunk mattress to player length without narrowing the remaining walking lane.
edit('CabinLayout254.java','{1.34,1.40,1.65,2.30}','{1.22,1.16,1.65,2.37}')
edit('CabinVisual254.java','1.34,1.45,1.40,1.64,1.74,2.30','1.22,1.45,1.16,1.64,1.74,2.37')
edit('CabinVisual254.java','1.34,1.74,1.43,1.64,1.83,2.10','1.22,1.74,1.19,1.64,1.83,2.14')
edit('CabinVisual254.java','1.34,1.83,2.10,1.64,1.91,2.29','1.22,1.83,2.14,1.64,1.91,2.37')
# Lower the local sleeping camera and preserve the standard model rotation.
edit('SystemsClient257.java','int i=view(m,e);if(i==0)return null;','if(Bunk258.sleeping(m,e))return Bunk258.camera(m);int i=view(m,e);if(i==0)return null;')
edit('ControlPanelScreen.java','entry("Rest in living room","v257_rest"','entry("Sleep / wake in mobile bunk","v257_rest"')
edit('CabinClient254.java','else if(Cabin254.walking(m,c.player)){int mask=','else if(Cabin254.walking(m,c.player)&&!Bunk258.sleeping(m,c.player)){int mask=')
edit('CabinClient254.java','String s=a==null?"SPACE: stand up and walk":','String s=Bunk258.sleeping(m,c.player)?"SLEEPING | SPACE or right-click to wake":a==null?"SPACE: stand up and walk":')
edit('CabinClient254.java','case "LIVING ROOM"->"Right-click: equipment locker";','case "LIVING ROOM"->Bunk258.sleeping(m,c.player)?"Mobile bunk — resting":Bunk258.aimed(m,c.player)?"Right-click: sleep in bunk":"Right-click: equipment locker";')
edit('CabinClient254.java','if(action!=1)return false;','if(action!=1)return false;if(Bunk258.sleeping(m,c.player)){if(!use){use=true;send(2,0);}return true;}')
# Frozen / damaged crew wake, rather than retaining state across save, logout or evacuation.
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.5.7-preview','2.5.8-preview'))
print('V2.5.8 moving bunk integrated: live cabin-relative sleep, safe wake and retained existing autopilot.')
