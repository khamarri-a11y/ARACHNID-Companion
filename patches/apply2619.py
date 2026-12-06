from pathlib import Path
import json,re,struct,zlib
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
# Access: shared owner/crew authority, automatic boarding only at an explicitly
# deployed ramp. An optional lift carries a mounted pilot up the existing path.
(root/'Access2619.java').write_text('''package dev.arachnid;
import net.minecraft.entity.*;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.*;
import java.util.UUID;
final class Access2619 {
 static void tick(MechEntity m,ServerWorld w){
  if(!Authority268.live(m)||!m.access267.deployed())return;
  Vec3d tip=m.access267.world(AccessRules267.TIP,AccessRules267.floor(AccessRules267.TIP),AccessRules267.Z);
  for(ServerPlayerEntity p:w.getPlayers()){
   if(p.isSneaking()||!Board2616.ready(m,p)||p.getPos().squaredDistanceTo(tip)>1.1*1.1||!m.access267.safe(p,AccessRules267.TIP,AccessRules267.Z))continue;
   if(p.startRiding(m)){m.motion250.assign(p);m.cabin254.walkers.put(p.getUuid(),new double[]{AccessRules267.TIP,AccessRules267.Z});m.cabin254.sync();PilotMod.say(p,"Ramp boarded: WASD to walk inside, or G > Boarding lift.");}
   break;
  }
 }
 static boolean execute(ServerPlayerEntity p,String a){
  if(!a.equals("set_lift")&&!a.equals("set_exit_safe"))return false;
  MechEntity m=ControlPanelServer.resolve(p);
  if(m==null||!Authority268.live(m)||!m.authorized(p))return true;
  if(a.equals("set_lift")){
   if(!m.access267.deployed()||(!Board2616.ready(m,p)&&p.getVehicle()!=m)||!m.access267.safe(p,AccessRules267.TIP,AccessRules267.Z)){PilotMod.say(p,"Deploy ramp, stand near its foot and keep walker stationary.");return true;}
   Vec3d tip=m.access267.world(AccessRules267.TIP,AccessRules267.floor(AccessRules267.TIP),AccessRules267.Z);
   if(p.getPos().squaredDistanceTo(tip)>6.25||(p.getVehicle()!=m&&!p.startRiding(m)))return true;
   m.motion250.assign(p);m.cabin254.walkers.put(p.getUuid(),new double[]{AccessRules267.TIP,AccessRules267.Z});m.lift2619=p.getUuid();m.cabin254.sync();
   PilotMod.say(p,"Boarding lift rising.");
  }else if(p.getVehicle()==m){
   Vec3d dest=safeExit(m,p);if(dest==null){PilotMod.say(p,"No safe dry exit found. Remain aboard or move walker.");return true;}
   p.stopRiding();p.teleport(dest.x,dest.y,dest.z);p.fallDistance=0;PilotMod.say(p,"Emergency exit complete.");
  }return true;
 }
 static void lift(MechEntity m,ServerWorld w){
  if(m.lift2619==null)return;ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(m.lift2619);
  if(p==null||!Cabin254.valid(m,p)||!m.access267.deployed()){m.lift2619=null;return;}
  double[] a=m.cabin254.walkers.get(p.getUuid());if(a==null){m.lift2619=null;return;}
  double x=Math.max(3.55,a[0]-.085);
  if(!m.access267.safe(p,x,AccessRules267.Z)){m.lift2619=null;PilotMod.say(p,"Lift stopped: path obstructed.");return;}
  m.cabin254.walkers.put(p.getUuid(),new double[]{x,AccessRules267.Z});m.cabin254.sync();
  if(x<=3.55){m.lift2619=null;PilotMod.say(p,"Lift at cabin platform. Walk through entrance.");}
 }
 static Vec3d safeExit(MechEntity m,LivingEntity p){
  for(int r:new int[]{8,10,12,14})for(int i=0;i<16;i++){
   double a=i*Math.PI/8;int x=MathHelper.floor(m.getX()+r*Math.sin(a)),z=MathHelper.floor(m.getZ()+r*Math.cos(a));
   BlockPos probe=new BlockPos(x,m.getBlockY(),z);if(!m.getWorld().isChunkLoaded(probe))continue;
   for(int dy:new int[]{0,1,-1,2,-2,3,-3,4,-4}){
    BlockPos pos=probe.up(dy);Vec3d dest=Vec3d.ofBottomCenter(pos);Box b=p.getBoundingBox().offset(dest.subtract(p.getPos()));
    if(!m.getWorld().getWorldBorder().contains(b)||!m.getWorld().getFluidState(pos).isEmpty()||!m.getWorld().getFluidState(pos.down()).isEmpty()||!m.getWorld().getBlockState(pos.down()).isSolidBlock(m.getWorld(),pos.down()))continue;
    if(m.getWorld().isSpaceEmpty(p,b)&&m.getWorld().getOtherEntities(p,b,e->e instanceof LivingEntity&&e!=m&&e.isAlive()).isEmpty())return dest;
   }
  }return null;
 }
}''')
edit('MechEntity.java','boolean orbitCorrected250,orbitPrepared2614;','boolean orbitCorrected250,orbitPrepared2614;java.util.UUID lift2619;')
edit('MechEntity.java','access267.tick(w);','access267.tick(w);Access2619.lift(this,w);Access2619.tick(this,w);')
edit('ControlPanelServer.java','if(Board2616.execute(p,a))return;','if(Access2619.execute(p,a)||Board2616.execute(p,a))return;')
edit('ControlPanelScreen.java','if(tab==0&&!mounted())e.add(entry("Board walker (within 11m)","set_board","",this::human));','''if(tab==0&&!mounted()){e.add(entry("Board walker (within 11m)","set_board","",this::human));e.add(entry("Boarding lift (at ramp foot)","set_lift","",this::human));}if(tab==0&&mounted()){e.add(entry("Boarding lift (at ramp foot)","set_lift","",()->true));e.add(entry("Safe emergency exit","set_exit_safe","",()->true));}''')
# While a lift is moving the passenger remains in the original bounded cabin
# coordinate protocol. Manual walking resumes after the lift stops.
edit('Cabin254.java','void move(ServerPlayerEntity p,int mask){','void move(ServerPlayerEntity p,int mask){if(p.getUuid().equals(m.lift2619))return;')
# Local interior positions may be outside the compact shell by design;
# never use exterior colliders as passenger walking obstructions.
edit('HullProxy268.java','e!=m&&!(e instanceof HullProxy268)','e!=m&&!(e instanceof HullProxy268)')
# Joint-sampled collision geometry shares the renderer's solved leg pose.
# Two beam spans, each represented by three narrow collision samples.
(root/'LegPose2619.java').write_text('''package dev.arachnid;
import net.minecraft.util.math.*;
final class LegPose2619 {
 static Vec3d[] pose(MechEntity m,int i){
  int side=i%2==0?-1:1,row=i/2;
  Vec3d foot=m.getWorld().isClient?WalkerMotion250.footView(m,i):m.motion250.lastLocal[i];
  if(foot==null)foot=new Vec3d(side*3.10,0,(row-1)*1.77);
  Vec3d hip=new Vec3d(side*.82,1.44,(row-1)*.98);
  double[] k=LegMath.knee(hip.x,hip.y,hip.z,foot.x,foot.y,foot.z,1.65,1.85,side);
  return new Vec3d[]{hip,new Vec3d(k[0],k[1],k[2]),foot};
 }
 static Box collision(MechEntity m,int i,int segment){
  Vec3d[] q=pose(m,i);int span=segment/3;double t=(segment%3+.5)/3d;
  Vec3d pos=q[span].lerp(q[span+1],t).multiply(1.5).rotateY((float)Math.toRadians(180-m.getYaw())).add(m.getPos());
  double r=span==0?.23:.20;return new Box(pos.x-r,pos.y-r,pos.z-r,pos.x+r,pos.y+r,pos.z+r);
 }
}''')
# Keep compact shell colliders, add 36 bounded moving samples to cover legs.
edit('HullProxy268.java','static final int COUNT=Hull267.SECTIONS.length*2;','static final int HULL_COUNT=Hull267.SECTIONS.length*2,COUNT=HULL_COUNT+36;')
edit('HullProxy268.java','static Box shape(MechEntity m,int index){','static Box shape(MechEntity m,int index){if(index>=HULL_COUNT)return LegPose2619.collision(m,(index-HULL_COUNT)/6,(index-HULL_COUNT)%6);')
edit('HullProxy268.java','if(index/2==Hull267.DOOR)','if(index>=HULL_COUNT)return HullPhysics268.intact(m,(index-HULL_COUNT)/6);if(index/2==Hull267.DOOR)')
# Don't use terrain support as an entity-interaction barrier; no extra broad
# collision envelope. Fix foot contact updates on sectional support.
p=root/'WalkerMotion250.java';s=p.read_text();s=s.replace('mech.isOnGround()','Board2616.grounded(mech)');p.write_text(s)
# Additional geometry on original limbs; shared leg pose used by renderer and
# collision. Preserve visible foot articulation and power state.
p=root/'MechRenderer.java';s=p.read_text()
s=s.replace('Vec3d hip=new Vec3d(side*.82,1.44+average+side*roll,(row-1)*.98);','Vec3d hip=LegPose2619.pose(p,i)[0];')
assert 'Vec3d hip=' in s
s=s.replace('MechDetail.leg(m,b,light,hip,knee,foot,side,row,(p.legView()&(1<<i))!=0);','MechDetail.leg(m,b,light,hip,knee,foot,side,row,(p.legView()&(1<<i))!=0);SETUpgradeVisual2619.leg(m,b,light,hip,knee,foot,side);')
# Retract the main cannon into the top housing while shut down; the existing
# server weapon interlock prevents firing when offline.
s=s.replace('m.translate(0,3.16,0);m.translate(0,2.25,0);','m.translate(0,3.16-.82*(1-pose.power),0);m.translate(0,2.25,0);')
s=s.replace('m.translate(0,-2.625,.5+pose.recoil+.30f*(1-pose.power));','m.translate(0,-2.625,.5+pose.recoil+1.40f*(1-pose.power));')
s=s.replace('SETVisual2616.draw(p,m,consumers,light);','SETVisual2616.draw(p,m,consumers,light);SETUpgradeVisual2619.exterior(p,m,consumers,light);')
p.write_text(s)
(root/'SETUpgradeVisual2619.java').write_text('''package dev.arachnid;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.client.render.model.json.ModelTransformationMode;
import net.minecraft.item.*;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.*;
final class SETUpgradeVisual2619 {
 static final Identifier WHITE=new Identifier("arachnid_companion","textures/white.png");
 static final Identifier WEAR=PilotMod.id("textures/entity/set_wear.png");
 static void box(MatrixStack m,VertexConsumer b,int l,int c,double x,double y,double z,double X,double Y,double Z){SETVisual2616.box(m,b,l,c,x,y,z,X,Y,Z);}
 static void leg(MatrixStack m,VertexConsumer b,int l,Vec3d hip,Vec3d knee,Vec3d foot,int side){
  Vec3d a=hip.add(side*.17,-.18,-.15),z=knee.add(side*.17,-.18,-.15);
  MechDetail.rod(m,b,l,0x252b29,a,z,.044);
  MechDetail.rod(m,b,l,0xb8c2ba,a,a.lerp(z,.55),.065);
  MechDetail.rod(m,b,l,0xdaa84c,a.lerp(z,.51),a.lerp(z,.62),.072);
  Vec3d last=knee.add(side*.16,-.12,.14);
  for(int j=1;j<=5;j++){double t=j/5d;Vec3d next=knee.lerp(foot,t).add(side*.16,-.12+.10*Math.sin(Math.PI*t),.14+.08*Math.sin(Math.PI*t));MechDetail.rod(m,b,l,0x252a28,last,next,.035);last=next;}
 }
 static void exterior(MechEntity p,MatrixStack m,VertexConsumerProvider c,int l){
  VertexConsumer b=c.getBuffer(RenderLayer.getEntitySolid(WHITE));
  // Bevelled armour corners and maintenance fasteners, on both shoulders.
  for(int side:new int[]{-1,1})for(int i=0;i<5;i++){double z=-.9+i*1.12;double x=side*2.79;
   m.push();m.translate(x,3.37,z);m.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(side*22.5f));box(m,b,l,0x475344,-.06,-.055,-.14,.06,.055,.14);m.pop();
   box(m,b,l,0xa0a78e,x-.025,3.43,z-.025,x+.025,3.48,z+.025);
  }
  double f=p.oxygenView256().getInt("AirlockDoor257")/10d;
  // Sliding locking pins follow the existing animated door opening.
  for(double z:new double[]{1.35,2.13}){box(m,b,l,0x2d3734,2.89,1.53,z-.045,2.97,2.82,z+.045);
   for(double y:new double[]{1.72,2.54})box(m,b,l,0xb5c0b5,2.94,y,z-.055,3.00-.03*f,y+.09,z+.055);}
  // Lift platform rides along the deployed ramp, driven by cabin walk position.
  double ramp=p.oxygenView256().getInt("Ramp257")/10d;
  if(ramp>.98){double x=p.oxygenView256().getDouble("Lift2619");if(x<3.55||x>6.15)x=6.15;double y=AccessRules267.floor(x);
   box(m,b,l,0x66736c,x-.28,y-.03,1.36,x+.28,y+.035,2.12);
   for(double z:new double[]{1.36,2.10}){box(m,b,l,0x9ea992,x-.25,y,z,x-.19,y+.52,z+.045);box(m,b,l,0x9ea992,x+.19,y,z,x+.25,y+.52,z+.045);}
  }
  // Damage and abrasion overlay, intensity follows actual hull health.
  if(p.getHealth()<p.getMaxHealth()*.96f){
   VertexConsumer wear=c.getBuffer(RenderLayer.getEntityCutoutNoCull(WEAR));
   int count=Math.min(8,Math.max(1,(int)((1-p.getHealth()/p.getMaxHealth())*10)));
   for(int i=0;i<count;i++){double z=-.65+i*.39;SETVisual2616.quad(m,wear,l,new Vec3d(-2.947,2.68,z+.33),new Vec3d(-2.947,2.68,z),new Vec3d(-2.947,1.91,z),new Vec3d(-2.947,1.91,z+.33));}
  }
 }
 static void locker(MechEntity p,MatrixStack m,VertexConsumerProvider c,int l){
  int bits=p.oxygenView256().getInt("GearDisplay2619");
  Item[] items={PilotGear2613.HELMET,PilotGear2613.CHEST,PilotGear2613.LEGS,PilotGear2613.BOOTS,PilotAbilities.SIDEARM};
  var mc=MinecraftClient.getInstance();for(int i=0;i<items.length;i++)if((bits&(1<<i))!=0){
   m.push();m.translate(2.30,4.12+(i%2)*.45,3.28+(i/2)*.40);m.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(90));m.scale(.31f,.31f,.31f);
   mc.getItemRenderer().renderItem(new ItemStack(items[i]),ModelTransformationMode.FIXED,l,OverlayTexture.DEFAULT_UV,m,c,p.getWorld(),i);m.pop();
  }
 }
}''')
# Equipment display state is based on actual cargo contents (no ghost items).
edit('Systems257.java','m.access267.snapshot(n);','''m.access267.snapshot(n);
  int gear=0;net.minecraft.item.Item[] display={PilotGear2613.HELMET,PilotGear2613.CHEST,PilotGear2613.LEGS,PilotGear2613.BOOTS,PilotAbilities.SIDEARM};
  for(int i=0;i<m.cargo.size();i++)for(int j=0;j<display.length;j++)if(m.cargo.getStack(i).isOf(display[j]))gear|=1<<j;
  n.putInt("GearDisplay2619",gear);double[] lift=m.lift2619==null?null:m.cabin254.walkers.get(m.lift2619);n.putDouble("Lift2619",lift==null?6.15:lift[0]);''')
