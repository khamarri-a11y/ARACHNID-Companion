package dev.arachnid;
import java.util.*;
import java.nio.file.*;
import net.fabricmc.loader.api.FabricLoader;
import net.fabricmc.fabric.api.client.networking.v1.*;
import net.fabricmc.fabric.api.client.rendering.v1.HudRenderCallback;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.text.Text;
import net.minecraft.util.math.*;

final class CombatHud {
 static final int GREEN=0xffb7d68e, AMBER=0xffedbc67, RED=0xffed7266, CYAN=0xff8cc9d8, WHITE=0xffdde4d3;
 static final String[] WEAPONS={"HEAVY CANNON","HIGH EXPLOSIVE","INCENDIARY","CHARGED CANNON","ARTILLERY","PRECISION","MACHINE GUN","MISSILE"};
 static final String[] PANELS={"Hull / reactor","Weapon / ammo","Crew / legs","Pilot / drone","Navigation","Radar"};
 // Anchor index: upper-left, upper-right, lower-left, lower-right.
 static final int[] defaults={0,3,2,0,2,1}, anchors=defaults.clone();
 static int scale=100,opacity=60,zoom=1;static boolean minimal=false,enabled=true;static NbtCompound data=new NbtCompound();
 static long received=0,hitTime=0,boot=0;static boolean mounted=false;
 static Path file(){return FabricLoader.getInstance().getConfigDir().resolve("arachnid-hud.properties");}
 static int bounded(Properties p,String k,int d,int lo,int hi){try{return MathHelper.clamp(Integer.parseInt(p.getProperty(k,""+d)),lo,hi);}catch(RuntimeException ex){return d;}}
 static void load(){try(var in=Files.newInputStream(file())){Properties p=new Properties();p.load(in);scale=bounded(p,"scale",100,75,125);opacity=bounded(p,"opacity",60,0,90);zoom=bounded(p,"zoom",1,1,2);minimal=Boolean.parseBoolean(p.getProperty("minimal","false"));enabled=Boolean.parseBoolean(p.getProperty("enabled","true"));for(int i=0;i<anchors.length;i++)anchors[i]=bounded(p,"anchor"+i,defaults[i],0,3);}catch(Exception ignored){}}
 static void save(){try{Properties p=new Properties();p.setProperty("scale",""+scale);p.setProperty("opacity",""+opacity);p.setProperty("zoom",""+zoom);p.setProperty("minimal",""+minimal);p.setProperty("enabled",""+enabled);for(int i=0;i<anchors.length;i++)p.setProperty("anchor"+i,""+anchors[i]);Files.createDirectories(file().getParent());try(var out=Files.newOutputStream(file())){p.store(out,"ARACHNID HUD");}}catch(Exception ignored){}}
 static void clear(){data=new NbtCompound();received=hitTime=boot=0;mounted=false;}
 static void register(){load();ClientPlayConnectionEvents.JOIN.register((h,s,c)->clear());ClientPlayConnectionEvents.DISCONNECT.register((h,c)->clear());
  ClientPlayNetworking.registerGlobalReceiver(CombatHudData.DATA,(c,h,b,s)->{NbtCompound n=b.readNbt();var world=c.world;if(n==null||b.isReadable())return;c.execute(()->{if(c.world!=world)return;if(n.getBoolean("mounted")&&!mounted)boot=System.nanoTime();mounted=n.getBoolean("mounted");data=n;received=System.nanoTime();});});
  ClientPlayNetworking.registerGlobalReceiver(CombatHudData.HIT,(c,h,b,s)->{if(!b.isReadable())c.execute(()->hitTime=System.nanoTime());});HudRenderCallback.EVENT.register(CombatHud::render);
 }
 static boolean valid(){return data.getBoolean("valid")&&System.nanoTime()-received<2_000_000_000L;}
 static int n(String k){return data.getInt(k);}static boolean b(String k){return data.getBoolean(k);}
 static int at(String k,int i){int[] a=data.getIntArray(k);return i>=0&&i<a.length?a[i]:0;}
 static Vec3d position(NbtCompound n,String k){return new Vec3d(n.getDouble(k+"X"),n.getDouble(k+"Y"),n.getDouble(k+"Z"));}
 static int tone(double f){return f<.25?RED:f<.55?AMBER:GREEN;}
 static int bg(){return (opacity*255/100<<24)|0x17221a;}
 static void line(DrawContext d,int x,int y,String s,int color){MinecraftClient c=MinecraftClient.getInstance();d.drawTextWithShadow(c.textRenderer,s,x,y,color);}
 static void center(DrawContext d,int x,int y,String s,int color){line(d,x-MinecraftClient.getInstance().textRenderer.getWidth(s)/2,y,s,color);}
 static void bar(DrawContext d,int x,int y,int w,double fraction,int col){d.fill(x,y,x+w,y+4,0xff35453a);d.fill(x,y,x+(int)(w*MathHelper.clamp(fraction,0,1)),y+4,col);}
 static void cross(DrawContext d,int x,int y,int radius,int gap,int col){d.fill(x-radius,y,x-gap,y+1,col);d.fill(x+gap,y,x+radius,y+1,col);d.fill(x,y-radius,x+1,y-gap,col);d.fill(x,y+gap,x+1,y+radius,col);}
 static void bracket(DrawContext d,int x,int y,int r,int col){for(int s:new int[]{-1,1})for(int t:new int[]{-1,1}){int X=x+s*r,Y=y+t*r;d.fill(Math.min(X,X-s*6),Y,Math.max(X,X-s*6)+1,Y+1,col);d.fill(X,Math.min(Y,Y-t*6),X+1,Math.max(Y,Y-t*6)+1,col);}}
 static int[] anchor(int index,int w,int h,int pw,int ph,int offset){int a=anchors[index];return new int[]{(a&1)==0?8:w-pw-8,(a&2)==0?12+offset:h-ph-34-offset};}
 static int[] radarAnchor(int w,int h,int size){return anchor(5,w,h,size+10,size+40,18);}
 static void panel(DrawContext d,int x,int y,int w,int h,String title,int col){d.fill(x-3,y-3,x+w+3,y+h+2,bg());d.fill(x-3,y-3,x+w+3,y-2,col);line(d,x,y,title,col);}
 static String sec(int ticks){return String.format(Locale.ROOT,"%02d:%02d",(ticks+19)/1200,((ticks+19)/20)%60);}
 static String state(){return b("frozen")?"TIME SUSPENDED":n("orbit")==1?"POD DESCENDING":n("orbit")==2?"POD OPENING":b("blocked")?"SHUTDOWN":b("anchored")?"SIEGE":n("mode")==2?"GUARD":n("mode")==3?"RETREAT":data.getFloat("speed")>.15?"WALKING":"STANDBY";}
 static String ready(int weapon,int seat){int slot=weapon<6?0:weapon==6?1:2;if(b("frozen")||b("blocked")||b("shorted")||n("orbit")!=0)return "OFFLINE";if(weapon<6&&b("lock"))return "REACTOR LOCK";if(n("heat")>=n("heatCap"))return "OVERHEATED";int cd=seat>0?at("crewCd",seat-1):at("cd",weapon);if(cd>0)return "COOLDOWN "+sec(cd);if(at("reload",slot)>0)return "RELOADING";int rounds=seat>0?4:weapon==4||weapon==7?4:weapon==6?8:1;if(at("loaded",slot)<rounds&&(weapon>=6||at("variants",weapon)<rounds))return "NO AMMO";if(n("energy")<(seat>0?6:MechState.COST[weapon]))return "LOW ENERGY";return weapon==3&&n("charge")>=0?"CHARGING":"READY";}
 static int[] project(MinecraftClient c,Vec3d p,int w,int h){var cam=c.gameRenderer.getCamera();Vec3d v=p.subtract(cam.getPos());double yaw=Math.toRadians(cam.getYaw()),pitch=Math.toRadians(cam.getPitch());Vec3d forward=new Vec3d(-Math.sin(yaw)*Math.cos(pitch),-Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch)),right=new Vec3d(-Math.cos(yaw),0,-Math.sin(yaw)),up=right.crossProduct(forward);double depth=v.dotProduct(forward);if(depth<=.1)return null;double focal=h*.5/Math.tan(Math.toRadians(c.options.getFov().getValue())*.5);int x=(int)Math.round(w*.5+v.dotProduct(right)*focal/depth),y=(int)Math.round(h*.5-v.dotProduct(up)*focal/depth);return x>10&&x<w-10&&y>10&&y<h-10?new int[]{x,y}:null;}
 static String nav(MinecraftClient c,Vec3d p){Vec3d v=p.subtract(c.player.getPos());double a=MathHelper.wrapDegrees(Math.toDegrees(Math.atan2(-v.x,v.z))-c.player.getYaw());return (Math.abs(a)<15?"ahead":Math.abs(a)>165?"behind":a>0?"right":"left")+" "+Math.round(v.length())+"m";}
 static void render(DrawContext d,float tick){
  MinecraftClient c=MinecraftClient.getInstance();if(!enabled||!valid()||c.player==null||c.currentScreen!=null||c.options.hudHidden)return;
  int rawW=c.getWindow().getScaledWidth(),rawH=c.getWindow().getScaledHeight();float sc=Math.min(scale/100f,Math.min(rawW/330f,rawH/245f));if(sc<=0)return;int w=(int)(rawW/sc),h=(int)(rawH/sc),x=w/2,y=h/2;
  d.getMatrices().push();d.getMatrices().scale(sc,sc,1);try{
   boolean found=b("found"),inside=b("mounted");int seat=n("seat"),weapon=MathHelper.clamp(n("weapon"),0,7),col=found?tone(data.getFloat("hp")/Math.max(1,data.getFloat("maxHp"))):GREEN;int[] p;
   if(found){
    p=anchor(0,w,h,112,76,0);int X=p[0],Y=p[1];panel(d,X,Y,112,76,inside?(seat>0?"GUNNER "+seat:"A.R.A.C.H.N.I.D."):"MECH LINK",col);
    line(d,X,Y+12,"HULL "+Math.round(data.getFloat("hp")/2)+"/"+Math.round(data.getFloat("maxHp")/2)+"h  A"+n("armour")+"%",col);bar(d,X,Y+23,112,data.getFloat("hp")/Math.max(1,data.getFloat("maxHp")),col);
    line(d,X,Y+30,"REACTOR "+n("energy")+"/"+n("energyCap"),CYAN);bar(d,X,Y+41,112,n("energy")/(double)Math.max(1,n("energyCap")),CYAN);
    int heat=tone(1-n("heat")/(double)Math.max(1,n("heatCap")));line(d,X,Y+48,"HEAT "+n("heat")+"/"+n("heatCap")+"  F"+n("fuel"),heat);bar(d,X,Y+59,112,n("heat")/(double)Math.max(1,n("heatCap")),heat);
    line(d,X,Y+66,String.format(Locale.ROOT,"%+.1f E/s | %.1f b/s",data.getFloat("energyRate"),data.getFloat("speed")),WHITE);
    if(!minimal||inside){p=anchor(1,w,h,114,65,0);X=p[0];Y=p[1];String status=ready(weapon,seat);panel(d,X,Y,114,65,seat>0?"SEAT "+seat+" TURRET":WEAPONS[weapon],GREEN);line(d,X,Y+11,status,status.equals("READY")?GREEN:AMBER);
     for(int i=0;i<3;i++){line(d,X,Y+23+i*11,new String[]{"SHELL","MG","MISSILE"}[i]+" "+at("loaded",i)+" / "+at("reserve",i),WHITE);if(at("reload",i)>0)bar(d,X+83,Y+25+i*11,30,1-at("reload",i)/(double)Math.max(1,at("reloadMax",i)),AMBER);}
     if(n("charge")>=0){line(d,X,Y+57,String.format(Locale.ROOT,"CHARGE %.1fh",data.getFloat("chargeDamage")),AMBER);bar(d,X+83,Y+59,30,n("charge")/(double)Math.max(1,n("chargeMax")),AMBER);}else line(d,X,Y+57,state(),GREEN);
    }
    if(!minimal){p=anchor(2,w,h,111,64,0);X=p[0];Y=p[1];panel(d,X,Y,111,64,"SYSTEMS / CREW",GREEN);
     for(int i=0;i<6;i++){int xx=X+(i%2)*18,yy=Y+13+(i/2)*10;bar(d,xx,yy,15,at("parts",i+3)/100d,tone(at("parts",i+3)/100d));}
     line(d,X+39,Y+12,"R "+at("parts",0)+"% T "+at("parts",1)+"%",WHITE);line(d,X+39,Y+23,"CAB "+at("parts",2)+"%",WHITE);
     for(int i=0;i<6;i++){int xx=X+i*18;d.fill(xx,Y+45,xx+15,Y+52,i<n("crewCount")?(i>0&&at("crewCd",i-1)>0?AMBER:GREEN):0xff4a534a);line(d,xx+4,Y+44,""+i,0xff1a241a);}
     line(d,X,Y+55,n("repairCd")>0?"REPAIR CD "+sec(n("repairCd")):"REPAIRS "+n("repairCount"),GREEN);
    }
    if(inside){
     cross(d,x,y,weapon==4?21:weapon==5?10:seat>0?9:14,weapon==3?7:4,col);
     center(d,x,y+23,String.format(Locale.ROOT,"%.0fm | %s",data.getFloat("range"),ready(weapon,seat)),GREEN);
     if(data.getBoolean("target")){int[] q=project(c,position(data,"target"),w,h);if(q!=null){bracket(d,q[0],q[1],12,AMBER);center(d,q[0],q[1]-24,c.textRenderer.trimToWidth(data.getString("targetName"),100),AMBER);bar(d,q[0]-20,q[1]+15,40,data.getFloat("targetHp")/Math.max(1,data.getFloat("targetMax")),AMBER);}}
     if(b("impact")){int[] q=project(c,position(data,"impact"),w,h);if(q!=null){cross(d,q[0],q[1],10,2,AMBER);center(d,q[0],q[1]+12,"EST. IMPACT",AMBER);}}
     if(b("damage")){Vec3d v=position(data,"damage").subtract(c.player.getPos());double a=Math.toRadians(MathHelper.wrapDegrees(Math.toDegrees(Math.atan2(-v.x,v.z))-c.player.getYaw()));int dx=x+(int)(Math.sin(a)*36),dy=y-(int)(Math.cos(a)*36);d.fill(dx-3,dy-3,dx+4,dy+4,RED);}
     if(data.getFloat("hp")<data.getFloat("maxHp")*.25&&System.nanoTime()/300_000_000L%2==0)center(d,x,48,"CRITICAL HULL",RED);
     if(System.nanoTime()-boot<1_400_000_000L)center(d,x,y-45,"INITIALISING SYSTEMS...",GREEN);
     if(b("shorted")||at("parts",0)<25){d.fill(0,0,w,2,0x666a874f);if(System.nanoTime()/150_000_000L%3==0)d.fill(0,h/3,w,h/3+1,0x335b7556);}
    }
   }
   if(!inside&&b("pilot")){p=anchor(3,w,h,116,found?55:72,found&&anchors[0]==anchors[3]?84:0);int X=p[0],Y=p[1];panel(d,X,Y,116,found?55:72,"PILOT EQUIPMENT",GREEN);line(d,X,Y+12,"BAT "+n("battery")+"/"+n("batteryCap")+"  ARW "+n("arrows"),CYAN);line(d,X,Y+23,"NV "+(b("goggles")?"ON":"OFF")+" | "+(b("sidearm")?"SIDEARM":"NO SIDEARM"),WHITE);line(d,X,Y+34,b("drone")?"DRONE "+n("droneBattery")+"E "+Math.round(data.getFloat("droneHp")/2)+"h":b("droneRegistered")?"DRONE OFFLINE":"NO DRONE",GREEN);line(d,X,Y+45,b("drone")?data.getString("droneMode").toUpperCase(Locale.ROOT):"ORBIT "+(n("orbitalCd")>0?sec(n("orbitalCd")):"READY"),GREEN);if(!found)line(d,X,Y+56,"MECH "+data.getString("mechStatus"),AMBER);}
   // Direction strip and navigation, also when outside.
   String[] dirs={"S","SW","W","NW","N","NE","E","SE"};int heading=Math.floorMod(Math.round(c.player.getYaw()),360);center(d,x,7,dirs[Math.floorMod(Math.round(heading/45f),8)]+"  "+heading+"°",GREEN);d.fill(x-32,18,x+33,19,GREEN);for(int i=-3;i<=3;i++)d.fill(x+i*10,16,x+i*10+1,21,GREEN);
   if(!minimal){p=anchor(4,w,h,116,42,anchors[4]==anchors[2]&&found?70:0);int X=p[0],Y=p[1];if(b("pilot")||b("landing")){panel(d,X,Y,116,42,"NAV / ORBITAL",GREEN);line(d,X,Y+12,b("landing")?"POD "+nav(c,position(data,"landing")):!inside&&b("mech")?(b("lastKnown")?"LAST ":"MECH ")+nav(c,position(data,"mech")):"ORBIT "+(n("orbitalCd")>0?sec(n("orbitalCd")):"READY"),AMBER);if(b("garage"))line(d,X,Y+23,"GARAGE "+nav(c,position(data,"garage")),GREEN);var list=data.getList("waypoints",10);int i=n("waypointIndex")-1;if(i>=0&&i<list.size())line(d,X,Y+34,"WP "+(i+1)+" "+nav(c,position(list.getCompound(i),"p")),GREEN);}}
   if(b("landing")){int[] q=project(c,position(data,"landing"),w,h);if(q!=null){bracket(d,q[0],q[1],12,CYAN);center(d,q[0],q[1]+14,"LANDING ZONE",CYAN);}}
   if(System.nanoTime()-hitTime<350_000_000L){center(d,x,y-5,"×",WHITE);}
   if(RadarHud.threatNear())center(d,x,29,"HOSTILE CONTACT NEAR",AMBER);
  }finally{d.getMatrices().pop();}
 }
 static final class Settings extends Screen{
  final Screen parent;Settings(Screen p){super(Text.literal("ARACHNID HUD configuration"));parent=p;}
  void button(int x,int y,int w,String name,Runnable r){addDrawableChild(ButtonWidget.builder(Text.literal(name),b->{r.run();save();clearChildren();init();}).dimensions(x,y,w,20).build());}
  @Override protected void init(){int x=width/2-144,y=25;button(x,y,140,"HUD: "+(enabled?"ON":"OFF"),()->enabled=!enabled);button(x+144,y,140,"Minimal: "+minimal,()->minimal=!minimal);button(x,y+23,140,"Scale: "+scale+"%",()->scale=scale>=125?75:scale+25);button(x+144,y+23,140,"Opacity: "+opacity+"%",()->opacity=opacity>=90?0:opacity+30);button(x,y+46,140,"Radar zoom: "+zoom+"x",()->zoom=3-zoom);button(x+144,y+46,140,"Reset positions",()->System.arraycopy(defaults,0,anchors,0,anchors.length));String[] names={"top left","top right","bottom left","bottom right"};for(int i=0;i<anchors.length;i++){final int j=i;button(x+(i%2)*144,y+69+(i/2)*23,140,PANELS[i]+": "+names[anchors[i]],()->anchors[j]=(anchors[j]+1)%4);}button(x,y+145,284,"Done",this::close);}
  @Override public boolean shouldPause(){return false;}@Override public void close(){save();if(client!=null)client.setScreen(parent);}
  @Override public void render(DrawContext d,int x,int y,float dt){renderBackground(d);d.drawCenteredTextWithShadow(textRenderer,title,width/2,8,GREEN);super.render(d,x,y,dt);}
 }
}
