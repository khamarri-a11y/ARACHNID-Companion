from pathlib import Path
import shutil,json,re
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
for name in ('PhysicsRules268.java','HullPhysics268.java','HullProxy268.java','InteriorLight268.java','FluidRender268.java','PhysicsSmoke268.java','Authority268.java'):
 shutil.copyfile('../patches/'+name,root/name)
for name in ('SectionCollision268.java','TerrainScope268.java','TerrainProgram268.java'):
 shutil.copyfile('../patches/'+name,root/'mixin'/name)
p=Path('src/main/resources/arachnid249.mixins.json');j=json.loads(p.read_text());j.setdefault('mixins',[]).append('SectionCollision268');j['client']+=['TerrainScope268','TerrainProgram268'];p.write_text(json.dumps(j,indent=2))
# Namespaced terrain programs: no global asset override.
shaders=Path('src/main/resources/assets/arachnid_pilot/shaders/core');shaders.mkdir(parents=True,exist_ok=True)
for suffix in ('vsh','fsh'):shutil.copyfile('../patches/hull268.'+suffix,shaders/('hull268.'+suffix))
def u(name,kind,values):return {'name':name,'type':kind,'count':len(values),'values':values}
identity=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]
uniforms=[u('ModelViewMat','matrix4x4',identity),u('ProjMat','matrix4x4',identity),u('ChunkOffset','float',[0,0,0]),u('FogShape','int',[0]),u('ColorModulator','float',[1,1,1,1]),u('FogStart','float',[0]),u('FogEnd','float',[1]),u('FogColor','float',[0,0,0,0]),u('HullOrigin','float',[0,0,0]),u('HullRotation','float',[1,0]),u('DryBits','int',[0]),u('LampBits','int',[0]),u('SearchOn','int',[0]),u('SearchDir','float',[0,-1]),u('WaterStill','float',[0,0,0,0]),u('WaterFlow','float',[0,0,0,0]),u('WaterOverlay','float',[0,0,0,0])]
for kind in ('translucent','solid'):
 data={'vertex':'arachnid_pilot:hull268','fragment':'arachnid_pilot:hull268','attributes':['Position','Color','UV0','UV2','Normal'],'samplers':[{'name':'Sampler0'},{'name':'Sampler2'}],'uniforms':uniforms}
 if kind=='translucent':data['blend']={'func':'add','srcrgb':'srcalpha','dstrgb':'1-srcalpha','srcalpha':'1','dstalpha':'1-srcalpha'}
 (shaders/('hull_'+kind+'268.json')).write_text(json.dumps(data,indent=2))
