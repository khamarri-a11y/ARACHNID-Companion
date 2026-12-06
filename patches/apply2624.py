from pathlib import Path
import struct,zlib,random
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
# Automatic close defence must not depend on the main cannon's aim.
edit('AutoFire2623.java','if(!mounted&&m.s.charge<0)return Expansion.automatic(m,w,target);','''if(!mounted&&m.s.charge<0&&target.getEyePos().squaredDistanceTo(m.muzzle())>MechState.RANGE[6]*MechState.RANGE[6])return Expansion.automatic(m,w,target);''')
# Four simultaneous player battery connections; each battery is player-owned
# energy, not a second item inventory. Stop on disconnect, flood or loss of power.
p=root/'BatteryCharger2621.java';s=p.read_text().replace('UUID charging;','final java.util.LinkedHashSet<UUID> charging=new java.util.LinkedHashSet<>();')
s=s.replace('if(p.getUuid().equals(charging)){charging=null;','if(charging.remove(p.getUuid())){').replace('if(charging!=null){','if(charging.size()>=4){').replace('charging=p.getUuid();','charging.add(p.getUuid());')
a=s.index(' void tick(ServerWorld w)');b=s.index(' static boolean execute',a)
s=s[:a]+''' void tick(ServerWorld w){
  var it=charging.iterator();
  while(it.hasNext()){
   ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(it.next());
   if(p==null||!permitted(p)){it.remove();continue;}
   if(m.age%20!=0)continue;
   NbtCompound d=PilotAbilities.data(p);int old=Math.max(0,Math.min(CAP,d.getInt("battery24")));
   int n=amount(old,m.s.energy);
   if(n<=0||!m.s.pay(n)){it.remove();continue;}
   d.putInt("battery24",old+n);PilotAbilities.dirty(p);m.sync();
   if(old+n>=CAP){it.remove();PilotMod.say(p,"Portable battery fully charged (200/200).");}
  }
 }
 void snapshot(NbtCompound n){n.putBoolean("Charging2621",!charging.isEmpty());n.putInt("ChargePorts2624",charging.size());}
'''+s[b:];p.write_text(s)
# Server-authoritative room services. Reuse persistent stock, fridge and cargo
# rather than creating inventories outside the existing recovery transaction.
(root/'Interior2624.java').write_text('''package dev.arachnid;
import java.util.*;
import net.minecraft.entity.*;
import net.minecraft.entity.effect.*;
import net.minecraft.entity.EquipmentSlot;
import net.minecraft.item.*;
import net.minecraft.inventory.SimpleInventory;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.math.Vec3d;
final class Interior2624 {
 final MechEntity m;
 boolean autoRepair,hydroponics,delivery;
 int decor,cabinet,cabinetTarget;
 Interior2624(MechEntity m){this.m=m;}
 boolean aboard(ServerPlayerEntity p){return Authority268.live(m)&&Cabin254.valid(m,p)&&m.authorized(p)&&!m.frozen()&&!OrbitalDrop.active(m);}
 boolean room(ServerPlayerEntity p,String name){return aboard(p)&&Systems257.inRoom(m,p,name)&&m.base259.roomSafe(p);}
 boolean power(){return m.systems257.power(SystemsRules257.WORKSHOP)&&m.s.parts[0]>0&&m.s.shorted==0;}
 static int find(SimpleInventory inv,Item item){for(int i=0;i<inv.size();i++)if(inv.getStack(i).isOf(item))return i;return -1;}
 static boolean canSpend(double energy,int cost){return energy-cost>=100;}
 boolean pay(int n){return power()&&canSpend(m.s.energy,n)&&m.s.pay(n);}
 void tick(ServerWorld w){
  if(!Authority268.live(m)||m.frozen()||OrbitalDrop.active(m))return;
  if(cabinetTarget>0)cabinetTarget--;
  int old=cabinet;cabinet+=Integer.compare(cabinetTarget>0?10:0,cabinet);if(old!=cabinet)m.life256.sync();
  if(m.age%20!=0)return;
  if(power()){
   if(autoRepair&&Board2616.stationary(m)&&m.combatTicks<=0&&m.age%100==0){
    int part=m.s.weakest();int i=find(m.base259.equipment,PilotMod.SPARE);
    if(i>=0&&part>=0&&part<m.s.parts.length&&m.s.parts[part]<100&&pay(35)){m.base259.equipment.removeStack(i,1);m.s.parts[part]=100;m.sync();}
   }
   if(delivery){
    for(int i=0;i<m.workshop255.storage.size();i++){
     ItemStack s=m.workshop255.storage.getStack(i);if(s.isEmpty())continue;
     SimpleInventory dest=BaseServices259.ammo(s)?m.base259.magazine:s.isOf(PilotMod.SPARE)?m.base259.equipment:null;
     if(dest==null||!canSpend(m.s.energy,2))continue;
     ItemStack one=s.copy();one.setCount(1);
     if(dest.canInsert(one)&&pay(2)){ItemStack left=dest.addStack(one);if(left.isEmpty())m.workshop255.storage.removeStack(i,1);}
     break;
    }
   }
   if(hydroponics&&m.age%600==0&&m.base259.water>0&&m.base259.flood[7]<70){
    ItemStack output=new ItemStack(Items.CARROT,1);int seed=find(m.systems257.fridge,Items.CARROT);
    if(seed>=0&&m.systems257.fridge.canInsert(output)&&pay(30)){m.base259.water--;m.systems257.fridge.addStack(output);}
   }
  }
  for(Entity e:m.getPassengerList())if(e instanceof ServerPlayerEntity p&&aboard(p)){
   if(m.life256.wet&&!m.base259.roomSafe(p)&&p.getEquippedStack(EquipmentSlot.HEAD).isOf(PilotGear2613.HELMET)&&p.getAir()<60&&PilotMod.count(p,Expansion.OXYGEN)>0){
    PilotMod.take(p,Expansion.OXYGEN,1);p.addStatusEffect(new StatusEffectInstance(StatusEffects.WATER_BREATHING,200,0,false,false));p.setAir(300);
   }
   if(m.age%80==0&&m.s.energy>100)p.playSound(SoundEvents.BLOCK_BEACON_AMBIENT,.12f,.65f);
   if(m.age%40==0&&m.getHealth()<m.getMaxHealth()*.25f)p.playSound(SoundEvents.BLOCK_NOTE_BLOCK_PLING.value(),.28f,.6f);
  }
  if(m.age%40==0&&m.hasPassengers()&&m.s.failed()>0){Vec3d q=m.getPos().add(0,3,1);w.spawnParticles(ParticleTypes.SMOKE,q.x,q.y,q.z,2,.12,.12,.12,.01);}
 }
 void scan(ServerPlayerEntity p){
  StringBuilder s=new StringBuilder("Medical scan: "+Math.round(p.getHealth()*10)/10d+"/"+p.getMaxHealth()+" HP, air "+p.getAir()+". Effects: ");
  for(var e:p.getStatusEffects())s.append(e.getEffectType().getName().getString()).append(" (").append(e.getDuration()/20).append("s) ");
  PilotMod.say(p,s.toString());
 }
 void repairGear(ServerPlayerEntity p,boolean weapon){
  if(!room(p,"EQUIPMENT ROOM")){PilotMod.say(p,"Use the equipment room repair bench.");return;}
  ItemStack s=p.getMainHandStack();
  if(weapon?!s.isOf(PilotAbilities.SIDEARM):!(s.isOf(PilotGear2613.HELMET)||s.isOf(PilotGear2613.CHEST)||s.isOf(PilotGear2613.LEGS)||s.isOf(PilotGear2613.BOOTS))){PilotMod.say(p,"Hold the equipment to service.");return;}
  if(!s.isDamageable()||s.getDamage()==0){PilotMod.say(p,"This item has no durability damage.");return;}
  if(PilotMod.count(p,PilotMod.SPARE)<1||!pay(20)){PilotMod.say(p,"Requires one spare component and 20 reactor energy.");return;}
  PilotMod.take(p,PilotMod.SPARE,1);s.setDamage(Math.max(0,s.getDamage()-Math.max(1,s.getMaxDamage()/4)));PilotMod.say(p,"Equipment serviced.");m.sync();
 }
 void diagnostics(ServerPlayerEntity p){
  PilotMod.say(p,"Reactor "+(int)m.s.energy+"/"+m.s.capEnergy()+" | components "+java.util.Arrays.toString(m.s.parts)+"% | seals "+java.util.Arrays.toString(m.base259.seals)+"% | each component: 1 spare +35 energy.");
 }
 static boolean execute(ServerPlayerEntity p,String a){
  if(!a.startsWith("set24_"))return false;
  MechEntity m=ControlPanelServer.resolve(p);if(m==null||!m.interior2624.aboard(p))return true;
  Interior2624 x=m.interior2624;
  switch(a){
   case "set24_scan"->{if(x.room(p,"MEDICAL ROOM"))x.scan(p);else PilotMod.say(p,"Go to medical room.");}
   case "set24_armour"->x.repairGear(p,false);
   case "set24_weapon"->x.repairGear(p,true);
   case "set24_diagnostic"->x.diagnostics(p);
   case "set24_repair"->{if(m.engineer(p)&&x.room(p,"ENGINE ROOM")){x.autoRepair=!x.autoRepair;PilotMod.say(p,"Automatic component repair: "+x.autoRepair);}}
   case "set24_delivery"->{if(m.engineer(p)){x.delivery=!x.delivery;PilotMod.say(p,"Internal supply transfer: "+x.delivery);}}
   case "set24_food"->{if(x.room(p,"KITCHEN")&&m.engineer(p)){x.hydroponics=!x.hydroponics;PilotMod.say(p,"Food grower: "+x.hydroponics+" (carrot in fridge, water and reactor power).");}}
   case "set24_decor"->{if(m.isOwner(p)&&x.room(p,"LIVING ROOM")){x.decor=(x.decor+1)%4;PilotMod.say(p,"Interior accent palette "+(x.decor+1)+"/4");}}
   case "set24_cabinet"->{if(x.room(p,"EQUIPMENT ROOM")){x.cabinetTarget=100;m.base259.stock(p,false);}}
   case "set24_map"->PilotMod.say(p,"LOWER: cockpit > crew aisle > engine left / living right > crafting left / storage & medical right. Port stairs up. UPPER: kitchen / observation > crew berths / hangar > shower > equipment aft.");
   case "set24_entertain"->{if(x.room(p,"LIVING ROOM")){StringBuilder b=new StringBuilder("Collection: ");for(int i=0;i<m.base259.equipment.size();i++){ItemStack s=m.base259.equipment.getStack(i);if(s.getItem() instanceof MusicDiscItem||s.isOf(Items.FILLED_MAP)||s.isOf(Items.WRITTEN_BOOK)||s.isOf(Items.BOOK))b.append(s.getName().getString()).append(" x").append(s.getCount()).append("; ");}PilotMod.say(p,b.toString());}}
  }
  m.sync();m.life256.sync();return true;
 }
 void snapshot(NbtCompound n){n.putBoolean("AutoRepair2624",autoRepair);n.putBoolean("Hydro2624",hydroponics);n.putBoolean("Delivery2624",delivery);n.putInt("Decor2624",decor);n.putInt("Cabinet2624",cabinet);n.putIntArray("Magazine2624",new int[]{m.s.total(0),m.s.total(1),m.s.total(2)});}
 void read(NbtCompound n){autoRepair=n.getBoolean("AutoRepair2624");hydroponics=n.getBoolean("Hydro2624");delivery=n.getBoolean("Delivery2624");decor=Math.max(0,Math.min(3,n.getInt("Decor2624")));cabinet=0;cabinetTarget=0;}
}''')
# Oxygen item is registered under LifeSupport256, not a new battery or supply.
p=root/'Interior2624.java';s=p.read_text();oxygen=(root/'LifeSupport256.java').read_text()
import re
match=re.search(r'\b(?:static final|static)\s+Item\s+(\w+)\s*=\s*[^;\n]*oxygen_canister',oxygen)
if match:s=s.replace('Expansion.OXYGEN','LifeSupport256.'+match.group(1))
else:
 s=s.replace('Expansion.OXYGEN','net.minecraft.registry.Registries.ITEM.get(PilotMod.id("oxygen_canister"))')
