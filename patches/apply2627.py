from pathlib import Path
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
(root/'InteriorAudit2627.java').write_text('''package dev.arachnid;
import java.util.*;
import net.minecraft.entity.*;
import net.minecraft.item.*;
import net.minecraft.nbt.*;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.util.math.Vec3d;
import net.minecraft.sound.SoundCategory;
import net.minecraft.network.packet.s2c.play.StopSoundS2CPacket;
final class InteriorAudit2627{
 static final Item[] AMMO={PilotMod.SHELL,PilotMod.ROUND,PilotMod.MISSILE,PilotMod.HE,PilotMod.INC,PilotMod.ART,PilotMod.PREC};
 static final int[] VARIANT={-1,-1,-1,1,2,4,5};
 final MechEntity m;
 int musicSlot=-1;net.minecraft.util.Identifier sound;final Set<UUID> listeners=new HashSet<>();
 InteriorAudit2627(MechEntity m){this.m=m;}
 static int units(int i){return i==1?16:1;}
 static int available(MechState s,int i){return i<0||i>=AMMO.length?0:i<3?s.reserve[i]/units(i):s.variants[VARIANT[i]];}
 static boolean remove(MechState s,int i){if(available(s,i)<1)return false;if(i<3)s.reserve[i]-=units(i);else s.variants[VARIANT[i]]--;return true;}
 void withdraw(ServerPlayerEntity p,int i){
  if(!m.interior2624.room(p,"EQUIPMENT ROOM")||!m.engineer(p)||i<0||i>=AMMO.length)return;
  if(available(m.s,i)<1){PilotMod.say(p,"No complete reserve item available.");return;}
  ItemStack item=new ItemStack(AMMO[i]);
  // Insertion and debit are on the same server thread; never debit on a full inventory.
  if(p.getInventory().insertStack(item)&&item.isEmpty()){remove(m.s,i);p.getInventory().markDirty();m.sync();m.life256.sync();}
  else PilotMod.say(p,"Inventory full.");
 }
 void music(ServerPlayerEntity p){
  if(!m.interior2624.room(p,"LIVING ROOM")||!m.interior2624.power())return;
  for(int i=1;i<=m.base259.equipment.size();i++){
   int idx=Math.floorMod(musicSlot+i,m.base259.equipment.size());ItemStack s=m.base259.equipment.getStack(idx);
   if(!(s.getItem() instanceof MusicDiscItem disc))continue;
   stop(p.getServerWorld());musicSlot=idx;sound=disc.getSound().getId();
   for(Entity e:m.getPassengerList())if(e instanceof ServerPlayerEntity crew&&m.interior2624.aboard(crew)){
    crew.playSound(disc.getSound(),.45f,1f);listeners.add(crew.getUuid());
   }
   PilotMod.say(p,"Playing "+s.getName().getString());return;
  }
  PilotMod.say(p,"Place a music disc in the equipment cabinet first.");
 }
 void stop(ServerWorld w){
  if(sound!=null)for(UUID id:listeners){var p=w.getServer().getPlayerManager().getPlayer(id);if(p!=null)p.networkHandler.sendPacket(new StopSoundS2CPacket(sound,null));}
  listeners.clear();sound=null;
 }
 void tick(ServerWorld w){
  if(m.age%20!=0)return;
  if(sound!=null){
   if(!Authority268.live(m)||!m.interior2624.power()||m.isRemoved()||m.frozen()||musicSlot<0||!(m.base259.equipment.getStack(musicSlot).getItem() instanceof MusicDiscItem d)||!d.getSound().getId().equals(sound)){stop(w);}
   else listeners.removeIf(id->{var p=w.getServer().getPlayerManager().getPlayer(id);if(p==null)return true;if(p.getVehicle()!=m){p.networkHandler.sendPacket(new StopSoundS2CPacket(sound,null));return true;}return false;});
  }
  if(!Authority268.live(m)||m.frozen()||!m.hasPassengers()||OrbitalDrop.active(m))return;
  for(int i=0;i<m.base259.seals.length&&i<RoomCamera2626.POINTS.length;i++){
   if(m.base259.seals[i]>=50&&m.base259.flood[i]<30)continue;
   Vec3d q=m.getPos().add(PassengerTurrets.worldVector(m,RoomCamera2626.point(i).add(0,-.35,0)));
   w.spawnParticles(m.base259.flood[i]>=30?ParticleTypes.FALLING_WATER:ParticleTypes.ELECTRIC_SPARK,q.x,q.y,q.z,2,.08,.12,.08,.01);
  }
 }
 void snapshot(NbtCompound n){
  NbtList slots=new NbtList();int used=0;
  for(int i=0;i<m.base259.equipment.size()&&used<12;i++){
   ItemStack s=m.base259.equipment.getStack(i);if(s.isEmpty())continue;
   NbtCompound tag=new NbtCompound();tag.putInt("Item",net.minecraft.registry.Registries.ITEM.getRawId(s.getItem()));tag.putInt("Count",s.getCount());slots.add(tag);used++;
  }
  n.put("Display2627",slots);
  int[] reserves=new int[AMMO.length];for(int i=0;i<reserves.length;i++)reserves[i]=available(m.s,i);n.putIntArray("ReserveItems2627",reserves);
  NbtList crew=new NbtList();
  for(Entity e:m.getPassengerList()){
   double[] a=Cabin254.pos(m,e);
   if(a==null){int slot=WalkerMotion250.slot(m,e);if(slot<0||slot>=CabinLayout254.ACCESS.length)continue;a=CabinLayout254.ACCESS[slot];}
   NbtCompound t=new NbtCompound();t.putInt("Id",e.getId());t.putDouble("X",a[0]);t.putDouble("Z",a[1]);crew.add(t);
  }
  n.put("CrewMap2627",crew);
  n.putInt("MusicSlot2627",sound==null?-1:musicSlot);
 }
 static boolean execute(ServerPlayerEntity p,String a,String arg){
  if(!a.startsWith("set27_"))return false;
  if(!(p.getVehicle() instanceof MechEntity m)||!m.interior2624.aboard(p))return true;
  var x=m.audit2627;
  switch(a){
   case "set27_ammo"->{try{x.withdraw(p,Integer.parseInt(arg));}catch(NumberFormatException ignored){}}
   case "set27_music"->x.music(p);
   case "set27_stop"->{if(m.interior2624.room(p,"LIVING ROOM"))x.stop(p.getServerWorld());}
   case "set27_repair"->SidearmService2627.repair(m.interior2624,p);
  }
  m.life256.sync();return true;
 }
}''')
(root/'SidearmService2627.java').write_text('''package dev.arachnid;
import net.minecraft.item.ItemStack;
import net.minecraft.server.network.ServerPlayerEntity;
final class SidearmService2627{
 static int wear(ItemStack s){return s.hasNbt()?Math.max(0,Math.min(100,s.getNbt().getInt("SETWear2627"))):0;}
 static boolean ready(ItemStack s){return !s.isEmpty()&&wear(s)<100;}
 static void shot(ItemStack s){s.getOrCreateNbt().putInt("SETWear2627",Math.min(100,wear(s)+1));}
 static void repair(Interior2624 x,ServerPlayerEntity p){
  if(!x.room(p,"EQUIPMENT ROOM")){PilotMod.say(p,"Use the equipment room service bench.");return;}
  ItemStack s=p.getMainHandStack();if(!s.isOf(PilotAbilities.SIDEARM)){PilotMod.say(p,"Hold the sidearm.");return;}
  int w=wear(s);if(w==0){PilotMod.say(p,"Sidearm has no wear.");return;}
  if(PilotMod.count(p,PilotMod.SPARE)<1||!x.pay(20)){PilotMod.say(p,"Requires one spare and 20 reactor energy.");return;}
  PilotMod.take(p,PilotMod.SPARE,1);s.getOrCreateNbt().putInt("SETWear2627",Math.max(0,w-50));p.getInventory().markDirty();PilotMod.say(p,"Sidearm serviced: "+wear(s)+"% wear.");
 }
}''')
edit('PilotAbilities.java','ItemStack weapon=SidearmService2626.weapon(p);','ItemStack weapon=SidearmService2626.weapon(p);if(!SidearmService2627.ready(weapon)){say(p,"Sidearm jammed: service it in the equipment room.");return;}')
edit('PilotAbilities.java','cd(p,"sideCd",SidearmService2626.cooldown(weapon));','SidearmService2627.shot(weapon);p.getInventory().markDirty();cd(p,"sideCd",SidearmService2626.cooldown(weapon));')
edit('MechEntity.java','final DeckLift2625 deckLift2625=new DeckLift2625(this);','final InteriorAudit2627 audit2627=new InteriorAudit2627(this);final DeckLift2625 deckLift2625=new DeckLift2625(this);')
edit('MechEntity.java','deckLift2625.tick(w);','deckLift2625.tick(w);audit2627.tick(w);')
edit('Systems257.java','m.deckLift2625.snapshot(n);','m.deckLift2625.snapshot(n);m.audit2627.snapshot(n);')
edit('ControlPanelServer.java','if(RoomCamera2626.execute(p,a,k)||','if(InteriorAudit2627.execute(p,a,k)||RoomCamera2626.execute(p,a,k)||')
# Keep all current server permissions; add a dedicated workbench client view.
p=root/'ControlPanelScreen.java';s=p.read_text()
s=s.replace('if(action.equals("set24_map")&&client!=null){','if(action.equals("set27_bench")&&client!=null){client.setScreen(new Bench2627(this));return;}if(action.equals("set24_map")&&client!=null){')
s=s.replace('e.add(entry("Upgrade held sidearm (equipment room)","set24_weapon","",this::mounted));','''e.add(entry("Sidearm service workbench","set27_bench","",this::mounted));
  e.add(entry("Upgrade held sidearm (equipment room)","set24_weapon","",this::mounted));
  String[] ammoNames={"shell","16-round bundle","missile","HE shell","incendiary shell","artillery shell","precision shell"};
  for(int i=0;i<ammoNames.length;i++)e.add(entry("Withdraw reserve "+ammoNames[i],"set27_ammo",Integer.toString(i),this::engineer));
  e.add(entry("Play next stored music disc","set27_music","",this::mounted));
  e.add(entry("Stop cabin music","set27_stop","",this::mounted));''')
