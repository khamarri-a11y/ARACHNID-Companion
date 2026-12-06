from pathlib import Path
import shutil,json,re
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
    p=root/file;s=p.read_text()
    assert old in s,(file,old)
    p.write_text(s.replace(old,new,1))
for name in ('WalkerMotion250.java','LegContact250.java','Workshop250.java','WalkerVisual250.java'):
    shutil.copyfile('../patches/'+name,root/name)
edit('PilotMod.java','public static final EntityType<ServicePod> SERVICE_POD=', 'public static final EntityType<LegContact250> LEG_CONTACT=Registry.register(Registries.ENTITY_TYPE,id("leg_contact"),EntityType.Builder.<LegContact250>create(LegContact250::new,SpawnGroup.MISC).setDimensions(.52f,.75f).maxTrackingRange(10).trackingTickInterval(2).disableSaving().build("arachnid_pilot:leg_contact"));\n public static final EntityType<ServicePod> SERVICE_POD=')
edit('PilotMod.java','WalkerSystems.register();CommandRegistrationCallback','WalkerSystems.register();Workshop250.register();CommandRegistrationCallback')
edit('PilotClient.java','EntityRendererRegistry.register(PilotMod.SERVICE_POD,ServicePodRenderer::new);','EntityRendererRegistry.register(PilotMod.SERVICE_POD,ServicePodRenderer::new);EntityRendererRegistry.register(PilotMod.LEG_CONTACT,net.minecraft.client.render.entity.EmptyEntityRenderer::new);')
edit('PilotClient.java','WalkerClient.register();var terminal=','WalkerClient.register();net.fabricmc.fabric.api.client.rendering.v1.WorldRenderEvents.AFTER_ENTITIES.register(WalkerVisual250::overlay);var terminal=')
edit('MechEntity.java','UUID pod249;','UUID pod249; final WalkerMotion250 motion250=new WalkerMotion250(this);final LegContact250[] legContacts250=new LegContact250[6];final SimpleInventory crew250=new SimpleInventory(9),parts250=new SimpleInventory(27);final ArrayDeque<Integer> jobs250=new ArrayDeque<>();int jobTime250,jobAnim250,scars250,backup250=200; Vec3d auto250; final Map<UUID,Integer> board250=new HashMap<>();')
edit('MechEntity.java','private static final TrackedData<Integer> POD249=','private static final TrackedData<NbtCompound> MOTION250=DataTracker.registerData(MechEntity.class,TrackedDataHandlerRegistry.NBT_COMPOUND);NbtCompound motionView250(){return dataTracker.get(MOTION250);}void motionView250(NbtCompound n){dataTracker.set(MOTION250,n);}\n private static final TrackedData<Integer> POD249=')
edit('MechEntity.java','dataTracker.startTracking(POD249,-1);','dataTracker.startTracking(MOTION250,new NbtCompound());dataTracker.startTracking(POD249,-1);')
edit('MechEntity.java','return (getWorld().isClient?(stateView()&1)!=0:blocked())?Vec3d.ZERO:new Vec3d(movement.x*.8,0,movement.z);','''boolean stop=getWorld().isClient?(stateView()&1)!=0:blocked();
 if(getWorld().isClient){motion250.crouch=motionView250().getBoolean("Crouch");motion250.lock=motionView250().getBoolean("Lock");}
 if(!getWorld().isClient&&auto250!=null){if(movement.horizontalLengthSquared()>.01||stop||motion250.lock||auto250.squaredDistanceTo(getPos())<4)auto250=null;else{Vec3d v=auto250.subtract(getPos());float yaw=(float)Math.toDegrees(Math.atan2(-v.x,v.z));setYaw(yaw);setBodyYaw(yaw);movement=new Vec3d(0,0,.75);}}
 return motion250.input(movement,stop);''')
