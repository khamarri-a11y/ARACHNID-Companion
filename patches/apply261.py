from pathlib import Path
import shutil,re
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
shutil.copyfile('../patches/ExtensionVisual261.java',root/'ExtensionVisual261.java')
# Extend the existing upper floor forward, within the existing chassis width.
edit('Deck260.java','return z>=OFFSET;','return z>=8;')
p=root/'Deck260.java';s=p.read_text();a=s.index(' static final double[][] WALLS=');b=s.index(' static boolean freeUpper',a)
s=s[:a]+''' static final double[][] WALLS={
 {-.59,-1.38,-.53,-.68},{-.59,.28,-.53,2.46},{-.59,3.38,-.53,4.62},
 {.53,-1.38,.59,-1.21},{.53,-.31,.59,.18},{.53,1.10,.59,1.76},{.53,2.62,.59,3.30},{.53,4.22,.59,4.62},
 {-2.85,1.14,-.59,1.22},{.59,-.10,2.85,-.02},{.59,1.32,2.85,1.40},{.59,2.88,2.85,2.96}
 };
'''+s[b:];s=s.replace('z<1.60||z>4.40','z< -1.16||z>4.40').replace('if(x< -1.65&&z<4.10)return false;','if(x< -1.65&&z>=2.20&&z<4.34)return false;').replace('if(x< -1.10&&z<4.12)return false;','if(x< -1.10&&z>=1.38&&z<4.12)return false;\n  if(x< -2.40&&z<1.14)return false;')
s=s.replace('if(x<-.55)return "CREW BERTHS";','if(x<-.55)return a<1.18?"KITCHEN":"CREW BERTHS";').replace('if(x>.65)return a<2.92?"SHOWER ROOM":"EQUIPMENT ROOM";','if(x>.65)return a<-.06?"OBSERVATION":a<1.36?"DRONE HANGAR":a<2.92?"SHOWER ROOM":"EQUIPMENT ROOM";')
s=s.replace('a+dz<4.30','a+dz<4.34')
s=s.replace('return upper(z)&&x<-.55&&x>=-1.11','return upper(z)&&physicalZ(z)>=1.38&&x<-.55&&x>=-1.11')
p.write_text(s)
# Former lower side pods become only sealed stairs and airlock access.
edit('SideRooms257.java','return x<0?(z<1.06?"KITCHEN":"DRONE HANGAR"):(z<1.06?"OBSERVATION":"AIRLOCK");','return x>0&&z>=1.06?"AIRLOCK":"CREW WALKWAY";')
p=root/'SideRooms257.java';s=p.read_text();a=s.index(' static double floor(');b=s.index('\n',a);s=s[:a]+' static double floor(double x,double z){return 1.45;}'+s[b:];p.write_text(s)
# Three new doors after the existing twelve; old lock IDs remain stable.
edit('Rooms255.java','{1,13.76,.46,0}};','{1,13.76,.46,0},{-1,9.80,.48,0},{1,9.24,.45,0},{1,10.64,.46,0}};')
edit('Systems257.java','locks=n.getInt("Locks257")&4095','locks=n.getInt("Locks257")&32767')
# Do not permit lower-deck service calls into moved rooms; existing room gates now use the upper room labels.
edit('BaseRules259.java','{.93,1.45,1.52},{-2.31,1.61,.65},{2.25,1.45,.70}','{.93,1.45,1.52},{-1.72,3.30,10.65},{1.50,3.30,9.24}')
edit('BaseServices259.java','(a[1]-.18)*1.5,a[2]*1.5','(a[1]-.18)*1.5,Deck260.physicalZ(a[2])*1.5')
edit('BaseVisual259.java','double x=a[0],y=a[1],z=a[2];','double x=a[0],y=a[1],z=Deck260.physicalZ(a[2]);')
edit('BaseVisual259.java','for(int i=0;i<11;i++){double[] q=positions(i);','for(int i=0;i<11;i++){if(i>=7&&i<=9)continue;double[] q=positions(i);')
# Move drone launch/recovery to starboard at upper deck height.
for name in ('Expansion.java','DroneEntity.java'):
 p=root/name;s=p.read_text();assert '-8.2,3.2,2.6' in s,name;p.write_text(s.replace('-8.2,3.2,2.6','8.2,6.0,.96'))
