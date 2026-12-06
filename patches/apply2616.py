from pathlib import Path
import json,re,struct,zlib
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))

# Sectional collision leaves the entity centre beyond vanilla interaction range.
# Permit a bounded, owner-authorised boarding request at the actual hull/feet.
(root/'Board2616.java').write_text('''package dev.arachnid;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.util.math.*;
import net.minecraft.entity.Entity;
final class Board2616 {
 static boolean grounded(MechEntity m){
  if(m.isOnGround())return true;
  double support=HullPhysics268.support(m,m.getPos(),m.getYaw());
  return Double.isFinite(support)&&Math.abs(support-m.getY())<=.18;
 }
 static boolean near(MechEntity m,ServerPlayerEntity p){
  if(p.getWorld()!=m.getWorld())return false;
  Vec3d d=p.getPos().subtract(m.getPos());return d.horizontalLengthSquared()<=121&&d.y>=-1.5&&d.y<=4.5;
 }
 static boolean ready(MechEntity m,ServerPlayerEntity p){
  return Authority268.live(m)&&p.isAlive()&&!p.isSpectator()&&p.getVehicle()==null&&m.authorized(p)&&!m.frozen()&&!OrbitalDrop.active(m)&&!p.getCommandTags().contains("ar18_frozen")&&near(m,p)&&m.systems257.still()&&(grounded(m)||m.isTouchingWater())&&m.systems257.canBoard(p)&&m.getPassengerList().size()<6&&(m.hasPassengers()||m.canOperate(p));
 }
 static boolean board(MechEntity m,ServerPlayerEntity p){
  if(!ready(m,p)){PilotMod.say(p,"Boarding requires an authorised pilot within 11 blocks, a landed stationary walker and a free seat.");return false;}
  if(!p.startRiding(m)){PilotMod.say(p,"No available authorised crew seat.");return false;}
  m.motion250.assign(p);m.hatch=20;m.s.mode=1;m.systems257.boarded(p);m.sync();
  PilotMod.say(p,"Boarded Space Enhancing Tech. SPACE to walk; G opens the expanded interior.");return true;
 }
}''')
p=root/'MechEntity.java';s=p.read_text()
a=s.index(' void boarding250(');b=s.index('\n',a)
s=s[:a]+''' void boarding250(net.minecraft.server.world.ServerWorld w){for(var it=board250.entrySet().iterator();it.hasNext();){var x=it.next();if(age<x.getValue())continue;it.remove();ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(x.getKey());if(p!=null)Board2616.board(this,p);}}'''+s[b:]
a=s.index('public ActionResult interactMob(');b=s.index('\n',a);line=s[a:b]
# Preserve repairs, loading, cargo and airlock authority; replace only the
# ordinary boarding tail with a shared validated boarding action.
i=line.index('board250.putIfAbsent(')
j=line.rfind('if(',0,i)
# Locate the specific final guard; its condition can contain method calls.
k=line.rfind('if(!isOnGround()',0,i)
if k<0:k=line.rfind('if(frozen()',0,i)
if k<0:k=line.rfind('if(OrbitalDrop.active',0,i)
if k<0:
 k=line.rfind('if(!',0,i)
