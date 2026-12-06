from pathlib import Path
root=Path('src/main/java/dev/arachnid')
# Shared joint solver: grounded contacts are model-space, world support
# positions are 1.5 times larger. Use the same solution for leg rendering
# and collision instead of the previous two different knee lengths.
(root/'LegPose2619.java').write_text('''package dev.arachnid;
import net.minecraft.util.math.*;
final class LegPose2619 {
 static Vec3d[] pose(MechEntity m,int i){
  Vec3d foot=m.getWorld().isClient?WalkerMotion250.footView(m,i):m.motion250.lastLocal[i];
  if(foot==null)foot=new Vec3d((i%2==0?-1:1)*5.23/1.5,0,(i/2-1)*4.15/1.5);
  return solve(i,foot);
 }
 static Vec3d[] solve(int i,Vec3d foot){
  int side=i%2==0?-1:1,row=i/2;
  Vec3d hip=new Vec3d(side*.99,1.56,(row-1)*1.10);
  double reach=hip.distanceTo(foot);
  // Preserve an exposed upper linkage and a longer, angled lower armour.
  double upper=Math.max(1.12,reach*.44),lower=Math.max(1.62,reach*.77);
  double[] k=LegMath.knee(hip.x,hip.y,hip.z,foot.x,foot.y,foot.z,upper,lower,side);
  return new Vec3d[]{hip,new Vec3d(k[0],k[1],k[2]),foot};
 }
 static Box collision(MechEntity m,int i,int segment){
  Vec3d[] q=pose(m,i);int span=segment/3;double t=(segment%3+.5)/3d;
  Vec3d pos=q[span].lerp(q[span+1],t).multiply(1.5).rotateY((float)Math.toRadians(180-m.getYaw())).add(m.getPos());
  double r=span==0?.27:i/2==2?.43:.36;
  return new Box(pos.x-r,pos.y-r,pos.z-r,pos.x+r,pos.y+r,pos.z+r);
 }
}''')
(root/'ReferenceLeg2622.java').write_text('''package dev.arachnid;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.math.*;
import org.joml.Quaternionf;
final class ReferenceLeg2622 {
 static final int OLIVE=0x929c62,PALE=0xb0b77b,DARK=0x626e48,STEEL=0x899395,CHROME=0xc4ccc7,BLACK=0x343b39,ORANGE=0xcb7039,WHITE=0xe2e2cf;
 static final int FULL=0xf000f0;
 static void box(MatrixStack m,VertexConsumer b,int l,int c,double x,double y,double z,double X,double Y,double Z){MechDetail.box(m,b,l,c,x,y,z,X,Y,Z);}
 static void face(MatrixStack m,VertexConsumer b,int l,int c,Vec3d a,Vec3d d,Vec3d e,Vec3d f){
  Vec3d n=d.subtract(a).crossProduct(e.subtract(a)).normalize();
  Vec3d[] v={a,d,e,f};var entry=m.peek();
  for(int j=0;j<4;j++)b.vertex(entry.getPositionMatrix(),(float)v[j].x,(float)v[j].y,(float)v[j].z).color(c>>16&255,c>>8&255,c&255,255).texture(j==0||j==3?0:1,j<2?0:1).overlay(OverlayTexture.DEFAULT_UV).light(l).normal(entry.getNormalMatrix(),(float)n.x,(float)n.y,(float)n.z).next();
 }
 static Vec3d corner(double w,double h,double y,int i){
  double q=.25;double[][] p={{-w+q*w,-h},{w-q*w,-h},{w,-h+q*h},{w,h-q*h},{w-q*w,h},{-w+q*w,h},{-w,h-q*h},{-w,-h+q*h}};
  return new Vec3d(p[i][0],y,p[i][1]);
 }
 // Eight-sided bevelled sections with different widths at each end.
 static void plate(MatrixStack m,VertexConsumer b,int l,int c,double y,double Y,double w,double W,double h,double H){
  for(int i=0;i<8;i++){int j=(i+1)%8;face(m,b,l,c,corner(w,h,y,j),corner(w,h,y,i),corner(W,H,Y,i),corner(W,H,Y,j));}
  for(int i=1;i<7;i++){face(m,b,l,c,corner(w,h,y,0),corner(w,h,y,i),corner(w,h,y,i+1),corner(w,h,y,i+1));face(m,b,l,c,corner(W,H,Y,0),corner(W,H,Y,i+1),corner(W,H,Y,i),corner(W,H,Y,i));}
 }
 static void axis(MatrixStack m,VertexConsumer b,int l,int c,Vec3d a,Vec3d z,double r){
  Vec3d v=z.subtract(a);double len=v.length();if(len<.0001)return;Vec3d n=v.normalize();
  m.push();m.translate(a.x,a.y,a.z);m.multiply(new Quaternionf().rotationTo(0,1,0,(float)n.x,(float)n.y,(float)n.z));
  for(int i=0;i<12;i++){
   double t=i*Math.PI/6,u=(i+1)*Math.PI/6;
   Vec3d p=new Vec3d(r*Math.cos(t),0,r*Math.sin(t)),q=new Vec3d(r*Math.cos(u),0,r*Math.sin(u));
   face(m,b,l,c,q,p,p.add(0,len,0),q.add(0,len,0));face(m,b,l,c,Vec3d.ZERO,p,q,q);face(m,b,l,c,new Vec3d(0,len,0),q.add(0,len,0),p.add(0,len,0),p.add(0,len,0));
  }m.pop();
 }
 static void joint(MatrixStack m,VertexConsumer b,int l,Vec3d p,int side,double radius,boolean broken){
  Vec3d a=p.add(-.19,0,0),z=p.add(.19,0,0);
  axis(m,b,l,BLACK,a,z,radius);
  Vec3d q=p.add(side*.195,0,0);
  axis(m,b,l,broken?ORANGE:STEEL,q,q.add(side*.067,0,0),radius*.88);
  axis(m,b,l,CHROME,q.add(side*.068,0,0),q.add(side*.087,0,0),radius*.65);
  axis(m,b,l,BLACK,q.add(side*.088,0,0),q.add(side*.105,0,0),radius*.20);
  for(int i=0;i<6;i++){double a1=i*Math.PI/3;Vec3d s=q.add(side*.09,Math.cos(a1)*radius*.52,Math.sin(a1)*radius*.52);axis(m,b,l,BLACK,s,s.add(side*.018,0,0),.021);}
 }
 static void hydraulic(MatrixStack m,VertexConsumer b,int l,Vec3d a,Vec3d z,double r){
  Vec3d mid=a.lerp(z,.56);axis(m,b,l,BLACK,a,a.lerp(z,.13),r*1.1);axis(m,b,l,STEEL,a.lerp(z,.1),mid,r);
  axis(m,b,l,CHROME,mid,z,r*.53);axis(m,b,l,PALE,mid.subtract(z.subtract(a).normalize().multiply(.035)),mid.add(z.subtract(a).normalize().multiply(.035)),r*1.08);
 }
 static void linkage(MatrixStack m,VertexConsumer b,int l,Vec3d hip,Vec3d knee,int side){
  Vec3d d=knee.subtract(hip);double len=d.length();if(len<.05)return;
  m.push();m.translate(hip.x,hip.y,hip.z);Vec3d n=d.normalize();m.multiply(new Quaternionf().rotationTo(0,1,0,(float)n.x,(float)n.y,(float)n.z));
  plate(m,b,l,BLACK,0,len,.16,.17,.13,.13);
  for(int s:new int[]{-1,1}){box(m,b,l,STEEL,s*.18-.045,len*.12,-.16,s*.18+.045,len*.86,.16);box(m,b,l,CHROME,s*.18-.050,len*.25,-.165,s*.18+.050,len*.68,-.145);}
  m.pop();
  hydraulic(m,b,l,hip.add(0,-.19,.15),knee.add(0,-.16,.15),.085);
  hydraulic(m,b,l,hip.add(0,.08,-.16),knee.add(0,.08,-.16),.067);
 }
 static void shin(MatrixStack m,VertexConsumer b,int l,Vec3d knee,Vec3d foot,int side,boolean rear,boolean broken){
  Vec3d d=foot.subtract(knee);double len=d.length();if(len<.08)return;Vec3d n=d.normalize();
  m.push();m.translate(knee.x,knee.y,knee.z);m.multiply(new Quaternionf().rotationTo(0,1,0,(float)n.x,(float)n.y,(float)n.z));
  plate(m,b,l,BLACK,len*.05,len*.96,.16,.14,.15,.12);
  box(m,b,l,STEEL,-.15,len*.68,-.15,.15,len*.92,.15);
  if(!broken){
   double w=rear?.39:.28,depth=rear?.34:.25;
   // Broad shoulder, long tapered outer greave and exposed ankle.
   plate(m,b,l,DARK,len*.12,len*.22,w*.66,w,depth*.65,depth);
   plate(m,b,l,OLIVE,len*.22,len*.46,w,w*.94,depth,depth*.96);
   plate(m,b,l,ORANGE,len*.31,len*.40,w+.008,w*.96+.008,depth+.008,depth*.97+.008);
   plate(m,b,l,OLIVE,len*.40,len*.55,w*.96,w*.86,depth*.98,depth*.9);
   plate(m,b,l,WHITE,len*.49,len*.525,w*.91+.009,w*.88+.009,depth*.94+.009,depth*.92+.009);
   plate(m,b,l,OLIVE,len*.525,len*.77,w*.88,w*.56,depth*.91,depth*.58);
   // Raised chamfered cover plate, with inset service hardware.
   box(m,b,l,DARK,-w*.66,len*.17,-depth-.045,w*.66,len*.71,-depth+.015);
   box(m,b,l,PALE,-w*.52,len*.19,-depth-.075,w*.52,len*.30,-depth-.042);
   box(m,b,l,OLIVE,-w*.52,len*.40,-depth-.075,w*.52,len*.48,-depth-.042);
   box(m,b,l,PALE,-w*.43,len*.55,-depth*.94-.055,w*.43,len*.69,-depth*.94-.025);
   for(int s:new int[]{-1,1}){
    box(m,b,l,STEEL,s*w*.59-.038,len*.66,-depth*.78-.055,s*w*.59+.038,len*.76,-depth*.78+.025);
    box(m,b,l,BLACK,s*w*.39-.018,len*.24,-depth-.081,s*w*.39+.018,len*.28,-depth-.074);
   }
  }
  m.pop();
  hydraulic(m,b,l,knee.add(-side*.14,-.08,.17),foot.add(-side*.12,.16,.14),.062);
  for(int s:new int[]{-1,1}){
   Vec3d last=knee.add(s*.22,-.12,-.16);
   for(int j=1;j<=6;j++){double t=j/6d;Vec3d q=knee.lerp(foot,t).add(s*(.22+.07*Math.sin(Math.PI*t)),-.12+.24*t,-.16-.17*Math.sin(Math.PI*t));axis(m,b,l,BLACK,last,q,.023);last=q;}
  }
 }
 static void foot(MatrixStack m,VertexConsumer b,int l,Vec3d f,Vec3d hip,boolean rear,boolean broken){
  m.push();m.translate(f.x,f.y,f.z);m.multiply(RotationAxis.POSITIVE_Y.rotation((float)Math.atan2(f.x-hip.x,f.z-hip.z)));
  double w=rear?.29:.23;
  box(m,b,l,BLACK,-w,.015,-.25,w,.115,.30);
  box(m,b,l,STEEL,-w*.78,.115,-.18,w*.78,.23,.18);
  axis(m,b,l,STEEL,new Vec3d(-w,.18,0),new Vec3d(w,.18,0),.115);
  axis(m,b,l,CHROME,new Vec3d(-w-.014,.18,0),new Vec3d(-w+.008,.18,0),.065);
  axis(m,b,l,CHROME,new Vec3d(w-.008,.18,0),new Vec3d(w+.014,.18,0),.065);
  for(int s:new int[]{-1,1}){
   m.push();m.translate(s*w*.50,.075,.12);m.multiply(RotationAxis.POSITIVE_X.rotationDegrees(-12));
   box(m,b,l,STEEL,-w*.43,-.045,0,w*.43,.075,rear?.49:.43);box(m,b,l,CHROME,-w*.32,.075,.09,w*.32,.105,.27);m.pop();
   box(m,b,l,BLACK,s*w*.65-.04,.01,-.24,s*w*.65+.04,.09,-.12);
  }
  box(m,b,l,STEEL,-w*.55,.02,-.39,w*.55,.10,-.22);
  m.pop();
 }
 static void draw(MatrixStack m,VertexConsumer b,int l,Vec3d[] p,int index,boolean broken,boolean detail){
  int side=index%2==0?-1:1;boolean rear=index/2==2;
  Vec3d hip=p[0],knee=p[1],foot=p[2];
  if(!detail){MechDetail.rod(m,b,l,DARK,hip,knee,.17);MechDetail.rod(m,b,l,OLIVE,knee,foot,.25);box(m,b,l,STEEL,foot.x-.21,foot.y,foot.z-.25,foot.x+.21,foot.y+.14,foot.z+.25);return;}
  linkage(m,b,l,hip,knee,side);joint(m,b,l,hip,side,.25,broken);joint(m,b,l,knee,side,.28,broken);
  shin(m,b,l,knee,foot,side,rear,broken);foot(m,b,l,foot,hip,rear,broken);
 }
}''')
# Replace the actual six-leg renderer, not a screenshot or a texture-only swap.
p=root/'MechRenderer.java';s=p.read_text();a=s.index('for(int i=0;i<6;i++){int side=i%2==0?-1:1,row=i/2;Vec3d hip=');end=s.index('\n',a)
assert 'MechDetail.leg' in s[a:end] and 'Vec3d foot=feet[i]' in s[a:end],s[a:end]
s=s[:a]+'''for(int i=0;i<6;i++){
   int side=i%2==0?-1:1,row=i/2;boolean broken=(p.legView()&(1<<i))!=0;
   Vec3d foot=feet[i];
   Vec3d shared=WalkerMotion250.footView(p,i);
   if(shared!=null&&(p.stateView()&16)==0&&!broken)foot=shared;
   if((p.stateView()&16)!=0)foot=foot.lerp(new Vec3d(side*1.3,1.22,(row-1)*1.38),1-pose.podOpen);
   ReferenceLeg2622.draw(m,b,light,LegPose2619.solve(i,foot),i,broken,detailed);
  }'''+s[end:];p.write_text(s)
# Grounded contact solver keeps the same actual support polygon and ramp.
# Check finite geometry, both sides, every leg, and collision-pose bounds.
p=root/'PhysicsSmoke268.java';s=p.read_text();anchor='check(Board2616.grounded(m),"sectional foot support permits boarding");'
assert anchor in s
s=s.replace(anchor,anchor+'''
  for(int i=0;i<6;i++){
   Vec3d[] q=LegPose2619.pose(m,i);
   for(Vec3d v:q)check(Double.isFinite(v.x)&&Double.isFinite(v.y)&&Double.isFinite(v.z),"finite reference leg pose");
   check(q[0].x*q[2].x>0&&Math.abs(q[2].x-((i%2==0?-1:1)*5.23/1.5))<.02,"correct scaled foot position");
   check(q[1].distanceTo(q[0])>.8&&q[1].distanceTo(q[2])>1.1,"articulated linkage");
   Box limb=LegPose2619.collision(m,i,4);check(limb.maxX-limb.minX<.9,"bounded shin collision");
  }''',1);p.write_text(s)
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.21-preview','2.6.22-preview'))
print('V2.6.22 reference-inspired six-leg geometry, bevelled greaves, radial axles, hydraulics, cables and split articulated feet; original support and cabin retained.')