edit('CabinVisual254.java','InteriorLight268.component(p,m,b,l);','InteriorLight268.component(p,m,b,l);SETUpgradeVisual2619.locker(p,m,consumers,l);b=consumers.getBuffer(RenderLayer.getEntitySolid(tex));')
# Landing effects only after the existing validated grading transaction.
edit('LandingPad2614.java','w.spawnParticles(ParticleTypes.CLOUD,m.getX(),floor+.35,m.getZ(),100,5,.25,5,.07);','''w.spawnParticles(ParticleTypes.CLOUD,m.getX(),floor+.35,m.getZ(),100,5,.25,5,.07);
   for(int i=-8;i<=8;i+=2){w.spawnParticles(ParticleTypes.CLOUD,m.getX()+i,floor+.12,m.getZ()-8,4,.25,.12,.25,.025);w.spawnParticles(ParticleTypes.CLOUD,m.getX()+i,floor+.12,m.getZ()+8,4,.25,.12,.25,.025);}''')
# Carrier departs visibly after a successful delivery; never becomes a second
# payload or inventory. A bounded, non-collidable, persistent departure phase.
edit('ServicePod.java','static final int CARRIER=0,SUPPLY=1,EVAC=2;','static final int CARRIER=0,SUPPLY=1,EVAC=2,RETURN=3;int departTicks;')
edit('ServicePod.java','n.putBoolean("Claimed",claimed);','n.putBoolean("Claimed",claimed);n.putInt("Depart2619",departTicks);')
edit('ServicePod.java','kind(MathHelper.clamp(n.getInt("Kind"),0,2));','kind(MathHelper.clamp(n.getInt("Kind"),0,3));departTicks=MathHelper.clamp(n.getInt("Depart2619"),0,120);')
edit('ServicePod.java','return kind()!=CARRIER&&opening()==40&&!claimed;','return kind()!=CARRIER&&kind()!=RETURN&&opening()==40&&!claimed;')
edit('ServicePod.java','return kind()!=CARRIER&&!claimed;','return kind()!=CARRIER&&kind()!=RETURN&&!claimed;')
edit('ServicePod.java','static void cleanup(MechEntity m){','''static void depart(MechEntity m){
  if(m.getWorld() instanceof ServerWorld w&&m.pod249!=null&&w.getEntity(m.pod249) instanceof ServicePod pod&&m.getUuid().equals(pod.walker)){
   pod.kind(RETURN);pod.walker=null;pod.departTicks=0;pod.dataTracker.set(OPEN,40);
  }
  m.pod249=null;m.podView249(-1);
 }
 static void cleanup(MechEntity m){''')
