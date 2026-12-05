package dev.arachnid;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.fabric.api.client.rendering.v1.WorldRenderEvents;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.math.*;
import org.joml.*;

public final class WalkerClient {
 private static Matrix4f projection,view;
 private static Vec3d camera;
 private static long stamp;
 public static void register(){WorldRenderEvents.LAST.register(ctx->{projection=new Matrix4f(ctx.projectionMatrix());view=new Matrix4f(ctx.matrixStack().peek().getPositionMatrix());camera=ctx.camera().getPos();stamp=System.nanoTime();});}
 public static int[] project(Vec3d p,int w,int h){if(projection==null||view==null||camera==null||System.nanoTime()-stamp>500_000_000L)return null;Vec3d v=p.subtract(camera);Vector4f q=new Vector4f((float)v.x,(float)v.y,(float)v.z,1);view.transform(q);projection.transform(q);if(q.w<=.001f||q.z<-q.w||q.z>q.w)return null;int x=(int)((q.x/q.w*.5+.5)*w),y=(int)((.5-q.y/q.w*.5)*h);return x>10&&x<w-10&&y>10&&y<h-10?new int[]{x,y}:null;}
 public static boolean mounted(){var c=MinecraftClient.getInstance();return c.player!=null&&c.player.getVehicle() instanceof MechEntity;}
 public static boolean input(int action){var c=MinecraftClient.getInstance();if(c.player==null||c.currentScreen!=null||!(c.player.getVehicle() instanceof MechEntity m)||!ClientPlayNetworking.canSend(WalkerSystems.INPUT))return false;
  if(action==0&&PassengerTurrets.slot(m,c.player)<0)return false;
  if(action==1&&(!c.options.getPerspective().isFirstPerson()||m.getFirstPassenger()!=c.player||WalkerSystems.consoleControl(m,c.player.getEyePos(),c.player.getRotationVec(1))<0))return false;
  var b=PacketByteBufs.create();b.writeByte(action);ClientPlayNetworking.send(WalkerSystems.INPUT,b);return true;
 }
 static void box(MatrixStack m,VertexConsumer b,int light,int col,float x,float y,float z,float X,float Y,float Z){MechRenderer.box(m,b,x,y,z,X,Y,Z,col>>16&255,col>>8&255,col&255,light);}
 static void cockpit(MechEntity p,float yaw,MatrixStack m,VertexConsumerProvider consumers,int light,net.minecraft.util.Identifier tex){
  var c=MinecraftClient.getInstance();if(c.player==null||p.getFirstPassenger()!=c.player)return;
  m.push();m.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(180-p.getYaw()));m.scale(1.5f,1.5f,1.5f);var b=consumers.getBuffer(RenderLayer.getEntitySolid(tex));
  int metal=0x4c5848,edge=0x818b69,seat=0x37413d,status=p.energyView()<100?0xf29b54:0x8fcf83;
  // Seat back, floor, console, overhead beam and side framing. Open view through front window.
  box(m,b,light,seat,-.27f,1.43f,-1.48f,.27f,1.53f,-1.02f);
  box(m,b,light,seat,-.27f,1.53f,-1.11f,.27f,2.1f,-1.01f);
  box(m,b,light,metal,-.46f,1.39f,-2.01f,.46f,1.45f,-1.04f);
  box(m,b,light,metal,-.45f,1.52f,-1.96f,.45f,1.72f,-1.61f);
  box(m,b,light,edge,-.44f,1.72f,-1.96f,.44f,1.74f,-1.61f);
  for(int i=0;i<3;i++){float x=-.28f+i*.28f;box(m,b,0xf000f0,i==2?status:i==1?0xe2c065:0x7bc5db,x-.08f,1.74f,-1.89f,x+.08f,1.77f,-1.68f);}
  for(int s:new int[]{-1,1}){float x=s*.46f;box(m,b,light,metal,x-.04f,1.45f,-2.06f,x+.04f,2.35f,-1.94f);box(m,b,light,metal,x-.04f,1.45f,-1.91f,x+.04f,1.78f,-1.04f);box(m,b,light,edge,x-.045f,2.29f,-2.04f,x+.045f,2.37f,-1.04f);}
  box(m,b,light,metal,-.5f,2.32f,-2.05f,.5f,2.39f,-1.91f);
  box(m,b,0xf000f0,status,-.24f,2.30f,-1.96f,.24f,2.32f,-1.93f);
  m.pop();
 }
 static void hull(MechEntity p,MatrixStack m,VertexConsumer b,int l){
  int color=WalkerSystems.PAINT[p.paint249()],accent=WalkerSystems.ACCENT[p.accent249()];
  for(int s:new int[]{-1,1}){
   box(m,b,l,color,s*1.205f-.035f,2.09f,-.76f,s*1.205f+.035f,2.19f,.87f);
   box(m,b,l,accent,s*1.26f-.015f,1.955f,-.98f,s*1.26f+.015f,2.045f,1.07f);
   box(m,b,l,color,s*.72f-.21f,2.21f,-.90f,s*.72f+.21f,2.30f,.85f);
   if(p.emblem249()!=0){box(m,b,l,accent,s*1.25f-.02f,2.11f,-.16f,s*1.25f+.02f,2.16f,.11f);if(p.emblem249()>1)box(m,b,l,accent,s*1.25f-.02f,2.07f,-.05f,s*1.25f+.02f,2.20f,0);}
  }
  if(p.getHealth()<p.getMaxHealth()*.6f)for(int i=0;i<4;i++)box(m,b,l,0x343b36,-.68f+i*.38f,2.31f,.72f,-.52f+i*.38f,2.32f,.87f);
  int mods=p.modules249();if((mods&1)!=0)box(m,b,l,0x71848a,-.36f,2.36f,.58f,.36f,2.55f,.92f);if((mods&2)!=0)for(int s:new int[]{-1,1})box(m,b,l,0x60664c,s*.89f-.17f,1.22f,.7f,s*.89f+.17f,1.53f,1.27f);
 }
}