edit('MechEntity.java','if(movement.horizontalLengthSquared()>.001){setYaw(p.getYaw());setBodyYaw(p.getYaw());}','if(movement.horizontalLengthSquared()>.001&&auto250==null){float yaw=getYaw()+MathHelper.clamp(MathHelper.wrapDegrees(p.getYaw()-getYaw()),-9f,9f);setYaw(yaw);setBodyYaw(yaw);}')
edit('MechEntity.java','int i=getPassengerList().indexOf(passenger);double[][] slots=', 'int i=WalkerMotion250.slot(this,passenger);if(i<0)i=getPassengerList().indexOf(passenger);double[][] slots=')
edit('MechEntity.java','if(p.startRiding(this)){hatch=20;s.mode=1;return ActionResult.CONSUME;}return ActionResult.FAIL;','if(!isOnGround()||frozen()||board250.size()>=6&&!board250.containsKey(p.getUuid())||getVelocity().horizontalLengthSquared()>.005)return ActionResult.FAIL;board250.putIfAbsent(p.getUuid(),age+15);hatch=30;return ActionResult.CONSUME;')
edit('MechEntity.java','@Override public boolean isCollidable(){return isAlive();}','''@Override public boolean isCollidable(){return isAlive();}
 @Override public boolean canCollideWith(Entity e){return !(e instanceof LegContact250 l&&l.parent()==this)&&super.canCollideWith(e);}
 @Override public void move(MovementType type,Vec3d movement){super.move(type,motion250==null?movement:motion250.constrain(movement));}
 void boarding250(ServerWorld w){for(var it=board250.entrySet().iterator();it.hasNext();){var x=it.next();if(age<x.getValue())continue;it.remove();ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(x.getKey());if(p==null||p.getWorld()!=w||!p.isAlive()||p.getVehicle()!=null||p.squaredDistanceTo(this)>36||!authorized(p)||frozen()||!isOnGround()||getVelocity().horizontalLengthSquared()>.005)continue;if(p.startRiding(this)){motion250.assign(p);hatch=20;s.mode=1;}}}
 ''')
