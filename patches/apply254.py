from pathlib import Path
import shutil,re
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
for name in ('CabinLayout254.java','Cabin254.java','CabinVisual254.java','CabinClient254.java'):
 shutil.copyfile('../patches/'+name,root/name)
edit('PilotMod.java','Workshop250.register();CommandRegistrationCallback','Workshop250.register();Cabin254.register();CommandRegistrationCallback')
edit('PilotClient.java','WalkerClient.register();','WalkerClient.register();CabinClient254.register();')
edit('PilotMod.java','setDimensions(5.25f,4.65f)','setDimensions(7.5f,6.35f)')
edit('MechEntity.java','final WalkerMotion250 motion250=new WalkerMotion250(this);','final WalkerMotion250 motion250=new WalkerMotion250(this);final Cabin254 cabin254=new Cabin254(this);')
edit('MechEntity.java','private static final TrackedData<NbtCompound> MOTION250=','private static final TrackedData<NbtCompound> CABIN254=DataTracker.registerData(MechEntity.class,TrackedDataHandlerRegistry.NBT_COMPOUND);NbtCompound cabinView254(){return dataTracker.get(CABIN254);}void cabinView254(NbtCompound n){dataTracker.set(CABIN254,n);}\n private static final TrackedData<NbtCompound> MOTION250=')
edit('MechEntity.java','dataTracker.startTracking(MOTION250,new NbtCompound());','dataTracker.startTracking(CABIN254,new NbtCompound());dataTracker.startTracking(MOTION250,new NbtCompound());')
edit('MechEntity.java','boolean stop=getWorld().isClient?(stateView()&1)!=0:blocked();','if(Cabin254.walking(this,p)){motion250.inputX=motion250.inputZ=0;return Vec3d.ZERO;}boolean stop=getWorld().isClient?(stateView()&1)!=0:blocked();')
edit('MechEntity.java','super.tickControlled(p,movement);if(movement.horizontalLengthSquared()>.001&&auto250==null)','super.tickControlled(p,movement);if(Cabin254.walking(this,p)){setVelocity(0,getVelocity().y,0);setPitch(0);return;}if(movement.horizontalLengthSquared()>.001&&auto250==null)')
edit('MechEntity.java','int i=WalkerMotion250.slot(this,passenger);if(i<0)i=getPassengerList().indexOf(passenger);double[][] slots=', 'double[] walk=Cabin254.pos(this,passenger);if(walk!=null){Vec3d v=PassengerTurrets.worldVector(this,new Vec3d(walk[0]*1.5,CabinLayout254.FLOOR*1.5,walk[1]*1.5)).add(getPos());update.accept(passenger,v.x,v.y,v.z);return;}int i=WalkerMotion250.slot(this,passenger);if(i<0)i=getPassengerList().indexOf(passenger);double[][] slots=')
p=root/'MechEntity.java';s=p.read_text();s,n=re.subn(r'double\[\]\[\] slots=\{\{[^;]+\};double\[\] a=slots', 'double[][] slots=CabinLayout254.SEATS;double[] a=slots',s,count=1);assert n==1;p.write_text(s)
edit('MechEntity.java','boarding250(w);long perf=','boarding250(w);cabin254.tick();long perf=')
# Preserve the ordinary control session but prevent main and passenger firing while walking.
edit('CockpitControls251.java','if(!driver(m,p)||!fireArc253','if(Cabin254.walking(m,p)||!driver(m,p)||!fireArc253')
edit('MechEntity.java','void fire(ServerPlayerEntity p,int w){if(!gunner(p)','void fire(ServerPlayerEntity p,int w){if(Cabin254.walking(this,p))return;if(!gunner(p)')
edit('PassengerTurrets.java','return p.isAlive()&&!p.isSpectator()&&p.getVehicle()==m&&m.authorized(p)&&slot(m,p)>=0','return !Cabin254.walking(m,p)&&p.isAlive()&&!p.isSpectator()&&p.getVehicle()==m&&m.authorized(p)&&slot(m,p)>=0')
edit('PassengerTurrets.java','{{-1.23,1.98,.35},{1.23,1.98,.35},{0,2.02,1.52},{-.96,1.97,1.42},{.96,1.97,1.42}}','{{-1.23,3.25,.35},{1.23,3.25,.35},{0,3.30,1.52},{-.96,3.25,1.42},{.96,3.25,1.42}}')
edit('WalkerVisual250.java','if(third||!(e.getVehicle() instanceof MechEntity m))return null;','if(third||!(e.getVehicle() instanceof MechEntity m)||Cabin254.walking(m,e))return null;')
edit('WalkerClient.java','boolean pilot=m.getFirstPassenger()==c.player;','if(CabinClient254.interact(m,action))return true;boolean pilot=m.getFirstPassenger()==c.player;')
# Replace old first-person cockpit render with the larger connected interior, preserving all console systems.
p=root/'WalkerClient.java';s=p.read_text();a=s.index(' static void cockpit(');b=s.index(' static void hull(',a);s=s[:a]+''' static void cockpit(MechEntity p,float yaw,MatrixStack m,VertexConsumerProvider consumers,int light,net.minecraft.util.Identifier tex){CabinVisual254.render(p,m,consumers,light,tex);}
'''+s[b:];p.write_text(s)
edit('MechRenderer.java','p.getFirstPassenger()==c.player&&c.options.getPerspective().isFirstPerson()','(p.getFirstPassenger()==c.player||Cabin254.walking(p,c.player))&&c.options.getPerspective().isFirstPerson()')
edit('MechRenderer.java','cubes(m,b,light,BODY);','cubes(m,b,light,BODY);CabinVisual254.shell(p,m,b,light);')
edit('MechRenderer.java','m.push();m.translate(0,2.25,0);','m.push();m.translate(0,1.18,0);m.translate(0,2.25,0);')
edit('MechEntity.java','getPos().add(0,3.825,0)','getPos().add(0,5.595,0)')
# Keep foot contacts outside the enlarged collision envelope and lengthen leg IK.
p=root/'WalkerMotion250.java';s=p.read_text().replace('(i%2==0?-1:1)*3,0,(i/2-1)*2.07','(i%2==0?-1:1)*4.65,0,(i/2-1)*2.65');p.write_text(s)
p=root/'MechRenderer.java';s=p.read_text().replace('side*2.0,0,(row-1)*1.38','side*3.10,0,(row-1)*1.77').replace('foot.z,1.15,1.25,side','foot.z,1.65,1.85,side');p.write_text(s)
edit('JetLayout253.java','0,2.56,-1.62,180','0,2.92,-1.62,180')
# Ensure larger pod model, spawn clearance, recovery and launch paths match the enlarged chassis.
p=root/'OrbitalDrop.java';s=p.read_text().replace('v.x-4.0,v.y+.02,v.z-4.0,v.x+4.0','v.x-5.5,v.y+.02,v.z-5.5,v.x+5.5').replace('v.z+4.0','v.z+5.5').replace('6.5','9.0').replace('getTopY()-8','getTopY()-11').replace('8x8','11x11').replace('8-block-wide','11-block-wide').replace('int x=-2;x<=2;x+=2','int x=-4;x<=4;x+=4').replace('int z=-2;z<=2;z+=2','int z=-4;z<=4;z+=4');p.write_text(s)
edit('ServicePodRenderer.java','if(p.kind()!=ServicePod.CARRIER)m.scale(.26f,.26f,.26f);','if(p.kind()!=ServicePod.CARRIER)m.scale(.26f,.26f,.26f);else m.scale(1.4f,1.4f,1.4f);')
p=root/'MechRenderer.java';s=p.read_text().replace('OrbitalPodRenderer.render(m,consumers,light,WHITE,0);','renderCarrier254(m,consumers,light,0);').replace('OrbitalPodRenderer.render(m,consumers,light,WHITE,pose.podOpen);','renderCarrier254(m,consumers,light,pose.podOpen);');i=s.index(' private static void cubes(');s=s[:i]+''' private static void renderCarrier254(MatrixStack m,VertexConsumerProvider v,int l,float open){m.push();m.scale(1.4f,1.4f,1.4f);OrbitalPodRenderer.render(m,v,l,WHITE,open);m.pop();}
'''+s[i:];p.write_text(s)
# Match private landing zone outline to new clearance. Increase third-person camera distance.
edit('WalkerVisual250.java','p.x-4,p.y+.03,p.z-4,p.x+4,p.y+.14,p.z+4','p.x-5.5,p.y+.03,p.z-5.5,p.x+5.5,p.y+.14,p.z+5.5')
edit('mixin/WalkerCameraMixin.java','Math.max(original,9.0)','Math.max(original,12.0)')
# Walk-mode state is transient, never persisted into orbital storage or world saves.
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.5.3-preview','2.5.4-preview'))
print('V2.5.4 enlarged cabin, room separation, walkable passenger stations and orbital clearance integrated.')
