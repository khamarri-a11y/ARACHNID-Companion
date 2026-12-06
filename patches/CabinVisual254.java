package dev.arachnid;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.*;
import net.minecraft.client.render.OverlayTexture;

/** Interior and external shell share the cabin footprint. */
final class CabinVisual254 {
 static void box(MatrixStack m,VertexConsumer b,int l,int c,double x,double y,double z,double X,double Y,double Z){WalkerClient.box(m,b,l,c,(float)x,(float)y,(float)z,(float)X,(float)Y,(float)Z);}
 static void shell(MechEntity p,MatrixStack m,VertexConsumer b,int l){
  int metal=WalkerSystems.PAINT[p.paint249()],edge=0x4b5745,accent=WalkerSystems.ACCENT[p.accent249()];
  box(m,b,l,edge,-1.71,1.30,-2.34,1.71,1.45,2.44);
  box(m,b,l,metal,-1.71,1.45,-2.34,-1.65,3.08,2.44);
  box(m,b,l,metal,1.65,1.45,-2.34,1.71,3.08,2.44);
  box(m,b,l,metal,-1.71,1.45,2.38,1.71,3.08,2.44);
  box(m,b,l,metal,-1.71,3.08,-2.34,1.71,3.18,2.44);
  box(m,b,l,metal,-1.71,1.45,-2.34,1.71,1.90,-2.28);
  box(m,b,l,edge,-1.71,2.91,-2.34,1.71,3.08,-2.28);
  for(int s:new int[]{-1,1}){double x=s*1.68;box(m,b,l,accent,x-.045,1.70,-2.22,x+.045,1.82,2.28);box(m,b,l,edge,x-.05,2.92,-2.25,x+.05,3.10,2.37);}
  // Front window represented by dark armoured glazing from outside.
  box(m,b,l,0x324a46,-1.64,1.91,-2.337,1.64,2.91,-2.291);
  for(double x:new double[]{-1.62,0,1.62})box(m,b,l,edge,x-.04,1.9,-2.35,x+.04,2.96,-2.27);
  // Engine radiator vents on the enlarged aft hull.
  for(int i=0;i<8;i++)box(m,b,l,0x343e35,-1.46+i*.12,1.88,2.441,-1.40+i*.12,2.59,2.466);
 }
 static void render(MechEntity p,MatrixStack m,VertexConsumerProvider consumers,int l,Identifier tex){
  var c=MinecraftClient.getInstance();if(c.player==null||c.player.getVehicle()!=p)return;
  m.push();m.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(180-p.getYaw()));m.scale(1.5f,1.5f,1.5f);
  VertexConsumer b=consumers.getBuffer(RenderLayer.getEntitySolid(tex));int metal=0x4f5c4d,edge=0x7d8b76,wall=0x687363;
  box(m,b,l,0x3c4840,-1.65,1.30,-2.28,1.65,1.45,2.38);
  box(m,b,l,metal,-1.71,1.45,-2.28,-1.65,3.08,2.38);box(m,b,l,metal,1.65,1.45,-2.28,1.71,3.08,2.38);
  box(m,b,l,metal,-1.71,1.45,2.38,1.71,3.08,2.44);box(m,b,l,metal,-1.71,3.08,-2.28,1.71,3.18,2.38);
  box(m,b,l,metal,-1.65,1.45,-2.34,1.65,1.90,-2.28);box(m,b,l,edge,-1.65,2.91,-2.34,1.65,3.08,-2.28);
  for(double x:new double[]{-1.62,0,1.62})box(m,b,l,edge,x-.04,1.90,-2.34,x+.04,2.94,-2.28);
  for(int i=0;i<6;i++){double z=-2.12+i*.79;box(m,b,l,edge,-1.65,3.015,z,1.65,3.08,z+.045);}
  int lamp=p.energyView()>0?0x9fd594:0xd5a663;if(p.getHealth()<p.getMaxHealth()*.25)lamp=0xd85545;
  for(double z:new double[]{-1.9,-.65,.6,1.9})box(m,b,0xf000f0,lamp,-.18,3.00,z-.12,.18,3.02,z+.12);
  // Central aisle and two doorway openings.
  for(int s:new int[]{-1,1}){
   double x=s*.47;box(m,b,l,0xa7aa70,x-.018,1.451,-.85,x+.018,1.457,2.25);
  }
  for(int i=0;i<6;i++){double[] a=CabinLayout254.WALLS[i];box(m,b,l,wall,a[0],1.45,a[1],a[2],3.08,a[3]);}
  for(int s:new int[]{-1,1}){
   double x=s*.57;
   box(m,b,l,edge,x-.055,2.84,1.32,x+.055,3.08,2.16);
   box(m,b,0xf000f0,lamp,x-.06,2.80,1.34,x+.06,2.82,2.14);
  }
  // Pilot seat with passable centre aisle behind it.
  box(m,b,l,0x36433c,-.27,1.43,-1.65,.27,1.53,-1.20);box(m,b,l,0x47574b,-.27,1.53,-1.23,.27,1.94,-1.16);
  // Turret access plates in the floor and armoured overhead turret rings.
  for(int i=1;i<6;i++){double[] a=CabinLayout254.ACCESS[i];box(m,b,l,0x69796b,a[0]-.21,1.451,a[1]-.20,a[0]+.21,1.46,a[1]+.20);box(m,b,0xf000f0,0x83c5a2,a[0]-.16,1.462,a[1]+.17,a[0]+.16,1.468,a[1]+.19);
   var pivot=PassengerTurrets.pivot(i-1);box(m,b,l,0x3d4a40,pivot.x-.26,2.98,pivot.z-.26,pivot.x+.26,3.08,pivot.z+.26);}
  // Enclosed engine compartment, real reactor state drives the core and coolant lamps.
  box(m,b,l,0x3b4842,-1.64,1.45,1.40,-1.34,2.72,2.30);
  box(m,b,0xf000f0,p.energyView()>0?0x80ca9a:0xe6a452,-1.335,1.87,1.62,-1.31,2.37,2.08);
  for(int i=0;i<4;i++)box(m,b,l,0x9ba8a0,-1.32,1.56+i*.29,1.48,-1.25,1.65+i*.29,2.23);
  box(m,b,l,0x3f4d43,-1.33,1.89,1.69,-1.24,2.17,1.98);box(m,b,0xf000f0,lamp,-1.239,1.95,1.75,-1.23,2.09,1.92);
  // Separate living compartment: low bunk, pillow, bench and equipment locker.
  box(m,b,l,0x505d50,1.34,1.45,1.40,1.64,1.74,2.30);
  box(m,b,l,0x8b9b76,1.34,1.74,1.43,1.64,1.83,2.10);
  box(m,b,l,0xc2c7ae,1.34,1.83,2.10,1.64,1.91,2.29);
  box(m,b,l,0x69796a,1.37,1.91,1.47,1.64,2.60,1.95);box(m,b,l,0xb8c2b1,1.348,2.10,1.59,1.37,2.25,1.64);
  // Preserve the previous live monitors, animated joystick and full aircraft console.
  WalkerVisual250.cockpit(p,m,b,l);
  var glass=consumers.getBuffer(RenderLayer.getEntityTranslucent(tex));var mat=m.peek();
  float[][] q={{-1.61f,1.91f,-2.29f},{1.61f,1.91f,-2.29f},{1.61f,2.91f,-2.29f},{-1.61f,2.91f,-2.29f}};
  for(int j=0;j<4;j++){float[] v=q[j];glass.vertex(mat.getPositionMatrix(),v[0],v[1],v[2]).color(122,175,166,25).texture(j==0||j==3?0:1,j<2?0:1).overlay(OverlayTexture.DEFAULT_UV).light(l).normal(mat.getNormalMatrix(),0,0,1).next();}
  JetCockpit253.render(p,m,consumers,tex,l);
  // Floor signs face up; all geometry stays relative to the moving hull.
  JetCockpit253.text(m,consumers,"ENGINE",-.93,1.464,1.73,.43f,0xffd9e6c6);
  JetCockpit253.text(m,consumers,"LIVING",.93,1.464,1.73,.43f,0xffd9e6c6);
  for(int i=1;i<6;i++){double[] a=CabinLayout254.ACCESS[i];JetCockpit253.text(m,consumers,"TURRET "+i,a[0],1.47,a[1],.37f,0xffe5f1d7);}
  m.pop();
 }
}
