from pathlib import Path
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
# Persist a safe docked position. On recovery a moving platform goes to
# its nearest deck; transient passenger attachments are not restored.
edit('BaseServices259.java','m.interior2624.read(n);','m.interior2624.read(n);m.deckLift2625.read(n);')
edit('BaseServices259.java','m.interior2624.snapshot(n);','m.interior2624.snapshot(n);m.deckLift2625.snapshot(n);')
edit('DeckLift2625.java','void snapshot(NbtCompound n){','void read(NbtCompound n){step=n.getInt("DeckLiftStep2625")>=TRAVEL/2?TRAVEL:0;target=step;rider=null;}\n void snapshot(NbtCompound n){')
# The two-dimensional floorplan uses exact shared walking coordinates.
# Restrict lift command to the landing and not neighbouring medical room.
edit('DeckLift2625.java','Math.abs(a[0])<.65&&Math.abs(Deck260.physicalZ(a[1])-Z)<.94','Math.abs(a[0])<.34&&Deck260.physicalZ(a[1])>3.48&&Deck260.physicalZ(a[1])<4.56')
# If the platform is called away, guard its full walkable corridor width.
edit('DeckLift2625.java','Math.abs(x)<HALF&&p>FRONT&&p<BACK','Math.abs(x)<.65&&p>FRONT&&p<BACK')
# Room security cameras: 15 named camera viewpoints in actual original
# geometry. Server validates the selected index and crew membership.
(root/'RoomCamera2626.java').write_text('''package dev.arachnid;
import net.minecraft.entity.Entity;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.util.math.Vec3d;
final class RoomCamera2626{
 static final double[][] POINTS={
  {0,2.84,-1.0},{0,2.85,.35},{-1.18,2.83,1.36},{1.18,2.83,1.36},
  {-1.15,2.84,2.58},{1.15,2.84,2.59},{1.15,2.84,3.71},
  {-1.35,4.72,-.83},{1.12,4.72,.20},{1.15,4.72,-1.05},
  {2.16,2.82,1.20},{-.94,4.72,1.5},{1.12,4.72,3.20},
  {1.14,4.72,1.54},{0,4.72,1.55}
 };
 static boolean valid(int i){return i>=0&&i<POINTS.length;}
 static Vec3d point(int i){if(!valid(i))return null;double[] a=POINTS[i];return new Vec3d(a[0]*1.5,a[1]*1.5,a[2]*1.5);}
 static boolean execute(ServerPlayerEntity p,String action,String arg){
  if(!action.equals("set26_camera"))return false;
  if(!(p.getVehicle() instanceof MechEntity m)||!Authority268.live(m)||!Cabin254.valid(m,p))return true;
  int i;try{i=Integer.parseInt(arg);}catch(NumberFormatException e){return true;}
  if(i!=-1&&!valid(i))return true;
  if(i>=0&&!m.systems257.power(SystemsRules257.WORKSHOP)){PilotMod.say(p,"Security cameras require workshop power.");return true;}
  m.systems257.camera.put(p.getUuid(),i<0?0:5+i);m.life256.sync();
  PilotMod.say(p,i<0?"Normal view restored.":"Security camera: "+BaseRules259.NAMES[i]+" | look around with mouse; G to change or exit.");
  return true;
 }
}''')
edit('ControlPanelServer.java','if(DeckLift2625.execute(p,a)||','if(RoomCamera2626.execute(p,a,k)||DeckLift2625.execute(p,a)||')
edit('SystemsClient257.java','if(i==0)return null;','''if(i==0)return null;
  if(i>=5){Vec3d offset=RoomCamera2626.point(i-5);if(offset==null)return null;return m.getPos().add(PassengerTurrets.worldVector(m,offset));}''')
# Keep local interior visible in room cameras. Cancel weapon and movement
# input while monitoring; the player stays in their real seat/walk position.
edit('Cabin254.java','void move(ServerPlayerEntity p,int mask){','void move(ServerPlayerEntity p,int mask){if(m.systems257.camera.getOrDefault(p.getUuid(),0)>=5)return;')
edit('CockpitControls251.java','if(!driver(m,p)||hit(m,p.getEyePos(),p.getRotationVec(1))>=0','if(m.systems257.camera.getOrDefault(p.getUuid(),0)>=5||!driver(m,p)||hit(m,p.getEyePos(),p.getRotationVec(1))>=0')
# In-world cockpit view already exists; route room camera selection through
# authenticated server actions, with a real graphical map on the client.
p=root/'ControlPanelScreen.java';s=p.read_text()
a=s.index('private void send(String action,String arg){')+len('private void send(String action,String arg){')
s=s[:a]+'''if(action.equals("set24_map")&&client!=null){client.setScreen(new InteriorMap2626(this));return;}'''+s[a:]
s=s.replace('e.add(entry("Interior map / room directions","set24_map","",this::mounted));','''e.add(entry("Interactive two-deck map","set24_map","",this::mounted));
  e.add(entry("Restore normal camera","set26_camera","-1",this::mounted));
  for(int i=0;i<BaseRules259.NAMES.length;i++){final int n=i;e.add(entry("Camera: "+BaseRules259.NAMES[n],"set26_camera",Integer.toString(n),this::mounted));}''')