edit('MechEntity.java','PassengerTurrets.tick(this);WalkerSystems.tick(this,w);','boarding250(w);motion250.tick(w);LegContact250.update(this,w);PassengerTurrets.tick(this);WalkerSystems.tick(this,w);Workshop250.tick(this,w);if(jobAnim250>0)jobAnim250--;if(s.energy>50&&age%20==0&&backup250<200&&s.pay(1))backup250++;else if(s.energy<=0&&hasPassengers()&&age%20==0&&backup250>0)backup250--;')
edit('MechEntity.java','boolean blocked(){return weaponBlocked()||s.anchored;}','boolean blocked(){return weaponBlocked()||s.anchored||motion250.lock;}')
edit('MechEntity.java','damage249+=Math.max(0,Math.round(amount));','damage249+=Math.max(0,Math.round(amount));scars250|=1<<component;')
edit('MechEntity.java','evacuate();shots.clear();MechLedger','evacuate();LegContact250.clear(this);Workshop250.death(this);shots.clear();MechLedger')
edit('MechEntity.java','void secure(){s.mode=0;','void secure(){auto250=null;board250.clear();s.mode=0;')
edit('MechEntity.java','WalkerSystems.write(this,n);','WalkerSystems.write(this,n);motion250.write(n);Workshop250.write(this,n);')
edit('MechEntity.java','WalkerSystems.read(this,n);','WalkerSystems.read(this,n);motion250.read(n);Workshop250.read(this,n);')
# Repair scars cleared only when corresponding component is restored.
edit('WalkerMotion250.java','n.putInt("Backup",mech.backup250);','n.putInt("Backup",mech.backup250);for(int j=0;j<9;j++)if(mech.s.parts[j]>=100)mech.scars250&=~(1<<j);n.putInt("Scars",mech.scars250);n.putInt("Job",mech.jobAnim250);')
edit('PassengerTurrets.java','int i=m.getPassengerList().indexOf(p)-1;','int i=WalkerMotion250.slot(m,p)-1;')
edit('PassengerTurrets.java','Entity rider=m.getPassengerList().size()>i+1?m.getPassengerList().get(i+1):null;','Entity rider=m.getPassengerList().stream().filter(v->WalkerMotion250.slot(m,v)==i+1).findFirst().orElse(null);')
edit('PassengerTurretRenderer.java','Entity rider=mech.getPassengerList().size()>i+1?mech.getPassengerList().get(i+1):null;','final int station=i+1;Entity rider=mech.getPassengerList().stream().filter(v->WalkerMotion250.slot(mech,v)==station).findFirst().orElse(null);')
# Keep original local slot numbering, but map exact occupancy for the HUD.
edit('CombatHudData.java','n.putInt("crewCount",m.getPassengerList().size());','n.putInt("crewCount",m.getPassengerList().size());int seatMask=0;for(Entity e:m.getPassengerList()){int index=WalkerMotion250.slot(m,e);if(index>=0)seatMask|=1<<index;}n.putInt("seatMask",seatMask);n.putInt("backup250",m.backup250);')
edit('CombatHud.java','i<n("crewCount")?','(n("seatMask")&(1<<i))!=0?')
# Handle new terminal actions before legacy handlers.
edit('ControlPanelServer.java','if(WalkerSystems.execute(p,a,k)||','if(Workshop250.execute(p,a,k)||WalkerSystems.execute(p,a,k)||')
edit('ControlPanelServer.java','&& !a.equals("beacon")','&& !a.equals("beacon")') if False else None
edit('ControlPanelServer.java','&&!a.equals("beacon")','&&!a.equals("beacon")&&!a.equals("v250_cinematic")')
edit('ControlPanelServer.java','WalkerSystems.snapshot(p,n);','Workshop250.snapshot(p,n);WalkerSystems.snapshot(p,n);')
edit('ControlPanelScreen.java','if(tab==0&&mounted())e.add(entry("Emergency eject","v249_escape","",this::mounted));','''if(tab==0&&mounted()){e.add(entry("Emergency eject","v249_escape","",this::mounted));e.add(entry("Crew equipment locker","v250_crewstock","",this::mounted));e.add(entry(()->"Crouch: "+on(b("crouch250")),"v250_crouch","",this::owner));e.add(entry(()->"Leg lock: "+on(b("leglock250")),"v250_leglock","",this::owner));e.add(entry(()->"Autopilot: "+on(b("autopilot250")),"v250_autopilot","",this::owner));}
 if(tab==0&&!mounted())e.add(entry("Watch orbital descent","v250_cinematic","",()->human()&&b("orbital")));
 if(tab==8&&!mounted()){e.add(entry("Spare-parts inventory","v250_parts","",()->owner()&&b("docked249")));e.add(entry("Inspect all components","v250_inspect","",()->owner()&&b("docked249")));e.add(entry(()->"Automatic maintenance: "+on(b("auto250")),"v250_auto","",()->owner()&&b("docked249")));for(String type:new String[]{"shell","round","spare"})e.add(entry(()->"Queue "+type+" ("+n("jobs250")+"/16)","v250_queue",type,()->owner()&&b("docked249")));for(int i=0;i<6;i++){final int leg=i;e.add(entry("Replace leg "+(leg+1),"v250_replaceleg",""+leg,()->owner()&&b("docked249")));}e.add(entry("Reactor overhaul","v250_overhaul","",()->owner()&&b("docked249")));}
 ''')