edit('ServicePod.java','if(pilot==null||claimed||!Double.isFinite(ground)){discard();return;}','''if(kind()==RETURN){
   if(++departTicks>100||getY()+14>=w.getTopY()){discard();return;}
   dataTracker.set(OPEN,Math.max(0,40-departTicks*2));
   if(departTicks<20)return;
   Vec3d next=getPos().add(0,.25+Math.min(1.1,(departTicks-20)*.035),0);
   if(!w.isChunkLoaded(BlockPos.ofFloored(next))||!Repair263.safeBoxForPod(w,this,new Box(next.x-8,next.y+2,next.z-8,next.x+8,next.y+12,next.z+8))){discard();return;}
   setPosition(next.x,next.y,next.z);w.spawnParticles(ParticleTypes.FLAME,getX(),getY(),getZ(),8,2,.10,2,.03);return;
  }
  if(pilot==null||claimed||!Double.isFinite(ground)){discard();return;}''')
# Use block-only shape query, so the departing empty carrier can rise around
# the delivered walker without entity collisions or terrain damage.
p=root/'ServicePod.java';s=p.read_text().replace('!Repair263.safeBoxForPod(w,this,new Box(next.x-8,next.y+2,next.z-8,next.x+8,next.y+12,next.z+8))','w.getBlockCollisions(this,new Box(next.x-8,next.y+2,next.z-8,next.x+8,next.y+12,next.z+8)).iterator().hasNext()');s=s.replace('if(getWorld().isClient)return kind()!=CARRIER?ActionResult.SUCCESS:ActionResult.PASS;','if(kind()==RETURN)return ActionResult.PASS;if(getWorld().isClient)return kind()!=CARRIER?ActionResult.SUCCESS:ActionResult.PASS;');p.write_text(s)
edit('OrbitalDrop.java','ServicePod.cleanup(m);e.pilotData.remove("FreeDrop2611");','ServicePod.depart(m);e.pilotData.remove("FreeDrop2611");')
p=root/'ServicePodRenderer.java';s=p.read_text().replace('if(p.kind()!=ServicePod.CARRIER)','if(p.kind()!=ServicePod.CARRIER&&p.kind()!=ServicePod.RETURN)');p.write_text(s)
# A real landing-zone outline, using particles at the already accepted target
# while the carrier is descending. No changes to the landing transaction.
p=root/'OrbitalDrop.java';s=p.read_text();i=s.index('Vec3d next=m.getPos().add(0,-step,0);');s=s[:i]+'''if(m.age%10==0)for(int i=-8;i<=8;i+=2){
   w.spawnParticles(net.minecraft.particle.ParticleTypes.END_ROD,m.getX()+i,m.orbitGround+.12,m.getZ()-8,1,0,0,0,0);
   w.spawnParticles(net.minecraft.particle.ParticleTypes.END_ROD,m.getX()+i,m.orbitGround+.12,m.getZ()+8,1,0,0,0,0);
   w.spawnParticles(net.minecraft.particle.ParticleTypes.END_ROD,m.getX()-8,m.orbitGround+.12,m.getZ()+i,1,0,0,0,0);
   w.spawnParticles(net.minecraft.particle.ParticleTypes.END_ROD,m.getX()+8,m.orbitGround+.12,m.getZ()+i,1,0,0,0,0);
  }
  '''+s[i:];p.write_text(s)
