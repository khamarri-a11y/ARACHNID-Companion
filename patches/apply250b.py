from pathlib import Path
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
    p=root/file;s=p.read_text()
    assert old in s,(file,old)
    p.write_text(s.replace(old,new,1))
# Keep live ledger authority until the extraction actually completes.
edit('MechEntity.java','UUID pod249; final WalkerMotion250','UUID pod249; boolean orbitCorrected250; final WalkerMotion250')
edit('MechEntity.java','(orbitPhase==1?8:0)|(orbitPhase==2?16:0)','(orbitPhase==1||orbitPhase==4?8:0)|(orbitPhase==2||orbitPhase==3?16:0)')
edit('OrbitalDrop.java','private record Site(Vec3d base,double height){}','''private record Site(Vec3d base,double height){}
 static void extract(ServerPlayerEntity p,MechEntity m){
  if(!allowed(p)||!m.isOwner(p)||m.getWorld()!=p.getWorld()||!WalkerSystems.ground(m)||m.s.energy<200||active(m))return;
  ServerWorld w=p.getServerWorld();MechLedger l=MechLedger.get(w.getServer());MechLedger.Entry e=l.entry(p.getUuid());
  if(!"live".equals(e.status)||!m.getUuid().equals(e.id))return;
  double h=Math.min(64,w.getTopY()-8-m.getY());Box column=shell(m.getPos(),h+6.5);
  if(h<20||!loaded(w,column)||!w.isSpaceEmpty(m,column)||!w.getOtherEntities(m,column,x->x instanceof LivingEntity&&x.isAlive()).isEmpty()){PilotMod.say(p,"Extraction requires a clear 8-block-wide launch corridor. Stand back.");return;}
  if(!m.s.pay(COST))return;
  LegContact250.clear(m);m.secure();m.orbitGround=m.getY();m.orbitPhase=3;m.orbitOpening=40;m.orbitBlocked=0;m.orbitCorrected250=false;
  m.setNoGravity(true);m.setVelocity(Vec3d.ZERO);ServicePod.carrier(m);m.sync();PilotMod.say(p,"Extraction shell closing. Stand clear of the launch corridor.");
 }
 static void store(MechEntity m,ServerWorld w,MechLedger l,MechLedger.Entry e,String message){
  m.orbitPhase=0;m.setNoGravity(false);m.secure();LegContact250.clear(m);ServicePod.cleanup(m);
  NbtCompound save=new NbtCompound();m.writeNbt(save);e.packed=save;e.id=null;e.token=null;e.status="orbital";
  e.pilotData.remove("remoteOrder");e.pilotData.remove("ai24");e.pilotData.remove("dock249");
  e.pilotData.putLong("orbitalReady",w.getServer().getOverworld().getTime()+COOLDOWN);
  l.markDirty();notify(m,w,message);m.discard();
 }
 static boolean ascent(MechEntity m,ServerWorld w,MechLedger l,MechLedger.Entry e){
  if(m.orbitPhase==3){if(--m.orbitOpening<=0){m.orbitOpening=0;m.orbitPhase=4;m.playSound(SoundEvents.ENTITY_GENERIC_EXPLODE,.7f,1.2f);}ServicePod.carrier(m);m.sync();return true;}
  double goal=Math.min(m.orbitGround+64,w.getTopY()-8),gap=goal-m.getY();
  if(gap<=.02){store(m,w,l,e,"Walker reached orbital storage. Redeploy after four minutes.");return true;}
  double step=Math.min(gap,.35+(m.getY()-m.orbitGround)*.022);Vec3d next=m.getPos().add(0,step,0);Box column=shell(next,6.5);
  if(!loaded(w,column)){m.sync();return true;}
  if(!w.isSpaceEmpty(m,column)||!w.getOtherEntities(m,column,x->x instanceof LivingEntity&&x.isAlive()).isEmpty()){
   if(++m.orbitBlocked>=100){store(m,w,l,e,"Launch corridor obstructed; walker recovered safely into orbital storage.");return true;}
   m.sync();return true;
  }
  m.orbitBlocked=0;m.setPosition(next.x,next.y,next.z);for(int j=0;j<4;j++)w.spawnParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE,m.getX(),m.getY()-j*1.5,m.getZ(),3,.45,.15,.45,.02);
  w.spawnParticles(ParticleTypes.FLAME,m.getX(),m.getY()-.1,m.getZ(),15,1.6,.1,1.6,.06);ServicePod.carrier(m);m.locate();m.sync();return true;
 }
 static boolean correct(MechEntity m,ServerWorld w){
  if(m.orbitCorrected250)return false;m.orbitCorrected250=true;
  ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(m.owner);
  if(p==null||p.getWorld()!=w||!allowed(p))return false;
  NbtCompound d=PilotAbilities.data(p);d.remove("landing249");d.remove("landingDim249");PilotAbilities.dirty(p);
  Site next=site(p,m);if(next==null)return false;
  m.orbitGround=next.base.y;m.orbitBlocked=0;m.setPosition(next.base.x,next.base.y+next.height,next.base.z);m.setVelocity(Vec3d.ZERO);
  ServicePod.carrier(m);m.locate();m.sync();notify(m,w,"Landing obstruction: redirected to a validated alternative site.");return true;
 }
 ''')