assert k>=0,line
line=line[:k]+'return Board2616.board(this,p)?ActionResult.CONSUME:ActionResult.FAIL;}'
s=s[:a]+line+s[b:];p.write_text(s)
# Let a stationary supported hull deploy the ramp even when vanilla's
# onGround flag is cleared by the sectional movement solver.
edit('Access267.java','&&m.isOnGround()&&!m.frozen()','&&Board2616.grounded(m)&&!m.frozen()')
# A genuine separate dimension: owner-specific cells, not exterior-scale
# geometry or camera illusion. All legacy cockpit/crew rooms remain intact.
(root/'Pocket2616.java').write_text('''package dev.arachnid;
import java.util.*;
import net.minecraft.block.*;
import net.minecraft.entity.*;
import net.minecraft.item.BlockItem;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.*;
import net.minecraft.util.math.*;
import net.minecraft.world.World;
import net.minecraft.world.Heightmap;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
final class Pocket2616 {
 static final RegistryKey<World> KEY=RegistryKey.of(RegistryKeys.WORLD,PilotMod.id("expanded_interior"));
 static final int W=36,L=28,Y=80,HEIGHT=6;
 static boolean inside(ServerPlayerEntity p){return p.getWorld().getRegistryKey().equals(KEY);}
 static int cell(MechLedger ledger,MechLedger.Entry e){
  if(e.pilotData.contains("SETCell2616"))return e.pilotData.getInt("SETCell2616");
  int i=0;HashSet<Integer> used=new HashSet<>();
  for(var r:ledger.records.values())if(r.pilotData.contains("SETCell2616"))used.add(r.pilotData.getInt("SETCell2616"));
  while(used.contains(i))i++;e.pilotData.putInt("SETCell2616",i);ledger.markDirty();return i;
 }
 static BlockPos base(int i){return new BlockPos((i%512)*96,Y,(i/512)*96);}
 static boolean contains(BlockPos a,Vec3d p){return p.x>=a.getX()+.5&&p.x<a.getX()+W+.5&&p.z>=a.getZ()+.5&&p.z<a.getZ()+L+.5&&p.y>=Y&&p.y<=Y+HEIGHT+1;}
 static void place(ServerWorld w,BlockPos a,int x,int y,int z,Block b){w.setBlockState(a.add(x,y,z),b.getDefaultState(),Block.NOTIFY_LISTENERS);}
 static void create(ServerWorld w,BlockPos a){
  if(w.getBlockState(a.add(-1,0,-1)).isOf(Blocks.BEDROCK))return;
  // Real enclosed floor and roof, four rooms off a central 5-block aisle.
  for(int x=0;x<=W;x++)for(int z=0;z<=L;z++){
   place(w,a,x,0,z,(x>=16&&x<=20)?Blocks.LIGHT_GRAY_CONCRETE:Blocks.GRAY_CONCRETE);
   place(w,a,x,HEIGHT,z,((x+z)%7==0)?Blocks.SEA_LANTERN:Blocks.SMOOTH_STONE);
   if(x==0||x==W||z==0||z==L)for(int y=1;y<HEIGHT;y++)place(w,a,x,y,z,y==2?Blocks.ORANGE_CONCRETE:Blocks.POLISHED_DEEPSLATE);
  }
  for(int z=1;z<L;z++)for(int x:new int[]{15,21}){
   boolean door=z>=5&&z<=7||z>=19&&z<=21;
   for(int y=1;y<HEIGHT;y++)if(!door||y>=4)place(w,a,x,y,z,y==2?Blocks.ORANGE_CONCRETE:Blocks.IRON_BLOCK);
  }
  for(int x=1;x<W;x++)if(x<15||x>21)for(int y=1;y<HEIGHT;y++)place(w,a,x,y,14,Blocks.SMOOTH_STONE);
  // Functional, ordinary Minecraft room furnishings; no generated loot.
  for(int x=2;x<=12;x+=2)place(w,a,x,1,2,Blocks.BARREL);
  for(int x=24;x<=34;x+=2)place(w,a,x,1,2,Blocks.BARREL);
  place(w,a,3,1,4,Blocks.CRAFTING_TABLE);place(w,a,4,1,4,Blocks.FURNACE);place(w,a,5,1,4,Blocks.SMITHING_TABLE);
  place(w,a,32,1,16,Blocks.CRAFTING_TABLE);place(w,a,33,1,16,Blocks.FURNACE);
  for(int x=3;x<=12;x+=3){place(w,a,x,1,20,Blocks.LIGHT_GRAY_WOOL);place(w,a,x,1,21,Blocks.LIGHT_GRAY_WOOL);place(w,a,x,1,22,Blocks.WHITE_WOOL);}
  for(int x=25;x<=33;x+=4){place(w,a,x,1,22,Blocks.GRAY_CONCRETE);place(w,a,x,2,22,Blocks.TINTED_GLASS);}
  // Central exit marker and emergency return instruction are also in HUD messages.
  for(int x=16;x<=20;x++)place(w,a,x,0,2,Blocks.ORANGE_CONCRETE);
  place(w,a,-1,0,-1,Blocks.BEDROCK);
 }
 static void enter(ServerPlayerEntity p){
  if(inside(p)){PilotMod.say(p,"Already inside. G > Return to walker.");return;}
  if(!(p.getVehicle() instanceof MechEntity m)||!m.isOwner(p)||!m.canOperate(p)||!Authority268.live(m)||m.frozen()||OrbitalDrop.active(m)||!m.systems257.still()||!m.base259.roomSafe(p)){PilotMod.say(p,"Board your stationary, safe walker as its owner first.");return;}
  MinecraftServer server=p.getServer();ServerWorld w=server.getWorld(KEY);
  if(w==null){PilotMod.say(p,"Expanded dimension not available; check mod datapack loading.");return;}
  var ledger=MechLedger.get(server);var e=ledger.entry(p.getUuid());BlockPos a=base(cell(ledger,e));
  create(w,a);e.pilotData.putBoolean("SETInside2616",true);
  e.pilotData.putString("SETReturnDim2616",m.getWorld().getRegistryKey().getValue().toString());
  e.pilotData.putLong("SETReturnPos2616",m.getBlockPos().asLong());ledger.markDirty();
  m.secure();m.setVelocity(Vec3d.ZERO);p.stopRiding();
  p.teleport(w,a.getX()+18.5,Y+1,a.getZ()+5.5,0,0);
  PilotMod.say(p,"SPACE ENHANCING TECH | expanded interior. G > Return to walker. Workshop left, storage right, quarters and observation aft.");
 }
 static boolean dryStand(ServerWorld w,BlockPos b){
  return w.getWorldBorder().contains(b)&&w.getBlockState(b.down()).isSolidBlock(w,b.down())&&w.getBlockState(b).isAir()&&w.getBlockState(b.up()).isAir()&&w.getFluidState(b).isEmpty();
 }
 static void leave(ServerPlayerEntity p){
  if(!inside(p))return;
  MinecraftServer server=p.getServer();var ledger=MechLedger.get(server);var e=ledger.entry(p.getUuid());
  MechEntity m=PilotMod.find(p);ServerWorld w=m!=null&&Authority268.live(m)?(ServerWorld)m.getWorld():server.getWorld(RegistryKey.of(RegistryKeys.WORLD,new Identifier(e.pilotData.getString("SETReturnDim2616").isBlank()?"minecraft:overworld":e.pilotData.getString("SETReturnDim2616"))));
  if(w==null)w=server.getOverworld();BlockPos centre=m!=null&&m.getWorld()==w?m.getBlockPos():BlockPos.fromLong(e.pilotData.getLong("SETReturnPos2616"));
  BlockPos target=null;
  for(int r:new int[]{8,10,12,16}){for(int i=0;i<8;i++){int x=centre.getX()+(int)Math.round(Math.sin(i*Math.PI/4)*r),z=centre.getZ()+(int)Math.round(Math.cos(i*Math.PI/4)*r);int y=w.getTopY(Heightmap.Type.MOTION_BLOCKING_NO_LEAVES,x,z);BlockPos b=new BlockPos(x,y,z);if(dryStand(w,b)){target=b;break;}}if(target!=null)break;}
  if(target==null){w=server.getOverworld();BlockPos spawn=w.getSpawnPos();target=new BlockPos(spawn.getX(),w.getTopY(Heightmap.Type.MOTION_BLOCKING_NO_LEAVES,spawn.getX(),spawn.getZ()),spawn.getZ());}
  e.pilotData.remove("SETInside2616");ledger.markDirty();p.teleport(w,target.getX()+.5,target.getY(),target.getZ()+.5,p.getYaw(),0);
  if(m!=null&&Board2616.ready(m,p))Board2616.board(m,p);else PilotMod.say(p,"Returned to exterior. G > Board walker when nearby.");
 }
 static boolean execute(ServerPlayerEntity p,String a){
  if(a.equals("set_enter")){enter(p);return true;}if(a.equals("set_exit")){leave(p);return true;}
  if(a.equals("set_board")){MechEntity m=PilotMod.linked(p);if(m!=null)Board2616.board(m,p);else PilotMod.say(p,"No loaded owned walker in this dimension.");return true;}
  if(inside(p)){PilotMod.say(p,"Return to the walker before using exterior systems.");return true;}
  return false;
 }
 static void register(){
  PlayerBlockBreakEvents.BEFORE.register((w,p,b,s,be)->!w.getRegistryKey().equals(KEY));
  UseBlockCallback.EVENT.register((p,w,h,hit)->w.getRegistryKey().equals(KEY)&&p.getStackInHand(h).getItem() instanceof BlockItem?ActionResult.FAIL:ActionResult.PASS);
  ServerTickEvents.END_SERVER_TICK.register(server->{if(server.getTicks()%20!=0)return;
   for(ServerPlayerEntity p:server.getPlayerManager().getPlayerList())if(inside(p)){
    var e=MechLedger.get(server).records.get(p.getUuid());
    if(e==null||!e.pilotData.getBoolean("SETInside2616")||!e.pilotData.contains("SETCell2616")||!PilotMod.pilot(p)||!contains(base(e.pilotData.getInt("SETCell2616")),p.getPos()))leave(p);
   }
  });
 }
}''')
dim=Path('src/main/resources/data/arachnid_pilot/dimension');dim.mkdir(parents=True,exist_ok=True)
(dim/'expanded_interior.json').write_text(json.dumps({'type':'minecraft:overworld','generator':{'type':'minecraft:flat','settings':{'biome':'minecraft:the_void','features':False,'lakes':False,'layers':[{'block':'minecraft:air','height':1}],'structure_overrides':[]}}}))
edit('PilotMod.java','PilotGear2613.register();','PilotGear2613.register();Pocket2616.register();')
edit('PilotMod.java','static void publicAction(ServerPlayerEntity p,String a,String k){','static void publicAction(ServerPlayerEntity p,String a,String k){if(a.startsWith("set_")||Pocket2616.inside(p)){if(Pocket2616.execute(p,a))return;}')
edit('ControlPanelServer.java','static void execute(ServerPlayerEntity p,String a,String k){','static void execute(ServerPlayerEntity p,String a,String k){if(Pocket2616.execute(p,a))return;')
p=root/'ControlPanelServer.java';s=p.read_text();a=s.index(' static void send(');b=s.index('NbtCompound n=new NbtCompound();',a)+len('NbtCompound n=new NbtCompound();');s=s[:b]+'n.putBoolean("SETInside2616",Pocket2616.inside(p));'+s[b:];p.write_text(s)
edit('ControlPanelScreen.java','private List<Entry> entries(){List<Entry> e=new ArrayList<>();','''private List<Entry> entries(){List<Entry> e=new ArrayList<>();
 if(b("SETInside2616")){e.add(entry("Return to walker","set_exit","",()->true));return e;}
 if(tab==0){if(!mounted())e.add(entry("Board walker (within 11m)","set_board","",this::human));else e.add(entry("Enter expanded interior","set_enter","",this::owner));}
''')
# Brand in terminal, language and body; retain registry identifiers and saves.
p=root/'ControlPanelScreen.java';s=p.read_text().replace('ARACHNID TERMINAL','SPACE ENHANCING TECH').replace('ARACHNID Terminal','Space Enhancing Tech');p.write_text(s)
lang=Path('src/main/resources/assets/arachnid_pilot/lang/en_us.json');d=json.loads(lang.read_text());d['entity.arachnid_pilot.walker']='Space Enhancing Tech Walker';d['key.arachnid_pilot.terminal']='Open Space Enhancing Tech Terminal';d['category.arachnid_pilot']='Space Enhancing Tech';lang.write_text(json.dumps(d,indent=2))
# Textured exterior fairing panels, stepped chamfers, dark vent inserts,
# white running lights and physical branding. Keep all original collision,
# pressure hull and ramp openings intact.
(root/'SETVisual2616.java').write_text('''package dev.arachnid;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.Vec3d;
final class SETVisual2616 {
 static final Identifier METAL=PilotMod.id("textures/entity/set_panel.png"),LOGO=PilotMod.id("textures/entity/set_logo.png");
 static void box(MatrixStack m,VertexConsumer b,int l,int c,double x,double y,double z,double X,double Y,double Z){MechRenderer.box(m,b,(float)x,(float)y,(float)z,(float)X,(float)Y,(float)Z,c>>16&255,c>>8&255,c&255,l);}
 static void quad(MatrixStack m,VertexConsumer b,int light,Vec3d a,Vec3d c,Vec3d d,Vec3d e){
  Vec3d n=c.subtract(a).crossProduct(d.subtract(a)).normalize();var mat=m.peek();Vec3d[] q={a,c,d,e};
  for(int i=0;i<4;i++)b.vertex(mat.getPositionMatrix(),(float)q[i].x,(float)q[i].y,(float)q[i].z).color(255,255,255,255).texture(i==0||i==3?0:1,i<2?0:1).overlay(OverlayTexture.DEFAULT_UV).light(light).normal(mat.getNormalMatrix(),(float)n.x,(float)n.y,(float)n.z).next();
 }
 static Vec3d v(double x,double y,double z){return new Vec3d(x,y,z);}
 static void draw(MechEntity p,MatrixStack m,VertexConsumerProvider consumers,int l){
  VertexConsumer b=consumers.getBuffer(RenderLayer.getEntitySolid(METAL));int olive=0xb6bb91,dark=0x656f69,edge=0xd0d3b5;
  for(int side:new int[]{-1,1}){
   double x=side<0?-2.916:2.892;
   // Long segmented upper side armour. Leave forward observation window visible.
   for(int i=0;i<4;i++){double z=1.42+i*.80;box(m,b,l,i%2==0?olive:edge,x,3.50,z,x+.025,4.83,z+.75);}
   for(int i=0;i<10;i++){double z=2.2+i*.17;box(m,b,l,dark,x-.008,3.36,z,x+.035,3.48,z+.12);}
   box(m,b,l,edge,x,4.90,1.42,x+.035,5.04,4.66);
   box(m,b,l,dark,x,3.19,1.42,x+.035,3.29,4.66);
   // Lower panels on port only, starboard doorway/ramp must stay clear.
   if(side<0)for(int i=0;i<4;i++){double z=-.82+i*.76;box(m,b,l,olive,x,1.58,z,x+.025,2.89,z+.69);}
   for(int i=0;i<5;i++){double z=2.55+i*.32;box(m,b,l,dark,x,1.45,z,x+.026,1.61,z+.23);}
  }
  // Layered front armour and sloping transition to the upper deck.
  box(m,b,l,dark,-1.68,1.47,-2.36,1.68,1.78,-2.34);
  box(m,b,l,edge,-1.67,2.92,-2.36,1.67,3.07,-2.34);
  quad(m,b,l,v(-1.68,3.18,-2.34),v(1.68,3.18,-2.34),v(2.70,3.74,-1.40),v(-2.70,3.74,-1.40));
  for(int i=0;i<8;i++){double x=-2.56+i*.65;box(m,b,l,olive,x,4.99,-1.28,x+.57,5.10,4.56);}
  VertexConsumer white=consumers.getBuffer(RenderLayer.getEntitySolid(new Identifier("arachnid_companion","textures/white.png")));
  for(int s:new int[]{-1,1}){
   double x=s*1.28;box(m,white,0xf000f0,0xe4f7ff,x-.27,1.72,-2.37,x+.27,1.78,-2.35);
   box(m,white,0xf000f0,0xf4aa47,x-.18,3.00,-2.37,x+.18,3.04,-2.35);
  }
  VertexConsumer logo=consumers.getBuffer(RenderLayer.getEntitySolid(LOGO));
  quad(m,logo,l,v(-2.943,4.70,4.54),v(-2.943,4.70,1.58),v(-2.943,3.78,1.58),v(-2.943,3.78,4.54));
  quad(m,logo,l,v(2.943,4.70,1.58),v(2.943,4.70,4.54),v(2.943,3.78,4.54),v(2.943,3.78,1.58));
 }
}''')
edit('MechRenderer.java','CabinVisual254.shell(p,m,b,light);','CabinVisual254.shell(p,m,b,light);SETVisual2616.draw(p,m,consumers,light);b=consumers.getBuffer(RenderLayer.getEntitySolid(WHITE));')
# Create real textured panel image and legible pixel-art logo, deterministic.
tex=Path('src/main/resources/assets/arachnid_pilot/textures/entity');tex.mkdir(parents=True,exist_ok=True)
def png(path,p):
 h=len(p);w=len(p[0])
 def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
 raw=b''.join(b'\0'+b''.join(bytes(c) for c in row) for row in p)
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
p=[]
for y in range(64):
 row=[]
 for x in range(64):
  n=((x*37+y*19+x*y*7)%13)-6
  c=169+n
  if x in (0,1,62,63) or y in (0,1,62,63):c=62
  elif x==2 or y==2:c=205
  elif (x in (5,58) and y in (5,58)):c=72
  row.append((c,c,c,255))
 p.append(row)
