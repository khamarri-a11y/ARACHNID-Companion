from pathlib import Path
import shutil
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
for name in ('JetLayout253.java','JetCockpit253.java'):
 shutil.copyfile('../patches/'+name,root/name)
edit('CockpitControls251.java','return LeverLayout252.hit(s.x,s.y,s.z,d.x,d.y,d.z);','return JetLayout253.hit(s.x,s.y,s.z,d.x,d.y,d.z);')
edit('CockpitControls251.java','static boolean driver(MechEntity','''static boolean fireArc253(MechEntity m,Vec3d eye,Vec3d dir){
  float yaw=(float)Math.toRadians(m.getYaw()-180);
  Vec3d s=eye.subtract(m.getPos()).rotateY(yaw).multiply(2d/3),d=dir.rotateY(yaw);
  return JetLayout253.fireArc(new JetLayout253.V(s.x,s.y,s.z),new JetLayout253.V(d.x,d.y,d.z));
 }
 static boolean driver(MechEntity''')
edit('CockpitControls251.java','if(!driver(m,p)||hit(m,p.getEyePos(),p.getRotationVec(1))>=0||p.getPitch()>55)return;','if(!driver(m,p)||!fireArc253(m,p.getEyePos(),p.getRotationVec(1)))return;')
edit('WalkerClient.java','if(CockpitVisual251.hover(m)>=0||c.player.getPitch()>55)return true;','if(!CockpitControls251.fireArc253(m,c.player.getEyePos(),c.player.getRotationVec(1)))return true;')
# Keep all earlier systems and move the existing instruments and steering geometry, rather than overlaying a second dashboard.
edit('WalkerClient.java','box(m,b,light,metal,-.60f,1.52f,-2.07f,.60f,1.72f,-1.30f);','box(m,b,light,metal,-.51f,1.48f,-2.20f,.51f,1.70f,-1.98f);')
edit('WalkerClient.java','box(m,b,light,edge,-.59f,1.72f,-2.06f,.59f,1.74f,-1.30f);','box(m,b,light,edge,-.55f,1.70f,-2.21f,.55f,1.73f,-1.98f);')
p=root/'WalkerClient.java';s=p.read_text();a=s.index('  for(int s:new int[]{-1,1}){float x=s*.63f;');b=s.index('WalkerVisual250.cockpit(p,m,b,light);',a)
s=s[:a]+'''  for(int side:new int[]{-1,1}){
   float x=side*.83f;
   box(m,b,light,metal,x-.038f,1.45f,-2.24f,x+.038f,2.66f,-2.16f);
   box(m,b,light,metal,x-.04f,1.45f,-2.15f,x+.04f,1.60f,-.79f);
   box(m,b,light,edge,x-.035f,2.61f,-2.22f,x+.035f,2.68f,-.84f);
   box(m,b,light,metal,x-.038f,1.43f,-.93f,x+.038f,2.66f,-.85f);
   box(m,b,light,0x4f5d4c,x-.032f,1.58f,-1.83f,x+.032f,1.76f,-1.13f);
  }
  box(m,b,light,metal,-.86f,2.61f,-2.24f,.86f,2.68f,-2.15f);
  box(m,b,light,metal,-.85f,2.61f,-.94f,.85f,2.68f,-.85f);
  box(m,b,0xf000f0,status,-.22f,2.595f,-2.17f,.22f,2.615f,-2.13f);
  '''+s[b:]
s=s.replace('CockpitVisual251.render(p,m,consumers,tex,light);','JetCockpit253.render(p,m,consumers,tex,light);')
s=s.replace('-.46f,1.39f,-2.01f,.46f,1.45f,-1.04f','-.86f,1.39f,-2.25f,.86f,1.45f,-.80f')
# Forward glass and lower seat framing leave the rear shoulder panels visible.
s=s.replace('-.41f,1.78f,-2.035f','-.78f,1.90f,-2.205f').replace('.41f,1.78f,-2.035f','.78f,1.90f,-2.205f').replace('.41f,2.29f,-2.035f','.78f,2.60f,-2.205f').replace('-.41f,2.29f,-2.035f','-.78f,2.60f,-2.205f')
s=s.replace('-2.029','-2.199').replace('new Vec3d(x,1.81,-2.199)','new Vec3d(x,1.94,-2.199)')
s=s.replace('-.27f,1.53f,-1.11f,.27f,2.1f,-1.01f','-.27f,1.53f,-1.11f,.27f,1.95f,-1.01f')
p.write_text(s)
# Keep the instrument indicators just behind the new front console, above its keys.
p=root/'WalkerVisual250.java';s=p.read_text().replace('1.84f,-2.021f','2.038f,-2.151f').replace('1.89f,-2.009f','2.088f,-2.139f').replace('1.82f+i*.039f,-2.021f','2.027f+i*.039f,-2.151f').replace('1.85f+i*.039f,-2.009f','2.057f+i*.039f,-2.139f')
p.write_text(s)
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.5.2-preview','2.5.3-preview'))
print('V2.5.3 seven aircraft panels with shared hit tests, forward firing safety and retained terminal actions.')
