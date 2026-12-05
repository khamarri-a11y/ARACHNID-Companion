package dev.arachnid;

import net.minecraft.client.render.VertexConsumer;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.math.Vec3d;
import net.minecraft.util.math.RotationAxis;
import org.joml.Quaternionf;

/** Reference-inspired mechanical detail geometry. Coordinates are unscaled model blocks. */
final class MechDetail {
 static final int OLIVE=0x8b914d,LIGHT=0xa7ad68,DARK=0x60663d,EDGE=0x777f49,
 STEEL=0x838c8b,CHROME=0xbcc4bf,BLACK=0x363d3c,ORANGE=0xcc7537,WHITE=0xd7d7c4,YELLOW=0xe4c249;
 static final int FULL=0xf000f0;
 static void box(MatrixStack m,VertexConsumer b,int l,int c,double x,double y,double z,double X,double Y,double Z){
  MechRenderer.box(m,b,(float)x,(float)y,(float)z,(float)X,(float)Y,(float)Z,c>>16&255,c>>8&255,c&255,l);
 }
 static void rod(MatrixStack m,VertexConsumer b,int l,int c,Vec3d a,Vec3d z,double r){
  Vec3d d=z.subtract(a);double len=d.length();if(len<.0001)return;
  Vec3d n=d.multiply(1/len);m.push();m.translate(a.x,a.y,a.z);
  m.multiply(new Quaternionf().rotationTo(0,1,0,(float)n.x,(float)n.y,(float)n.z));
  box(m,b,l,c,-r,0,-r,r,len,r);m.pop();
 }
 static Vec3d at(Vec3d a,Vec3d b,double t){return a.add(b.subtract(a).multiply(t));}
 static void body(MatrixStack m,VertexConsumer b,int l,MechEntity e){
  // Broad stepped octagonal shoulder deck and overlapping armour.
  box(m,b,l,DARK,-1.16,1.83,-1.13,1.16,2.08,1.17);
  box(m,b,l,OLIVE,-1.20,2.08,-.78,1.20,2.20,.90);
  box(m,b,l,OLIVE,-.85,2.08,-1.21,.85,2.20,1.22);
  for(int s:new int[]{-1,1})for(int z:new int[]{-1,1}){
   m.push();m.translate(s*.86,2.08,z*.86);m.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(s*z*45));
   box(m,b,l,EDGE,-.33,0,-.24,.33,.13,.24);m.pop();
  }
  box(m,b,l,LIGHT,-.79,2.21,-.93,.79,2.32,.97);
  box(m,b,l,OLIVE,-.60,2.32,-.82,.60,2.39,.84);
  for(int s:new int[]{-1,1}){
   // Long yellow stripe, grey crash rail, front/rear anchors and visible cylinders.
   box(m,b,l,BLACK,s*1.18-.075,1.91,-.97,s*1.18+.075,2.08,1.08);
   for(int i=0;i<4;i++){double z=-.94+i*.49;box(m,b,l,YELLOW,s*1.25-.035,1.96,z,s*1.25+.035,2.045,z+.44);}
   box(m,b,l,STEEL,s*1.20-.065,1.89,-1.09,s*1.20+.065,1.95,1.13);
   for(int i=0;i<3;i++){
    double z=(i-1)*.98;
    box(m,b,l,BLACK,s*.89-.17,1.28,z-.22,s*.89+.17,1.72,z+.22);
    box(m,b,l,STEEL,s*1.03-.11,1.42,z-.16,s*1.03+.11,1.67,z+.16);
    rod(m,b,l,CHROME,new Vec3d(s*.69,1.45,z-.28),new Vec3d(s*1.10,1.37,z-.34),.055);
   }
   // Armoured front cockpit cheeks and side grab rails.
   box(m,b,l,DARK,s*.43-.12,1.19,-2.10,s*.43+.12,1.81,-1.25);
   box(m,b,l,OLIVE,s*.50-.075,1.32,-2.03,s*.50+.075,1.88,-1.39);
   rod(m,b,l,STEEL,new Vec3d(s*.61,1.42,-2.00),new Vec3d(s*.61,1.64,-1.38),.042);
   box(m,b,l,BLACK,s*.73-.11,1.88,-1.28,s*.73+.11,2.05,-1.20);
   box(m,b,e.energyView()>0?FULL:l,e.energyView()>0?0xc7ddaa:ORANGE,s*.73-.07,1.92,-1.30,s*.73+.07,2.01,-1.28);
   // Rear exhaust banks and storage.
   box(m,b,l,DARK,s*.68-.16,1.42,1.12,s*.68+.16,1.83,1.49);
   for(int i=0;i<4;i++)box(m,b,l,STEEL,s*.68-.12,1.48+i*.075,1.49,s*.68+.12,1.51+i*.075,1.53);
   box(m,b,FULL,0xa63228,s*.48-.08,1.56,1.565,s*.48+.08,1.65,1.58);
  }
  // Recessed cockpit visor and pointed lower nose, with orange identification.
  box(m,b,l,BLACK,-.39,1.32,-2.21,.39,1.67,-2.18);
  box(m,b,l,0x31453c,-.32,1.38,-2.225,-.035,1.61,-2.21);
  box(m,b,l,0x31453c,.035,1.38,-2.225,.32,1.61,-2.21);
  box(m,b,l,LIGHT,-.37,1.64,-2.23,.37,1.70,-2.17);
  box(m,b,l,ORANGE,-.14,1.23,-2.26,.14,1.32,-2.24);
  box(m,b,l,OLIVE,-.29,1.07,-2.13,.29,1.19,-1.70);
  box(m,b,l,BLACK,-.57,1.06,-.90,.57,1.24,1.08);
  for(int i=0;i<5;i++)box(m,b,l,STEEL,-.43+i*.20,1.03,-.68,-.35+i*.20,1.08,.77);
 }
 static void hatch(MatrixStack m,VertexConsumer b,int l){
  box(m,b,l,OLIVE,-.40,2.00,-1.98,.40,2.08,-1.23);
  box(m,b,l,LIGHT,-.31,2.08,-1.89,.31,2.16,-1.30);
  box(m,b,l,EDGE,-.23,2.16,-1.78,.23,2.20,-1.39);
  for(int s:new int[]{-1,1}){
   box(m,b,l,STEEL,s*.29-.055,1.98,-1.33,s*.29+.055,2.08,-1.18);
   box(m,b,l,BLACK,s*.19-.04,2.20,-1.66,s*.19+.04,2.24,-1.57);
  }
  rod(m,b,l,STEEL,new Vec3d(-.15,2.25,-1.68),new Vec3d(.15,2.25,-1.68),.027);
 }
 static void turret(MatrixStack m,VertexConsumer b,int l,MechEntity e){
  for(int i=0;i<12;i++){
   double a=i*Math.PI/6;m.push();m.translate(Math.sin(a)*.53,2.32,Math.cos(a)*.53);
   m.multiply(new Quaternionf().rotateY((float)a));box(m,b,l,BLACK,-.10,-.07,-.06,.10,.07,.06);m.pop();
  }
  for(int s:new int[]{-1,1}){
   box(m,b,l,OLIVE,s*.60-.12,2.47,-.46,s*.60+.12,2.79,.57);
   box(m,b,l,LIGHT,s*.63-.09,2.78,-.47,s*.63+.09,2.88,.53);
   box(m,b,l,ORANGE,s*.73-.02,2.52,-.05,s*.73+.02,2.73,.10);
   box(m,b,l,WHITE,s*.73-.02,2.52,.11,s*.73+.02,2.73,.18);
   // Machine gun housings and twin exposed barrels.
   box(m,b,l,BLACK,s*.74-.10,2.43,-1.15,s*.74+.10,2.63,-.38);
   for(int i=0;i<2;i++){double x=s*.74+(i-.5)*.105;box(m,b,l,STEEL,x-.036,2.49,-1.52,x+.036,2.56,-.85);box(m,b,l,BLACK,x-.043,2.48,-1.57,x+.043,2.57,-1.49);}
   box(m,b,l,DARK,s*.43-.13,2.75,.43,s*.43+.13,3.01,.91);
   box(m,b,l,BLACK,s*.43-.11,2.77,.91,s*.43+.11,2.99,.95);
   for(int i=0;i<2;i++)for(int j=0;j<2;j++){double x=s*.43+(i-.5)*.10,y=2.83+j*.10;box(m,b,l,STEEL,x-.033,y-.033,.95,x+.033,y+.033,.975);}
  }
  box(m,b,l,BLACK,-.33,2.55,.70,.33,2.87,.77);
  for(int i=0;i<5;i++)box(m,b,l,STEEL,-.30+i*.12,2.60,.77,-.24+i*.12,2.83,.82);
  box(m,b,l,DARK,-.11,2.94,-.48,.11,3.11,-.16);
  box(m,b,FULL,e.energyView()>0?0x62e086:BLACK,-.07,2.99,-.50,.07,3.07,-.48);
  rod(m,b,l,STEEL,new Vec3d(.38,2.88,.34),new Vec3d(.38,3.28,.42),.022);
 }
 static void cannon(MatrixStack m,VertexConsumer b,int l){
  for(int s:new int[]{-1,1}){
   box(m,b,l,DARK,s*.24-.055,2.55,-1.34,s*.24+.055,2.77,-.44);
   box(m,b,l,CHROME,s*.24-.027,2.62,-1.69,s*.24+.027,2.68,-.67);
  }
  box(m,b,l,OLIVE,-.22,2.52,-1.36,.22,2.80,-.97);
  // Long slim grey barrel with a dark bore and pale muzzle ring.
  box(m,b,l,STEEL,-.087,2.60,-3.72,.087,2.715,-1.48);
  for(double z:new double[]{-1.55,-2.48,-3.58})box(m,b,l,EDGE,-.112,2.57,z-.05,.112,2.74,z+.05);
  box(m,b,l,WHITE,-.13,2.55,-3.77,.13,2.765,-3.66);
  box(m,b,l,BLACK,-.087,2.595,-3.78,.087,2.725,-3.77);
 }
 static void joint(MatrixStack m,VertexConsumer b,int l,Vec3d pos,int s,double r,boolean broken){
  // An eight-sided axle approximated with rotated overlapping solid plates.
  m.push();m.translate(pos.x,pos.y,pos.z);
  for(int i=0;i<4;i++){m.push();m.multiply(RotationAxis.POSITIVE_X.rotationDegrees(i*45));box(m,b,l,BLACK,-r,-r*.8,-r*.8,r,r*.8,r*.8);m.pop();}
  for(int i=0;i<4;i++){m.push();m.multiply(RotationAxis.POSITIVE_X.rotationDegrees(i*45));double x=s*r;box(m,b,l,broken?ORANGE:STEEL,x-.045,-r*.62,-r*.62,x+.045,r*.62,r*.62);m.pop();}
  double x=s*r;box(m,b,l,CHROME,x-.05,-r*.27,-r*.27,x+.05,r*.27,r*.27);
  for(int i=0;i<4;i++){double y=Math.cos(i*Math.PI/2)*r*.52,z=Math.sin(i*Math.PI/2)*r*.52;box(m,b,l,BLACK,x-.052,y-.026,z-.026,x+.052,y+.026,z+.026);}
  m.pop();
 }
 static void segment(MatrixStack m,VertexConsumer b,int l,Vec3d a,Vec3d z,int s,boolean rear,boolean broken){
  Vec3d d=z.subtract(a);double len=d.length();if(len<.05)return;Vec3d n=d.multiply(1/len);
  m.push();m.translate(a.x,a.y,a.z);m.multiply(new Quaternionf().rotationTo(0,1,0,(float)n.x,(float)n.y,(float)n.z));
  double w=rear?.32:.26;
  box(m,b,l,BLACK,-w*.70,len*.09,-.17,w*.70,len*.94,.17);
  if(!broken){
   // Thick tapered, layered greaves; orange and white wrap-around markings.
   box(m,b,l,DARK,-w,len*.19,-.24,w,len*.80,.24);
   box(m,b,l,OLIVE,-w*.96,len*.12,-.27,w*.96,len*.72,.27);
   box(m,b,l,LIGHT,-w*.76,len*.17,-.31,w*.76,len*.62,.31);
   box(m,b,l,OLIVE,-w*.76,len*.72,-.23,w*.76,len*.87,.23);
   box(m,b,l,ORANGE,-w-.006,len*.30,-.279,w+.006,len*.43,.279);
   box(m,b,l,WHITE,-w-.008,len*.51,-.282,w+.008,len*.57,.282);
   box(m,b,l,STEEL,-w*.51,len*.73,-.29,w*.51,len*.86,-.23);
   for(int i=0;i<2;i++)box(m,b,l,EDGE,-w*.48+i*w*.75,len*.19,-.325,-w*.48+i*w*.75+.055,len*.25,-.305);
  }
  m.pop();
 }
 static void leg(MatrixStack m,VertexConsumer b,int l,Vec3d hip,Vec3d knee,Vec3d foot,int s,int row,boolean broken){
  joint(m,b,l,hip,s,.23,broken);joint(m,b,l,knee,s,.225,broken);
  Vec3d a=hip.add(s*.13,-.13,.11),z=knee.add(s*.13,-.12,.11);
  rod(m,b,l,BLACK,a,z,.079);rod(m,b,l,STEEL,a,at(a,z,.55),.086);rod(m,b,l,CHROME,at(a,z,.49),z,.047);
  Vec3d a2=knee.add(s*.13,-.05,.13),z2=foot.add(s*.10,.15,.13);
  rod(m,b,l,STEEL,a2,at(a2,z2,.52),.073);rod(m,b,l,CHROME,at(a2,z2,.46),z2,.043);
  rod(m,b,l,BLACK,hip.add(-s*.13,-.10,-.13),knee.add(-s*.13,-.12,-.13),.031);
  segment(m,b,l,knee,foot,s,row==2,broken);
  // Wide split mechanical toe and heel, resting on the solved ground contact.
  m.push();m.translate(foot.x,foot.y,foot.z);
  m.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(s*(row==0?-28:row==2?32:0)));
  box(m,b,l,BLACK,-.22,.015,-.27,.22,.17,.27);
  box(m,b,l,STEEL,-.20,.03,-.40,-.025,.105,.26);
  box(m,b,l,STEEL,.025,.03,-.40,.20,.105,.26);
  box(m,b,l,CHROME,-.16,.105,-.31,.16,.16,-.12);
  box(m,b,l,EDGE,-.17,.17,-.14,.17,.24,.13);
  m.pop();
 }
}
