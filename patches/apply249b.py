from pathlib import Path
import shutil
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
    p=root/file
    s=p.read_text()
    assert old in s,(file,old)
    p.write_text(s.replace(old,new,1))
for name in ('ServicePod.java','ServicePodRenderer.java','HudLayout249.java'):
    shutil.copyfile('../patches/'+name,root/name)
shutil.copyfile('../patches/Test249.java',Path('Test249.java'))
edit('PilotMod.java','public static final EntityType<DroneEntity> DRONE_ENTITY=', 'public static final EntityType<ServicePod> SERVICE_POD=Registry.register(Registries.ENTITY_TYPE,id("orbital_pod"),EntityType.Builder.<ServicePod>create(ServicePod::new,SpawnGroup.MISC).setDimensions(2f,2.3f).maxTrackingRange(12).trackingTickInterval(2).build("arachnid_pilot:orbital_pod"));\n public static final EntityType<DroneEntity> DRONE_ENTITY=')
edit('PilotClient.java','EntityRendererRegistry.register(PilotMod.DRONE_ENTITY,DroneRenderer::new);','EntityRendererRegistry.register(PilotMod.DRONE_ENTITY,DroneRenderer::new);EntityRendererRegistry.register(PilotMod.SERVICE_POD,ServicePodRenderer::new);')
edit('MechEntity.java','long operating249,damage249,deploy249;','long operating249,damage249,deploy249; UUID pod249;')
edit('MechEntity.java','private static final TrackedData<Integer> STYLE249=','private static final TrackedData<Integer> POD249=DataTracker.registerData(MechEntity.class,TrackedDataHandlerRegistry.INTEGER);int podView249(){return dataTracker.get(POD249);}void podView249(int id){dataTracker.set(POD249,id);}\n private static final TrackedData<Integer> STYLE249=')
edit('MechEntity.java','dataTracker.startTracking(STYLE249,0);','dataTracker.startTracking(POD249,-1);dataTracker.startTracking(STYLE249,0);')
edit('WalkerSystems.java','n.putInt("Serial249",m.serial249());','n.putInt("Serial249",m.serial249());if(m.pod249!=null)n.putUuid("Pod249",m.pod249);')
edit('WalkerSystems.java','m.style249(MathHelper.clamp','m.pod249=n.containsUuid("Pod249")?n.getUuid("Pod249"):null;m.style249(MathHelper.clamp')
edit('WalkerSystems.java','if(a.equals("v249_beacon"))','if(a.equals("v249_supply")){ServicePod.request(p,ServicePod.SUPPLY);return true;}if(a.equals("v249_evac")){ServicePod.request(p,ServicePod.EVAC);return true;}if(a.equals("v249_cancelpod")){ServicePod.cancel(p);return true;}\n  if(a.equals("v249_beacon"))')
edit('OrbitalDrop.java','m.deploy249++;m.locate();m.sync();','m.deploy249++;ServicePod.carrier(m);m.locate();m.sync();')
edit('OrbitalDrop.java','e->e.isAlive()','e->e.isAlive()&&!(e instanceof ServicePod)')
# Change the other two site checks and the descent obstruction predicate.
p=root/'OrbitalDrop.java';s=p.read_text().replace('e->e.isAlive()).isEmpty()','e->e.isAlive()&&!(e instanceof ServicePod)).isEmpty()').replace('a->a.isAlive()).isEmpty()','a->a.isAlive()&&!(a instanceof ServicePod)).isEmpty()');p.write_text(s)
edit('OrbitalDrop.java','m.getNavigation().stop();m.setVelocity(Vec3d.ZERO);m.fallDistance=0;','m.getNavigation().stop();m.setVelocity(Vec3d.ZERO);m.fallDistance=0;ServicePod.carrier(m);')
edit('OrbitalDrop.java','m.orbitPhase=0;m.setNoGravity(false);m.secure();m.sync();notify(m,w,"Landing aborted: obstruction. Walker released at its current position.");return true;','m.orbitPhase=0;m.setNoGravity(false);m.secure();ServicePod.cleanup(m);m.s.energy=Math.min(m.s.capEnergy(),m.s.energy+(m.s.reactor249==3?90:COST));NbtCompound saved=new NbtCompound();m.writeNbt(saved);e.packed=saved;e.id=null;e.token=null;e.status="orbital";l.markDirty();notify(m,w,"Landing obstructed: walker returned to orbital storage safely.");m.discard();return true;')
edit('OrbitalDrop.java','m.orbitPhase=0;m.setNoGravity(false);m.s.mode=0;','m.orbitPhase=0;m.setNoGravity(false);ServicePod.cleanup(m);m.s.mode=0;')
edit('MechRenderer.java','pose.podOpen=0;OrbitalPodRenderer.render(m,consumers,light,WHITE,0);','pose.podOpen=0;if(c.world==null||!(c.world.getEntityById(p.podView249()) instanceof ServicePod))OrbitalPodRenderer.render(m,consumers,light,WHITE,0);')
edit('MechRenderer.java','if((p.stateView()&16)!=0)OrbitalPodRenderer.render(m,consumers,light,WHITE,pose.podOpen);','if((p.stateView()&16)!=0&&(c.world==null||!(c.world.getEntityById(p.podView249()) instanceof ServicePod)))OrbitalPodRenderer.render(m,consumers,light,WHITE,pose.podOpen);')
edit('ControlPanelScreen.java','e.add(entry("Clear landing beacon","v249_clearbeacon","",this::human));','e.add(entry("Clear landing beacon","v249_clearbeacon","",this::human));e.add(entry("Request paid orbital supply pod","v249_supply","",this::human));e.add(entry("Emergency evacuation to garage","v249_evac","",this::human));e.add(entry("Cancel active service pod (no refund)","v249_cancelpod","",this::human));')
# Show individual weapon upgrades and chassis serial/emblem; add first-person transparent armour glass.
edit('WalkerClient.java','m.pop();\n }\n static void hull','''var glass=consumers.getBuffer(RenderLayer.getEntityTranslucent(tex));var e=m.peek();
  float[][] q={{-.41f,1.78f,-2.035f},{.41f,1.78f,-2.035f},{.41f,2.29f,-2.035f},{-.41f,2.29f,-2.035f}};
  for(int j=0;j<4;j++){float[] v=q[j];glass.vertex(e.getPositionMatrix(),v[0],v[1],v[2]).color(122,175,166,26).texture(j==0||j==3?0:1,j<2?0:1).overlay(OverlayTexture.DEFAULT_UV).light(light).normal(e.getNormalMatrix(),0,0,1).next();}
  if(CombatHud.valid()&&CombatHud.at("parts",2)<50){
   for(int j=0;j<4;j++){float x=-.34f+j*.21f;MechDetail.rod(m,glass,light,0x8c9c92,new Vec3d(x,1.81,-2.029),new Vec3d(x+.1,2.10+(j%2)*.12,-2.029),.004);}
  }
  m.pop();
 }
 static void hull''')
