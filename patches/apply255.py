from pathlib import Path
import shutil
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
for name in ('Rooms255.java','RoomsVisual255.java','PoweredWorkshop255.java'):
 shutil.copyfile('../patches/'+name,root/name)
edit('CabinLayout254.java','REAR=2.38','REAR=Rooms255.REAR')
edit('CabinLayout254.java','return true;\n }\n static double[] step','return Rooms255.free(x,z);\n }\n static double[] step')
edit('CabinLayout254.java','static String room(double x,double z){return','static String room(double x,double z){String extra=Rooms255.room(x,z);if(extra!=null)return extra;return')
edit('Cabin254.java','final Map<UUID,Integer> last=new HashMap<>();','final Map<UUID,Integer> last=new HashMap<>();final int[] doors=new int[Rooms255.DOORS.length];')
edit('Cabin254.java','m.cabinView254(n);','n.putIntArray("Doors255",doors);m.cabinView254(n);')
edit('Cabin254.java','if(changed)sync();','for(int i=0;i<doors.length;i++){boolean near=false;for(double[] a:walkers.values())if(Rooms255.near(a[0],a[1],i)){near=true;break;}int next=Math.max(0,Math.min(10,doors[i]+(near?1:-1)));if(next!=doors[i]){doors[i]=next;changed=true;}}if(changed)sync();')
edit('Cabin254.java','if(q[0]!=a[0]||q[1]!=a[1])','if(!Rooms255.through(q[0],q[1],doors))return;if(q[0]!=a[0]||q[1]!=a[1])')
edit('Cabin254.java','else if(room.equals("LIVING ROOM"))Workshop250.inventory(m,p,false);','''else if(room.equals("LIVING ROOM"))Workshop250.inventory(m,p,false);
  else if(room.equals("CRAFTING ROOM")){int station=PoweredWorkshop255.aimed(m,p);if(station<0)PilotMod.say(p,"Look at a labelled workstation on the left wall.");else m.workshop255.open(p,station);}
  else if(room.equals("STORAGE ROOM"))m.workshop255.store(p);
  else if(room.equals("MEDICAL ROOM"))m.workshop255.med(p);''')
edit('CabinClient254.java','if(room.equals("ENGINE ROOM")||room.equals("LIVING ROOM"))d.drawCenteredTextWithShadow(c.textRenderer,room.equals("ENGINE ROOM")?"Right-click: engineering terminal":"Right-click: equipment locker",x,y-12,0xffe5c47f);','''String prompt=switch(room){case "ENGINE ROOM"->"Right-click: engineering terminal";case "LIVING ROOM"->"Right-click: equipment locker";case "CRAFTING ROOM"->{int i=PoweredWorkshop255.aimed(m,c.player);yield i<0?"Look at a workstation":"Right-click: "+Rooms255.STATIONS[i];}case "STORAGE ROOM"->"Right-click: supply storage";case "MEDICAL ROOM"->"Right-click: treatment (40 energy + kit)";default->"";};if(!prompt.isEmpty())d.drawCenteredTextWithShadow(c.textRenderer,prompt,x,y-12,0xffe5c47f);''')
edit('CabinClient254.java','if(!room.equals("ENGINE ROOM")&&!room.equals("LIVING ROOM"))return false;','if(!java.util.Set.of("ENGINE ROOM","LIVING ROOM","CRAFTING ROOM","STORAGE ROOM","MEDICAL ROOM").contains(room))return false;')
edit('MechEntity.java','final Cabin254 cabin254=new Cabin254(this);','final Cabin254 cabin254=new Cabin254(this);final PoweredWorkshop255 workshop255=new PoweredWorkshop255(this);')
edit('MechEntity.java','Workshop250.tick(this,w);','Workshop250.tick(this,w);workshop255.tick(w);')
edit('MechEntity.java','Workshop250.write(this,n);','Workshop250.write(this,n);workshop255.write(n);')
edit('MechEntity.java','Workshop250.read(this,n);','Workshop250.read(this,n);workshop255.read(n);')
edit('MechEntity.java','Workshop250.death(this);','Workshop250.death(this);workshop255.death();')
# Extend the cabin shell; the original two rooms and cockpit remain unchanged.
p=root/'CabinVisual254.java';s=p.read_text();s=s.replace('2.44','4.68').replace('2.38','4.62').replace('2.441','4.681').replace('2.466','4.706').replace('2.37);','4.61);')
s=s.replace('WalkerVisual250.cockpit(p,m,b,l);','RoomsVisual255.render(p,m,b,l);WalkerVisual250.cockpit(p,m,b,l);')
s=s.replace('JetCockpit253.text(m,consumers,"ENGINE"','RoomsVisual255.labels(m,consumers);JetCockpit253.text(m,consumers,"ENGINE"')
p.write_text(s)
# Conservative central AABB covers the entire elongated hull at any rotation.
edit('PilotMod.java','setDimensions(7.5f,6.35f)','setDimensions(14.5f,6.35f)')
p=root/'WalkerMotion250.java';s=p.read_text().replace('*4.65,0,(i/2-1)*2.65','*7.85,0,(i/2-1)*4.15');p.write_text(s)
p=root/'MechRenderer.java';s=p.read_text().replace('side*3.10,0,(row-1)*1.77','side*5.23,0,(row-1)*2.77').replace('foot.z,1.65,1.85,side','foot.z,3.1,3.45,side').replace('m.scale(1.4f,1.4f,1.4f);OrbitalPodRenderer','m.scale(2.35f,1.4f,2.35f);OrbitalPodRenderer');p.write_text(s)
p=root/'OrbitalDrop.java';s=p.read_text().replace('v.x-5.5','v.x-9.0').replace('v.z-5.5','v.z-9.0').replace('v.x+5.5','v.x+9.0').replace('v.z+5.5','v.z+9.0').replace('11x11','18x18').replace('11-block-wide','18-block-wide').replace('new int[]{10,14,18}','new int[]{14,18,24}').replace('int x=-4;x<=4;x+=4','int x=-7;x<=7;x+=7').replace('int z=-4;z<=4;z+=4','int z=-7;z<=7;z+=7');p.write_text(s)
edit('ServicePodRenderer.java','else m.scale(1.4f,1.4f,1.4f);','else m.scale(2.35f,1.4f,2.35f);')
edit('WalkerVisual250.java','p.x-5.5,p.y+.03,p.z-5.5,p.x+5.5,p.y+.14,p.z+5.5','p.x-9,p.y+.03,p.z-9,p.x+9,p.y+.14,p.z+9')
edit('mixin/WalkerCameraMixin.java','Math.max(original,12.0)','Math.max(original,18.0)')
# Move garage pillars and approach point to clear the widened chassis.
edit('WalkerSystems.java','p.add(s*3,0,0)','p.add(s*10,0,0)')
edit('WalkerSystems.java','m.garage.south(5)','m.garage.south(10)')
edit('WalkerSystems.java','isWithinDistance(m.garage,6)','isWithinDistance(m.garage,13)')
edit('WalkerSystems.java','isWithinDistance(m.garage,5)','isWithinDistance(m.garage,10)')
# Update the old cabin bounds assertion to account for the intentional extension.
p=Path('Test254.java');p.write_text(p.read_text().replace('CabinLayout254.free(0,3)','CabinLayout254.free(0,5)'))
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.5.4-preview','2.5.5-preview'))
print('V2.5.5 powered workshop and expanded rear compartments integrated.')