p.write_text(s)
(root/'Bench2627.java').write_text('''package dev.arachnid;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.text.Text;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
final class Bench2627 extends Screen{
 final Screen parent;
 Bench2627(Screen parent){super(Text.literal("SET / Sidearm service workbench"));this.parent=parent;}
 void send(String a){if(!ClientPlayNetworking.canSend(ControlPanelServer.ACTION))return;var b=PacketByteBufs.create();b.writeString(a);b.writeString("");ClientPlayNetworking.send(ControlPanelServer.ACTION,b);}
 @Override protected void init(){int x=width/2-95,y=height/2;
  addDrawableChild(ButtonWidget.builder(Text.literal("Service: 1 spare + 20 energy"),b->send("set27_repair")).dimensions(x,y+22,190,20).build());
  addDrawableChild(ButtonWidget.builder(Text.literal("Upgrade held sidearm"),b->send("set24_weapon")).dimensions(x,y+46,190,20).build());
  addDrawableChild(ButtonWidget.builder(Text.literal("Back"),b->close()).dimensions(x,y+70,190,20).build());
 }
 @Override public void close(){client.setScreen(parent);}
 @Override public boolean shouldPause(){return false;}
 @Override public void render(DrawContext d,int mx,int my,float delta){
  d.fill(0,0,width,height,0xee182421);int x=width/2,y=height/2-78;
  d.drawCenteredTextWithShadow(textRenderer,"SIDEARM SERVICE WORKBENCH",x,y,0xffbce8d6);
  if(client!=null&&client.player!=null){var s=client.player.getMainHandStack();
   if(s.isOf(PilotAbilities.SIDEARM)){int l=SidearmService2626.level(s);d.drawItem(s,x-8,y+15);d.drawCenteredTextWithShadow(textRenderer,"Mk "+(l+1)+" | wear "+SidearmService2627.wear(s)+"%",x,y+37,0xffe4ead9);
    d.drawCenteredTextWithShadow(textRenderer,SidearmService2626.damage(s)+" HP | "+SidearmService2626.range(s)+" blocks | "+SidearmService2626.cooldown(s)+" ticks",x,y+49,0xffc9d9cd);
    d.drawCenteredTextWithShadow(textRenderer,l>=2?"Maximum upgrade":("Next: "+(l+1)+" spare + "+(40*(l+1))+" energy"),x,y+61,0xffe2c581);
   }else d.drawCenteredTextWithShadow(textRenderer,"Hold a sidearm in the equipment room",x,y+40,0xffe2c581);
  }
  super.render(d,mx,my,delta);
 }
}''')
# Map shows live crew and room status using existing synchronized compartment data.
p=root/'InteriorMap2626.java';s=p.read_text()
s=s.replace('if(selected>=0)d.drawTextWithShadow(textRenderer,"Selected: "+SHORT[selected],8,32,0xffd5e6c8);','''if(client!=null&&client.player!=null&&client.player.getVehicle() instanceof MechEntity m){
   var state=m.oxygenView256();int[] seals=state.getIntArray("Seals259"),floods=state.getIntArray("Floods259");
   for(int i=0;i<RoomCamera2626.POINTS.length&&i<seals.length&&i<floods.length;i++){
    double[] a=RoomCamera2626.POINTS[i];if((a[1]>3.30)!=upper)continue;
    if(seals[i]<100||floods[i]>0){int x=px(a[0]),y=py(a[2])+8;d.drawCenteredTextWithShadow(textRenderer,seals[i]+"% / "+floods[i]+"% water",x,y,seals[i]<50?0xffff786a:0xffe5bd76);}
   }
   var crew=state.getList("CrewMap2627",10);
   for(int i=0;i<crew.size();i++){var t=crew.getCompound(i);if(t.getInt("Id")==client.player.getId())continue;double z=t.getDouble("Z");if(Deck260.upper(z)!=upper)continue;int x=px(t.getDouble("X")),y=py(Deck260.physicalZ(z));d.fill(x-2,y-2,x+3,y+3,0xffefbc62);}
  }
  if(selected>=0)d.drawTextWithShadow(textRenderer,"Selected: "+SHORT[selected],8,32,0xffd5e6c8);''')