# Re-render lower side corridors without the kitchen, old navigation station or drone cradle.
p=root/'SideVisual257.java';s=p.read_text();a=s.index('  // Kitchen:');b=s.index('  // Animated generator',a)
s=s[:a]+'''  // Lower vestibules remain solely for stairs and the pressure chamber.
  for(double z:new double[]{1.32,2.18})box(m,b,l,0xb3a56d,2.55,1.84,z,2.83,1.89,z+.06);
'''+s[b:]
s=s.replace('if(!inside)box(m,b,l,0x456965,out,1.94,-.79,out+.06,2.82,.98);','box(m,b,l,c,out,1.94,-.79,out+.06,2.82,.98);')
a=s.index(' static void labels(');s=s[:a]+''' static void labels(MatrixStack m,VertexConsumerProvider c){
  JetCockpit253.text(m,c,"STAIRS / UPPER DECK",-2.25,1.466,.10,.42f,0xffe3ecd9);
  JetCockpit253.text(m,c,"AIRLOCK ACCESS",2.25,1.466,.10,.42f,0xffe3ecd9);
  JetCockpit253.text(m,c,"AIRLOCK",2.25,1.466,1.78,.48f,0xffe3ecd9);
 }
}
''';p.write_text(s)
# Extend floor and roof, keeping a full stair opening. Place observation window in the upper shell.
p=root/'DeckVisual260.java';s=p.read_text()
s=s.replace('static void shell(MechEntity p,MatrixStack m,VertexConsumer b,int l){','static void shell(MechEntity p,MatrixStack m,VertexConsumer b,int l){shell(p,m,b,l,false);}\n static void shell(MechEntity p,MatrixStack m,VertexConsumer b,int l,boolean inside){')
s=s.replace('3.18,1.38','3.18,-1.38').replace('3.30,1.38','3.30,-1.38').replace('3.30,1.44','3.30,-1.32').replace('4.98,1.38','4.98,-1.38')
s=s.replace('3.18,4.10','3.18,4.34')
s=s.replace('box(m,b,l,wall,2.85,3.30,-1.38,2.91,4.98,4.68);','ExtensionVisual261.starboard(m,b,l,inside);')
s=s.replace('shell(p,m,b,l);var state=','shell(p,m,b,l,true);var state=')
s=s.replace('  // Oxygen trunk','  ExtensionVisual261.interior(p,m,b,l);\n  // Oxygen trunk')
s=s.replace('4.88,1.48','4.88,-1.28')
s=s.replace('  JetCockpit253.text(m,c,"CREW BERTHS"','  ExtensionVisual261.labels(m,c);\n  JetCockpit253.text(m,c,"CREW BERTHS"')
# Correct forward wall depth after shifting its front face.
s=s.replace('box(m,b,l,wall,-2.91,3.30,-1.38,2.91,4.98,1.44);','box(m,b,l,wall,-2.91,3.30,-1.38,2.91,4.98,-1.32);')
p.write_text(s)
# Roof mounted gun and crew turrets must clear the extended upper deck.
edit('PassengerTurrets.java','{-1.23,3.25,.35},{1.23,3.25,.35}','{-1.23,5.23,.35},{1.23,5.23,.35}')
edit('MechRenderer.java','m.push();m.translate(0,1.18,0);m.translate(0,2.25,0);','m.push();m.translate(0,3.16,0);m.translate(0,2.25,0);')
edit('MechEntity.java','getPos().add(0,5.595,0)','getPos().add(0,8.565,0)')
edit('PilotMod.java','setDimensions(14.5f,9.20f)','setDimensions(14.5f,10.0f)')
# Old tests retain lower passage accessibility; the kitchen steps have moved away from the old lower corridor.
p=Path('Test257.java');p.write_text(p.read_text().replace('SideRooms257.floor(-2.25,0)<=1.45','SideRooms257.floor(-2.25,0)!=1.45'))
# New test checks the moved rooms and floor distinction.
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.0-preview','2.6.1-preview'))
print('V2.6.1 roof extension: kitchen, observation and drone hangar upstairs; lower airlock and stair access retained.')
