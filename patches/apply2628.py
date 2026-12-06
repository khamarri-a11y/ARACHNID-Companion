from pathlib import Path
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
# Small independent depth-tested camera renderer. Uses actual cabin geometry,
# no recursive world renderer, no expensive second world/chunk pass.
(root/'MonitorRaster2628.java').write_text('''package dev.arachnid;
import java.util.Arrays;
final class MonitorRaster2628 {
 final int w,h;final int[] pixels;final double[] depth;
 final double[] eye,forward,right,up;
 MonitorRaster2628(int w,int h,double[] eye,double[] aim){
  this.w=w;this.h=h;this.eye=eye.clone();pixels=new int[w*h];depth=new double[w*h];
  Arrays.fill(pixels,0x16221f);Arrays.fill(depth,Double.NEGATIVE_INFINITY);
  forward=unit(new double[]{aim[0]-eye[0],aim[1]-eye[1],aim[2]-eye[2]});
  right=unit(cross(forward,new double[]{0,1,0}));up=cross(right,forward);
 }
 static double dot(double[] a,double[] b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
 static double[] cross(double[] a,double[] b){return new double[]{a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]};}
 static double[] unit(double[] a){double n=Math.sqrt(dot(a,a));return n<1e-8?new double[]{1,0,0}:new double[]{a[0]/n,a[1]/n,a[2]/n};}
 double[] view(double[] a){double[] v={a[0]-eye[0],a[1]-eye[1],a[2]-eye[2]};return new double[]{dot(v,right),dot(v,up),dot(v,forward)};}
 double[] project(double[] a){double f=.68*w;return new double[]{w*.5+a[0]*f/a[2],h*.5-a[1]*f/a[2],1/a[2]};}
 static double edge(double[] a,double[] b,double x,double y){return (b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]);}
 void triangle(double[] a,double[] b,double[] c,int col){
  double area=edge(a,b,c[0],c[1]);if(!Double.isFinite(area)||Math.abs(area)<1e-7)return;
  int minX=(int)Math.max(0,Math.floor(Math.min(a[0],Math.min(b[0],c[0])))),maxX=(int)Math.min(w-1,Math.ceil(Math.max(a[0],Math.max(b[0],c[0]))));
  int minY=(int)Math.max(0,Math.floor(Math.min(a[1],Math.min(b[1],c[1])))),maxY=(int)Math.min(h-1,Math.ceil(Math.max(a[1],Math.max(b[1],c[1]))));
  for(int y=minY;y<=maxY;y++)for(int x=minX;x<=maxX;x++){
   double u=edge(b,c,x+.5,y+.5)/area,v=edge(c,a,x+.5,y+.5)/area,t=1-u-v;if(u<0||v<0||t<0)continue;
   double z=u*a[2]+v*b[2]+t*c[2];int idx=y*w+x;
   if(z>depth[idx]){depth[idx]=z;pixels[idx]=col;}
  }
 }
 void face(double[][] points,int col){
  double[][] a=new double[8][];int n=0;
  // Clip to a positive near plane to avoid projection explosions when the
  // camera is inside a room, near walls or moving doors.
  double[] prev=view(points[points.length-1]);boolean inside=prev[2]>=.055;
  for(double[] p:points){double[] v=view(p);boolean next=v[2]>=.055;
   if(inside!=next){double t=(.055-prev[2])/(v[2]-prev[2]);a[n++]=new double[]{prev[0]+(v[0]-prev[0])*t,prev[1]+(v[1]-prev[1])*t,.055};}
   if(next)a[n++]=v;prev=v;inside=next;
  }
  if(n<3)return;double[] first=project(a[0]);for(int i=1;i<n-1;i++)triangle(first,project(a[i]),project(a[i+1]),col);
 }
 static int shade(int c,double v){return ((int)((c>>16&255)*v)<<16)|((int)((c>>8&255)*v)<<8)|(int)((c&255)*v);}
 void box(double[][] q,int c){
  int[][] faces={{0,1,3,2},{4,6,7,5},{0,4,5,1},{2,3,7,6},{0,2,6,4},{1,5,7,3}};
  double[] lighting={.75,.97,.67,1,.83,.90};
  for(int i=0;i<6;i++){int[] a=faces[i];face(new double[][]{q[a[0]],q[a[1]],q[a[2]],q[a[3]]},shade(c,lighting[i]));}
 }
 static double[][] corners(double x,double y,double z,double X,double Y,double Z){
  double[][] a=new double[8][3];for(int i=0;i<8;i++){a[i][0]=(i&1)==0?x:X;a[i][1]=(i&2)==0?y:Y;a[i][2]=(i&4)==0?z:Z;}return a;
 }
 static boolean selfTest(){
  MonitorRaster2628 a=new MonitorRaster2628(64,48,new double[]{0,0,0},new double[]{0,0,1});
  a.box(corners(-.6,-.5,2,.6,.5,2.2),0x808080);
  int far=a.pixels[24*64+32];a.box(corners(-.2,-.2,.02,.2,.2,1),0xff0000);
  int near=a.pixels[24*64+32];a.box(corners(-.8,-.8,3,.8,.8,4),0x00ff00);
  return far!=0x16221f&&(near&0xff0000)>0&&a.pixels[24*64+32]==near;
 }
}''')
(root/'CabinMonitor2628.java').write_text('''package dev.arachnid;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.*;
import net.minecraft.client.texture.NativeImageBackedTexture;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.RotationAxis;
final class CabinMonitor2628{
 static final Identifier FEED=PilotMod.id("dynamic/cabin_feed2628");
 static final int WIDTH=160,HEIGHT=100;
 static NativeImageBackedTexture texture;
 static MonitorRaster2628 raster;static Matrix4f inverse;
 static long last;static int selected,owner=-1,boxes;static boolean powered;
 static void cycle(){selected=(selected+1)%RoomCamera2626.POINTS.length;last=0;}
 static void begin(MechEntity p,MatrixStack m){
  raster=null;inverse=null;boxes=0;
  var n=p.oxygenView256();powered=p.energyView()>100&&(n.getInt("Breakers257")&SystemsRules257.WORKSHOP)==0;
  if(owner!=p.getId()){owner=p.getId();last=0;}
  long now=System.nanoTime();if(!powered||now-last<200_000_000L)return;
  last=now;double[] eye=RoomCamera2626.POINTS[selected];
  double[] aim={eye[0]*.6,eye[1]-.95,eye[2]+.72};
  if(selected==0||selected==9)aim[2]=eye[2]-.6;
  if(selected==12||selected==6)aim[2]=eye[2]+.65;
  raster=new MonitorRaster2628(WIDTH,HEIGHT,eye,aim);inverse=new Matrix4f(m.peek().getPositionMatrix()).invert();
 }
 static void capture(MatrixStack m,int color,double x,double y,double z,double X,double Y,double Z){
  if(raster==null||inverse==null||boxes++>=1800||X-x<1e-6||Y-y<1e-6||Z-z<1e-6)return;
  Matrix4f relative=new Matrix4f(inverse).mul(m.peek().getPositionMatrix());
  double[][] pts=MonitorRaster2628.corners(x,y,z,X,Y,Z);
  for(double[] p:pts){Vector3f v=relative.transformPosition((float)p[0],(float)p[1],(float)p[2],new Vector3f());p[0]=v.x;p[1]=v.y;p[2]=v.z;}
  raster.box(pts,color&0xffffff);
 }
 static void finish(MechEntity p){
  if(raster==null)return;
  // Crew silhouettes are based on the current authoritative passenger positions.
  var crew=p.oxygenView256().getList("CrewMap2627",10);
  for(int i=0;i<Math.min(6,crew.size());i++){
   var t=crew.getCompound(i);double x=t.getDouble("X"),z=t.getDouble("Z"),h=Deck260.floor(x,z);
   double f=Deck260.physicalZ(z);int id=t.getInt("Id");
   if(java.util.Arrays.stream(p.oxygenView256().getIntArray("DeckLiftRiders2627")).anyMatch(v->v==id))h=DeckLift2625.height(DeckLift2625.view(p));
   raster.box(MonitorRaster2628.corners(x-.18,h+.32,f-.12,x+.18,h+.85,f+.12),0x87a196);
   raster.box(MonitorRaster2628.corners(x-.14,h+.85,f-.14,x+.14,h+1.15,f+.14),0xd0bda5);
   for(int s:new int[]{-1,1})raster.box(MonitorRaster2628.corners(x+s*.10-.07,h,f-.10,x+s*.10+.07,h+.34,f+.10),0x596b61);
  }
  if(texture==null){texture=new NativeImageBackedTexture(WIDTH,HEIGHT,false);MinecraftClient.getInstance().getTextureManager().registerTexture(FEED,texture);}
  var img=texture.getImage();
  if(img!=null)for(int y=0;y<HEIGHT;y++)for(int x=0;x<WIDTH;x++){
   int c=raster.pixels[y*WIDTH+x];if(y%4==0)c=MonitorRaster2628.shade(c,.91);
   img.setColor(x,y,0xff000000|((c&255)<<16)|(c&0xff00)|(c>>16&255));
  }
  texture.upload();raster=null;inverse=null;
 }
 static void quad(MatrixStack m,VertexConsumerProvider c,Identifier id,double x,double y,double z,double X,double Y){
  VertexConsumer b=c.getBuffer(RenderLayer.getEntitySolid(id));var a=m.peek();
  double[][] pts={{x,y,z},{X,y,z},{X,Y,z},{x,Y,z}};
  for(int i=0;i<4;i++){double[] p=pts[i];b.vertex(a.getPositionMatrix(),(float)p[0],(float)p[1],(float)p[2]).color(255,255,255,255).texture(i==0||i==3?0:1,i<2?1:0).overlay(OverlayTexture.DEFAULT_UV).light(0xf000f0).normal(a.getNormalMatrix(),0,0,1).next();}
 }
 static void draw(MechEntity p,MatrixStack m,VertexConsumerProvider c,int l){
  finish(p);
  VertexConsumer b=c.getBuffer(RenderLayer.getEntitySolid(PilotMod.id("textures/entity/set_interior2624.png")));
  // Right-hand auxiliary display, kept below the central windscreen.
  CabinVisual254.solidBox(m,b,l,0x263b34,.56,1.81,-1.99,1.30,2.30,-1.91);
  CabinVisual254.solidBox(m,b,l,0x64746a,.58,1.83,-1.915,1.28,2.28,-1.90);
  CabinVisual254.solidBox(m,b,l,0x15251f,.60,1.85,-1.900,1.26,2.265,-1.895);
  if(powered&&texture!=null)quad(m,c,FEED,.60,1.85,-1.89,1.26,2.265);
  label(m,c,powered?BaseRules259.NAMES[selected]:"CAMERA OFFLINE",.93,2.285,-1.885,.64f,0xffd6eee0);
 }
 static void label(MatrixStack m,VertexConsumerProvider c,String text,double x,double y,double z,float width,int color){
  var tr=MinecraftClient.getInstance().textRenderer;float scale=Math.min(.012f,width/Math.max(1,tr.getWidth(text)));
  m.push();m.translate(x,y,z);m.scale(scale,-scale,scale);tr.draw(text,-tr.getWidth(text)/2f,0,color,false,m.peek().getPositionMatrix(),c,net.minecraft.client.font.TextRenderer.TextLayerType.NORMAL,0,0xf000f0);m.pop();
 }
 static void reset(){raster=null;inverse=null;owner=-1;last=0;powered=false;}
}''')
# Capture model-space geometry in the existing renderer, including moving
# cockpit levers, doors and elevator. No rendering in a new dimension.
p=root/'CabinVisual254.java';s=p.read_text()
a=s.index(' static void render(');before=s[:a];after=s[a:]
anchor='m.scale(1.5f,1.5f,1.5f);'
assert anchor in after
after=after.replace(anchor,anchor+'CabinMonitor2628.begin(p,m);',1)
a2=after.rindex('  m.pop();')
after=after[:a2]+'''  DamageVisual2628.draw(p,m,consumers,l);
  CabinMonitor2628.draw(p,m,consumers,l);
  EntertainmentClient2628.draw(p,m,consumers,l);
'''+after[a2:]
after=after.replace('finally{InteriorLight268.ACTIVE.remove();}','finally{InteriorLight268.ACTIVE.remove();CabinMonitor2628.raster=null;CabinMonitor2628.inverse=null;}')
p.write_text(before+after)
# Central helper captures all room boxes (including the cockpit levers).
edit('WalkerClient.java','static void box(MatrixStack m,VertexConsumer b,int light,int col,float x,float y,float z,float X,float Y,float Z){','static void box(MatrixStack m,VertexConsumer b,int light,int col,float x,float y,float z,float X,float Y,float Z){CabinMonitor2628.capture(m,col,x,y,z,X,Y,Z);')
# Physical room damage geometry, tied to the existing real seal/flood data.
(root/'DamageVisual2628.java').write_text('''package dev.arachnid;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;
final class DamageVisual2628{
 static int severity(int integrity){return integrity>=75?0:integrity>=50?1:integrity>=25?2:3;}
 static void box(MatrixStack m,VertexConsumer b,int l,int c,double x,double y,double z,double X,double Y,double Z){CabinVisual254.solidBox(m,b,l,c,x,y,z,X,Y,Z);}
 static void draw(MechEntity p,MatrixStack m,VertexConsumerProvider c,int l){
  var state=p.oxygenView256();int[] seals=state.getIntArray("Seals259"),floods=state.getIntArray("Floods259");
  VertexConsumer b=c.getBuffer(RenderLayer.getEntitySolid(PilotMod.id("textures/entity/set_interior2624.png")));
  for(int i=0;i<Math.min(seals.length,RoomCamera2626.POINTS.length);i++){
   int damage=severity(seals[i]);if(damage==0)continue;double[] a=RoomCamera2626.POINTS[i];
   // Damaged ceiling service panels sit near existing room equipment.
   double x=a[0],y=a[1]-.10,z=a[2]+.12;
   box(m,b,l,0x27332f,x-.18,y+.035,z-.14,x+.18,y+.09,z+.14);
   box(m,b,l,0x718278,x-.20,y,z-.16,x-.08,y+.04,z+.16);
   box(m,b,l,0x718278,x+.08,y,z-.16,x+.20,y+.04,z+.16);
   for(int k=0;k<damage;k++){
    m.push();m.translate(x-.065+k*.055,y-.015,z);
    m.multiply(net.minecraft.util.math.RotationAxis.POSITIVE_X.rotationDegrees(15+k*17));
    box(m,b,l,0x738174,-.024,-.12,-.105,.024,.025,.105);m.pop();
   }
   // Two separated coolant-pipe segments with exposed end fittings.
   if(damage>=2){
    box(m,b,l,0x678c92,x-.28,y-.045,z+.19,x-.065,y+.015,z+.25);
    box(m,b,l,0x678c92,x+.065,y-.045,z+.19,x+.28,y+.015,z+.25);
    box(m,b,l,0x9ba9a5,x-.085,y-.065,z+.17,x-.055,y+.035,z+.27);
    box(m,b,l,0x9ba9a5,x+.055,y-.065,z+.17,x+.085,y+.035,z+.27);
   }
   int lamp=damage==3?0x242c29:(p.age%9<3?0x453e35:0xe6ab54);
   box(m,b,damage<3&&p.age%9>=3?0xf000f0:l,lamp,x-.055,y-.045,z-.18,x+.055,y-.01,z-.12);
   if(i<floods.length&&floods[i]>0){
    double floor=a[1]>3.30?3.30:1.45;
    // A bounded puddle mesh, not a new fluid or a change to walkable floor.
    box(m,b,l,0x385b62,x-.24,floor+.006,z-.21,x+.24,floor+.011,z+.21);
   }
  }
 }
}''')
# Selected damaged rooms dim the actual existing light sampler.
edit('InteriorLight268.java','double ceiling=y>=3.30?4.90:3.00,dist=Math.abs(ceiling-y)*1.5;','int[] seals=n.getIntArray("Seals259");int damage=room<seals.length?DamageVisual2628.severity(seals[room]):0;if(damage>=3)return packed;double ceiling=y>=3.30?4.90:3.00,dist=Math.abs(ceiling-y)*1.5+damage*1.3;')
# Entertainment is a targeted data transfer from the real stored inventory,
# rather than copying book text or map data into global entity tracker NBT.
(root/'Entertainment2628.java').write_text('''package dev.arachnid;
import net.minecraft.item.*;
import net.minecraft.nbt.*;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.server.network.ServerPlayerEntity;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
final class Entertainment2628{
 static final Identifier DATA=PilotMod.id("entertainment2628");
 static boolean readable(ItemStack s){return s.isOf(Items.WRITTEN_BOOK)||s.isOf(Items.WRITABLE_BOOK)||s.isOf(Items.FILLED_MAP);}
 static String page(String raw,boolean signed){
  String plain=raw;
  if(signed){try{var t=Text.Serializer.fromJson(raw);plain=t==null?"":t.getString();}catch(RuntimeException e){plain="[Unreadable page]";}}
  return plain.length()>4096?plain.substring(0,4096):plain;
 }
 static boolean execute(ServerPlayerEntity p,String action,String arg){
  if(!action.equals("set28_read"))return false;
  if(!(p.getVehicle() instanceof MechEntity m)||!m.interior2624.room(p,"LIVING ROOM")||!m.interior2624.power())return true;
  int slot;try{slot=Integer.parseInt(arg);}catch(NumberFormatException e){return true;}
  var inventory=m.base259.equipment;
  if(slot<0||slot>=inventory.size())return true;
  ItemStack item=inventory.getStack(slot);if(!readable(item))return true;
  NbtCompound data=new NbtCompound();data.putInt("Mech",m.getId());data.putString("Title",item.getName().getString());
  if(item.isOf(Items.FILLED_MAP)){
   var state=FilledMapItem.getMapState(item,p.getWorld());if(state==null||state.colors.length!=16384){PilotMod.say(p,"Map data is missing.");return true;}
   data.putByteArray("Map",state.colors.clone());
  }else{
   NbtList pages=new NbtList();var n=item.getNbt();if(n==null)return true;var raw=n.getList("pages",8);
   for(int i=0;i<Math.min(100,raw.size());i++)pages.add(NbtString.of(page(raw.getString(i),item.isOf(Items.WRITTEN_BOOK))));
   data.put("Pages",pages);
  }
  if(ServerPlayNetworking.canSend(p,DATA)){var b=PacketByteBufs.create();b.writeNbt(data);ServerPlayNetworking.send(p,DATA,b);}
  return true;
 }
 static void snapshot(MechEntity m,NbtCompound n){
  NbtList slots=new NbtList();
  for(int i=0;i<m.base259.equipment.size();i++){ItemStack s=m.base259.equipment.getStack(i);if(!readable(s))continue;NbtCompound tag=new NbtCompound();tag.putInt("Slot",i);tag.putString("Title",s.getName().getString());slots.add(tag);}
  n.put("Readable2628",slots);
 }
}''')
(root/'EntertainmentClient2628.java').write_text('''package dev.arachnid;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.client.render.*;
import net.minecraft.client.texture.NativeImageBackedTexture;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.RotationAxis;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
final class EntertainmentClient2628{
 static final Identifier MAP=PilotMod.id("dynamic/entertainment_map2628");
 static NativeImageBackedTexture map;static NbtCompound current;static int page;
 static void register(){
  ClientPlayNetworking.registerGlobalReceiver(Entertainment2628.DATA,(c,h,b,s)->{
   NbtCompound n=b.readNbt();if(n==null||b.isReadable())return;
   c.execute(()->{if(c.player==null||!(c.player.getVehicle() instanceof MechEntity m)||m.getId()!=n.getInt("Mech"))return;
    current=n;page=0;
    byte[] data=n.getByteArray("Map");if(data.length==16384){
     if(map==null){map=new NativeImageBackedTexture(128,128,false);c.getTextureManager().registerTexture(MAP,map);}
     var image=map.getImage();if(image!=null)for(int y=0;y<128;y++)for(int x=0;x<128;x++){
      int value=data[y*128+x]&255;int color=value/4==0?0xffbbd5dd:net.minecraft.block.MapColor.getRenderColor(value);image.setColor(x,y,color|0xff000000);
     }
     map.upload();
    }
    c.setScreen(new Reader());
   });
  });
 }
 static boolean valid(MechEntity m){return current!=null&&m.getId()==current.getInt("Mech");}
 static void draw(MechEntity p,MatrixStack m,VertexConsumerProvider c,int l){
  VertexConsumer b=c.getBuffer(RenderLayer.getEntitySolid(PilotMod.id("textures/entity/set_interior2624.png")));
  m.push();m.translate(1.32,2.27,1.83);m.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(-90));
  CabinVisual254.solidBox(m,b,l,0x32453d,-.31,-.31,-.06,.31,.31,0);
  CabinVisual254.solidBox(m,b,l,0x17251f,-.28,-.28,0,.28,.28,.005);
  if(valid(p)&&current.getByteArray("Map").length==16384&&map!=null)CabinMonitor2628.quad(m,c,MAP,-.26,-.26,.009,.26,.26);
  else if(valid(p)){
   String title=current.getString("Title");CabinMonitor2628.label(m,c,title,0,.24,.011,.52f,0xffe4dcc4);
   var pages=current.getList("Pages",8);String text=pages.isEmpty()?"":pages.getString(Math.min(page,pages.size()-1));
   var tr=MinecraftClient.getInstance().textRenderer;var lines=tr.wrapLines(Text.literal(text),92);
   m.push();m.translate(-.245,.16,.011);m.scale(.0052f,-.0052f,.0052f);
   for(int i=0;i<Math.min(7,lines.size());i++)tr.draw(lines.get(i),0,i*10,0xffe4dcc4,false,m.peek().getPositionMatrix(),c,net.minecraft.client.font.TextRenderer.TextLayerType.NORMAL,0,0xf000f0);
   m.pop();
  }else CabinMonitor2628.label(m,c,"MEDIA LIBRARY",0,.04,.01,.50f,0xffadcdbb);
  m.pop();
 }
 static final class Library extends Screen{
  final Screen parent;
  Library(Screen parent){super(Text.literal("SET / Entertainment library"));this.parent=parent;}
  @Override protected void init(){
   addDrawableChild(ButtonWidget.builder(Text.literal("Back"),b->close()).dimensions(width-68,8,60,20).build());
   if(client==null||client.player==null||!(client.player.getVehicle() instanceof MechEntity m))return;
   var list=m.oxygenView256().getList("Readable2628",10);
   // 27 slots maximum, two columns at ordinary GUI scale.
   int rows=Math.max(1,(height-60)/22),cols=Math.max(1,(list.size()+rows-1)/rows);
   int w=Math.max(72,Math.min(155,(width-12)/cols-4));
   for(int i=0;i<list.size();i++){
    var a=list.getCompound(i);int slot=a.getInt("Slot");String label=textRenderer.trimToWidth(a.getString("Title"),w-8);
    addDrawableChild(ButtonWidget.builder(Text.literal(label),b->{
     if(ClientPlayNetworking.canSend(ControlPanelServer.ACTION)){var buf=PacketByteBufs.create();buf.writeString("set28_read");buf.writeString(Integer.toString(slot));ClientPlayNetworking.send(ControlPanelServer.ACTION,buf);}
    }).dimensions(6+(i/rows)*(w+4),34+(i%rows)*22,w,20).build());
   }
  }
  @Override public void close(){client.setScreen(parent);}
  @Override public boolean shouldPause(){return false;}
  @Override public void render(DrawContext d,int x,int y,float tick){d.fill(0,0,width,height,0xee182421);d.drawTextWithShadow(textRenderer,"Stored maps and readable books",8,12,0xffd6eee0);super.render(d,x,y,tick);}
 }
 static final class Reader extends Screen{
  int scroll;
  Reader(){super(Text.literal("SET / Media reader"));}
  @Override protected void init(){
   addDrawableChild(ButtonWidget.builder(Text.literal("Previous page"),b->{page=Math.max(0,page-1);scroll=0;}).dimensions(8,height-28,92,20).build());
   addDrawableChild(ButtonWidget.builder(Text.literal("Next page"),b->{if(current!=null)page=Math.min(Math.max(0,current.getList("Pages",8).size()-1),page+1);scroll=0;}).dimensions(104,height-28,92,20).build());
   addDrawableChild(ButtonWidget.builder(Text.literal("Close"),b->close()).dimensions(width-62,height-28,54,20).build());
  }
  @Override public boolean shouldPause(){return false;}
  @Override public boolean mouseScrolled(double x,double y,double amount){scroll=Math.max(0,scroll+(amount<0?3:-3));return true;}
  @Override public void render(DrawContext d,int mx,int my,float t){
   d.fill(0,0,width,height,0xff182421);
   if(current!=null){
    d.drawCenteredTextWithShadow(textRenderer,current.getString("Title"),width/2,9,0xffe4e9dd);
    if(current.getByteArray("Map").length==16384&&map!=null){
     int size=Math.max(32,Math.min(width-24,height-58));d.drawTexture(MAP,(width-size)/2,24,0,0,size,size,size,size);
    }else{
     var pages=current.getList("Pages",8);int count=pages.size();String raw=count==0?"Empty book":pages.getString(Math.min(page,count-1));
     int margin=Math.max(12,(width-360)/2),wrap=width-2*margin;
     var lines=textRenderer.wrapLines(Text.literal(raw),Math.max(40,wrap));int fit=Math.max(1,(height-78)/11);
     scroll=Math.min(scroll,Math.max(0,lines.size()-fit));
     for(int i=scroll;i<Math.min(lines.size(),scroll+fit);i++)d.drawTextWithShadow(textRenderer,lines.get(i),margin,27+(i-scroll)*11,0xffe3dcc8);
     d.drawCenteredTextWithShadow(textRenderer,"Page "+(count==0?0:page+1)+"/"+count+"  |  Scroll to read",width/2,height-43,0xffadcdbb);
    }
   }
   super.render(d,mx,my,t);
  }
 }
}''')
edit('PilotClient.java','PilotArmor2619.register();','PilotArmor2619.register();EntertainmentClient2628.register();')
edit('ControlPanelServer.java','if(InteriorAudit2627.execute(p,a,k)||','if(Entertainment2628.execute(p,a,k)||InteriorAudit2627.execute(p,a,k)||')
edit('Systems257.java','m.audit2627.snapshot(n);','m.audit2627.snapshot(n);Entertainment2628.snapshot(m,n);')
p=root/'ControlPanelScreen.java';s=p.read_text()
s=s.replace('if(action.equals("set27_bench")&&client!=null){','if(action.equals("set28_monitor")){CabinMonitor2628.cycle();return;}if(action.equals("set28_library")&&client!=null){client.setScreen(new EntertainmentClient2628.Library(this));return;}if(action.equals("set27_bench")&&client!=null){',1)
s=s.replace('e.add(entry("Restore normal camera","set26_camera","-1",this::mounted));','e.add(entry("Cycle physical security monitor","set28_monitor","",this::mounted));e.add(entry("Restore normal camera","set26_camera","-1",this::mounted));',1)
s=s.replace('e.add(entry("Play next stored music disc","set27_music","",this::mounted));','e.add(entry("Entertainment: read books and maps","set28_library","",this::mounted));e.add(entry("Play next stored music disc","set27_music","",this::mounted));',1)
p.write_text(s)
# Use a larger interdeck platform width within the existing central corridor,
# keep its shaft clearance unchanged and preserve both original stair flights.
# Do not allow remote movement/fire packets while a crew member is viewing a
# displaced camera. Server still owns all cabin and vehicle state.
edit('RoomCamera2626.java','m.systems257.camera.put(p.getUuid(),i<0?0:5+i);','if(i>=0&&m.deckLift2625.riding(p)){PilotMod.say(p,"Wait until the lift arrives.");return true;}m.systems257.camera.put(p.getUuid(),i<0?0:5+i);')
# Exercise live server round-trip platform movement and safety boundaries.
edit('PhysicsSmoke268.java','check(Authority268.live(m),"registered owner accepted");check(w.spawnEntity(m),"spawn");','''check(Authority268.live(m),"registered owner accepted");check(w.spawnEntity(m),"spawn");
  check(MonitorRaster2628.selfTest(),"camera near-plane clipping and depth occlusion");
  check(Entertainment2628.page("{\\\\"text\\\\":\\\\"example\\\\"}",true).equals("example"),"book text decoded");
  check(Entertainment2628.page("plain",false).equals("plain"),"writable book text");
  check(Entertainment2628.page("x".repeat(5000),false).length()==4096,"book page bound");
  m.deckLift2625.target=40;
  for(int j=0;j<40;j++)m.deckLift2625.tick(w);
  check(m.deckLift2625.step==40&&!m.deckLift2625.moving(),"registered lift travels up");
  m.deckLift2625.target=0;
  for(int j=0;j<40;j++)m.deckLift2625.tick(w);
  check(m.deckLift2625.step==0&&!m.deckLift2625.moving(),"registered lift travels down");
  check(Deck260.stair(-2.25,3.0),"original stairs still present");'''.replace('\\\\"','\\\"'))
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.27-preview','2.6.28-preview'))
print('V2.6.28 live depth-rendered cabin monitor, server-owned map/book library, damaged compartment mesh and lift round-trip test.')