png(tex/'set_panel.png',p)
font={'S':['111','100','111','001','111'],'P':['110','101','110','100','100'],'A':['010','101','111','101','101'],'C':['111','100','100','100','111'],'E':['111','100','110','100','111'],'N':['101','111','111','111','101'],'H':['101','101','111','101','101'],'I':['111','010','010','010','111'],'G':['111','100','101','101','111'],'T':['111','010','010','010','010']}
p=[[(55,65,52,255) for _ in range(128)] for _ in range(48)]
def rect(x,y,w,h,c):
 for yy in range(y,y+h):
  for xx in range(x,x+w):
   if 0<=xx<128 and 0<=yy<48:p[yy][xx]=c
for x in range(128):rect(x,0,1,2,(143,153,127,255));rect(x,46,1,2,(20,27,23,255))
for text,x,y in [('SPACE',8,5),('ENHANCING',8,18),('TECH',8,31)]:
 for i,ch in enumerate(text):
  for j,line in enumerate(font[ch]):
   for k,b in enumerate(line):
    if b=='1':rect(x+i*8+k*2,y+j*2,2,2,(225,230,208,255))
for i in range(3):
 for y in range(12):rect(95+i*9-y//2,31+y,5,1,(233,156,54,255))
png(tex/'set_logo.png',p)
# Smoke assertions for stable ground and independent dimension registration.
edit('PhysicsSmoke268.java','check(Math.abs(HullPhysics268.support(m,m.getPos(),180)-100)<.01,"six feet on support");','''check(Math.abs(HullPhysics268.support(m,m.getPos(),180)-100)<.01,"six feet on support");
  check(Board2616.grounded(m),"sectional foot support permits boarding");
  var pocket=server.getWorld(Pocket2616.KEY);check(pocket!=null,"expanded interior dimension registered");
  var cell=Pocket2616.base(0);check(Pocket2616.contains(cell,new Vec3d(18.5,81,5.5)),"expanded cell entry inside");
  check(!Pocket2616.contains(cell,new Vec3d(90,81,5.5)),"other cell inaccessible");''')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.14-preview','2.6.16-preview'))
print('V2.6.16 Space Enhancing Tech: textured exterior, repaired boarding and actual owner-specific expanded interior dimension.')
