from pathlib import Path
import shutil
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
for name in ('LeverLayout252.java','CockpitLevers252.java'):
 shutil.copyfile('../patches/'+name,root/name)
edit('CockpitControls251.java','return CockpitLayout251.ray(s.x,s.y,s.z,d.x,d.y,d.z);','return LeverLayout252.hit(s.x,s.y,s.z,d.x,d.y,d.z);')
edit('CockpitVisual251.java','int color=active(mech,i)?0x9ddf84:CockpitLayout251.COLOR[i];','if(LeverLayout252.lever(i))continue;int color=active(mech,i)?0x9ddf84:CockpitLayout251.COLOR[i];')
edit('CockpitVisual251.java','TextRenderer tr=MinecraftClient.getInstance().textRenderer;','CockpitLevers252.render(mech,m,b,light,hit);TextRenderer tr=MinecraftClient.getInstance().textRenderer;')
edit('CockpitVisual251.java','m.push();m.translate(CockpitLayout251.x(i),1.784,CockpitLayout251.z(i));','boolean lever=LeverLayout252.lever(i);if(lever)sc=Math.min(sc,.0035f);m.push();m.translate(CockpitLayout251.x(i),lever?1.774:1.784,CockpitLayout251.z(i)+(lever?.041:0));')
edit('CockpitVisual251.java','tr.draw(label,-width/2f,-4,0xff18201b,','tr.draw(label,-width/2f,-4,lever?0xffe3e6ce:0xff18201b,')
edit('CockpitVisual251.java','String label="Right-click: "+CockpitLayout251.LABEL[i];','String label="Right-click: "+CockpitLayout251.LABEL[i]+(LeverLayout252.lever(i)?(!live()?" [LINK STALE]":active(m,i)?" [ON → OFF]":" [OFF → ON]"):"");')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.5.1-preview','2.5.2-preview'))
print('Eleven state-driven physical levers, raised hit volumes, live lamps and lever prompts integrated.')
