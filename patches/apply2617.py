from pathlib import Path
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
# Remove the pocket-dimension feature and all routes to it, retain the
# shared physical boarding implementation. Legacy world saves are not erased.
edit('PilotMod.java','PilotGear2613.register();Pocket2616.register();','PilotGear2613.register();')
edit('PilotMod.java','if(a.startsWith("set_")||Pocket2616.inside(p)){if(Pocket2616.execute(p,a))return;}','if(Board2616.execute(p,a))return;')
edit('ControlPanelServer.java','if(Pocket2616.execute(p,a))return;','if(Board2616.execute(p,a))return;')
edit('ControlPanelServer.java','n.putBoolean("SETInside2616",Pocket2616.inside(p));','')
edit('ControlPanelScreen.java',' if(b("SETInside2616")){e.add(entry("Return to walker","set_exit","",()->true));return e;}\n if(tab==0){if(!mounted())e.add(entry("Board walker (within 11m)","set_board","",this::human));else e.add(entry("Enter expanded interior","set_enter","",this::owner));}',' if(tab==0&&!mounted())e.add(entry("Board walker (within 11m)","set_board","",this::human));')
p=root/'Board2616.java';s=p.read_text().replace('SPACE to walk; G opens the expanded interior.','SPACE to stand and walk; G opens the terminal.')
i=s.rfind('}');s=s[:i]+''' static boolean execute(ServerPlayerEntity p,String a){
  if(!a.equals("set_board"))return false;
  MechEntity m=PilotMod.linked(p);if(m!=null)board(m,p);else PilotMod.say(p,"No loaded owned walker in this dimension.");return true;
 }
'''+s[i:];p.write_text(s)
(root/'Pocket2616.java').unlink()
Path('src/main/resources/data/arachnid_pilot/dimension/expanded_interior.json').unlink()
p=root/'PhysicsSmoke268.java';s=p.read_text()
a=s.index('  var pocket=server.getWorld(Pocket2616.KEY);');b=s.index('\n',s.index('"other cell inaccessible");',a))
s=s[:a]+s[b:];p.write_text(s)
# Only the exterior branch of CabinVisual254.shell changes. All first-person
# cabin geometry, door positions, seat coordinates and services stay as before.
edit('CabinVisual254.java','DeckVisual260.shell(p,m,b,l);','SETVisual2616.upper(m,b,l);')
p=root/'SETVisual2616.java';s=p.read_text()
a=s.index(' static void draw(')
s=s[:a]+''' // A low-profile, faceted exterior above the original pressure hull.
 // The actual interior layout is intentionally left unchanged for SET lore.
 static void upper(MatrixStack m,VertexConsumer b,int l){
  int dark=0x333d36,olive=0x626e50,edge=0x87916b;
  box(m,b,l,dark,-2.91,3.08,-1.38,2.91,3.25,4.68);
  box(m,b,l,olive,-2.78,3.25,-1.23,2.78,3.66,4.50);
  box(m,b,l,edge,-2.38,3.66,-.94,2.38,3.96,4.18);
  box(m,b,l,dark,-1.98,3.96,-.59,1.98,4.10,3.85);
  // Mounts retain the existing weapon origin and elevation.
  box(m,b,l,dark,-.67,4.10,-.67,.67,5.40,.67);
  for(int i=0;i<5;i++){
   Vec3d q=PassengerTurrets.pivot(i);
   box(m,b,l,dark,q.x-.24,4.10,q.z-.24,q.x+.24,q.y-.08,q.z+.24);
   box(m,b,l,edge,q.x-.29,q.y-.15,q.z-.29,q.x+.29,q.y-.08,q.z+.29);
  }
 }
 static void draw(MechEntity p,MatrixStack m,VertexConsumerProvider consumers,int l){
  VertexConsumer b=consumers.getBuffer(RenderLayer.getEntitySolid(METAL));int olive=0xb6bb91,dark=0x656f69,edge=0xd0d3b5;
  // Sloping armour shoulders and nose fairing, textured on each face.
  quad(m,b,l,v(-2.80,3.65,-1.23),v(-2.38,3.97,-.94),v(-2.38,3.97,4.18),v(-2.80,3.65,4.50));
  quad(m,b,l,v(2.80,3.65,4.50),v(2.38,3.97,4.18),v(2.38,3.97,-.94),v(2.80,3.65,-1.23));
  quad(m,b,l,v(-2.78,3.66,-1.24),v(2.78,3.66,-1.24),v(2.38,3.97,-.94),v(-2.38,3.97,-.94));
  quad(m,b,l,v(2.78,3.66,4.51),v(-2.78,3.66,4.51),v(-2.38,3.97,4.18),v(2.38,3.97,4.18));
  for(int side:new int[]{-1,1}){
   double x=side<0?-2.916:2.892;
   // Distinct replaceable lower panels, with open starboard hatch retained.
   if(side<0)for(int i=0;i<4;i++){double z=-.82+i*.76;box(m,b,l,olive,x,1.58,z,x+.025,2.89,z+.69);}
   for(int i=0;i<5;i++){double z=2.55+i*.32;box(m,b,l,dark,x,1.45,z,x+.026,1.61,z+.23);}
   double u=side<0?-2.799:2.778;
   for(int i=0;i<6;i++){double z=-1.15+i*.91;box(m,b,l,i%2==0?olive:edge,u,3.29,z,u+.025,3.61,z+.84);}
   for(int i=0;i<8;i++){double z=2.10+i*.26;box(m,b,l,dark,u-.01,3.70,z,u+.04,3.77,z+.16);}
  }
  box(m,b,l,dark,-1.68,1.47,-2.36,1.68,1.78,-2.34);
  box(m,b,l,edge,-1.67,2.92,-2.36,1.67,3.07,-2.34);
  quad(m,b,l,v(-1.68,3.18,-2.34),v(1.68,3.18,-2.34),v(2.70,3.66,-1.24),v(-2.70,3.66,-1.24));
  for(int i=0;i<8;i++){double x=-1.90+i*.48;box(m,b,l,olive,x,4.10,-.58,x+.42,4.13,3.82);}
  VertexConsumer white=consumers.getBuffer(RenderLayer.getEntitySolid(new Identifier("arachnid_companion","textures/white.png")));
  for(int s:new int[]{-1,1}){
   double x=s*1.28;box(m,white,0xf000f0,0xe4f7ff,x-.27,1.72,-2.37,x+.27,1.78,-2.35);
   box(m,white,0xf000f0,0xf4aa47,x-.18,3.00,-2.37,x+.18,3.04,-2.35);
   double u=s*2.79;for(int i=0;i<4;i++){double z=-.9+i*1.56;box(m,white,0xf000f0,0xf4aa47,u-.026,3.27,z,u+.026,3.32,z+.25);}
  }
  // Place branding along the sloped shoulder, not across the hatch.
  VertexConsumer logo=consumers.getBuffer(RenderLayer.getEntitySolid(LOGO));
  quad(m,logo,l,v(-2.805,3.66,4.07),v(-2.805,3.66,1.04),v(-2.375,3.98,1.04),v(-2.375,3.98,4.07));
  quad(m,logo,l,v(2.805,3.66,1.04),v(2.805,3.66,4.07),v(2.375,3.98,4.07),v(2.375,3.98,1.04));
 }
}'''
p.write_text(s)
# Confirm old interior classes remain unmodified by this patch, no pocket
# references or dimension definition remain in the generated runtime sources.
for p in root.rglob('*.java'):
 assert 'Pocket2616' not in p.read_text(),p
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.16-preview','2.6.17-preview'))
print('V2.6.17: original cabin retained, no pocket world, compact exterior only and boarding retained.')