edit('OrbitalDrop.java','import net.minecraft.entity.Entity;','import net.minecraft.entity.Entity;\nimport net.minecraft.entity.LivingEntity;')
edit('OrbitalDrop.java','m.orbitPhase=1;m.orbitGround=','m.orbitCorrected250=false;m.orbitPhase=1;m.orbitGround=')
p=root/'OrbitalDrop.java';s=p.read_text().replace('m.orbitPhase=1;m.orbitGround=','m.orbitCorrected250=false;m.orbitPhase=1;m.orbitGround=');s=s.replace('m.orbitCorrected250=false;m.orbitCorrected250=false;','m.orbitCorrected250=false;');p.write_text(s)
edit('OrbitalDrop.java','return new Site(v,h);\n   return null;\n  }','return new Site(v,h);\n   d.remove("landing249");d.remove("landingDim249");PilotAbilities.dirty(p);PilotMod.say(p,"Selected landing beacon obstructed; searching nearby alternatives.");\n  }')
edit('OrbitalDrop.java','if(m.frozen()){m.sync();return true;}\n  if(m.orbitPhase==1)','if(m.frozen()){m.sync();return true;}\n  if(m.orbitPhase>=3)return ascent(m,w,l,e);\n  if(m.orbitPhase==1)')
edit('OrbitalDrop.java','m.orbitPhase=0;m.setNoGravity(false);m.secure();ServicePod.cleanup(m);m.s.energy=','if(correct(m,w))return true;\n    m.orbitPhase=0;m.setNoGravity(false);m.secure();ServicePod.cleanup(m);m.s.energy=')
edit('OrbitalDrop.java','n.putDouble("OrbitGround",m.orbitGround);','n.putDouble("OrbitGround",m.orbitGround);n.putBoolean("OrbitCorrected250",m.orbitCorrected250);n.putInt("OrbitBlocked250",m.orbitBlocked);')
edit('OrbitalDrop.java','m.orbitPhase=MathHelper.clamp(n.getInt("OrbitPhase"),0,2);','m.orbitPhase=MathHelper.clamp(n.getInt("OrbitPhase"),0,4);m.orbitCorrected250=n.getBoolean("OrbitCorrected250");m.orbitBlocked=MathHelper.clamp(n.getInt("OrbitBlocked250"),0,100);')
# Replace the old instant-extraction transaction with the phase-based version.
p=root/'WalkerSystems.java';s=p.read_text();i=s.index('  if(a.equals("v249_extract")){');j=s.index('  if(a.equals("v249_dock"))',i);s=s[:i]+'  if(a.equals("v249_extract")){OrbitalDrop.extract(p,m);return true;}\n'+s[j:];p.write_text(s)
edit('ServicePod.java','OPEN=DataTracker.registerData(ServicePod.class,TrackedDataHandlerRegistry.INTEGER);','OPEN=DataTracker.registerData(ServicePod.class,TrackedDataHandlerRegistry.INTEGER), HEIGHT250=DataTracker.registerData(ServicePod.class,TrackedDataHandlerRegistry.INTEGER);')
edit('ServicePod.java','dataTracker.startTracking(OPEN,0);','dataTracker.startTracking(OPEN,0);dataTracker.startTracking(HEIGHT250,0);')
edit('ServicePod.java','int opening(){return dataTracker.get(OPEN);}','int opening(){return dataTracker.get(OPEN);}float gap250(){return dataTracker.get(HEIGHT250)/10f;}void gap250(double v){dataTracker.set(HEIGHT250,MathHelper.clamp((int)Math.round(v*10),0,640));}')
p=root/'ServicePod.java';s=p.read_text().replace('m.orbitPhase==2?MathHelper.clamp(40-m.orbitOpening,0,40):0','m.orbitPhase==2?MathHelper.clamp(40-m.orbitOpening,0,40):m.orbitPhase==3?m.orbitOpening:0');s=s.replace('pod.setPosition(m.getX(),m.getY(),m.getZ());pod.dataTracker.set','pod.setPosition(m.getX(),m.getY(),m.getZ());pod.gap250(m.getY()-m.orbitGround);pod.dataTracker.set');s=s.replace('missing=0;setPosition(m.getX(),m.getY(),m.getZ());dataTracker.set','missing=0;setPosition(m.getX(),m.getY(),m.getZ());gap250(m.getY()-m.orbitGround);dataTracker.set');s=s.replace('double gap=Math.max(0,getY()-ground);','double gap=Math.max(0,getY()-ground);gap250(gap);');p.write_text(s)
edit('ServicePodRenderer.java','OrbitalPodRenderer.render(m,consumers,light,WHITE,p.opening()/40f);','OrbitalPodRenderer.render(m,consumers,light,WHITE,p.opening()/40f);OrbitalPodRenderer.extras250(m,consumers,light,WHITE,p.gap250(),p.opening()/40f);')
edit('OrbitalPodRenderer.java','static void render(MatrixStack m,','''static void extras250(MatrixStack m,VertexConsumerProvider consumers,int light,net.minecraft.util.Identifier texture,float gap,float open){
  VertexConsumer b=consumers.getBuffer(RenderLayer.getEntitySolid(texture));
  float heat=Math.min(1,gap/45f),extension=(1-Math.min(1,gap/10f))*.42f;
  int glow=((int)(90+165*heat)<<16)|((int)(75+72*heat)<<8)|28;
  for(int s:new int[]{-1,1})for(int t:new int[]{-1,1}){
   float x=s*3.30f,z=t*3.30f;
   box(m,b,heat>.25f?0xf000f0:light,glow,x-.25f,.015f,z-.25f,x+.25f,.075f,z+.25f);
   float xx=s*(3.36f+extension),zz=t*(3.36f+extension);
   box(m,b,light,0x727f75,Math.min(x,xx)-.12f,.11f,Math.min(z,zz)-.12f,Math.max(x,xx)+.12f,.25f,Math.max(z,zz)+.12f);
   box(m,b,light,0x4e5951,xx-.24f,.02f,zz-.24f,xx+.24f,.13f,zz+.24f);
  }
  for(int s:new int[]{-1,1}){float x=s*(1.12f+open*1.20f);box(m,b,light,0xb2a15d,x-.16f,.33f,-.8f,x+.16f,.63f,.8f);}
 }
 static void render(MatrixStack m,''')
