package dev.arachnid;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.entity.Entity;
import net.minecraft.util.math.*;
import net.minecraft.world.RaycastContext;
import net.minecraft.util.hit.HitResult;

public final class WalkerVisual250 {
 private WalkerVisual250(){}
 public static Vec3d gunnerCamera(Entity e,boolean third){
  if(third||!(e.getVehicle() instanceof MechEntity m))return null;
  int i=WalkerMotion250.slot(m,e)-1;if(i<0||i>=5)return null;
  Vec3d pivot=m.getPos().add(PassengerTurrets.worldVector(m,PassengerTurrets.pivot(i).multiply(1.5)));
  Vec3d dir=PassengerTurrets.direction(m,i),target=pivot.subtract(dir.multiply(.46)).add(0,.48,0);
  Vec3d eye=e.getEyePos();var hit=m.getWorld().raycast(new RaycastContext(eye,target,RaycastContext.ShapeType.COLLIDER,RaycastContext.FluidHandling.NONE,e));
  return hit.getType()==HitResult.Type.MISS?target:null;
 }
 static void box(MatrixStack m,VertexConsumer b,int l,int c,float x,float y,float z,float X,float Y,float Z){WalkerClient.box(m,b,l,c,x,y,z,X,Y,Z);}
 static void cockpit(MechEntity p,MatrixStack m,VertexConsumer b,int l){
  // Indicators are driven only by private telemetry, not guessed from the scene.
  boolean live=CombatHud.valid()&&CombatHud.b("mounted");int cap=live?Math.max(1,CombatHud.n("energyCap")):1000;
  float ratio=MathHelper.clamp(p.energyView()/(float)cap,0,1);
  int col=p.energyView()>0?0x8bcf80:p.motionView250().getInt("Backup")>0?0xe3b569:0x484d46;
  for(int i=0;i<10;i++){int color=i<ratio*10?col:0x34483a;box(m,b,0xf000f0,color,-.41f+i*.025f,1.786f,-1.81f,-.39f+i*.025f,1.795f,-1.69f);}
  for(int i=0;i<3;i++){int ammo=live?CombatHud.at("loaded",i):0;for(int j=0;j<4;j++)box(m,b,0xf000f0,j<ammo?0x92cddd:0x3d4d49,.16f+j*.052f,1.787f,-1.83f+i*.039f,.20f+j*.052f,1.795f,-1.80f+i*.039f);}
  var c=MinecraftClient.getInstance();float steering=c.options.leftKey.isPressed()?-.20f:c.options.rightKey.isPressed()?.20f:0;
  m.push();m.translate(0,1.70,-1.48);m.multiply(RotationAxis.POSITIVE_Z.rotation(steering));box(m,b,l,0x414c42,-.03f,0,-.03f,.03f,.19f,.03f);box(m,b,l,0x78866d,-.09f,.18f,-.04f,.09f,.24f,.04f);m.pop();
  float pedal=c.options.forwardKey.isPressed()?.04f:0;box(m,b,l,0x535b4d,-.28f,1.46f,-1.60f-pedal,-.14f,1.49f,-1.44f-pedal);
  box(m,b,l,0x535b4d,.14f,1.46f,-1.60f+pedal,.28f,1.49f,-1.44f+pedal);
 }
 static void hull(MechEntity p,MatrixStack m,VertexConsumer b,int l){
  int[] ids=p.motionView250().getIntArray("Seats");
  for(int i=1;i<Math.min(6,ids.length);i++)if(ids[i]>=0){double[] a=WalkerMotion250.SEATS[i];box(m,b,0xf000f0,0x8bd6a2,(float)a[0]-.065f,(float)a[1]+.16f,(float)a[2]+.15f,(float)a[0]+.065f,(float)a[1]+.20f,(float)a[2]+.21f);}
  int scars=p.motionView250().getInt("Scars");
  for(int i=0;i<3;i++)if((scars&(1<<i))!=0){float x=-.65f+i*.55f;box(m,b,l,0x383b34,x,2.252f,.22f,x+.11f,2.26f,.48f);box(m,b,l,0x4a4135,x+.12f,2.252f,.30f,x+.20f,2.26f,.55f);}
  if((scars&4)!=0){m.push();m.translate(.83,1.82,-.7);m.multiply(RotationAxis.POSITIVE_Z.rotationDegrees(8));box(m,b,l,0x858e57,-.04f,-.15f,-.22f,.04f,.15f,.22f);m.pop();}
  int job=p.motionView250().getInt("Job");
  if(job>0){float bend=(float)Math.sin((60-job)*.12)*.28f;for(int s:new int[]{-1,1}){Vec3d a=new Vec3d(s*2.15,2.9,1.0),k=new Vec3d(s*1.66,2.65+bend,.55),end=new Vec3d(s*1.16,2.16,.3);MechDetail.rod(m,b,l,0x687574,a,k,.11);MechDetail.rod(m,b,l,0xa2aaa5,k,end,.07);box(m,b,0xf000f0,0xead27b,(float)end.x-.05f,(float)end.y-.04f,(float)end.z-.05f,(float)end.x+.05f,(float)end.y+.04f,(float)end.z+.05f);}}
 }
 static void gun(MechEntity p,MatrixStack m,VertexConsumer b,int l,float recoil){
  float t=MathHelper.clamp(p.heatView()/100f,0,1);if(t>.5f){int red=170+(int)(85*t),green=(int)(135-70*t);box(m,b,0xf000f0,(red<<16)|(green<<8)|20,-.095f,2.60f,-2.99f,.095f,2.70f,-2.65f);}
  float belt=(p.age%4)*.035f;for(int i=0;i<5;i++){float z=-.65f+i*.12f+belt;box(m,b,l,0xb8a16e,.59f,2.48f,z,.68f,2.56f,z+.055f);}
  if(recoil>.04f){float x=.7f+(.4f-recoil)*1.4f;box(m,b,l,0xc6a26a,x,2.6f,-.45f,x+.065f,2.67f,-.28f);}
 }
 static void overlay(net.fabricmc.fabric.api.client.rendering.v1.WorldRenderContext ctx){
  MinecraftClient c=MinecraftClient.getInstance();if(c.player==null||c.options.hudHidden||!CombatHud.valid()||ctx.matrixStack()==null||ctx.consumers()==null)return;
  boolean landing=CombatHud.b("landing"),garage=CombatHud.b("garage");if(!landing&&!garage)return;
  MatrixStack m=ctx.matrixStack();Vec3d camera=ctx.camera().getPos();VertexConsumer b=ctx.consumers().getBuffer(RenderLayer.getLines());
  m.push();m.translate(-camera.x,-camera.y,-camera.z);
  if(landing){Vec3d p=CombatHud.position(CombatHud.data,"landing");WorldRenderer.drawBox(m,b,p.x-4,p.y+.03,p.z-4,p.x+4,p.y+.14,p.z+4,.35f,.85f,.95f,.8f);}
  if(garage){Vec3d p=CombatHud.position(CombatHud.data,"garage").add(0,0,5);WorldRenderer.drawBox(m,b,p.x-2.8,p.y+.03,p.z-2.8,p.x+2.8,p.y+.12,p.z+2.8,.85f,.76f,.34f,.65f);}
  m.pop();
 }
}