# Sidearm: real shot feedback, tied to server-authoritative successful shot.
edit('PilotAbilities.java','cd(p,"sideCd",20);','''cd(p,"sideCd",20);p.getItemCooldownManager().set(SIDEARM,20);p.swingHand(Hand.MAIN_HAND,true);
  Vec3d start=p.getEyePos(),end=e.getEyePos();for(int i=1;i<=12;i++){Vec3d q=start.lerp(end,i/12d);p.getServerWorld().spawnParticles(ParticleTypes.FLAME,q.x,q.y,q.z,1,0,0,0,0);}
  p.playSound(net.minecraft.sound.SoundEvents.BLOCK_RESPAWN_ANCHOR_CHARGE,.55f,1.8f);''')
# Client helmet HUD and boarding entrance fade. Avoid any changes to cabin
# positions, cockpit controls, world view or interior dimension.
(root/'PilotVisual2619.java').write_text('''package dev.arachnid;
import net.fabricmc.fabric.api.client.rendering.v1.HudRenderCallback;
import net.minecraft.client.MinecraftClient;
import net.minecraft.entity.EquipmentSlot;
import net.minecraft.entity.effect.StatusEffects;
final class PilotVisual2619 {
 static boolean mounted;static int ticks;
 static void register(){
  net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents.END_CLIENT_TICK.register(c->{
   boolean now=c.player!=null&&c.player.getVehicle() instanceof MechEntity;
   if(now!=mounted){mounted=now;ticks=now?12:0;}else if(ticks>0)ticks--;
  });
  HudRenderCallback.EVENT.register((d,delta)->{
   var c=MinecraftClient.getInstance();if(c.player==null||c.options.hudHidden||c.currentScreen!=null)return;
   int w=c.getWindow().getScaledWidth(),h=c.getWindow().getScaledHeight();
   if(ticks>0){int alpha=Math.min(100,ticks*9);d.fill(0,0,w,h,(alpha<<24)|0x143329);}
   if(!c.player.getEquippedStack(EquipmentSlot.HEAD).isOf(PilotGear2613.HELMET))return;
   int col=0xff88cfbc;d.drawTextWithShadow(c.textRenderer,"SET // PILOT VISOR",8,h-52,col);
   d.drawTextWithShadow(c.textRenderer,c.player.hasStatusEffect(StatusEffects.NIGHT_VISION)?"NV ACTIVE":"NV STANDBY",8,h-41,col);
   d.fill(w/2-12,h/2-10,w/2-7,h/2-9,0x8890ddc0);d.fill(w/2+7,h/2-10,w/2+12,h/2-9,0x8890ddc0);
  });
 }
}''')
edit('PilotClient.java','WalkerClient.register();','WalkerClient.register();PilotVisual2619.register();')
# PNG texture with transparent abrasion marks; mapped only to damage overlay.
p=[]
for y in range(32):
 row=[]
 for x in range(32):
  a=(x*19+y*31+x*y*3)%97
  row.append((177,180,165,200) if (x-y)%13==0 and a<65 else (51,47,35,130) if a<8 else (0,0,0,0))
 p.append(row)
