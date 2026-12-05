package dev.arachnid;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.math.RotationAxis;
final class OrbitalPodRenderer {
 static void box(MatrixStack m,VertexConsumer b,int light,int c,float x,float y,float z,float X,float Y,float Z){MechRenderer.box(m,b,x,y,z,X,Y,Z,c>>16&255,c>>8&255,c&255,light);}
 static void render(MatrixStack m,VertexConsumerProvider consumers,int light,net.minecraft.util.Identifier texture,float opening){
  VertexConsumer b=consumers.getBuffer(RenderLayer.getEntitySolid(texture));
  m.push();
  // Reinforced landing platform, sacrificial heat shield and thruster housings.
  box(m,b,light,0x424a48,-3.75f,.02f,-3.75f,3.75f,.20f,3.75f);
  box(m,b,light,0x777f4b,-3.55f,.20f,-3.55f,3.55f,.33f,3.55f);
  for(int s:new int[]{-1,1})for(int t:new int[]{-1,1}){
   float x=s*3.45f,z=t*3.45f;
   box(m,b,light,0x464c47,x-.22f,0,z-.22f,x+.22f,.65f,z+.22f);
   box(m,b,0xf000f0,opening>0?0x424a48:0xeab34b,x-.13f,.01f,z-.13f,x+.13f,.08f,z+.13f);
  }
  for(int i=0;i<4;i++){
   m.push();m.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(i*90));m.translate(0,.28,-3.67);
   m.multiply(RotationAxis.POSITIVE_X.rotationDegrees(-opening*85));
   box(m,b,light,0x515a43,-3.64f,0,-.11f,3.64f,5.7f,.11f);
   box(m,b,light,0x8a9157,-3.36f,.28f,-.19f,3.36f,5.45f,-.10f);
   for(int j=0;j<3;j++){float x=-2.55f+j*2.55f;box(m,b,light,0x626c50,x-.07f,.40f,-.24f,x+.07f,5.30f,-.18f);}
   box(m,b,light,0xdcae43,-3.35f,1.0f,-.235f,3.35f,1.28f,-.19f);
   box(m,b,light,0xc16b36,-.43f,2.8f,-.25f,.43f,3.9f,-.19f);
   box(m,b,light,0xd4d3bc,-.43f,3.95f,-.25f,.43f,4.13f,-.19f);
   for(int s:new int[]{-1,1}){float x=s*3.39f;box(m,b,light,0x454b43,x-.13f,.25f,-.27f,x+.13f,5.7f,.16f);}
   box(m,b,light,0x4b5347,-3.42f,5.35f,-.15f,3.42f,5.8f,.25f);
   m.pop();
  }
  if(opening<.95f){float h=5.98f+opening*4;float w=3.65f*(1-opening);
   box(m,b,light,0x696f4a,-w,h,-w,w,h+.32f,w);
   box(m,b,light,0x929a61,-w*.78f,h+.32f,-w*.78f,w*.78f,h+.58f,w*.78f);
   box(m,b,0xf000f0,0xe5aa37,-.13f,h+.58f,-.13f,.13f,h+.73f,.13f);
  }
  m.pop();
 }
}
