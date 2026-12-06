from pathlib import Path
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
(root/'DeckLift2625.java').write_text('''package dev.arachnid;
import java.util.UUID;
import net.minecraft.entity.Entity;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
final class DeckLift2625{
 static final double X=0,Z=4.18,HALF=.43,FRONT=3.73,BACK=4.62;
 static final int TRAVEL=40,COST=12;
 final MechEntity m;int step,target;UUID rider;
 DeckLift2625(MechEntity m){this.m=m;}
 static double height(int step){double t=Math.max(0,Math.min(TRAVEL,step))/(double)TRAVEL;return 1.45+(Deck260.FLOOR-1.45)*t;}
 static boolean shaft(double x,double z){double p=Deck260.physicalZ(z);return Math.abs(x)<HALF&&p>FRONT&&p<BACK;}
 static boolean near(double[] a){return a!=null&&Math.abs(a[0])<.65&&Math.abs(Deck260.physicalZ(a[1])-Z)<.94&&!AccessRules267.exterior(a[0],a[1]);}
 boolean moving(){return step!=target;}
 boolean riding(Entity p){return p!=null&&p.getUuid().equals(rider)&&moving();}
 static int view(MechEntity m){return m.getWorld().isClient?m.oxygenView256().getInt("DeckLiftStep2625"):m.deckLift2625.step;}
 static boolean docked(MechEntity m,double z){int n= view(m);return n==(Deck260.upper(z)?TRAVEL:0);}
 static double floor(MechEntity m,Entity p,double x,double z){
  if(m.getWorld().isClient?m.oxygenView256().getInt("DeckLiftRider2625")==p.getId():m.deckLift2625.riding(p))return height(view(m));
  return Deck260.floor(x,z);
 }
 boolean canMove(double[] q){return !shaft(q[0],q[1])||!moving()&&docked(m,q[1]);}
 void command(ServerPlayerEntity p){
  double[] a=Cabin254.pos(m,p);
  if(!Authority268.live(m)||!Cabin254.valid(m,p)||!near(a)||!m.base259.roomSafe(p)||Bunk259.sleeping(m,p)||m.frozen()||OrbitalDrop.active(m)){PilotMod.say(p,"Stand beside the rear central lift on either deck.");return;}
  if(moving()){PilotMod.say(p,"Lift travelling.");return;}
  int here=Deck260.upper(a[1])?TRAVEL:0;
  for(Entity e:m.getPassengerList()){double[] pos=Cabin254.pos(m,e);if(e!=p&&pos!=null&&shaft(pos[0],pos[1])){PilotMod.say(p,"Lift platform occupied.");return;}}
  if(!m.systems257.power(SystemsRules257.WORKSHOP)||m.s.energy<COST+100||!m.s.pay(COST)){PilotMod.say(p,"Lift requires workshop power and 12 reactor energy.");return;}
  if(step!=here){target=here;rider=null;PilotMod.say(p,"Lift called to your deck. Wait at the landing.");}
  else{
   rider=p.getUuid();target=here==0?TRAVEL:0;
   m.cabin254.walkers.put(rider,new double[]{X,Z+(here==TRAVEL?Deck260.OFFSET:0)});
   m.cabin254.sync();PilotMod.say(p,"Lift travelling to "+(target==0?"lower":"upper")+" deck.");
  }
  m.life256.sync();m.sync();
 }
 void tick(ServerWorld w){
  if(!moving())return;
  if(!Authority268.live(m)||m.frozen()||OrbitalDrop.active(m))return;
  if(rider!=null){
   ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(rider);
   if(p==null||!Cabin254.valid(m,p)||!Cabin254.walking(m,p))rider=null;
  }
  step+=Integer.compare(target,step);
  if(!moving()&&rider!=null){
   UUID id=rider;rider=null;
   var p=w.getServer().getPlayerManager().getPlayer(id);
   if(p!=null&&Cabin254.valid(m,p)){m.cabin254.walkers.put(id,new double[]{X,Z+(step==TRAVEL?Deck260.OFFSET:0)});m.cabin254.sync();PilotMod.say(p,"Lift arrived. Walk forward into the corridor.");}
  }
  m.life256.sync();
 }
 void snapshot(NbtCompound n){
  n.putInt("DeckLiftStep2625",step);n.putInt("DeckLiftTarget2625",target);
  int id=-1;for(Entity e:m.getPassengerList())if(riding(e))id=e.getId();
  n.putInt("DeckLiftRider2625",id);
 }
 static boolean execute(ServerPlayerEntity p,String action){
  if(!action.equals("set_deck_lift"))return false;
  if(p.getVehicle() instanceof MechEntity m)m.deckLift2625.command(p);return true;
 }
}''')
edit('MechEntity.java','final Interior2624 interior2624=new Interior2624(this);','final DeckLift2625 deckLift2625=new DeckLift2625(this);final Interior2624 interior2624=new Interior2624(this);')
edit('MechEntity.java','interior2624.tick(w);','interior2624.tick(w);deckLift2625.tick(w);')
edit('MechEntity.java','Deck260.floor(walk[0],walk[1]))*1.5','DeckLift2625.floor(this,passenger,walk[0],walk[1]))*1.5')
edit('Systems257.java','m.interior2624.snapshot(n);','m.interior2624.snapshot(n);m.deckLift2625.snapshot(n);')
edit('ControlPanelServer.java','if(Interior2624.execute(p,a)||','if(DeckLift2625.execute(p,a)||Interior2624.execute(p,a)||')
edit('ControlPanelScreen.java','e.add(entry("Interior map / room directions"','e.add(entry("Internal deck lift","set_deck_lift","",this::mounted));e.add(entry("Interior map / room directions"')
edit('Cabin254.java','void move(ServerPlayerEntity p,int mask){','void move(ServerPlayerEntity p,int mask){if(m.deckLift2625.riding(p))return;')
edit('Cabin254.java','void toggle(ServerPlayerEntity p){','void toggle(ServerPlayerEntity p){if(m.deckLift2625.riding(p))return;')
edit('Cabin254.java','if(q[0]!=a[0]||q[1]!=a[1])','if(!m.deckLift2625.canMove(q))return;if(q[0]!=a[0]||q[1]!=a[1])')
edit('Cabin254.java','void service(ServerPlayerEntity p){','void service(ServerPlayerEntity p){if(DeckLift2625.near(walkers.get(p.getUuid()))){m.deckLift2625.command(p);return;}')
# Client right-click sends the already validated cabin interaction packet.
p=root/'CabinClient254.java';s=p.read_text();a=s.index(' static boolean interact(');i=s.index('double[] a=Cabin254.pos(m,c.player);',a)+len('double[] a=Cabin254.pos(m,c.player);');s=s[:i]+'if(DeckLift2625.near(a)){if(!use){use=true;send(2,0);}return true;}'+s[i:];p.write_text(s)
# Render a real shaft opening only in the original interior's interdeck slabs.
# Keep external geometry and staircase untouched; split any ceiling/floor
# spanning the shaft into four rectangular pieces.
p=root/'CabinVisual254.java';s=p.read_text()
a=s.index(' static void box(');b=s.index('\n',a)
line=s[a:b]
assert 'WalkerClient.box' in line
raw=line.replace('static void box(','static void solidBox(',1)
s=s[:a]+raw+'''
 static void box(MatrixStack m,VertexConsumer b,int l,int c,double x,double y,double z,double X,double Y,double Z){
  if(InteriorLight268.ACTIVE.get()==null||y<3.0||Y>3.33||X<=-.43||x>=.43||Z<=3.73||z>=4.62){solidBox(m,b,l,c,x,y,z,X,Y,Z);return;}
  double a=Math.max(x,-.43),d=Math.min(X,.43),e=Math.max(z,3.73),f=Math.min(Z,4.62);
  if(x<a)solidBox(m,b,l,c,x,y,z,a,Y,Z);if(d<X)solidBox(m,b,l,c,d,y,z,X,Y,Z);
  if(z<e)solidBox(m,b,l,c,a,y,z,d,Y,e);if(f<Z)solidBox(m,b,l,c,a,y,f,d,Y,Z);
 }
'''+s[b:]
s=s.replace('InteriorVisual2624.draw(p,m,consumers,l);','InteriorVisual2624.draw(p,m,consumers,l);DeckLiftVisual2625.draw(p,m,consumers,l);')
p.write_text(s)
(root/'DeckLiftVisual2625.java').write_text('''package dev.arachnid;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;
final class DeckLiftVisual2625{
 static void box(MatrixStack m,VertexConsumer b,int l,int c,double x,double y,double z,double X,double Y,double Z){CabinVisual254.solidBox(m,b,l,c,x,y,z,X,Y,Z);}
 static void draw(MechEntity p,MatrixStack m,VertexConsumerProvider c,int l){
  var n=p.oxygenView256();int step=n.getInt("DeckLiftStep2625"),target=n.getInt("DeckLiftTarget2625");double y=DeckLift2625.height(step);
  VertexConsumer b=c.getBuffer(RenderLayer.getEntitySolid(PilotMod.id("textures/entity/set_interior2624.png")));
  // Real platform, twin guide rails and moving piston.
  box(m,b,l,0x788a81,-.42,y-.10,3.75,.42,y,4.59);
  for(int i=0;i<6;i++)box(m,b,l,i%2==0?0xdab35d:0x444d43,-.41+i*.14,y+.005,3.75,-.28+i*.14,y+.016,3.83);
  for(int side:new int[]{-1,1}){
   double x=side*.43;box(m,b,l,0x929e99,x-.025,1.46,4.51,x+.025,4.62,4.57);
   box(m,b,l,0x5d6b61,x-.045,y,4.44,x+.045,y+.65,4.49);
   box(m,b,l,0xa1b0a5,x-.055,y+.62,3.90,x+.055,y+.67,4.49);
  }
  box(m,b,l,0x64746c,-.10,1.45,4.44,.10,Math.max(1.46,y),4.58);
  // Guard doors close automatically when the platform is away.
  for(int deck:new int[]{0,40}){
   double h=DeckLift2625.height(deck);boolean open=step==deck&&target==deck;
   box(m,b,l,0x515f55,-.45,h,3.72,-.39,h+1.25,3.78);box(m,b,l,0x515f55,.39,h,3.72,.45,h+1.25,3.78);
   if(!open){box(m,b,l,0x808c80,-.39,h+.10,3.73,.39,h+.17,3.78);box(m,b,l,0x808c80,-.39,h+.65,3.73,.39,h+.72,3.78);}
   box(m,b,l,0x424f45,.45,h+.60,3.76,.58,h+.90,3.87);
   box(m,b,0xf000f0,open?0x6ce3a4:0xd5aa55,.465,h+.75,3.745,.565,h+.83,3.76);
  }
  JetCockpit253.text(m,c,"LIFT / CALL",0,1.468,3.55,.35f,0xffd9e6c6);
  JetCockpit253.text(m,c,"LIFT / CALL",0,3.318,3.55,.35f,0xffd9e6c6);
 }
}''')
edit('PhysicsSmoke268.java','check(Board2616.grounded(m),"sectional foot support permits boarding");','''check(Board2616.grounded(m),"sectional foot support permits boarding");
  check(Math.abs(DeckLift2625.height(0)-1.45)<.001&&Math.abs(DeckLift2625.height(40)-Deck260.FLOOR)<.001,"lift aligned with both decks");
  check(DeckLift2625.height(20)>1.45&&DeckLift2625.height(20)<Deck260.FLOOR,"physical intermediate platform");
  check(Deck260.stair(-2.25,3.0),"stairs retained");
  check(m.deckLift2625.canMove(new double[]{0,4.18})&&!m.deckLift2625.canMove(new double[]{0,14.18}),"shaft guarded on missing deck");
  m.deckLift2625.target=40;m.deckLift2625.tick(w);check(m.deckLift2625.step==0,"unregistered lift cannot move");m.deckLift2625.target=0;''')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.24-preview','2.6.25-preview'))
print('V2.6.25 physical rear interdeck elevator, call controls, moving passenger platform and guarded shaft. Original stairs unchanged.')
