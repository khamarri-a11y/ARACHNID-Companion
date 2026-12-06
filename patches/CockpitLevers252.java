package dev.arachnid;
import java.util.WeakHashMap;
import net.minecraft.client.render.VertexConsumer;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.math.RotationAxis;
import net.minecraft.util.math.MathHelper;

/** Low-profile steel toggle switches with a real pivot and interpolated authoritative state. */
final class CockpitLevers252 {
 private static final WeakHashMap<MechEntity,Pose> POSES=new WeakHashMap<>();
 private static final class Pose{final float[] value=new float[CockpitLayout251.COUNT];long last;boolean initialized;}
 static void render(MechEntity mech,MatrixStack m,VertexConsumer b,int light,int hover){
  Pose p=POSES.computeIfAbsent(mech,k->new Pose());long now=System.nanoTime();
  float dt=MathHelper.clamp((now-p.last)*1e-9f,0,.1f);p.last=now;boolean live=CockpitVisual251.live();
  for(int i=0;i<CockpitLayout251.COUNT;i++){
   if(!LeverLayout252.lever(i))continue;
   boolean on=CockpitVisual251.active(mech,i);
   if(!p.initialized)p.value[i]=on?1:0;
   else if(live)p.value[i]+=((on?1:0)-p.value[i])*(1-(float)Math.exp(-dt*18));
   float x=(float)CockpitLayout251.x(i),z=(float)CockpitLayout251.z(i);
   int lamp=!live?0xc19a56:on?(i==6||i==7||i==8?0xe0784d:0x88db80):0x46554a;
   // Wider horizontal base, compact handle so neighbouring controls remain accessible.
   box(m,b,light,0x303a31,x-.085f,1.727f,z-.052f,x+.085f,1.752f,z+.052f);
   box(m,b,light,hover==i?0xc7caa0:0x6f7b6c,x-.08f,1.752f,z-.046f,x+.08f,1.765f,z+.046f);
   box(m,b,light,0x2a312e,x-.037f,1.765f,z-.029f,x+.037f,1.778f,z+.029f);
   for(int s:new int[]{-1,1})box(m,b,light,0x9da49b,x+s*.032f-.008f,1.773f,z-.012f,x+s*.032f+.008f,1.791f,z+.012f);
   m.push();m.translate(x,1.777f,z);m.multiply(RotationAxis.POSITIVE_X.rotationDegrees(30-60*p.value[i]));
   box(m,b,light,0xadb6af,-.009f,0,-.009f,.009f,.048f,.009f);
   int grip=i==6||i==7||i==8?0x9e4c3d:0x4b5650;
   box(m,b,hover==i?0xf000f0:light,hover==i?0xe8c778:grip,-.022f,.042f,-.013f,.022f,.067f,.013f);
   m.pop();
   box(m,b,live&&on?0xf000f0:light,lamp,x+.049f,1.766f,z-.021f,x+.069f,1.772f,z+.021f);
  }
  p.initialized=true;
 }
 static void box(MatrixStack m,VertexConsumer b,int l,int c,float x,float y,float z,float X,float Y,float Z){WalkerClient.box(m,b,l,c,x,y,z,X,Y,Z);}
}
