from pathlib import Path
import struct,zlib,random,math
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
# A supported walker can still report downward gravity velocity when its
# sectional solver clips the attempted movement. Distinguish this from a fall.
p=root/'Board2616.java';s=p.read_text()
s=s.replace('Math.abs(support-m.getY())<=.18','Math.abs(support-m.getY())<=.60')
a=s.index(' static boolean ready(');b=s.index(' static boolean execute(',a)
s=s[:a]+''' static boolean stationary(MechEntity m){
  Vec3d v=m.getVelocity();
  return !OrbitalDrop.active(m)&&v.horizontalLengthSquared()<.0121&&(Math.abs(v.y)<.06||grounded(m)&&v.y<=.06&&v.y>=-.20);
 }
 static String problem(MechEntity m,ServerPlayerEntity p){
  if(!Authority268.live(m))return "Walker registration unavailable.";
  if(!p.isAlive()||p.isSpectator()||p.getVehicle()!=null)return "Leave your current vehicle first.";
  if(!m.authorized(p))return "You are not an authorised crew member.";
  if(m.frozen()||p.getCommandTags().contains("ar18_frozen"))return "Walker or pilot is frozen.";
  if(OrbitalDrop.active(m))return "Wait until orbital delivery finishes.";
  if(!near(m,p))return "Move within 11 blocks of the walker at ground or ramp height.";
  if(!grounded(m)&&!m.isTouchingWater())return "Walker has not established ground support.";
  if(!stationary(m))return "Walker is still moving. Set standby and try again.";
  if(!m.systems257.canBoard(p))return "Approach the starboard airlock for underwater boarding.";
  if(m.getPassengerList().size()>=6)return "All crew seats are occupied.";
  if(!m.hasPassengers()&&!m.canOperate(p))return "The owner must have the pilot origin to take the driver seat.";
  if(!m.canAddPassenger(p))return "No authorised crew seat available.";
  return null;
 }
 static boolean ready(MechEntity m,ServerPlayerEntity p){return problem(m,p)==null;}
 static boolean board(MechEntity m,ServerPlayerEntity p){
  // A deliberate boarding command stops an unoccupied, supported walker
  // before evaluating residual navigation velocity. Never stop a remote
  // vehicle, an occupied walker, a falling walker or an orbital carrier.
  if(Authority268.live(m)&&m.isOwner(p)&&near(m,p)&&!m.hasPassengers()&&!m.frozen()&&!OrbitalDrop.active(m)&&grounded(m)&&m.getVelocity().horizontalLengthSquared()<.09&&Math.abs(m.getVelocity().y)<.25){
   m.getNavigation().stop();m.setVelocity(Vec3d.ZERO);m.s.mode=0;
  }
  String why=problem(m,p);if(why!=null){PilotMod.say(p,why);return false;}
  // Vanilla boarding cooldown can otherwise reject a valid retry. Capacity
  // and authority have already been checked explicitly above.
  if(!p.startRiding(m,true)){PilotMod.say(p,"Mount rejected by Minecraft; try leaving the ramp and boarding again.");return false;}
  m.motion250.assign(p);m.hatch=20;m.s.mode=1;m.systems257.boarded(p);m.sync();
  PilotMod.say(p,"Boarded Space Enhancing Tech. SPACE to stand and walk; G opens the terminal.");return true;
 }
'''+s[b:]
s=s.replace('if(!a.equals("set_board"))return false;','''if(a.equals("set_ammo")){
   MechEntity m=ControlPanelServer.resolve(p);if(m!=null&&Authority268.live(m)&&m.authorized(p)){
    PilotMod.say(p,"Internal magazines: cannon "+m.s.loaded[0]+" loaded / "+m.s.reserve[0]+" reserve; MG "+m.s.loaded[1]+" / "+m.s.reserve[1]+"; missiles "+m.s.loaded[2]+" / "+m.s.reserve[2]+"; repair kits "+m.s.kits+". Use Reload in the weapons tab. Pilot armour is in cargo.");
   }return true;
  }
  if(!a.equals("set_board"))return false;''')
