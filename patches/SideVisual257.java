package dev.arachnid;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.math.RotationAxis;
import net.minecraft.util.math.Vec3d;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.OverlayTexture;
final class SideVisual257{
 static void box(MatrixStack m,VertexConsumer b,int l,int c,double x,double y,double z,double X,double Y,double Z){CabinVisual254.box(m,b,l,c,x,y,z,X,Y,Z);}
 static void coreWall(MatrixStack m,VertexConsumer b,int l,int color,double x,double X,double front,double rear){
  box(m,b,l,color,x,1.45,front,X,3.08,-.55);box(m,b,l,color,x,1.45,.35,X,3.08,rear);
  box(m,b,l,color,x,2.91,-.55,X,3.08,.35);
 }
 static void shell(MechEntity p,MatrixStack m,VertexConsumer b,int l,boolean inside){
  int c=0x526252,edge=0x728071;
  for(int s:new int[]{-1,1}){
   double x=s<0?-2.91:1.65,X=s<0?-1.65:2.91;
   box(m,b,l,edge,x,1.30,-.91,X,1.45,2.48);box(m,b,l,c,x,3.08,-.91,X,3.18,2.48);
   box(m,b,l,c,x,1.45,-.91,X,3.08,-.85);box(m,b,l,c,x,1.45,2.42,X,3.08,2.48);
   double out=s<0?-2.91:2.85;
   if(s<0)box(m,b,l,c,out,1.45,-.85,out+.06,3.08,2.42);
   else{
    box(m,b,l,c,out,1.45,-.85,out+.06,1.94,1.02);
    box(m,b,l,c,out,2.82,-.85,out+.06,3.08,1.02);
    for(double z:new double[]{-.85,.98})box(m,b,l,edge,out,1.94,z,out+.06,2.82,z+.06);
    if(!inside)box(m,b,l,0x456965,out,1.94,-.79,out+.06,2.82,.98);
    box(m,b,l,c,out,1.45,1.02,out+.06,3.08,1.35);
    box(m,b,l,c,out,1.45,2.13,out+.06,3.08,2.42);
    box(m,b,l,c,out,2.91,1.35,out+.06,3.08,2.13);
    int hatch=p.oxygenView256().getInt("AirlockDoor257");double f=Math.max(0,Math.min(1,hatch/10d));
    if(f<1)box(m,b,l,edge,out,1.45,1.35,out+.06,2.91,1.35+.78*(1-f));
   }
  }
 }
 static void inside(MechEntity p,MatrixStack m,VertexConsumer b,int l){
  shell(p,m,b,l,true);
  for(double[] a:SideRooms257.WALLS)box(m,b,l,0x677467,a[0],1.45,a[1],a[2],a[0]<-2.6?2.20:3.08,a[3]);
  // Kitchen: two shallow step treads, cooker, fridge, dining bench.
  box(m,b,l,0x7a897b,-2.0,1.45,-.62,-1.85,1.53,.96);
  box(m,b,l,0x6b7b6a,-2.63,1.45,-.62,-2.0,1.61,.96);
  box(m,b,l,0x36443d,-2.84,1.61,-.66,-2.63,2.08,-.05);
  box(m,b,l,0x9ba59a,-2.84,2.08,-.66,-2.63,2.12,-.05);
  for(double z:new double[]{-.50,-.20})box(m,b,0xf000f0,0xdc8e51,-2.64,1.85,z-.06,-2.625,1.93,z+.06);
  box(m,b,l,0x909f92,-2.84,1.61,.02,-2.63,2.65,.40);
  box(m,b,l,0x627364,-2.84,1.61,.49,-2.63,1.88,.88);
  // Drone bay: deck cradle and animated roof rail. Launch uses the existing drone system.
  box(m,b,l,0x465849,-2.84,1.45,1.24,-2.63,1.80,2.31);
  for(double z:new double[]{1.44,2.12})box(m,b,l,0x9ba69b,-2.57,2.88,z,-1.91,2.94,z+.04);
  // Observation/navigation desk and emergency airlock handrails.
  box(m,b,l,0x536b60,2.63,1.45,-.55,2.84,1.99,.79);
  box(m,b,0xf000f0,0x70b7a7,2.61,1.95,-.3,2.63,2.12,.52);
  for(double z:new double[]{1.32,2.18})box(m,b,l,0xb3a56d,2.55,1.84,z,2.83,1.89,z+.06);
  // Animated generator rotors and visible piston rods on reactor side of engine room.
  for(int j=0;j<3;j++){double z=1.43+j*.27;float a=p.age*(p.energyView()>0?13:0)+j*40;
   m.push();m.translate(-1.24,2.32,z);m.multiply(RotationAxis.POSITIVE_X.rotationDegrees(a));box(m,b,l,0xa2aea3,-.04,-.1,-.028,.04,.1,.028);box(m,b,l,0x819b8b,-.04,-.028,-.1,.04,.028,.1);m.pop();
   double stroke=.045*Math.sin(Math.toRadians(a));box(m,b,l,0xa9b5ae,-1.23+stroke,1.60,z,-1.16+stroke,1.67,z+.09);
  }
 }
 static void door(MechEntity p,MatrixStack m,VertexConsumer b,int l,int i,double[] a,double f){
  double x=a[0]*.57,z=a[1],r=a[2];
  m.push();m.translate(x,0,z);if(a.length>3&&a[3]==1)m.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(90));
  box(m,b,l,0x3e5044,-.09,1.45,-r-.06,.09,3.08,-r);
  box(m,b,l,0x3e5044,-.09,1.45,r,.09,3.08,r+.06);
  box(m,b,l,0x596c5b,-.09,2.91,-r,.09,3.08,r);
  if(f<1){double e=r*(1-f);box(m,b,l,0x778879,-.045,1.45,-r,.045,2.91,-r+e);box(m,b,l,0x778879,-.045,1.45,r-e,.045,2.91,r);}
  int locked=p.oxygenView256().getInt("Locks257");
  int c=(locked&(1<<i))!=0?0xd46d55:f>=.8?0x8fdf99:0xe2b46c;
  box(m,b,0xf000f0,c,-.10,2.94,-.08,.10,2.97,.08);
  for(int s:new int[]{-1,1})box(m,b,0xf000f0,c,s*.105-.018,2.10,r+.07,s*.105+.018,2.19,r+.15);
  m.pop();
 }
 static void ramp(MechEntity p,MatrixStack m,VertexConsumer b,int l){
  double f=p.oxygenView256().getInt("Ramp257")/10d;if(f<=0)return;
  m.push();m.translate(2.88,1.45,1.74);m.multiply(RotationAxis.POSITIVE_Z.rotationDegrees((float)(-35*f)));
  box(m,b,l,0x627061,0,-.045,-.38,1.5*f,.025,.38);
  for(int i=0;i<8;i++)box(m,b,l,0x9aa68c,i*.18*f,.027,-.36,i*.18*f+.035,.04,.36);
  m.pop();
 }
 static void labels(MatrixStack m,VertexConsumerProvider c){
  for(int i=0;i<4;i++){String s=new String[]{"KITCHEN","HANGAR","OBSERVATION","AIRLOCK"}[i];double x=i<2?-2.25:2.25,z=i%2==0?.10:1.78;
   JetCockpit253.text(m,c,s,x,SideRooms257.floor(x,z)+.016,z,.5f,0xffe3ecd9);}
 }
}