# Stable feet override the old approximate client-only footholds when tracked data is present.
edit('MechRenderer.java','feet[i]=f.add(0,lift,0);heights[i]=(float)f.y;','Vec3d shared=WalkerMotion250.footView(p,i);feet[i]=shared==null?f.add(0,lift,0):shared.add(0,(p.motionView250().getInt("Broken")&(1<<i))==0?lift:0,0);heights[i]=(float)feet[i].y;')
edit('MechRenderer.java','-.28f*(1-pose.power)','-.28f*(1-pose.power)') if False else None
edit('MechRenderer.java','-.28f*(1-pose.power);','-.28f*(1-pose.power);') if False else None
edit('MechRenderer.java','-.28f*(1-pose.power)','-.28f*(1-pose.power)') if False else None
edit('MechRenderer.java','-.28f*(1-pose.power);','-.28f*(1-pose.power);') if False else None
# The exact previous patch uses a subtraction with spaces absent.
edit('MechRenderer.java','-.28f*(1-pose.power)','-.28f*(1-pose.power)') if False else None
edit('MechRenderer.java','- .28f*(1-pose.power)','- .28f*(1-pose.power)') if False else None
edit('MechRenderer.java','MathHelper.clamp(average,-.35f,.35f)-.28f*(1-pose.power)','MathHelper.clamp(average,-.35f,.35f)-.28f*(1-pose.power)-(p.motionView250().getBoolean("Crouch")?.42f:0)')
edit('MechRenderer.java','WalkerClient.hull(p,m,b,light);','WalkerClient.hull(p,m,b,light);if(detailed)WalkerVisual250.hull(p,m,b,light);')
edit('MechRenderer.java','cubes(m,b,light,CANNON);','cubes(m,b,light,CANNON);if(detailed)WalkerVisual250.gun(p,m,b,light,pose.recoil);')
edit('MechRenderer.java','if(p.heatView()>50)box','if(false)box')
edit('WalkerClient.java','var glass=consumers.getBuffer','WalkerVisual250.cockpit(p,m,b,light);var glass=consumers.getBuffer')
# Add dedicated first-person camera offset only if the mixin and line-of-sight test succeed.
p=root/'mixin/WalkerCameraMixin.java';s=p.read_text().replace('import dev.arachnid.WalkerClient;','import dev.arachnid.WalkerClient;\nimport dev.arachnid.WalkerVisual250;\nimport net.minecraft.entity.Entity;\nimport net.minecraft.world.BlockView;\nimport org.spongepowered.asm.mixin.Shadow;\nimport org.spongepowered.asm.mixin.injection.callback.CallbackInfo;')
s=s.replace('public abstract class WalkerCameraMixin {','''public abstract class WalkerCameraMixin {
 @Shadow protected abstract void setPos(double x,double y,double z);
 @Inject(method="update",at=@At("RETURN"))
 private void arachnidGunner(BlockView world,Entity entity,boolean third,boolean inverse,float dt,CallbackInfo ci){var p=WalkerVisual250.gunnerCamera(entity,third);if(p!=null)setPos(p.x,p.y,p.z);}
 ''');p.write_text(s)
# Make transient proxies invisible to landing checks, clear before moving the walker.
edit('OrbitalDrop.java','m.secure();m.s.pay(COST);','LegContact250.clear(m);m.secure();m.s.pay(COST);')
p=root/'OrbitalDrop.java';s=p.read_text().replace('!(e instanceof ServicePod)','!(e instanceof ServicePod)&&!(e instanceof LegContact250)').replace('!(a instanceof ServicePod)','!(a instanceof ServicePod)&&!(a instanceof LegContact250)');p.write_text(s)
# Longer trail at the current pod position; not a separate persistent particle entity.
edit('OrbitalDrop.java','if(gap>25&&m.orbitBlocked==0)','if(gap>12&&m.orbitBlocked==0){for(int j=1;j<=4;j++)w.spawnParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE,m.getX(),m.getY()+j*2.5,m.getZ(),2,.35,.12,.35,.01);}\n   if(gap>25&&m.orbitBlocked==0)')
# Keep stored inventory in mech NBT on extraction and clear transient controls on unbind.
edit('PilotMod.java','PilotAbilities.data(p).remove("dock249");','PilotAbilities.data(p).remove("dock249");PilotAbilities.data(p).remove("auto250");')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
    p.write_text(p.read_text().replace('2.4.9-preview','2.5.0-preview'))
print('V2.5.0 motion/crew/workshop integration applied.')