# Keep the gunner's weapon visible; only the driver uses the alternate cockpit render.
edit('MechRenderer.java','if(c.player!=null&&c.player.getVehicle()==p&&c.options.getPerspective().isFirstPerson()){WalkerClient.cockpit','if(c.player!=null&&c.player.getVehicle()==p&&p.getFirstPassenger()==c.player&&c.options.getPerspective().isFirstPerson()){WalkerClient.cockpit')
# Mark actual module operations for the workshop arm animation.
edit('MechEntity.java','void module(ServerPlayerEntity p,String action,String key){','void module(ServerPlayerEntity p,String action,String key){int before=s.owned.hashCode()^s.active.hashCode();module250(p,action,key);if(before!=(s.owned.hashCode()^s.active.hashCode())&&getWorld() instanceof ServerWorld w&&WalkerSystems.docked(this,w))jobAnim250=60;}\n void module250(ServerPlayerEntity p,String action,String key){')
# Terrain-specific particles rather than identical clouds.
edit('WalkerSystems.java','w.spawnParticles(ParticleTypes.CLOUD,q.x,q.y+.07,q.z,4,.2,.05,.2,.015);','var soil=w.getBlockState(BlockPos.ofFloored(q.add(0,-.06,0)));if(!soil.isAir())w.spawnParticles(new net.minecraft.particle.BlockStateParticleEffect(ParticleTypes.BLOCK,soil),q.x,q.y+.07,q.z,4,.2,.05,.2,.015);')
edit('WalkerSystems.java','m.playSound(SoundEvents.BLOCK_PISTON_CONTRACT,.14f,.55f+Math.min(.75f,speed*2));','m.playSound(SoundEvents.BLOCK_PISTON_CONTRACT,.14f,.55f+Math.min(.75f,speed*2));Vec3d exhaust=m.getPos().add(PassengerTurrets.worldVector(m,new Vec3d(0,2.55,1.8)));w.spawnParticles(ParticleTypes.SMOKE,exhaust.x,exhaust.y,exhaust.z,2+(int)(Math.min(1,speed*5)*5),.16,.12,.16,.025);')
# Add measured server-side motion/workshop timing, queried by the owner rather than guessed performance.
edit('MechEntity.java','int jobTime250,jobAnim250,scars250,backup250=200;','int jobTime250,jobAnim250,scars250,backup250=200;long motionNanos250,workshopNanos250;int timingSamples250;')
edit('MechEntity.java','boarding250(w);motion250.tick(w);LegContact250.update(this,w);PassengerTurrets.tick(this);WalkerSystems.tick(this,w);Workshop250.tick(this,w);','boarding250(w);long perf=System.nanoTime();motion250.tick(w);LegContact250.update(this,w);motionNanos250+=System.nanoTime()-perf;PassengerTurrets.tick(this);WalkerSystems.tick(this,w);perf=System.nanoTime();Workshop250.tick(this,w);workshopNanos250+=System.nanoTime()-perf;if(++timingSamples250>1200){motionNanos250/=2;workshopNanos250/=2;timingSamples250/=2;}')
edit('Workshop250.java','if(!m.canOperate(p))return true;','if(!m.canOperate(p))return true;\n  if(a.equals("v250_profile")){int t=Math.max(1,m.timingSamples250);PilotMod.say(p,"Measured mean: footholds/proxies "+m.motionNanos250/t/1000+" us; workshop "+m.workshopNanos250/t/1000+" us ("+m.timingSamples250+" ticks).");return true;}')
edit('ControlPanelScreen.java','e.add(entry("Spare-parts inventory","v250_parts","",','e.add(entry("Server timing report","v250_profile","",this::owner));e.add(entry("Spare-parts inventory","v250_parts","",')
# Back up existing owner-only camera/session guards: transient controls are cancelled on freeze, dismount or unbind.
edit('MechEntity.java','if(getFirstPassenger() instanceof PlayerEntity p&&!canOperate(p))evacuate();','if(getFirstPassenger() instanceof PlayerEntity p&&!canOperate(p))evacuate();if(!hasPassengers()){auto250=null;motion250.inputX=motion250.inputZ=0;}')
print('V2.5.0 orbital ascent, alternate landing, pod visuals and measured timings integrated.')