edit('WalkerClient.java','int mods=p.modules249();','''// Four-digit serial on both upper side armour plates.
  int[] masks={63,6,91,79,102,109,125,7,127,111};
  for(int side:new int[]{-1,1})for(int i=0;i<4;i++){
   int digit=(p.serial249()/(int)java.lang.Math.pow(10,3-i))%10,mask=masks[digit];
   float z=.23f+i*.125f,x=side*1.239f,y=2.10f;
   float[][] seg={{0,.10f,.085f,.115f},{.074f,.056f,.089f,.11f},{.074f,.002f,.089f,.055f},{0,0,.085f,.015f},{0,.002f,.015f,.055f},{0,.056f,.015f,.11f},{0,.049f,.085f,.064f}};
   for(int k=0;k<7;k++)if((mask&(1<<k))!=0){float[] a=seg[k];box(m,b,l,0xd6dbc1,x-.003f,y+a[1],z+a[0],x+.003f,y+a[3],z+a[2]);}
  }
  int mods=p.modules249();''')
edit('WalkerClient.java','if((mods&2)!=0)for','if((mods&4)!=0)box(m,b,l,0x88938d,-.28f,2.41f,-.98f,.28f,2.58f,-.61f);if((mods&2)!=0)for')
# Actual engine power state, chassis lowers and cannon retracts when empty/offline.
edit('MechEntity.java','(orbitPhase==2?16:0));dataTracker.set(FIRE','(orbitPhase==2?16:0)|(s.mode==0?32:0));dataTracker.set(FIRE')
edit('MechRenderer.java','float turretYaw,turretPitch,hatch,recoil,podOpen;','float turretYaw,turretPitch,hatch,recoil,podOpen,power=1;')
edit('MechRenderer.java','float average=0;for(float h:heights)average+=h/6;','pose.power+=(((p.stateView()&32)==0||p.hasPassengers()?1f:0f)-pose.power)*.10f;float average=0;for(float h:heights)average+=h/6;')
edit('MechRenderer.java','average=MathHelper.clamp(average,-.35f,.35f);','average=MathHelper.clamp(average,-.35f,.35f)-.28f*(1-pose.power);')
edit('MechRenderer.java','m.translate(0,-2.625,.5+pose.recoil);','m.translate(0,-2.625,.5+pose.recoil+.30f*(1-pose.power));')
# Pack layout at draw time, hide lower priority panels when no safe rectangle fits.
p=root/'CombatHud.java';s=p.read_text();a=s.index('static int[] anchor(');b=s.index(' static void panel(',a)
s=s[:a]+'''static HudLayout249.Rect[] layout(int w,int h){
  boolean found=b("found"),inside=b("mounted");int size=MathHelper.clamp(Math.min(w/3,h/2-12),64,minimal?76:100);
  boolean[] visible={found,found&&(!minimal||inside),found&&!minimal,!inside&&b("pilot"),!minimal&&(b("pilot")||b("landing")),RadarHud.hasFrame()};
  return HudLayout249.layout(w,h,anchors,new int[][]{{118,83},{120,72},{117,71},{122,found?62:79},{122,49},{size+10,size+40}},visible);
 }
 static int[] anchor(int index,int w,int h,int pw,int ph,int offset){var q=layout(w,h)[index];return q==null?new int[]{-2000,-2000}:new int[]{q.x()+3,q.y()+3};}
 static int[] radarAnchor(int w,int h,int size){var q=layout(w,h)[5];return q==null?new int[]{-2000,-2000}:new int[]{q.x()+4,q.y()+1};}
 '''+s[b:];p.write_text(s)
edit('RadarHud.java','static boolean threatNear(){','static boolean hasFrame(){Frame f=frame;return f!=null&&System.nanoTime()-f.time()<2_500_000_000L;}\n static boolean threatNear(){')
# Preserve old ejection animation and update hatch when crew changes.
edit('WalkerSystems.java','if(m.s.mode!=0)m.operating249++;','if(m.s.mode!=0)m.operating249++;if(m.crewCount249!=m.getPassengerList().size()){m.crewCount249=m.getPassengerList().size();m.hatch=20;}')
edit('MechEntity.java','long operating249,damage249,deploy249; UUID pod249;','long operating249,damage249,deploy249; int crewCount249; UUID pod249;')
print('Persistent service pods, serials, cockpit glass, power pose and nonoverlapping HUD integrated.')