p.write_text(s)
edit('MechEntity.java','final BatteryCharger2621 charger2621=new BatteryCharger2621(this);','final Interior2624 interior2624=new Interior2624(this);final BatteryCharger2621 charger2621=new BatteryCharger2621(this);')
edit('MechEntity.java','charger2621.tick(w);','charger2621.tick(w);interior2624.tick(w);')
edit('ControlPanelServer.java','if(BatteryCharger2621.execute(p,a)||','if(Interior2624.execute(p,a)||BatteryCharger2621.execute(p,a)||')
edit('Systems257.java','m.charger2621.snapshot(n);','m.charger2621.snapshot(n);m.interior2624.snapshot(n);')
edit('BaseServices259.java','void read(NbtCompound n){','void read(NbtCompound n){m.interior2624.read(n);')
edit('BaseServices259.java','void write(NbtCompound n){snapshot(n);','void write(NbtCompound n){snapshot(n);m.interior2624.snapshot(n);')
# Equipment room physical interaction opens existing cabinet, battery action
# remains an independent path. No extra dimension or changes to room boundaries.
edit('Cabin254.java','else BaseServices259.execute(p,"v259_equipment","");','else Interior2624.execute(p,"set24_cabinet");')
p=root/'ControlPanelScreen.java';s=p.read_text();a=s.index('if(tab==0&&mounted()){')
s=s[:a]+'''if(tab==0&&mounted()){
  e.add(entry("Interior map / room directions","set24_map","",this::mounted));
  e.add(entry("Medical scan (medical room)","set24_scan","",this::mounted));
  e.add(entry("Repair held pilot armour (equipment room)","set24_armour","",this::mounted));
  e.add(entry("Service held sidearm (equipment room)","set24_weapon","",this::mounted));
  e.add(entry("Maintenance diagnostics","set24_diagnostic","",this::mounted));
  e.add(entry("Toggle auto component repair (engine room)","set24_repair","",this::engineer));
  e.add(entry("Toggle internal supply delivery","set24_delivery","",this::engineer));
  e.add(entry("Toggle food grower (kitchen)","set24_food","",this::engineer));
  e.add(entry("Change interior accent (living room)","set24_decor","",this::owner));
  e.add(entry("Open equipment cabinet","set24_cabinet","",this::mounted));
  e.add(entry("Entertainment collection (living room)","set24_entertain","",this::mounted));
 }
 '''+s[a:];p.write_text(s)