def png(path,p):
 def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
 raw=b''.join(b'\0'+b''.join(bytes(c) for c in row) for row in p)
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',len(p[0]),len(p),8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
png(Path('src/main/resources/assets/arachnid_pilot/textures/entity/set_wear.png'),p)
# Regression coverage for additional colliders, lift range and carrier safety.
edit('PhysicsSmoke268.java','HullProxy268.update(m,w);visitor.discard();','''HullProxy268.update(m,w);visitor.discard();
  check(HullProxy268.COUNT==HullProxy268.HULL_COUNT+36,"six articulated leg samples");
  Box sample=HullProxy268.shape(m,HullProxy268.HULL_COUNT);
  check(sample.maxX-sample.minX<.6&&sample.maxY-sample.minY<.6,"bounded limb sample");
  m.s.parts[3]=0;check(!HullProxy268.enabled(m,HullProxy268.HULL_COUNT),"broken leg removes collision");m.s.parts[3]=100;
  var carrier=PilotMod.SERVICE_POD.create(w);check(carrier!=null,"reusable carrier constructor");carrier.kind(ServicePod.RETURN);check(!carrier.isCollidable()&&!carrier.canHit(),"departing carrier no physical obstruction");carrier.discard();''')

# Real wearable armour models and articulated visor, using the Fabric client hook.
(root/'PilotArmor2619.java').write_text('''package dev.arachnid;
import net.fabricmc.fabric.api.client.rendering.v1.ArmorRenderer;
import net.minecraft.client.model.*;
import net.minecraft.client.render.*;
import net.minecraft.client.render.entity.model.BipedEntityModel;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.entity.EquipmentSlot;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.item.ItemStack;
import net.minecraft.util.Identifier;
final class PilotArmor2619 implements ArmorRenderer{
 BipedEntityModel<LivingEntity> model;
 static void register(){ArmorRenderer.register(new PilotArmor2619(),PilotGear2613.HELMET,PilotGear2613.CHEST,PilotGear2613.LEGS,PilotGear2613.BOOTS);}
 static void part(ModelPartData r,String p,String n,int u,int v,float x,float y,float z,float w,float h,float d){
  r.getChild(p).addChild(n,ModelPartBuilder.create().uv(u,v).cuboid(x,y,z,w,h,d),ModelTransform.NONE);
 }
 static BipedEntityModel<LivingEntity> make(){
  ModelData data=BipedEntityModel.getModelData(new Dilation(.4f),0);ModelPartData r=data.getRoot();
  part(r,"head","rim",32,0,-4.5f,-8.8f,-4.4f,9,1.2f,8.8f);
  part(r,"head","goggles",32,12,-4.2f,-5.7f,-5.1f,8.4f,2.8f,1.2f);
  part(r,"head","lens_l",32,22,-3.7f,-5.3f,-5.5f,3.1f,2,.6f);
  part(r,"head","lens_r",32,22,.6f,-5.3f,-5.5f,3.1f,2,.6f);
  part(r,"body","pack",32,0,-3,1.2f,2.1f,6,7,2);
  part(r,"body","plate",32,12,-3.6f,1,-3,7.2f,5,1);
  part(r,"right_arm","shoulder",32,0,-4.2f,-2.5f,-2.6f,5.5f,2.8f,5.2f);
  part(r,"left_arm","shoulder",32,0,-1.3f,-2.5f,-2.6f,5.5f,2.8f,5.2f);
  for(String p:new String[]{"right_leg","left_leg"}){
   part(r,p,"knee",32,12,-2.15f,5,-2.8f,4.3f,3,1);
   part(r,p,"toe",32,0,-2.3f,9.2f,-3,4.6f,2.7f,5.3f);
  }return new BipedEntityModel<>(TexturedModelData.of(data,64,32).createModel());
 }
 @Override public void render(MatrixStack m,VertexConsumerProvider c,ItemStack stack,LivingEntity e,EquipmentSlot slot,int light,BipedEntityModel<LivingEntity> context){
  if(model==null)model=make();context.copyBipedStateTo(model);model.setVisible(false);
  model.head.visible=slot==EquipmentSlot.HEAD;model.hat.visible=false;
  model.body.visible=slot==EquipmentSlot.CHEST||slot==EquipmentSlot.LEGS;
  model.leftArm.visible=model.rightArm.visible=slot==EquipmentSlot.CHEST;
  model.leftLeg.visible=model.rightLeg.visible=slot==EquipmentSlot.LEGS||slot==EquipmentSlot.FEET;
  model.body.getChild("pack").visible=model.body.getChild("plate").visible=slot==EquipmentSlot.CHEST;
  for(ModelPart p:new ModelPart[]{model.leftLeg,model.rightLeg}){p.getChild("knee").visible=slot==EquipmentSlot.LEGS;p.getChild("toe").visible=slot==EquipmentSlot.FEET;}
  for(String n:new String[]{"goggles","lens_l","lens_r"})model.head.getChild(n).pivotY=e.hasStatusEffect(StatusEffects.NIGHT_VISION)?0:-2.2f;
  ArmorRenderer.renderPart(m,c,light,stack,model,new Identifier("arachnid_pilot","textures/models/armor/set_worn_"+(slot==EquipmentSlot.LEGS?2:1)+".png"));
 }
}''')
edit('PilotClient.java','PilotVisual2619.register();','PilotVisual2619.register();PilotArmor2619.register();')
armor=Path('src/main/resources/assets/arachnid_pilot/textures/models/armor');armor.mkdir(parents=True,exist_ok=True)
for layer in (1,2):
 pixels=[[(0,0,0,0) for _ in range(64)] for _ in range(32)]
 def fill(x,y,X,Y,c):
  for yy in range(y,Y):
   for xx in range(x,X):pixels[yy][xx]=c
 green=(76,100,80,255);graph=(48,57,61,255);steel=(120,139,137,255);cyan=(63,199,222,255)
 fill(0,0,32,16,green);fill(0,16,16,32,graph);fill(16,16,40,32,green);fill(40,16,56,32,green)
 fill(8,8,16,16,graph);fill(20,20,28,32,graph);fill(21,21,23,28,steel);fill(25,21,27,28,steel)
 fill(20,29,28,31,(170,131,63,255));fill(0,28,16,32,graph);fill(4,22,8,25,steel)
 fill(32,0,64,12,steel);fill(32,12,64,22,graph);fill(32,22,46,27,cyan)
 png(armor/('set_worn_'+str(layer)+'.png'),pixels)
