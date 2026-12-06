from pathlib import Path
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
(root/'BatteryCharger2621.java').write_text('''package dev.arachnid;
import java.util.UUID;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.entity.Entity;
import net.minecraft.nbt.NbtCompound;
final class BatteryCharger2621 {
 static final int CAP=200,RATE=20,RESERVE=100;
 final MechEntity m;UUID charging;
 BatteryCharger2621(MechEntity m){this.m=m;}
 static int amount(int battery,double energy){return Math.max(0,Math.min(Math.min(RATE,CAP-Math.max(0,battery)),(int)Math.floor(energy-RESERVE)));}
 boolean permitted(ServerPlayerEntity p){
  return Authority268.live(m)&&Cabin254.valid(m,p)&&m.authorized(p)&&Systems257.inRoom(m,p,"EQUIPMENT ROOM")&&m.base259.roomSafe(p)&&!Bunk259.sleeping(m,p)&&!m.frozen()&&!OrbitalDrop.active(m)&&m.systems257.power(SystemsRules257.WORKSHOP)&&m.s.parts[0]>0&&m.s.shorted==0&&PilotAbilities.has(p,Expansion.BATTERY);
 }
 void toggle(ServerPlayerEntity p){
  if(p.getUuid().equals(charging)){charging=null;PilotMod.say(p,"Battery charger disconnected.");return;}
  if(!permitted(p)){PilotMod.say(p,"Bring your portable battery to the dry equipment room; workshop power must be enabled.");return;}
  if(charging!=null){PilotMod.say(p,"Charging station occupied.");return;}
  int old=PilotAbilities.data(p).getInt("battery24");
  if(old>=CAP){PilotMod.say(p,"Portable battery already full (200/200).");return;}
  if(amount(old,m.s.energy)==0){PilotMod.say(p,"Reactor reserve too low to charge (100 energy protected).");return;}
  charging=p.getUuid();PilotMod.say(p,"Charging connected: 20 energy per second. Stay in the equipment room.");
 }
 void tick(ServerWorld w){
  if(charging==null)return;
  ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(charging);
  if(p==null||!permitted(p)){charging=null;return;}
  if(m.age%20!=0)return;
  NbtCompound d=PilotAbilities.data(p);int old=Math.max(0,Math.min(CAP,d.getInt("battery24")));
  int n=amount(old,m.s.energy);
  if(n<=0||!m.s.pay(n)){charging=null;PilotMod.say(p,old>=CAP?"Battery fully charged.":"Charging paused: reactor reserve protected.");return;}
  d.putInt("battery24",old+n);PilotAbilities.dirty(p);m.sync();
  if(old+n>=CAP){charging=null;PilotMod.say(p,"Portable battery fully charged (200/200).");}
 }
 void snapshot(NbtCompound n){n.putBoolean("Charging2621",charging!=null);}
 static boolean execute(ServerPlayerEntity p,String a){
  if(!a.equals("set_charge_battery"))return false;
  MechEntity m=ControlPanelServer.resolve(p);if(m!=null)m.charger2621.toggle(p);return true;
 }
}''')
edit('MechEntity.java','java.util.UUID lift2619;','final BatteryCharger2621 charger2621=new BatteryCharger2621(this);java.util.UUID lift2619;')
edit('MechEntity.java','Access2619.lift(this,w);Access2619.tick(this,w);','Access2619.lift(this,w);Access2619.tick(this,w);charger2621.tick(w);')
edit('ControlPanelServer.java','if(Access2619.execute(p,a)||Board2616.execute(p,a))return;','if(BatteryCharger2621.execute(p,a)||Access2619.execute(p,a)||Board2616.execute(p,a))return;')
edit('ControlPanelScreen.java','e.add(entry("Equipment compartment","v259_equipment","",this::mounted));','e.add(entry("Equipment compartment","v259_equipment","",this::mounted));e.add(entry("Battery charger (equipment room)","set_charge_battery","",this::mounted));')
edit('Systems257.java','m.base259.snapshot(n);','m.base259.snapshot(n);m.charger2621.snapshot(n);')
# Use the battery in either hand while standing in equipment room to connect.
edit('Cabin254.java','else if(room.equals("EQUIPMENT ROOM"))BaseServices259.execute(p,"v259_equipment","");','else if(room.equals("EQUIPMENT ROOM")){if(p.getMainHandStack().isOf(Expansion.BATTERY)||p.getOffHandStack().isOf(Expansion.BATTERY))m.charger2621.toggle(p);else BaseServices259.execute(p,"v259_equipment","");}')
edit('CabinClient254.java','Right-click: equipment · G: magazine','Right-click: equipment / held battery charger')
# Mount charger on the existing rear workbench: no cabin boundary edits.
p=root/'DeckVisual260.java';s=p.read_text();a=s.index('  // Oxygen trunk')
s=s[:a]+'''  boolean charging=state.getBoolean("Charging2621");
  box(m,b,l,0x303d3c,1.02,4.02,4.41,1.59,4.43,4.60);
  box(m,b,l,0x8a998c,1.05,4.05,4.36,1.56,4.15,4.43);
  for(int i=0;i<2;i++){
   double x=1.11+i*.23;
   box(m,b,l,0x202b2a,x,4.16,4.37,x+.17,4.39,4.48);
   box(m,b,l,0xc2a767,x+.03,4.17,4.35,x+.14,4.21,4.37);
   box(m,b,charging?0xf000f0:l,charging?0x62dfbe:0x526257,x+.03,4.31,4.35,x+.14,4.35,4.37);
  }
  box(m,b,charging?0xf000f0:l,charging?0x72dfbe:0x526257,1.05,4.40,4.35,1.56,4.43,4.38);
'''+s[a:]
s=s.replace('JetCockpit253.text(m,c,"EQUIPMENT / AMMO"','JetCockpit253.text(m,c,"BATTERY CHARGER",1.28,3.32,4.34,.30f,0xffbce9d7);JetCockpit253.text(m,c,"EQUIPMENT / AMMO"');p.write_text(s)
edit('PhysicsSmoke268.java','check(Board2616.grounded(m),"sectional foot support permits boarding");','''check(Board2616.grounded(m),"sectional foot support permits boarding");
  check(BatteryCharger2621.amount(0,1000)==20,"charger rate");
  check(BatteryCharger2621.amount(195,1000)==5,"battery cap");
  check(BatteryCharger2621.amount(0,107)==7,"reactor reserve protected");
  check(BatteryCharger2621.amount(0,99)==0&&BatteryCharger2621.amount(200,1000)==0,"no overdraft or overcharge");''')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.20-preview','2.6.21-preview'))
print('V2.6.21 equipment-room battery charger with real reactor energy transfer, room checks and physical station.')