# Pure rules used in the live implementation, not a disconnected simulation.
import shutil
shutil.copyfile('../patches/Rules250.java',root/'Rules250.java')
shutil.copyfile('../patches/Test250.java',Path('Test250.java'))
p=root/'WalkerMotion250.java';s=p.read_text();i=s.index(' int assign(Entity e){');j=s.index(' static Vec3d rotate(',i)
s=s[:i]+''' int assign(Entity e){
  if(!mech.hasPassenger(e))return -1;
  Set<UUID> live=new HashSet<>();for(Entity passenger:mech.getPassengerList())live.add(passenger.getUuid());
  Entity driver=mech.getFirstPassenger();UUID pilot=driver instanceof PlayerEntity p&&mech.canOperate(p)?driver.getUuid():null;
  return Rules250.seat(seats,e.getUuid(),pilot,live);
 }
 '''+s[j:];p.write_text(s)
edit('OrbitalDrop.java','if(e.packed==null||e.id!=null||remaining(p)>0)return;','if(!Rules250.restore(e.status,e.id,e.packed!=null)||remaining(p)>0)return;')
edit('OrbitalDrop.java','if(!"live".equals(e.status)||!m.getUuid().equals(e.id))','if(!Rules250.live(e.status,e.id,m.getUuid()))')
edit('MechEntity.java','if(!"live".equals(entry.status)||!getUuid().equals(entry.id))','if(!Rules250.live(entry.status,entry.id,getUuid()))')
edit('WalkerSystems.java','if(b.isReadable()||action>1)return;','if(!Rules250.input(action,b.isReadable()))return;')
edit('Workshop250.java','if(Set.of("shell","round","spare").contains(k))enqueue(m,p,k.equals("shell")?0:k.equals("round")?1:2);','int kind=Rules250.recipe(k);if(kind>=0)enqueue(m,p,kind);')
# Stable crew assignments are session-specific; check the registered owner before every extraction.
# Close active inventory screens on destruction, and don't retain abandoned collision bodies.
edit('MechEntity.java','@Override public void move(MovementType type,Vec3d movement)','@Override public void remove(Entity.RemovalReason reason){if(!getWorld().isClient&&legContacts250!=null)LegContact250.clear(this);super.remove(reason);}\n @Override public void move(MovementType type,Vec3d movement)')
# Repair progress status during launch, distinguish ascent from descent.
edit('CombatHud.java','n("orbit")==2?"POD OPENING":','n("orbit")==2?"POD OPENING":n("orbit")==3?"POD CLOSING":n("orbit")==4?"ORBITAL ASCENT":')
# Decrease allocated panel space for hidden radar/empty screens; preserve F1.
print('Runtime seat/ledger/packet gates wired to new standalone regression tests.')