# A visible grading phase before the actual protected terrain transaction.
edit('MechEntity.java','java.util.UUID lift2619;','java.util.UUID lift2619;int orbitGradeTicks2619;')
p=root/'OrbitalDrop.java';s=p.read_text().replace('m.orbitPrepared2614=false;','m.orbitPrepared2614=false;m.orbitGradeTicks2619=0;')
a=s.index('if((gap<=8&&!LandingPad2614.prepare(m,w))')
s=s[:a]+'''if(gap<=8&&!m.orbitPrepared2614&&m.orbitGradeTicks2619++<20){m.sync();return true;}
   '''+s[a:];p.write_text(s)
p=root/'ServicePodRenderer.java';s=p.read_text();a=s.index('m.push();')
s=s[:a]+'''if(p.kind()==ServicePod.CARRIER&&p.opening()==0){
   int y=p.getWorld().getTopY(net.minecraft.world.Heightmap.Type.MOTION_BLOCKING_NO_LEAVES,p.getBlockX(),p.getBlockZ());
   if(p.getY()-y<12){var b=consumers.getBuffer(net.minecraft.client.render.RenderLayer.getEntitySolid(WHITE));double swing=Math.sin((p.age+delta)*.18)*1.5;
    for(int side:new int[]{-1,1}){double x=side*6.4;var a1=new net.minecraft.util.math.Vec3d(x,1,0);var end=new net.minecraft.util.math.Vec3d(x,-Math.max(0,p.getY()-y)+.3,swing);MechDetail.rod(m,b,light,0x8c9389,a1,end,.20);SETVisual2616.box(m,b,light,0xd8a14d,end.x-.5,end.y-.15,end.z-1.1,end.x+.5,end.y+.20,end.z+1.1);}
   }
  }
  '''+s[a:];p.write_text(s)
