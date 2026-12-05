package dev.arachnid;

import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.client.render.VertexConsumer;
import net.minecraft.client.render.OverlayTexture;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.entity.Entity;
import net.minecraft.util.math.*;

final class PassengerTurretRenderer {
 static final int DARK=0x47513c, OLIVE=0x828b50, LIGHT=0xa0a86b, STEEL=0x818c88, BLACK=0x333c38, ORANGE=0xc87535, YELLOW=0xd7b44b, SILVER=0xb8c0b9;
 private static final Map<MechEntity,Pose[]> POSES=new WeakHashMap<>();
 private static final class Pose {float yaw,pitch,last,recoilStart=-100;int seq=-1;boolean init;}
 static void box(MatrixStack m,VertexConsumer b,int l,int col,float x,float y,float z,float X,float Y,float Z){
  MechRenderer.box(m,b,x,y,z,X,Y,Z,col>>16&255,col>>8&255,col&255,l);
 }
 // Bevelled octagonal armour ring; sloping panels are real geometry rather than stacked cubes.
 static Vec3d[] ring(double y,double x,double z,double cut,double offset){
  return new Vec3d[]{new Vec3d(-x+cut,y,-z+offset),new Vec3d(x-cut,y,-z+offset),new Vec3d(x,y,-z+cut+offset),new Vec3d(x,y,z-cut+offset),new Vec3d(x-cut,y,z+offset),new Vec3d(-x+cut,y,z+offset),new Vec3d(-x,y,z-cut+offset),new Vec3d(-x,y,-z+cut+offset)};
 }
 static void quad(MatrixStack m,VertexConsumer b,int light,int col,Vec3d a,Vec3d c,Vec3d d,Vec3d e){
  Vec3d n=c.subtract(a).crossProduct(d.subtract(a)).normalize();var mat=m.peek();Vec3d[] v={a,c,d,e};
  for(int j=0;j<4;j++){Vec3d p=v[j];b.vertex(mat.getPositionMatrix(),(float)p.x,(float)p.y,(float)p.z).color(col>>16&255,col>>8&255,col&255,255).texture(j==0||j==3?0:1,j<2?0:1).overlay(OverlayTexture.DEFAULT_UV).light(light).normal(mat.getNormalMatrix(),(float)n.x,(float)n.y,(float)n.z).next();}
 }
 static void shell(MatrixStack m,VertexConsumer b,int l,int col,double y0,double y1,double x0,double z0,double x1,double z1,double cut,double off){
  Vec3d[] low=ring(y0,x0,z0,Math.min(cut,Math.min(x0,z0)*.75),off),high=ring(y1,x1,z1,Math.min(cut,Math.min(x1,z1)*.75),off);
  for(int k=0;k<8;k++){int j=(k+1)%8;quad(m,b,l,col,low[k],high[k],high[j],low[j]);}
  Vec3d top=new Vec3d(0,y1,off),bottom=new Vec3d(0,y0,off);
  for(int k=0;k<8;k+=2){quad(m,b,l,col,top,high[(k+2)%8],high[k+1],high[k]);quad(m,b,l,col,bottom,low[k],low[k+1],low[(k+2)%8]);}
 }
 static void fixedMount(MatrixStack m,VertexConsumer b,int l,int i){
  m.push();m.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(PassengerTurrets.localYaw(i)));
  // The inner end reaches into the existing hull, hiding the mounting joint.
  box(m,b,l,DARK,-.28f,-.32f,-.12f,.28f,-.12f,.43f);
  shell(m,b,l,DARK,-.23,-.10,.36,.34,.33,.32,.10,.11);
  shell(m,b,l,OLIVE,-.10,-.035,.33,.32,.27,.27,.085,.11);
  shell(m,b,l,STEEL,-.065,.005,.245,.245,.235,.235,.06,0);
  for(int s:new int[]{-1,1}){
   box(m,b,l,OLIVE,s*.27f-.065f,-.25f,.06f,s*.27f+.065f,-.08f,.40f);
   MechDetail.rod(m,b,l,BLACK,new Vec3d(s*.25,-.25,.38),new Vec3d(s*.24,-.17,-.12),.047);
   MechDetail.rod(m,b,l,SILVER,new Vec3d(s*.25,-.23,.24),new Vec3d(s*.24,-.17,-.13),.025);
   box(m,b,l,YELLOW,s*.27f-.035f,-.12f,.18f,s*.27f+.035f,-.08f,.34f);
  }
  m.pop();
 }
 static void render(MatrixStack m,VertexConsumer b,int light,MechEntity mech,float delta){
  Pose[] poses=POSES.computeIfAbsent(mech,k->{Pose[] p=new Pose[PassengerTurrets.COUNT];for(int i=0;i<p.length;i++)p[i]=new Pose();return p;});
  float time=mech.age+delta;
  for(int i=0;i<PassengerTurrets.COUNT;i++){
   Pose p=poses[i];int word=mech.crewPose(i),seq=PassengerTurrets.sequence(word);
   float yaw=PassengerTurrets.yaw(word),pitch=PassengerTurrets.pitch(word);
   if(!p.init||time<p.last||time-p.last>15){p.yaw=yaw;p.pitch=pitch;p.last=time;p.seq=seq;p.recoilStart=-100;p.init=true;}
   float dt=MathHelper.clamp(time-p.last,0,3);p.last=time;
   float blend=1-(float)Math.exp(-dt*.95);
   p.yaw+=MathHelper.wrapDegrees(yaw-p.yaw)*blend;p.pitch+=(pitch-p.pitch)*blend;
   if(seq!=p.seq){p.seq=seq;p.recoilStart=time;}
   float elapsed=time-p.recoilStart;
   // Four small return-to-battery pulses match the four-round burst.
   float recoil=elapsed>=0&&elapsed<12?.095f*(float)Math.exp(-(elapsed%3)*1.7):0;
   boolean flash=elapsed>=0&&elapsed<12&&elapsed%3<.75f;
   Entity rider=mech.getPassengerList().size()>i+1?mech.getPassengerList().get(i+1):null;
   Vec3d pivot=PassengerTurrets.pivot(i);
   m.push();m.translate(pivot.x,pivot.y,pivot.z);
   fixedMount(m,b,light,i);
   m.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(p.yaw));
   // Low sloping hull-integrated gun shield, with recessed front opening.
   shell(m,b,light,DARK,-.05,.025,.265,.30,.275,.31,.085,.06);
   shell(m,b,light,OLIVE,.025,.14,.275,.31,.245,.265,.085,.06);
   shell(m,b,light,LIGHT,.14,.21,.245,.265,.18,.195,.07,.08);
   box(m,b,light,BLACK,-.165f,-.11f,-.26f,.165f,.105f,-.185f);
   for(int s:new int[]{-1,1}){
    box(m,b,light,ORANGE,s*.268f-.012f,.045f,.015f,s*.268f+.012f,.095f,.16f);
    box(m,b,light,STEEL,s*.24f-.03f,-.055f,-.18f,s*.24f+.03f,.025f,-.04f);
    for(int j=0;j<3;j++)box(m,b,light,DARK,s*.21f-.022f,.142f,.10f+j*.045f,s*.21f+.022f,.156f,.12f+j*.045f);
   }
   box(m,b,rider!=null?0xf000f0:light,rider!=null?0x86d59a:BLACK,-.065f,.148f,-.185f,.065f,.166f,-.15f);
   m.multiply(RotationAxis.POSITIVE_X.rotationDegrees(-p.pitch));
   // Trunnion and tapered gun mantle remain on the rotation axis.
   box(m,b,light,STEEL,-.175f,-.105f,-.16f,.175f,.105f,.025f);
   box(m,b,light,DARK,-.137f,-.09f,-.34f,.137f,.09f,-.11f);
   for(int s:new int[]{-1,1})box(m,b,light,BLACK,s*.105f-.025f,-.055f,-.39f,s*.105f+.025f,.055f,-.22f);
   m.translate(0,0,recoil);
   box(m,b,light,STEEL,-.095f,-.083f,-.51f,.095f,.083f,-.28f);
   box(m,b,light,SILVER,-.054f,-.052f,-.82f,.054f,.052f,-.49f);
   box(m,b,light,DARK,-.078f,-.076f,-.90f,.078f,.076f,-.81f);
   box(m,b,light,BLACK,-.038f,-.037f,-.903f,.038f,.037f,-.90f);
   if(flash){box(m,b,0xf000f0,0xffcd69,-.075f,-.075f,-1.02f,.075f,.075f,-.90f);}
   m.pop();
  }
 }
}