p.write_text(s)
# Real item displays read only bounded registry IDs/counts, not arbitrary
# inventory NBT. The stored items remain owned by the real cabinet inventory.
p=root/'InteriorVisual2624.java';s=p.read_text()
a=s.index('  // New visual cabinet')
s=s[:a]+'''  var shown=state.getList("Display2627",10);
  for(int i=0;i<Math.min(12,shown.size());i++){
   var tag=shown.getCompound(i);var item=net.minecraft.registry.Registries.ITEM.get(tag.getInt("Item"));
   if(item==null)continue;
   m.push();m.translate(2.17,3.46+(i/4)*.28,3.15+(i%4)*.30);
   m.multiply(net.minecraft.util.math.RotationAxis.POSITIVE_Y.rotationDegrees(90));m.scale(.20f,.20f,.20f);
   mc.getItemRenderer().renderItem(new net.minecraft.item.ItemStack(item),net.minecraft.client.render.model.json.ModelTransformationMode.FIXED,l,OverlayTexture.DEFAULT_UV,m,c,p.getWorld(),100+i);m.pop();
  }
  b=c.getBuffer(RenderLayer.getEntitySolid(PilotMod.id("textures/entity/set_interior2624.png")));
'''+s[a:];p.write_text(s)
# Two actual rider positions along the platform. Both must already stand
# on the docked platform; don't teleport remote passengers into the shaft.
p=root/'DeckLift2625.java';s=p.read_text()
s=s.replace('UUID rider;','final java.util.LinkedHashMap<UUID,Double> riders=new java.util.LinkedHashMap<>();')
s=s.replace('p.getUuid().equals(rider)&&moving()','riders.containsKey(p.getUuid())&&moving()')
s=s.replace('m.oxygenView256().getInt("DeckLiftRider2625")==p.getId()','java.util.Arrays.stream(m.oxygenView256().getIntArray("DeckLiftRiders2627")).anyMatch(id->id==p.getId())')
a=s.index('  for(Entity e:m.getPassengerList()){double[] pos=');b=s.index('  m.life256.sync();m.sync();',a)
s=s[:a]+'''  java.util.ArrayList<ServerPlayerEntity> group=new java.util.ArrayList<>();
  for(Entity e:m.getPassengerList()){
   double[] pos=Cabin254.pos(m,e);
   if(pos==null||!shaft(pos[0],pos[1]))continue;
   if(step!=here||!(e instanceof ServerPlayerEntity crew)||!Cabin254.valid(m,crew)||!m.base259.roomSafe(crew)||Bunk259.sleeping(m,crew)||Deck260.upper(pos[1])!=Deck260.upper(a[1])){PilotMod.say(p,"Lift platform occupied.");return;}
   group.add(crew);
  }
  if(step==here&&!group.contains(p))group.add(p);
  if(group.size()>2){PilotMod.say(p,"Lift capacity: two crew.");return;}
  if(!m.systems257.power(SystemsRules257.WORKSHOP)||m.s.energy<COST+100||!m.s.pay(COST)){PilotMod.say(p,"Lift requires workshop power and 12 reactor energy.");return;}
  riders.clear();
  if(step!=here){target=here;PilotMod.say(p,"Lift called to your deck.");}
  else{
   target=here==0?TRAVEL:0;
   for(int i=0;i<group.size();i++){var crew=group.get(i);double z=group.size()==1?Z:3.96+i*.44;riders.put(crew.getUuid(),z);m.cabin254.walkers.put(crew.getUuid(),new double[]{X,z+(here==TRAVEL?Deck260.OFFSET:0)});PilotMod.say(crew,"Lift travelling.");}
   m.cabin254.sync();
  }
'''+s[b:]
a=s.index('  if(rider!=null){');b=s.index('  m.life256.sync();',a)
s=s[:a]+'''  riders.keySet().removeIf(id->{var p=w.getServer().getPlayerManager().getPlayer(id);return p==null||!Cabin254.valid(m,p)||!Cabin254.walking(m,p);});
  step+=Integer.compare(target,step);
  if(!moving()){
   for(var e:riders.entrySet()){var p=w.getServer().getPlayerManager().getPlayer(e.getKey());if(p!=null&&Cabin254.valid(m,p)){m.cabin254.walkers.put(e.getKey(),new double[]{X,e.getValue()+(step==TRAVEL?Deck260.OFFSET:0)});PilotMod.say(p,"Lift arrived. Walk forward.");}}
   riders.clear();m.cabin254.sync();
  }
'''+s[b:]
s=s.replace('target=step;rider=null;','target=step;riders.clear();')
a=s.index('  int id=-1;');b=s.index('\n }',a)
s=s[:a]+'''  n.putIntArray("DeckLiftRiders2627",m.getPassengerList().stream().filter(this::riding).mapToInt(Entity::getId).toArray());'''+s[b:];p.write_text(s)
# Power-off and frozen transitions clear camera mode rather than leaving
# a crew member stuck in a displaced view.
edit('Interior2624.java','if(!Authority268.live(m)||m.frozen()||OrbitalDrop.active(m))return;','if(!power())m.systems257.camera.replaceAll((id,v)->v>=5?0:v);if(!Authority268.live(m)||m.frozen()||OrbitalDrop.active(m))return;')
# Regression checks: bundle conservation, separate ammo variants, full wear,
# and two-rider bookkeeping without any additional persistent inventory.
edit('PhysicsSmoke268.java','check(Board2616.grounded(m),"sectional foot support permits boarding");','''check(Board2616.grounded(m),"sectional foot support permits boarding");
  MechState ms=new MechState();ms.starter();int oldRounds=ms.reserve[1];
  check(InteriorAudit2627.available(ms,1)==oldRounds/16&&InteriorAudit2627.remove(ms,1)&&ms.reserve[1]==oldRounds-16,"withdraw exact MG bundle");
  ms.reserve[1]=15;check(!InteriorAudit2627.remove(ms,1)&&ms.reserve[1]==15,"no partial bundle duplication");
  ms.variants[1]=1;check(InteriorAudit2627.remove(ms,3)&&ms.variants[1]==0&&!InteriorAudit2627.remove(ms,3),"variant debit once");
  var worn=new net.minecraft.item.ItemStack(PilotAbilities.SIDEARM);for(int i=0;i<100;i++)SidearmService2627.shot(worn);
  check(!SidearmService2627.ready(worn)&&SidearmService2627.wear(worn)==100,"worn sidearm jams");
  check(m.deckLift2625.riders.isEmpty(),"no stale lift passengers");''')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.26-preview','2.6.27-preview'))
print('V2.6.27 cabin audit: removable reserves, equipment displays, music, live crew/damage map, sidearm wear/service, two-rider lift, local damage effects.')