p.write_text(s)
p=root/'Systems257.java';s=p.read_text();a=s.index(' boolean still(){');b=s.index('\n',a)
s=s[:a]+' boolean still(){return Board2616.stationary(m);}'+s[b:]
s=s.replace('if(!m.life256.wet)return p.squaredDistanceTo(m)<=121;','if(!m.life256.wet)return Board2616.near(m,p);');p.write_text(s)
# Use the same corrected boarding entry path for ramp users, including cooldown.
p=root/'Access2619.java';s=p.read_text().replace('p.startRiding(m)','p.startRiding(m,true)');p.write_text(s)
# Existing ammunition is numeric in the mech, not loose inventory items.
# Expose a clear inventory readout without minting extra ammunition.
edit('ControlPanelScreen.java','if(tab==0&&!mounted()){e.add(entry("Board walker (within 11m)"','if(tab==0)e.add(entry("Ammo / magazine status","set_ammo","",()->true));if(tab==0&&!mounted()){e.add(entry("Board walker (within 11m)"')
# Restore the real armour material texture on EVERY exterior mesh, including
# base hull, underside, limbs, ramp, gun and broad shell. Cabin renderer
# keeps its existing white material and all room dimensions.
p=root/'MechRenderer.java';s=p.read_text();s=s.replace('private static final Identifier WHITE=','private static final Identifier ARMOUR2620=new Identifier("arachnid_pilot","textures/entity/set_metal2620.png");\n private static final Identifier WHITE=')
s=s.replace('consumers.getBuffer(RenderLayer.getEntitySolid(WHITE))','consumers.getBuffer(RenderLayer.getEntitySolid(ARMOUR2620))');p.write_text(s)
# Additional genuine UV-mapped belly plates (instead of one featureless
# underside slab). Render just below the original cabin floor, without
# lowering the physical shell or blocking approach.
p=root/'SETUpgradeVisual2619.java';s=p.read_text()
a=s.index('  // Bevelled armour corners')
s=s[:a]+'''  VertexConsumer armour=c.getBuffer(RenderLayer.getEntitySolid(PilotMod.id("textures/entity/set_panel.png")));
  for(int row=0;row<5;row++)for(int side:new int[]{-1,1}){
   double z=-2.29+row*1.38,x=side<0?-1.67:.05;
   box(m,armour,l,0xa6af98,x,1.278,z,x+1.60,1.299,z+1.30);
  }
  b=c.getBuffer(RenderLayer.getEntitySolid(WHITE));
  // Structural ribs, recessed dark vents and a guarded centre cable trunk.
  for(int i=0;i<6;i++){double z=-2.20+i*1.30;box(m,b,l,0x46534d,-1.68,1.265,z,1.68,1.30,z+.045);}
  box(m,b,l,0x424d48,-.12,1.275,-2.30,.12,1.301,4.60);
  for(int i=0;i<8;i++){double z=-1.9+i*.82;for(int side:new int[]{-1,1}){
   double x=side*1.45;box(m,b,l,0x9ea99b,x-.035,1.263,z-.04,x+.035,1.28,z+.04);
  }}
'''+s[a:];p.write_text(s)
# Real grayscale texture maps multiply original olive/steel paint colors.
# Pixel detail remains legible in shadow; opaque surfaces have no alpha holes.
tex=Path('src/main/resources/assets/arachnid_pilot/textures/entity')
def png(path,p):
 def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
 raw=b''.join(b'\0'+b''.join(bytes(c) for c in row) for row in p)
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',len(p[0]),len(p),8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
rng=random.Random(2620)
for detailed,name in [(False,'set_metal2620.png'),(True,'set_panel.png')]:
 size=128
 pixels=[]
 for y in range(size):
  row=[]
  for x in range(size):
   v=224+rng.randrange(-8,9)+int(5*math.sin(y*.18))+int(4*math.cos(x*.22))
   if detailed:
    if x in (0,1,63,64,126,127) or y in (0,1,63,64,126,127):v=85
    elif x%64 in (2,3) or y%64 in (2,3):v=249
    elif x%64 in (61,62) or y%64 in (61,62):v=152
    elif (x%64-8)**2+(y%64-8)**2<=5 or (x%64-55)**2+(y%64-55)**2<=5:v=122
    elif 14<x%64<50 and 23<y%64<39:v=98 if y%4<2 else 180
   else:
    if x in (0,127) or y in (0,127):v=115
    elif x in (1,126) or y in (1,126):v=175
    elif x in (2,125) or y in (2,125):v=245
    elif (x-7)**2+(y-7)**2<7 or (x-120)**2+(y-120)**2<7:v=130
   if (x*3+y*7)%173<2 and (x+y)%9<5:v=min(255,v+26)
   v=max(0,min(255,v));row.append((v,v,v,255))
  pixels.append(row)
 png(tex/name,pixels)
# Verify starter ammo counts, positive support, residual gravity tolerance.
edit('PhysicsSmoke268.java','check(Board2616.grounded(m),"sectional foot support permits boarding");','''check(Board2616.grounded(m),"sectional foot support permits boarding");
  check(m.s.loaded[0]==4&&m.s.reserve[0]==28&&m.s.loaded[1]==32&&m.s.reserve[1]==96&&m.s.loaded[2]==4&&m.s.reserve[2]==12,"starter magazine inventory preserved");
  m.setVelocity(0,-.0784,0);check(Board2616.stationary(m),"supported walker permits boarding despite residual gravity");
  m.setVelocity(.20,0,0);check(!Board2616.stationary(m),"moving walker not ready");
  m.setVelocity(Vec3d.ZERO);''')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.19-preview','2.6.20-preview'))
print('V2.6.20: actual exterior metal and underside panels, support-aware boarding, precise failure messages and ammo manifest.')
