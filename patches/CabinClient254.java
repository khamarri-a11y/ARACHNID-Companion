package dev.arachnid;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.fabric.api.client.rendering.v1.HudRenderCallback;
import net.minecraft.client.MinecraftClient;

final class CabinClient254 {
 static boolean jump,use;
 static void send(int action,int mask){if(!ClientPlayNetworking.canSend(Cabin254.INPUT))return;var b=PacketByteBufs.create();b.writeByte(action);b.writeByte(mask);ClientPlayNetworking.send(Cabin254.INPUT,b);}
 static void register(){
  ClientTickEvents.END_CLIENT_TICK.register(c->{
   boolean j=c.options.jumpKey.isPressed();if(!c.options.useKey.isPressed())use=false;
   if(c.player!=null&&c.currentScreen==null&&c.player.getVehicle() instanceof MechEntity m){
    if(j&&!jump)send(0,0);
    else if(Cabin254.walking(m,c.player)){int mask=(c.options.forwardKey.isPressed()?1:0)|(c.options.backKey.isPressed()?2:0)|(c.options.leftKey.isPressed()?4:0)|(c.options.rightKey.isPressed()?8:0);if(mask!=0)send(1,mask);}
   }jump=j;
  });
  HudRenderCallback.EVENT.register((d,t)->{
   var c=MinecraftClient.getInstance();if(c.player==null||c.currentScreen!=null||c.options.hudHidden||!(c.player.getVehicle() instanceof MechEntity m))return;
   double[] a=Cabin254.pos(m,c.player);String s=a==null?"SPACE: stand up and walk":CabinLayout254.room(a[0],a[1])+" | WASD walk · SPACE sit";
   int x=c.getWindow().getScaledWidth()/2,y=c.getWindow().getScaledHeight()-46;
   d.drawCenteredTextWithShadow(c.textRenderer,s,x,y,0xffd4e4c7);
   if(a!=null){String room=CabinLayout254.room(a[0],a[1]);if(room.equals("ENGINE ROOM")||room.equals("LIVING ROOM"))d.drawCenteredTextWithShadow(c.textRenderer,room.equals("ENGINE ROOM")?"Right-click: engineering terminal":"Right-click: equipment locker",x,y-12,0xffe5c47f);}
  });
 }
 static boolean interact(MechEntity m,int action){
  var c=MinecraftClient.getInstance();if(c.player==null||!Cabin254.walking(m,c.player))return false;
  if(action==0)return true;
  if(action!=1)return false;
  double[] a=Cabin254.pos(m,c.player);String room=CabinLayout254.room(a[0],a[1]);
  if(!room.equals("ENGINE ROOM")&&!room.equals("LIVING ROOM"))return false;
  if(!use){use=true;send(2,0);}return true;
 }
}