# Dedicated interior material map. Use existing white glass resource for
# transparent panes to avoid patterned windows.
p=root/'CabinVisual254.java';s=p.read_text();a=s.index(' static void render(');s=s[:a]+s[a:].replace('VertexConsumer b=consumers.getBuffer(RenderLayer.getEntitySolid(tex));','VertexConsumer b=consumers.getBuffer(RenderLayer.getEntitySolid(PilotMod.id("textures/entity/set_interior2624.png")));',1)
s=s.replace('ClearGlass2623.observation(m,consumers,l);','ClearGlass2623.observation(m,consumers,l);InteriorVisual2624.draw(p,m,consumers,l);')
p.write_text(s)
(root/'InteriorVisual2624.java').write_text('''package dev.arachnid;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.Identifier;
final class InteriorVisual2624 {
 static void box(MatrixStack m,VertexConsumer b,int l,int c,double x,double y,double z,double X,double Y,double Z){CabinVisual254.box(m,b,l,c,x,y,z,X,Y,Z);}
 static void draw(MechEntity p,MatrixStack m,VertexConsumerProvider c,int l){
  var state=p.oxygenView256();
  VertexConsumer b=c.getBuffer(RenderLayer.getEntitySolid(PilotMod.id("textures/entity/set_interior2624.png")));
  int accent=new int[]{0x9aa67d,0x5a90ad,0xb89259,0x9e7772}[Math.max(0,Math.min(3,state.getInt("Decor2624")))];
  // Floor strips, deck-specific placards, ceiling wiring and safety rails.
  for(int i=0;i<10;i++){double z=-.82+i*.50;box(m,b,l,accent,-.48,1.451,z,-.43,1.462,z+.42);box(m,b,l,accent,.43,1.451,z,.48,1.462,z+.42);}
  for(double z:new double[]{.5,1.15,2.46,3.5,4.4})box(m,b,l,0x8d9e94,-.48,3.301,z,.48,3.313,z+.035);
  boolean emergency=p.getHealth()<p.getMaxHealth()*.25f;
  int lamp=emergency&&p.age%20<10?0xec5146:0xa3cfb2;
  for(double z:new double[]{-1.8,-.4,1.0,2.5,4.0})box(m,b,0xf000f0,lamp,-.12,3.01,z-.07,.12,3.035,z+.07);
  // Four distinct charging indicators on the existing charger console.
  int ports=state.getInt("ChargePorts2624");
  for(int i=0;i<4;i++){double x=1.04+i*.13;box(m,b,i<ports?0xf000f0:l,i<ports?0x76e4c1:0x4c5b56,x,4.435,4.35,x+.095,4.465,4.39);}
  // Magazine indicators reflect actual internal ammo quantities.
  int[] ammo=state.getIntArray("Magazine2624");
  for(int i=0;i<Math.min(3,ammo.length);i++)for(int k=0;k<Math.min(6,(ammo[i]+7)/8);k++){
   double z=3.16+i*.40;double y=3.48+k*.13;box(m,b,l,i==0?0xc8ac63:i==1?0x9da9a7:0xc27853,2.25,y,z+.045,2.32,y+.10,z+.30);
  }
  // New visual cabinet front slides vertically on the existing face.
  double open=state.getInt("Cabinet2624")*.045;
  box(m,b,l,0x7c8b80,2.27,3.32+open,4.0,2.30,4.02+open,4.34);
  // Real cockpit readouts use existing synchronized HUD counters.
  b=c.getBuffer(RenderLayer.getEntitySolid(new Identifier("arachnid_companion","textures/white.png")));
  JetCockpit253.text(m,c,"REACTOR "+(int)p.energyView(),-.85,1.465,-.65,.30f,0xffbce9d7);
  JetCockpit253.text(m,c,"SPEED "+Math.round(p.getVelocity().horizontalLength()*200)/10d+" m/s",.85,1.465,-.65,.30f,0xffbce9d7);
  JetCockpit253.text(m,c,"HYDROPONICS",-1.55,3.32,.80,.29f,0xffbce9d7);
  JetCockpit253.text(m,c,"MAINTENANCE",-.98,1.465,2.1,.30f,0xffbce9d7);
  JetCockpit253.text(m,c,"MEDICAL SCAN",1.05,1.465,4.25,.30f,0xffbce9d7);
 }
}''')
# High-resolution opaque texture (edge seams, grain, rivets). Original
# exterior assets unchanged. No external resource pack.
rng=random.Random(2624);size=128
pixels=[]
for y in range(size):
 row=[]
 for x in range(size):
  v=225+rng.randrange(-7,8)
  if x%64 in (0,1) or y%64 in (0,1):v=105
  elif x%64==2 or y%64==2:v=248
  elif (x%64-7)**2+(y%64-7)**2<5 or (x%64-57)**2+(y%64-57)**2<5:v=135
  row.append((v,v,v,255))
 pixels.append(row)
