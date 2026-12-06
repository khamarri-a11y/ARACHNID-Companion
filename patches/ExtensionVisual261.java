package dev.arachnid;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;

/** Upper extension rooms share the same deck coordinates as walking and service authorization. */
final class ExtensionVisual261 {
 static void box(MatrixStack m,VertexConsumer b,int l,int c,double x,double y,double z,double X,double Y,double Z){CabinVisual254.box(m,b,l,c,x,y,z,X,Y,Z);}
 static void starboard(MatrixStack m,VertexConsumer b,int l,boolean inside){
  int wall=0x61715e,frame=0x879681;
  // The observation viewport is now on the upper floor. Keep the lower airlock sealed.
  box(m,b,l,wall,2.85,3.30,-1.38,2.91,3.86,-.10);
  box(m,b,l,wall,2.85,4.71,-1.38,2.91,4.98,-.10);
  for(double z:new double[]{-1.38,-.16})box(m,b,l,frame,2.85,3.86,z,2.91,4.71,z+.06);
  if(!inside)box(m,b,l,0x456965,2.85,3.86,-1.32,2.91,4.71,-.16);
  box(m,b,l,wall,2.85,3.30,-.10,2.91,4.98,4.68);
 }
 static void interior(MechEntity p,MatrixStack m,VertexConsumer b,int l){
  var state=p.oxygenView256();int lightMask=state.contains("Lights259")?state.getInt("Lights259"):32767;
  // Powered cooker, fridge and dining chair use the original shared inventories.
  box(m,b,l,0x526457,-2.84,3.30,-1.12,-2.63,3.98,-.25);
  box(m,b,l,0xb1bcb0,-2.84,3.98,-1.12,-2.63,4.04,-.25);
  for(double z:new double[]{-.92,-.53})box(m,b,0xf000f0,0xd88d53,-2.62,3.63,z-.06,-2.61,3.72,z+.06);
  box(m,b,l,0x93a59b,-2.84,3.30,-.18,-2.63,4.64,.23);
  box(m,b,l,0x788a73,-2.84,3.30,.31,-2.63,3.91,.91);
  // Observation console and external camera panel.
  box(m,b,l,0x536c62,2.33,3.30,-1.11,2.80,3.89,-.34);
  box(m,b,l,0x3b5047,2.31,3.89,-1.05,2.78,4.14,-.40);
  box(m,b,0xf000f0,0x77bcb4,2.30,3.96,-.99,2.31,4.09,-.46);
  // Compact starboard drone cradle and launch hatch indicator.
  box(m,b,l,0x4e6050,2.33,3.30,.22,2.84,3.70,1.12);
  for(double z:new double[]{.32,.96})box(m,b,l,0xa0af9d,2.34,4.72,z,2.80,4.78,z+.05);
  box(m,b,l,0x778779,2.83,3.74,.22,2.85,4.70,1.12);
  box(m,b,0xf000f0,0xb8d4a2,2.81,4.59,.59,2.83,4.64,.76);
  // Ceiling pipes and dedicated room status lights.
  for(double z:new double[]{-.72,.65})box(m,b,l,0x678f9a,-2.72,4.88,z-.035,2.63,4.94,z+.035);
  double[][] lamps={{-1.55,-.20,7},{1.50,.64,8},{1.50,-.76,9}};
  for(double[] a:lamps){boolean on=(lightMask&(1<<(int)a[2]))!=0;
   box(m,b,on?0xf000f0:l,on?0xc2e4bc:0x46534a,a[0]-.12,4.91,a[1]-.10,a[0]+.12,4.94,a[1]+.10);}
 }
 static void labels(MatrixStack m,VertexConsumerProvider c){
  JetCockpit253.text(m,c,"KITCHEN",-1.52,3.32,-.22,.5f,0xffe3ecd9);
  JetCockpit253.text(m,c,"OBSERVATION",1.48,3.32,-.76,.40f,0xffe3ecd9);
  JetCockpit253.text(m,c,"DRONE HANGAR",1.48,3.32,.64,.40f,0xffe3ecd9);
 }
}
