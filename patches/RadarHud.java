package dev.arachnid;

import java.util.*;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.fabricmc.fabric.api.client.rendering.v1.HudRenderCallback;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.world.ClientWorld;
import net.minecraft.util.math.MathHelper;

/** Compact heading-up radar drawn entirely on the receiving client's HUD. */
final class RadarHud {
 private record Contact(float dx,float dz,float dy,int kind){}
 private record Frame(int state,boolean mounted,float yaw,int range,List<Contact> contacts,long time,ClientWorld world){}
 private static Frame frame;
 private static final int GREEN=0xff9eb77a, GRID=0xff455f45, TEXT=0xffd5e5ad, BG=0xd51a241c;
 private static final int[] COLORS={0xffc4cbbd,0xffef7164,0xffedba63,0xff77c7ed};
 static void register(){
  ClientPlayConnectionEvents.DISCONNECT.register((handler,client)->frame=null);
  ClientPlayConnectionEvents.JOIN.register((handler,sender,client)->frame=null);
  ClientPlayNetworking.registerGlobalReceiver(RadarTelemetry.PACKET,(client,handler,buf,sender)->{
   try{
    int state=buf.readUnsignedByte();if(state>5)return;
    boolean mounted=false;float yaw=0;int range=64;List<Contact> contacts=new ArrayList<>();
    if(state==1){
     mounted=buf.readBoolean();yaw=buf.readFloat();range=buf.readInt();int count=buf.readInt();
     if((range!=64&&range!=96)||!Float.isFinite(yaw)||count<0||count>RadarTelemetry.MAX_CONTACTS)return;
     for(int i=0;i<count;i++){
      float x=buf.readFloat(),z=buf.readFloat(),y=buf.readFloat();int kind=buf.readUnsignedByte();
      if(Float.isFinite(x)&&Float.isFinite(y)&&Float.isFinite(z)&&kind<COLORS.length&&x*x+y*y+z*z<=range*range+.5f)contacts.add(new Contact(x,z,y,kind));
     }
    }
    if(buf.isReadable())return;
    Frame next=new Frame(state,mounted,yaw,range,List.copyOf(contacts),System.nanoTime(),client.world);
    client.execute(()->{if(client.world==next.world())frame=state==0?null:next;});
   }catch(RuntimeException ignored){}
  });
  HudRenderCallback.EVENT.register(RadarHud::render);
 }
 private static void line(DrawContext d,int x0,int y0,int x1,int y1,int col){
  int dx=Math.abs(x1-x0),dy=-Math.abs(y1-y0),sx=x0<x1?1:-1,sy=y0<y1?1:-1,err=dx+dy;
  for(int i=0;i<500;i++){d.fill(x0,y0,x0+1,y0+1,col);if(x0==x1&&y0==y1)break;int e=2*err;if(e>=dy){err+=dy;x0+=sx;}if(e<=dx){err+=dx;y0+=sy;}}
 }
 private static void ring(DrawContext d,int x,int y,int r,int color){
  int px=x+r,py=y;for(int i=1;i<=64;i++){double a=i*Math.PI*2/64;int nx=x+(int)Math.round(r*Math.cos(a)),ny=y+(int)Math.round(r*Math.sin(a));line(d,px,py,nx,ny,color);px=nx;py=ny;}
 }
 private static void text(DrawContext d,MinecraftClient c,String s,int x,int y,int col){d.drawTextWithShadow(c.textRenderer,s,x,y,col);}
 static void render(DrawContext d,float delta){
  MinecraftClient c=MinecraftClient.getInstance();Frame f=frame;
  if(f==null||c.player==null||c.world!=f.world()||c.options.hudHidden||c.currentScreen!=null||System.nanoTime()-f.time()>2_500_000_000L)return;
  int w=c.getWindow().getScaledWidth(),h=c.getWindow().getScaledHeight();
  int size=MathHelper.clamp(Math.min(w/3,h/2-12),76,112);
  if(w<200||h<150)return;
  int left=w-size-10,top=42;
  if(top+size+29>h-28)top=Math.max(10,h-size-57);
  d.fill(left-4,top-13,left+size+4,top+size+25,BG);
  text(d,c,f.mounted()?"RADAR":"MECH RADAR",left,top-10,TEXT);
  if(f.state()!=1){
   String msg=switch(f.state()){case 2->"NO LINK";case 3->"POD INBOUND";case 4->"SUSPENDED";default->"OFFLINE";};
   text(d,c,msg,left,top+5,0xffedba63);return;
  }
  int x=left+size/2,y=top+size/2,r=size/2-6;
  float yaw=f.mounted()?c.player.getYaw():f.yaw();
  double a=Math.toRadians(yaw),sin=Math.sin(a),cos=Math.cos(a);
  for(int yy=-r;yy<=r;yy++){int dx=(int)Math.sqrt(r*r-yy*yy);d.fill(x-dx,y+yy,x+dx+1,y+yy+1,0xff17271c);}
  ring(d,x,y,r,GREEN);ring(d,x,y,r/2,GRID);
  line(d,x-r,y,x+r,y,GRID);line(d,x,y-r,x,y+r,GRID);
  // North reference and centre chevron; heading-up rotates with pilot or remote walker.
  int nx=x+(int)Math.round(sin*(r-5)),ny=y+(int)Math.round(cos*(r-5));
  line(d,x,y-r,x-3,y-r+4,GREEN);line(d,x,y-r,x+3,y-r+4,GREEN);
  text(d,c,"N",nx-2,ny-4,GREEN);
  for(Contact ct:f.contacts()){
   double sx=(-ct.dx()*cos-ct.dz()*sin)*r/f.range(),sy=(ct.dx()*sin-ct.dz()*cos)*r/f.range();
   int px=x+(int)Math.round(sx),py=y+(int)Math.round(sy),col=COLORS[ct.kind()];
   d.fill(px-1,py-1,px+2,py+2,col);
   if(ct.dy()>4){d.fill(px-1,py-4,px+2,py-3,col);}
   else if(ct.dy()<-4){d.fill(px-1,py+3,px+2,py+4,col);}
  }
  line(d,x,y-4,x-3,y+2,0xffd5e5ad);line(d,x,y-4,x+3,y+2,0xffd5e5ad);line(d,x-3,y+2,x+3,y+2,0xffd5e5ad);
  text(d,c,f.range()+"m | "+f.contacts().size()+" contacts",left,top+size+2,TEXT);
  // Compact colour legend with no entity names or world coordinates.
  int ly=top+size+15;int step=size/4;
  String[] labels={"N","H","P","A"};
  for(int i=0;i<4;i++){int xx=left+i*step;d.fill(xx,ly+1,xx+3,ly+5,COLORS[i]);text(d,c,labels[i],xx+5,ly,COLORS[i]);}
 }
}