def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
raw=b''.join(b'\0'+b''.join(bytes(c) for c in row) for row in pixels)
(Path('src/main/resources/assets/arachnid_pilot/textures/entity')/'set_interior2624.png').write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',size,size,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
# Real save round-trip test for new toggles, plus charge and reserve rules.
edit('PhysicsSmoke268.java','check(Authority268.live(m),"registered owner accepted");check(w.spawnEntity(m),"spawn");','''check(Authority268.live(m),"registered owner accepted");check(w.spawnEntity(m),"spawn");
  check(Interior2624.canSpend(120,20)&&!Interior2624.canSpend(119,20),"interior reserve protected");
  m.interior2624.autoRepair=true;m.interior2624.delivery=true;m.interior2624.hydroponics=true;m.interior2624.decor=3;
  NbtCompound interiorSave=new NbtCompound();m.base259.write(interiorSave);
  var restored=PilotMod.MECH.create(w);restored.base259.read(interiorSave);
  check(restored.interior2624.autoRepair&&restored.interior2624.delivery&&restored.interior2624.hydroponics&&restored.interior2624.decor==3,"interior persistent settings");
  restored.discard();m.interior2624.autoRepair=false;m.interior2624.delivery=false;m.interior2624.hydroponics=false;
  check(m.charger2621.charging.isEmpty(),"no stale charging connections");''')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.23-preview','2.6.24-preview'))
print('V2.6.24 existing-deck services, four battery ports, repair and delivery, medical scanner, room details and auto-fire repair.')
