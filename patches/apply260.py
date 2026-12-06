from pathlib import Path
import shutil
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
for name in ('Deck260.java','DeckVisual260.java'):
 shutil.copyfile('../patches/'+name,root/name)
# Reuse existing cabin packet coordinate slots. z>=10 denotes the upper deck.
edit('CabinLayout254.java','static boolean free(double x,double z){','static boolean free(double x,double z){if(Deck260.upper(z)||Deck260.stair(x,z))return Deck260.bounds(x,z);')
edit('CabinLayout254.java','return Rooms255.free(x,z)&&SideRooms257.free(x,z)&&BerthLayout259.free(x,z);','return Rooms255.free(x,z)&&SideRooms257.free(x,z);')
edit('CabinLayout254.java','if(free(x+dx,z))x+=dx;','double[] deck=Deck260.step(x,z,dx,dz);if(deck!=null)return deck;\n  if(free(x+dx,z))x+=dx;')
edit('CabinLayout254.java','static String room(double x,double z){','static String room(double x,double z){String deck=Deck260.room(x,z);if(deck!=null)return deck;')
edit('SideRooms257.java','if(BerthLayout259.bounds(x,z)&&z>=2.20)return BerthLayout259.free(x,z);','')
edit('SideRooms257.java','return BerthLayout259.bounds(x,z)||Math.abs(x)<=1.43','return Math.abs(x)<=1.43')
edit('SideRooms257.java','String room=BerthLayout259.room(x,z);if(room!=null)return room;','')
edit('MechEntity.java','SideRooms257.floor(walk[0],walk[1])*1.5,walk[1]*1.5','Deck260.floor(walk[0],walk[1])*1.5,Deck260.physicalZ(walk[1])*1.5')
# Three upstairs bulkheads; the nine existing lower doors retain their IDs.
edit('Rooms255.java','{-2.25/.57,2.42,.46,1},{1.68/.57,2.94,.46,0}','{-1,12.92,.46,0},{1,12.19,.43,0},{1,13.76,.46,0}')
edit('Systems257.java','locks=n.getInt("Locks257")&2047','locks=n.getInt("Locks257")&4095')
edit('Systems257.java','return i<5?Math.abs(p[0])>.68:','return i>=9?Math.abs(p[0])>.68:i<5?Math.abs(p[0])>.68:')
edit('Systems257.java','double x=q[0]*.57,z=q[1];boolean turn=','double x=q[0]*.57,z=q[1];double y=i>=9?3.995:2.145;if(i>=9)z-=Deck260.OFFSET;boolean turn=')
edit('Systems257.java','new Vec3d(x+q[2]+.11,2.145,z+s*.105):new Vec3d(x+s*.105,2.145,z+q[2]+.11)','new Vec3d(x+q[2]+.11,y,z+s*.105):new Vec3d(x+s*.105,y,z+q[2]+.11)')
edit('RoomsVisual255.java','SideVisual257.door(p,m,b,light,i,a,f);','if(i>=9){m.push();m.translate(0,Deck260.FLOOR-1.45,-Deck260.OFFSET);SideVisual257.door(p,m,b,light,i,a,f);m.pop();}else SideVisual257.door(p,m,b,light,i,a,f);')
# Preserve bunk zero and the five other IDs, relocate the latter onto the new floor.
edit('BaseRules259.java','ROOMS=13','ROOMS=15')
edit('BaseRules259.java','"CREW BERTHS","EQUIPMENT ROOM"','"CREW BERTHS","EQUIPMENT ROOM","SHOWER ROOM","UPPER WALKWAY"')
edit('BaseRules259.java','{-2.92,1.62,2.83},{-2.92,2.08,2.83},{-2.92,2.54,2.83},{-1.88,1.62,2.83},{-1.88,2.08,2.83}','{-1.36,3.47,1.60},{-1.36,3.93,1.60},{-1.36,4.39,1.60},{-1.36,3.47,2.94},{-1.36,3.93,2.94}')
p=root/'BaseRules259.java';s=p.read_text();a=s.index(' static boolean bunkNear(');b=s.index('\n',a);s=s[:a]+' static boolean bunkNear(int i,double x,double z){return i>=0&&i<6&&Deck260.bunkNear(i,x,z);}'+s[b:];p.write_text(s)
edit('BaseServices259.java','if(a!=null&&a[1]>4.05&&Systems257.inRoom(m,p,"CREW BERTHS")','if(a!=null&&Systems257.inRoom(m,p,"SHOWER ROOM")')
edit('BaseServices259.java','i=BaseRules259.targetRoom(MathHelper.clamp(v.x,-3,2.6),MathHelper.clamp(v.z,-2.0,4.35));','i=BaseRules259.targetRoom(MathHelper.clamp(v.x,-3,2.6),MathHelper.clamp(v.z,-2.0,4.35)+(v.y>3.30?Deck260.OFFSET:0));')
edit('Cabin254.java','else if(room.equals("CREW BERTHS")){if(a[1]>4.05)BaseServices259.execute(p,"v259_shower","");else m.systems257.bunk.toggle(p);}','else if(room.equals("CREW BERTHS"))m.systems257.bunk.toggle(p);\n  else if(room.equals("SHOWER ROOM"))BaseServices259.execute(p,"v259_shower","");')
edit('CabinClient254.java','case "CREW BERTHS"->Bunk259.sleeping(m,c.player)?"Sleeping":a[1]>4.05?"Right-click: powered shower":"Right-click: select bunk";','case "CREW BERTHS"->Bunk259.sleeping(m,c.player)?"Sleeping":"Right-click: select bunk";case "SHOWER ROOM"->"Right-click: powered shower";')
edit('CabinClient254.java','"CREW BERTHS","EQUIPMENT ROOM").contains(room)','"CREW BERTHS","EQUIPMENT ROOM","SHOWER ROOM").contains(room)')
# Render the new deck instead of both old rear side extensions.
edit('CabinVisual254.java','BaseVisual259.shell(p,m,b,l,false);','DeckVisual260.shell(p,m,b,l);')
edit('CabinVisual254.java','BaseVisual259.labels(m,consumers);','DeckVisual260.labels(m,consumers);')
p=root/'BaseVisual259.java';s=p.read_text();a=s.index('  shell(p,m,b,l,true);');b=s.index('  // Seat bases',a)
s=s[:a]+'''  DeckVisual260.interior(p,m,b,l);var state=p.oxygenView256();int lights=state.contains("Lights259")?state.getInt("Lights259"):32767;
'''+s[b:]
s=s.replace('i<BaseRules259.ROOMS;i++','i<11;i++')
p.write_text(s)
# Restore starboard lower side wall; remove only the opening used by the moved rooms.
edit('SideVisual257.java','if(x>0){box(m,b,l,color,x,1.45,.35,X,3.08,2.48);box(m,b,l,color,x,1.45,3.40,X,3.08,rear);box(m,b,l,color,x,2.91,2.48,X,3.08,3.40);}\n  else box(m,b,l,color,x,1.45,.35,X,3.08,rear);','box(m,b,l,color,x,1.45,.35,X,3.08,rear);')
# Clearance and weapons: raise rear turret pivots above roof; keep front weapons unchanged.
edit('PassengerTurrets.java','{0,3.30,1.52},{-.96,3.25,1.42},{.96,3.25,1.42}','{0,5.28,1.52},{-.96,5.23,1.42},{.96,5.23,1.42}')
edit('PilotMod.java','setDimensions(14.5f,6.35f)','setDimensions(14.5f,9.20f)')
edit('LifeSupport256.java','m.getPos().add(0,5.1,0)','m.getPos().add(0,8.1,0)')
p=root/'OrbitalDrop.java';s=p.read_text().replace('h+9.0','h+12.0').replace('shell(v,9.0)','shell(v,12.0)').replace('shell(next,9.0)','shell(next,12.0)').replace('getTopY()-11','getTopY()-14')
s=s.replace('shell(m.getPos(),9.0)','shell(m.getPos(),12.0)')
p.write_text(s)
edit('MechRenderer.java','m.scale(2.35f,1.4f,2.35f);OrbitalPodRenderer','m.scale(2.35f,2.0f,2.35f);OrbitalPodRenderer')
edit('ServicePodRenderer.java','else m.scale(2.35f,1.4f,2.35f);','else m.scale(2.35f,2.0f,2.35f);')
# Update the older plan-only test; retain all resource and door checks. New deck traversal test uses actual step().
p=Path('Test259.java');p.write_text(p.read_text().replace('{ -2.4,3.45}', '').replace('{-2.4,3.45},{-2.4,4.27},{2.2,3.45},',''))
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.5.9-preview','2.6.0-preview'))
print('V2.6.0 upper deck, stair access, relocated bunks and increased vertical clearance integrated.')