# Recoil/reload pose uses the existing 20-tick server-confirmed cooldown.
p=root/'PilotVisual2619.java';s=p.read_text().replace('final class PilotVisual2619','public final class PilotVisual2619').replace('static boolean mounted;','public static boolean sidearm(net.minecraft.item.ItemStack stack){return stack.isOf(PilotAbilities.SIDEARM);}static boolean mounted;');p.write_text(s)
(root/'mixin/Sidearm2619.java').write_text('''package dev.arachnid.mixin;
import dev.arachnid.PilotVisual2619;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.render.item.HeldItemRenderer;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.item.ItemStack;
import net.minecraft.util.Hand;
import net.minecraft.util.math.RotationAxis;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(HeldItemRenderer.class)
public abstract class Sidearm2619 {
 @Inject(method="renderFirstPersonItem",at=@At("HEAD"))
 private void set$recoil(AbstractClientPlayerEntity p,float tick,float pitch,Hand hand,float swing,ItemStack stack,float equip,MatrixStack m,VertexConsumerProvider v,int light,CallbackInfo ci){
  if(!PilotVisual2619.sidearm(stack))return;
  m.push();float cd=p.getItemCooldownManager().getCooldownProgress(stack.getItem(),tick);
  if(cd>.80f){float k=(cd-.80f)*5;m.translate(0,0,.16*k);m.multiply(RotationAxis.POSITIVE_X.rotationDegrees(-14*k));}
  else if(cd>0){float k=(float)Math.sin(Math.PI*cd/.8);m.translate(0,-.12*k,.04*k);m.multiply(RotationAxis.POSITIVE_Z.rotationDegrees(18*k));}
 }
 @Inject(method="renderFirstPersonItem",at=@At("RETURN"))
 private void set$end(AbstractClientPlayerEntity p,float tick,float pitch,Hand hand,float swing,ItemStack stack,float equip,MatrixStack m,VertexConsumerProvider v,int light,CallbackInfo ci){if(PilotVisual2619.sidearm(stack))m.pop();}
}''')
p=Path('src/main/resources/arachnid249.mixins.json');j=json.loads(p.read_text());j['client'].append('Sidearm2619');p.write_text(json.dumps(j,indent=2))
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.18-preview','2.6.19-preview'))
print('V2.6.19: ramp/lift, safe exit, sampled limbs, surface wear, locker display, visor HUD, orbital return and shot effects integrated.')