p.write_text(s)
(root/'InteriorMap2626.java').write_text('''package dev.arachnid;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.text.Text;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
final class InteriorMap2626 extends Screen{
 final Screen parent;boolean upper;int selected=-1;
 static final int[] COLORS={0x526c76,0x56665e,0x866b49,0x667952,0x766846,0x607985,0x81636d,0x6b7752,0x6b7186,0x4c8080,0x8a7655,0x776b85,0x68776c,0x52808a,0x56665e};
 static final String[] SHORT={"COCKPIT","AISLE","ENGINE","LIVING","WORKSHOP","STORAGE","MEDICAL","KITCHEN","DRONES","OBSERVE","AIRLOCK","BERTHS","GEAR","SHOWER","WALKWAY"};
 InteriorMap2626(Screen p){super(Text.literal("Space Enhancing Tech / cabin map"));parent=p;}
 int scale(){return Math.max(12,Math.min(36,Math.min((width-110)/7,(height-80)/8)));}
 int left(){return width/2-3*scale();}int top(){return 38;}
 int px(double x){return left()+(int)Math.round((x+3)*scale());}
 int py(double z){return top()+(int)Math.round((z+2.4)*scale());}
 @Override protected void init(){
  addDrawableChild(ButtonWidget.builder(Text.literal("Lower deck"),b->{upper=false;selected=-1;}).dimensions(8,10,80,20).build());
  addDrawableChild(ButtonWidget.builder(Text.literal("Upper deck"),b->{upper=true;selected=-1;}).dimensions(92,10,80,20).build());
  addDrawableChild(ButtonWidget.builder(Text.literal("Back"),b->close()).dimensions(width-62,10,54,20).build());
  addDrawableChild(ButtonWidget.builder(Text.literal("View selected camera"),b->{if(selected>=0){send(selected);client.setScreen(null);}}).dimensions(8,height-28,138,20).build());
  addDrawableChild(ButtonWidget.builder(Text.literal("Normal view"),b->{send(-1);client.setScreen(null);}).dimensions(width-104,height-28,96,20).build());
 }
 void send(int i){if(!ClientPlayNetworking.canSend(ControlPanelServer.ACTION))return;var b=PacketByteBufs.create();b.writeString("set26_camera");b.writeString(Integer.toString(i));ClientPlayNetworking.send(ControlPanelServer.ACTION,b);}
 @Override public void close(){client.setScreen(parent);}
 @Override public boolean shouldPause(){return false;}
 int room(double x,double z){double p=z+(upper?Deck260.OFFSET:0);return BaseRules259.targetRoom(x,p);}
 @Override public boolean mouseClicked(double x,double y,int button){
  if(button==0&&x>=px(-2.9)&&x<=px(2.9)&&y>=py(-2.3)&&y<=py(4.62)){double a=(x-left())/scale()-3,z=(y-top())/scale()-2.4;double p=z+(upper?Deck260.OFFSET:0);if(CabinLayout254.free(a,p)){selected=room(a,z);return true;}}
  return super.mouseClicked(x,y,button);
 }
 @Override public void render(DrawContext d,int mx,int my,float delta){
  d.fill(0,0,width,height,0xee182421);int q=scale();boolean[] printed=new boolean[SHORT.length];
  for(int ix=0;ix<30;ix++)for(int iz=0;iz<36;iz++){
   double x=-2.9+ix*.2,z=-2.3+iz*.2,p=z+(upper?Deck260.OFFSET:0);
   if(!CabinLayout254.free(x,p))continue;int room=room(x,z);int c=room==selected?0x9baf88:COLORS[room];d.fill(px(x-.1),py(z-.1),px(x+.1)+1,py(z+.1)+1,0xff000000|c);
  }
  for(int i=0;i<RoomCamera2626.POINTS.length;i++){
   double[] a=RoomCamera2626.POINTS[i];if((a[1]>3.30)!=upper)continue;
   d.drawCenteredTextWithShadow(textRenderer,SHORT[i],px(a[0]),py(a[2]),0xffedf5e6);
  }
  d.fill(px(-.43),py(3.73),px(.43),py(4.62),0xffb49a5b);
  d.drawCenteredTextWithShadow(textRenderer,"LIFT",px(0),py(4.05),0xff182421);
  if(client!=null&&client.player!=null&&client.player.getVehicle() instanceof MechEntity m){
   double[] a=Cabin254.pos(m,client.player);
   if(a==null)a=new double[]{0,-1.5};
   if(Deck260.upper(a[1])==upper){
    int x=px(a[0]),y=py(Deck260.physicalZ(a[1]));d.fill(x-3,y-3,x+4,y+4,0xff63f2cf);
   }
   String name=CabinLayout254.room(a[0],a[1]);d.drawCenteredTextWithShadow(textRenderer,"YOU: "+name+" | "+(upper?"UPPER":"LOWER"),width/2,height-44,0xffbce8d6);
  }
  if(selected>=0)d.drawTextWithShadow(textRenderer,"Selected: "+SHORT[selected],8,32,0xffd5e6c8);
  super.render(d,mx,my,delta);
 }
}''')
# Sidearm upgrade is item-bound, consumes real spares and reactor energy.
# Use the same item when fired through the terminal or directly held.
(root/'SidearmService2626.java').write_text('''package dev.arachnid;
import net.minecraft.item.*;
import net.minecraft.server.network.ServerPlayerEntity;
final class SidearmService2626{
 static ItemStack weapon(ServerPlayerEntity p){
  if(p.getMainHandStack().isOf(PilotAbilities.SIDEARM))return p.getMainHandStack();
  for(int i=0;i<p.getInventory().size();i++){ItemStack s=p.getInventory().getStack(i);if(s.isOf(PilotAbilities.SIDEARM))return s;}return ItemStack.EMPTY;
 }
 static int level(ItemStack s){return s.hasNbt()?Math.max(0,Math.min(2,s.getNbt().getInt("SETUpgrade2626"))):0;}
 static int cooldown(ItemStack s){return 20-level(s)*2;}
 static int damage(ItemStack s){return 4+level(s);}
 static int range(ItemStack s){return 24+level(s)*4;}
 static void upgrade(Interior2624 x,ServerPlayerEntity p){
  if(!x.room(p,"EQUIPMENT ROOM"))return;
  ItemStack s=p.getMainHandStack();if(!s.isOf(PilotAbilities.SIDEARM)){PilotMod.say(p,"Hold your sidearm at the equipment bench.");return;}
  int old=level(s),cost=old+1;if(old>=2){PilotMod.say(p,"Sidearm already at maximum upgrade.");return;}
  if(PilotMod.count(p,PilotMod.SPARE)<cost||!x.pay(40*cost)){PilotMod.say(p,"Upgrade requires "+cost+" spare components and "+40*cost+" reactor energy.");return;}
  PilotMod.take(p,PilotMod.SPARE,cost);s.getOrCreateNbt().putInt("SETUpgrade2626",old+1);
  p.getInventory().markDirty();PilotMod.say(p,"Sidearm Mk "+(old+2)+": "+damage(s)+" damage, "+range(s)+" blocks, "+cooldown(s)+" ticks cooldown.");
 }
}''')
edit('PilotAbilities.java','new Item(new Item.Settings().maxCount(1)))','new Item(new Item.Settings().maxCount(1)))') # no new item identity
p=root/'PilotAbilities.java';s=p.read_text();a=s.index(' static void sidearm(');b=s.index('\n static ',a+1)
part=s[a:b];assert 'aimed(p,24,' in part and 'cd(p,"sideCd",20)' in part
part=part.replace('LivingEntity e=aimed(p,24,','ItemStack weapon=SidearmService2626.weapon(p);LivingEntity e=aimed(p,SidearmService2626.range(weapon),').replace('cd(p,"sideCd",20)','cd(p,"sideCd",SidearmService2626.cooldown(weapon))').replace('set(SIDEARM,20)','set(SIDEARM,SidearmService2626.cooldown(weapon))').replace('playerAttack(p),4)','playerAttack(p),SidearmService2626.damage(weapon))')
s=s[:a]+part+s[b:];p.write_text(s)
edit('Interior2624.java','case "set24_weapon"->x.repairGear(p,true);','case "set24_weapon"->SidearmService2626.upgrade(x,p);')
edit('ControlPanelScreen.java','Service held sidearm (equipment room)','Upgrade held sidearm (equipment room)')
# Prevent local player camera from inheriting irregular world-position
# interpolation on deck transitions. Smooth bounded LOCAL coordinates, then
# transform using the rendered vehicle orientation, not a delayed world pose.
(root/'CabinCamera2626.java').write_text('''package dev.arachnid;
import net.minecraft.entity.Entity;
import net.minecraft.util.math.*;
public final class CabinCamera2626{
 static int entity=-1,tick=-1;static Vec3d from,to;
 public static Vec3d camera(Entity e,boolean third,float dt){
  if(third||!(e.getVehicle() instanceof MechEntity m)||!Cabin254.walking(m,e)||SystemsClient257.view(m,e)!=0){entity=-1;from=to=null;return null;}
  double[] a=Cabin254.pos(m,e);if(a==null||AccessRules267.exterior(a[0],a[1]))return null;
  double floor=DeckLift2625.floor(m,e,a[0],a[1]);Vec3d goal=new Vec3d(a[0]*1.5,floor*1.5+e.getStandingEyeHeight(),Deck260.physicalZ(a[1])*1.5);
  if(entity!=e.getId()||to==null||goal.squaredDistanceTo(to)>2.25){entity=e.getId();from=to=goal;tick=e.age;}
  else if(tick!=e.age){from=to;to=goal;tick=e.age;}
  Vec3d v=from.lerp(to,MathHelper.clamp(dt,0,1));
  return m.getLerpedPos(dt).add(PassengerTurrets.worldVector(m,v));
 }
}''')
edit('mixin/WalkerCameraMixin.java','if(p!=null)setPos(p.x,p.y,p.z);','if(p==null)p=dev.arachnid.CabinCamera2626.camera(entity,third,dt);if(p!=null)setPos(p.x,p.y,p.z);')
# Window interior: remove middle vertical mullion and widen existing opening
# without changing the exterior silhouette or pressure collision.
p=root/'CabinVisual254.java';s=p.read_text();s=s.replace('new double[]{-1.62,0,1.62}','new double[]{-1.64,1.64}').replace('1.90,-2.34','1.72,-2.34').replace('1.90,-2.28','1.72,-2.28')
p.write_text(s)
p=root/'ClearGlass2623.java';s=p.read_text().replace('1.91,-2.338','1.73,-2.338').replace('2.91,-2.338','3.00,-2.338');p.write_text(s)
# Existing internal frame and front lip still define actual cabin boundaries.
# Draw real custom shell/missile item models for rack stocks.
p=root/'InteriorVisual2624.java';s=p.read_text()
a=s.index('  // Magazine indicators');b=s.index('  // New visual cabinet',a)
s=s[:a]+'''  int[] ammo=state.getIntArray("Magazine2624");
  net.minecraft.item.Item[] types={PilotMod.SHELL,PilotMod.ROUND,PilotMod.MISSILE};
  var mc=net.minecraft.client.MinecraftClient.getInstance();
  for(int i=0;i<Math.min(3,ammo.length);i++)for(int k=0;k<Math.min(6,(ammo[i]+7)/8);k++){
   m.push();m.translate(2.21,3.48+k*.15,3.31+i*.40);m.multiply(net.minecraft.util.math.RotationAxis.POSITIVE_Y.rotationDegrees(90));m.scale(.20f,.20f,.20f);
   mc.getItemRenderer().renderItem(new net.minecraft.item.ItemStack(types[i]),net.minecraft.client.render.model.json.ModelTransformationMode.FIXED,l,OverlayTexture.DEFAULT_UV,m,c,p.getWorld(),i*8+k);m.pop();
  }
  b=c.getBuffer(RenderLayer.getEntitySolid(PilotMod.id("textures/entity/set_interior2624.png")));
'''+s[b:];p.write_text(s)
# Add runtime regression checks rather than substituting a visual mock.
edit('PhysicsSmoke268.java','check(Board2616.grounded(m),"sectional foot support permits boarding");','''check(Board2616.grounded(m),"sectional foot support permits boarding");
  for(int i=0;i<RoomCamera2626.POINTS.length;i++)check(RoomCamera2626.point(i)!=null,"valid cabin security camera "+i);
  check(RoomCamera2626.point(-1)==null&&RoomCamera2626.point(15)==null,"camera index bounded");
  var gun=new net.minecraft.item.ItemStack(PilotAbilities.SIDEARM);
  check(SidearmService2626.damage(gun)==4&&SidearmService2626.range(gun)==24,"base sidearm");
  gun.getOrCreateNbt().putInt("SETUpgrade2626",2);
  check(SidearmService2626.damage(gun)==6&&SidearmService2626.cooldown(gun)==16&&SidearmService2626.range(gun)==32,"upgraded sidearm stats");
  gun.getOrCreateNbt().putInt("SETUpgrade2626",999);check(SidearmService2626.level(gun)==2,"upgrade clamped");
  NbtCompound liftSave=new NbtCompound();liftSave.putInt("DeckLiftStep2625",29);m.deckLift2625.read(liftSave);
  check(m.deckLift2625.step==40&&!m.deckLift2625.moving(),"safe lift recovery at upper deck");
  m.deckLift2625.read(new NbtCompound());''')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.25-preview','2.6.26-preview'))
print('V2.6.26 interactive map, security viewpoints, sidearm upgrades, local camera smoothing, rack models and lift recovery.')