# Original target/tracking volume retained; physical hull collision provided by
# transient sectional proxies, with a conservative fallback before they spawn.
edit('PilotMod.java','public static final EntityType<LegContact250> LEG_CONTACT=','public static final EntityType<HullProxy268> HULL_CONTACT=Registry.register(Registries.ENTITY_TYPE,id("hull_contact"),EntityType.Builder.<HullProxy268>create(HullProxy268::new,SpawnGroup.MISC).setDimensions(.1f,.1f).maxTrackingRange(12).trackingTickInterval(2).disableSaving().build("arachnid_pilot:hull_contact"));\n public static final EntityType<LegContact250> LEG_CONTACT=')
edit('PilotClient.java','EntityRendererRegistry.register(PilotMod.LEG_CONTACT,net.minecraft.client.render.entity.EmptyEntityRenderer::new);','EntityRendererRegistry.register(PilotMod.LEG_CONTACT,net.minecraft.client.render.entity.EmptyEntityRenderer::new);EntityRendererRegistry.register(PilotMod.HULL_CONTACT,net.minecraft.client.render.entity.EmptyEntityRenderer::new);FluidRender268.register();')
edit('MechEntity.java','final Access267 access267=new Access267(this);','final Access267 access267=new Access267(this);final HullProxy268[] hull268=new HullProxy268[HullProxy268.COUNT];boolean cabinPowered268;')
edit('MechEntity.java','public boolean isCollidable(){return isAlive();}','public boolean isCollidable(){return isAlive()&&!HullProxy268.ready(this);}')
edit('MechEntity.java','super.move(type,Hull267.constrain(this,motion250==null?v:motion250.support268(v)));','super.move(type,motion250==null?v:motion250.support268(v));')
edit('MechEntity.java','motion250.tick(w);LegContact250.update(this,w);','motion250.tick(w);HullPhysics268.suspension(this);LegContact250.update(this,w);HullProxy268.update(this,w);')
edit('MechEntity.java','if(!getWorld().isClient&&legContacts250!=null)LegContact250.clear(this);','if(!getWorld().isClient&&legContacts250!=null){LegContact250.clear(this);HullProxy268.clear(this);}')
edit('MechEntity.java','evacuate();LegContact250.clear(this);shots.clear();','evacuate();LegContact250.clear(this);HullProxy268.clear(this);shots.clear();')
edit('OrbitalDrop.java','LegContact250.clear(m);m.secure();','LegContact250.clear(m);HullProxy268.clear(m);m.secure();')
# Keep V2.6.8 swept rotation and support controls; the new movement solver
# adds a keel and independent foot contacts.
p=root/'WalkerMotion250.java';s=p.read_text();a=s.index(' static Vec3d ideal(');b=s.index('\n',a);s=s[:a]+' static Vec3d ideal(MechEntity m,int i){return HullPhysics268.foot(m,m.getPos(),m.getYaw(),i);}'+s[b:]
s=s.replace('!m.getWorld().isSpaceEmpty(m,new Box(v.x-.24,v.y+.05,v.z-.24,v.x+.24,v.y+.55,v.z+.24))','!Repair263.safeBox(m,new Box(v.x-.24,v.y+.05,v.z-.24,v.x+.24,v.y+.55,v.z+.24))')
s=s.replace('n.putInt("Backup",mech.backup250);','n.putInt("Backup",mech.backup250);n.putBoolean("Hull268",HullProxy268.ready(mech));')
p.write_text(s)
edit('Repair263.java','if(!safeBox(m,b)||!Hull267.clear(m,m.getPos().add(dir.multiply(d)),m.getYaw()))return false;','if(!Hull267.clear(m,m.getPos().add(dir.multiply(d)),m.getYaw()))return false;')
p=root/'Systems266.java';s=p.read_text();s=s.replace('if(!Repair263.safeBox(m,b))return false;','if(!Hull267.clear(m,at,m.getYaw()))return false;')
s=s.replace('Repair263.safeBox(m,m.getBoundingBox().offset(v.subtract(m.getPos())).offset(0,.08,0))','Hull267.clear(m,v,m.getYaw())')
# Light controls consume existing idle power budget; searchlight keeps its original cost.
s=s.replace('long start=System.nanoTime();int[] occupants=','m.cabinPowered268=m.s.parts[0]>0&&m.s.shorted==0&&m.s.mode!=0&&m.s.energy>0;\n  long start=System.nanoTime();int[] occupants=')
p.write_text(s)
edit('Systems257.java','m.access267.snapshot(n);','m.access267.snapshot(n);n.putBoolean("CabinPowered268",m.cabinPowered268);')
p=root/'CabinVisual254.java';s=p.read_text()
s=s.replace('WalkerClient.box(m,b,l,c,(float)x','WalkerClient.box(m,b,InteriorLight268.sample(l,(x+X)*.5,(y+Y)*.5,(z+Z)*.5),c,(float)x',1)
a=s.index(' static void render(');i=s.index('  m.push();',a);s=s[:i]+'  InteriorLight268.ACTIVE.set(p);try{\n'+s[i:]
i=s.rindex('  m.pop();');s=s[:i]+s[i:].replace('  m.pop();','  m.pop();\n  }finally{InteriorLight268.ACTIVE.remove();}',1)
p.write_text(s)
edit('Access267.java','if(part<3)return "ENGINE ROOM".equals(CabinLayout254.room(a[0],a[1]));','if("ENGINE ROOM".equals(CabinLayout254.room(a[0],a[1])))return true;if(part<3)return false;')
edit('Systems257.java','case "v257_replace"->{int i=number(k,3);','case "v257_replace"->{int i=number(k,9);')
edit('ControlPanelScreen.java','for(int i=0;i<3;i++){final int q=i;e.add(entry("Replace "+new String[]{"reactor","turret","seal"}[i]','for(int i=0;i<9;i++){final int q=i;e.add(entry("Replace "+new String[]{"reactor","turret","seal","port front leg","starboard front leg","port middle leg","starboard middle leg","port rear leg","starboard rear leg"}[i]')
edit('CabinVisual254.java','JetCockpit253.render(p,m,consumers,tex,l);','InteriorLight268.component(p,m,b,l);JetCockpit253.render(p,m,consumers,tex,l);')
# Authoritative ownership checks, including stale duplicated entities.
edit('Cabin254.java','return p.isAlive()&&!p.isSpectator()&&p.getVehicle()==m','return Authority268.live(m)&&p.isAlive()&&!p.isSpectator()&&p.getVehicle()==m')
p=root/'ControlPanelServer.java';s=p.read_text();a=s.index(' static MechEntity resolve(');b=s.index('\n',a);s=s[:a]+''' static MechEntity resolve(ServerPlayerEntity p){if(p.getVehicle() instanceof MechEntity m)return Authority268.live(m)&&m.isAlive()&&m.authorized(p)?m:null;MechEntity m=PilotMod.pilot(p)?PilotMod.linked(p):null;return m!=null&&Authority268.live(m)&&m.authorized(p)?m:null;}'''+s[b:];p.write_text(s)
edit('MechEntity.java','hand!=Hand.MAIN_HAND||!authorized(p)||!isAlive()','hand!=Hand.MAIN_HAND||!Authority268.live(this)||!authorized(p)||!isAlive()')
edit('MechEntity.java','return isAlive()&&engineer(pl)&&pl.squaredDistanceTo(MechEntity.this)<=36','return Authority268.live(MechEntity.this)&&isAlive()&&engineer(pl)&&pl.squaredDistanceTo(MechEntity.this)<=36')
edit('CargoRecovery265.java','NbtCompound cargo=new NbtCompound();','NbtCompound cargo=new NbtCompound();if(m.owner!=null)cargo.putUuid("RecoveryOwner268",m.owner);')
edit('CargoRecovery265.java','NbtCompound n=e.pilotData.getCompound(KEY).copy();','NbtCompound n=e.pilotData.getCompound(KEY).copy();if(n.containsUuid("RecoveryOwner268")&&!n.getUuid("RecoveryOwner268").equals(m.owner))return false;')
edit('CargoSmoke265.java','old.owner=owner;','old.owner=owner;next.owner=owner;')
edit('PilotMod.java','SERVER_STARTED.register(AccessSmoke267::run);','SERVER_STARTED.register(AccessSmoke267::run);if(Boolean.getBoolean("arachnid.test269"))net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents.SERVER_STARTED.register(PhysicsSmoke268::run);')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.8-preview','2.6.9-preview'))
print('V2.6.9 segmented physical collision, load support, scoped water mask, dynamic lighting and maintenance integrated.')
