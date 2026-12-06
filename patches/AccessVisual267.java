package dev.arachnid;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.math.RotationAxis;
final class AccessVisual267 {
 static void box(MatrixStack m,VertexConsumer b,int l,int c,double x,double y,double z,double X,double Y,double Z){CabinVisual254.box(m,b,l,c,x,y,z,X,Y,Z);}
 static void draw(MechEntity p,MatrixStack m,VertexConsumer b,int l){
  double f=p.oxygenView256().getInt("Ramp257")/10d;if(f<=0)return;
  double y=1.45;
  box(m,b,l,0x6d796a,2.88,y-.10,1.36,2.88+.67*f,y,2.12);
  for(int i=0;i<22;i++){
   double x=AccessRules267.PLATFORM+(AccessRules267.TIP-AccessRules267.PLATFORM)*i/22*f;
   double X=AccessRules267.PLATFORM+(AccessRules267.TIP-AccessRules267.PLATFORM)*(i+1)/22*f;
   double yy=AccessRules267.floor(x),Y=AccessRules267.floor(X);
   box(m,b,l,0x758475,x,Y-.08,1.38,X,yy,2.10);
   box(m,b,l,0x9dab99,x,Y,1.40,x+.018,yy+.018,2.08);
  }
  if(f>.99){
   box(m,b,l,0x627264,2.91,1.35,-.80,3.82,1.45,4.50);
   for(double z=-.75;z<4.51;z+=.65)box(m,b,l,0x8e9b8a,3.77,1.45,z,3.84,2.12,z+.05);
   box(m,b,l,0x83927e,3.77,2.06,-.75,3.84,2.13,1.36);
   box(m,b,l,0x83927e,3.77,2.06,2.12,3.84,2.13,4.50);
   for(int i=0;i<3;i++){double z=i*1.7;box(m,b,l,0x53674e,2.92,1.68,z-.16,3.01,2.03,z+.16);}
  }
  int part=p.oxygenView256().getInt("RepairPart267"),ticks=p.oxygenView256().getInt("RepairTicks267");
  if(ticks>0&&part>=4&&part%2==0){double z=(part-4)/2*1.7,shift=.15*(1-Math.abs(ticks-20)/20d);box(m,b,l,0x9caa98,3.01+shift,1.73,z-.13,3.10+shift,1.99,z+.13);}
 }
}
