package dev.arachnid;
import java.util.WeakHashMap;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.font.TextRenderer;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.*;

/** Aircraft-style geometry, local illumination, mechanical switches and live displays. */
final class JetCockpit253 {
 private static final class Pose{final float[] levers=new float[36];long last;boolean init;float throttle;}
 private static final WeakHashMap<MechEntity,Pose> POSES=new WeakHashMap<>();
 static void box(MatrixStack m,VertexConsumer b,int l,int c,double x,double y,double z,double X,double Y,double Z){WalkerClient.box(m,b,l,c,(float)x,(float)y,(float)z,(float)X,(float)Y,(float)Z);}
 static void transform(MatrixStack m,JetLayout253.Panel p){m.translate(p.origin.x(),p.origin.y(),p.origin.z());m.multiply(RotationAxis.POSITIVE_Z.rotationDegrees(p.roll));m.multiply(RotationAxis.POSITIVE_X.rotationDegrees(p.pitch));}
 static void text(MatrixStack m,VertexConsumerProvider v,String s,double x,double y,double z,float maxW,int color){
  TextRenderer tr=MinecraftClient.getInstance().textRenderer;int w=tr.getWidth(s);float sc=Math.min(.0058f,maxW/Math.max(1,w));
  m.push();m.translate(x,y,z);m.multiply(RotationAxis.POSITIVE_X.rotationDegrees(90));m.scale(sc,sc,sc);
  tr.draw(s,-w/2f,-4,color,false,m.peek().getPositionMatrix(),v,TextRenderer.TextLayerType.NORMAL,0,0xf000f0);m.pop();
 }
 static void render(MechEntity mech,MatrixStack m,VertexConsumerProvider consumers,Identifier tex,int light){
  Pose p=POSES.computeIfAbsent(mech,k->new Pose());long now=System.nanoTime();float dt=MathHelper.clamp((now-p.last)*1e-9f,0,.1f);p.last=now;
  boolean live=CockpitVisual251.live();int hover=CockpitVisual251.hover(mech);
  var c=MinecraftClient.getInstance();
  for(int i=0;i<36;i++){boolean on=CockpitVisual251.active(mech,i);if(!p.init)p.levers[i]=on?1:0;else if(live)p.levers[i]+=((on?1:0)-p.levers[i])*(1-(float)Math.exp(-dt*18));}
  p.init=true;p.throttle+=((c.options.forwardKey.isPressed()?1:c.options.backKey.isPressed()?-1:0)-p.throttle)*(1-(float)Math.exp(-dt*12));
  VertexConsumer b=consumers.getBuffer(RenderLayer.getEntitySolid(tex));
  for(JetLayout253.Panel panel:JetLayout253.PANELS){
   m.push();transform(m,panel);double w=panel.width(),d=panel.depth();
   box(m,b,light,0x3d493b,-w,-.095,-d,w,0,d);
   box(m,b,light,0x66745e,-w,-.015,-d,w,.004,-d+.014);
   box(m,b,light,0x66745e,-w,-.015,d-.014,w,.004,d);
   for(int s:new int[]{-1,1})for(int t:new int[]{-1,1})box(m,b,light,0xa0aa97,s*(w-.012)-.006,.005,t*(d-.012)-.006,s*(w-.012)+.006,.013,t*(d-.012)+.006);
   for(int j=0;j<panel.controls.length;j++){
    int id=panel.controls[j];if(id<0)continue;double x=panel.x(j),z=panel.z(j),hw=panel.dx*.42,hz=panel.dz*.39;boolean on=CockpitVisual251.active(mech,id),lever=LeverLayout252.lever(id);
    int color=hover==id?0xf3d99b:on?0x9ddf84:CockpitLayout251.COLOR[id];
    box(m,b,light,0x28352d,x-hw,0,z-hz,x+hw,.012,z+hz);
    if(lever){
     box(m,b,light,0x748177,x-hw+.004,.012,z-hz+.004,x+hw-.004,.022,z+hz-.004);
     box(m,b,light,0x313e35,x-.034,.022,z-.027,x+.034,.031,z+.027);
     m.push();m.translate(x,.032,z);m.multiply(RotationAxis.POSITIVE_X.rotationDegrees(30-60*p.levers[id]));
     box(m,b,light,0xaab6ad,-.008,0,-.008,.008,.049,.008);
     box(m,b,hover==id?0xf000f0:light,hover==id?0xe8c778:id<=8?0xa75444:0x4d5a52,-.022,.043,-.013,.022,.067,.013);m.pop();
     box(m,b,on&&live?0xf000f0:light,!live?0xba985b:on?(id<=8?0xe78562:0x96e48b):0x455348,x+hw-.019,.023,z-.015,x+hw-.005,.029,z+.015);
    }else{
     box(m,b,hover==id||on?0xf000f0:light,color,x-hw+.003,.012,z-hz+.003,x+hw-.003,.030,z+hz-.003);
     if(id==29){for(int s:new int[]{-1,1}){box(m,b,light,0xd1a54c,x+s*(hw-.006)-.009,.014,z-hz,x+s*(hw-.006)+.009,.07,z+hz);for(int k=0;k<3;k++)box(m,b,light,0x303632,x+s*(hw-.006)-.010,.071,z-hz+k*hz*.68,x+s*(hw-.006)+.010,.074,z-hz+k*hz*.68+.012);}}
    }
   }m.pop();
  }
  // Left throttle quadrant, distinct from the six toggle controls; follows existing WASD input.
  box(m,b,light,0x303c34,-.49,1.53,-1.16,-.36,1.65,-.79);
  box(m,b,light,0x8b9988,-.462,1.65,-1.13,-.388,1.665,-.82);
  box(m,b,light,0x28362d,-.441,1.665,-1.10,-.409,1.668,-.85);
  m.push();m.translate(-.425,1.66,-.975-p.throttle*.085);box(m,b,light,0x9da99c,-.012,0,-.012,.012,.09,.012);box(m,b,light,0x3a473e,-.056,.073,-.026,.056,.115,.026);m.pop();
  // Instrument hood and warning strip; no obstruction of the central windshield.
  box(m,b,light,0x29372c,-.51,1.94,-2.11,.51,2.02,-2.01);
  int warning=live&&(CombatHud.b("blocked")||CombatHud.b("shorted")||CombatHud.data.getFloat("hp")<CombatHud.data.getFloat("maxHp")*.25f)?0xe36d53:live?0x86c77e:0xd7ae67;
  box(m,b,0xf000f0,warning,-.14,1.978,-2.005,.14,1.993,-1.998);
  // Labels rendered last so vertex buffers are not reused after switching to text layers.
  for(JetLayout253.Panel panel:JetLayout253.PANELS){
   m.push();transform(m,panel);
   for(int j=0;j<panel.controls.length;j++){int id=panel.controls[j];if(id<0)continue;boolean lever=LeverLayout252.lever(id);
    text(m,consumers,CockpitLayout251.LABEL[id],panel.x(j),lever?.024:.032,panel.z(j)+(lever?panel.dz*.29:0),(float)(panel.dx*.75),lever?0xffedf0d9:0xff18221b);
   }m.pop();
  }
 }
}
