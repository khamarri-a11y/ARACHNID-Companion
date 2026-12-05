package dev.arachnid;

import net.minecraft.client.render.VertexConsumer;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.entity.Entity;
import net.minecraft.util.math.*;

final class PassengerTurretRenderer {
 static void box(MatrixStack m,VertexConsumer b,int l,int col,float x,float y,float z,float X,float Y,float Z){
  MechRenderer.box(m,b,x,y,z,X,Y,Z,col>>16&255,col>>8&255,col&255,l);
 }
 static void render(MatrixStack m,VertexConsumer b,int light,MechEntity mech){
  for(int i=0;i<PassengerTurrets.COUNT;i++){
   Vec3d pivot=PassengerTurrets.pivot(i);
   Entity rider=mech.getPassengerList().size()>i+1?mech.getPassengerList().get(i+1):null;
   Vec3d direction=PassengerTurrets.aim(mech,i,rider);
   float yaw=(float)Math.toDegrees(Math.atan2(-direction.x,direction.z));
   float pitch=(float)-Math.toDegrees(Math.asin(MathHelper.clamp(direction.y,-1,1)));
   m.push();m.translate(pivot.x,pivot.y,pivot.z);
   box(m,b,light,0x4e5642,-.27f,-.30f,-.27f,.27f,-.12f,.27f);
   box(m,b,light,0x899255,-.20f,-.12f,-.20f,.20f,.04f,.20f);
   m.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(MathHelper.wrapDegrees(mech.getYaw()-yaw)));
   box(m,b,light,0x60684a,-.26f,-.12f,.02f,.26f,.23f,.28f);
   box(m,b,light,0xabb174,-.22f,.18f,.035f,.22f,.27f,.25f);
   box(m,b,light,0xc87535,-.27f,.02f,.08f,-.26f,.16f,.20f);
   box(m,b,light,0xc87535,.26f,.02f,.08f,.27f,.16f,.20f);
   m.multiply(RotationAxis.POSITIVE_X.rotationDegrees(-pitch));
   box(m,b,light,0x414a45,-.15f,-.115f,-.28f,.15f,.115f,.10f);
   box(m,b,light,0x89918f,-.075f,-.065f,-.90f,.075f,.065f,-.24f);
   box(m,b,light,0x4e5651,-.105f,-.095f,-.90f,.105f,.095f,-.77f);
   box(m,b,light,0x282e2b,-.05f,-.04f,-.905f,.05f,.04f,-.90f);
   box(m,b,rider!=null?0xf000f0:light,rider!=null?0x78d88e:0x505850,-.075f,.12f,-.16f,.075f,.19f,-.07f);
   m.pop();
  }
 }
}
