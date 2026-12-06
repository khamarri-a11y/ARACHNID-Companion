package dev.arachnid;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.math.*;
import net.minecraft.client.MinecraftClient;

final class BaseVisual259 {
 static void box(MatrixStack m,VertexConsumer b,int l,int c,double x,double y,double z,double X,double Y,double Z){CabinVisual254.box(m,b,l,c,x,y,z,X,Y,Z);}
 static void shell(MechEntity p,MatrixStack m,VertexConsumer b,int l,boolean inside){
  for(int side:new int[]{-1,1}){
   double x=side<0?-3.21:1.65,X=side<0?-1.65:2.91,out=side<0?-3.21:2.85;
   box(m,b,l,0x526252,x,1.30,2.42,X,1.45,4.68);box(m,b,l,0x526252,x,3.08,2.42,X,3.18,4.68);
   box(m,b,l,0x687467,out,1.45,2.42,out+.06,3.08,4.68);
   box(m,b,l,0x687467,x,1.45,4.62,X,3.08,4.68);
   if(side<0){box(m,b,l,0x687467,x,1.45,2.42,-2.71,3.08,2.48);box(m,b,l,0x687467,-1.79,1.45,2.42,X,3.08,2.48);}
   else box(m,b,l,0x687467,x,1.45,2.42,X,3.08,2.48);
  }
 }
 static void interior(MechEntity p,MatrixStack m,VertexConsumer b,int l){
  shell(p,m,b,l,true);var state=p.oxygenView256();int lights=state.contains("Lights259")?state.getInt("Lights259"):8191;
  // Two stacked berth columns. All bunks have finite separate occupancy.
  int[] sleepers=state.getIntArray("Sleepers259");
  for(int i=1;i<6;i++){double[] a=BaseRules259.BUNKS[i];double x=a[0],y=a[1],z=a[2];
   box(m,b,l,0x546757,x-.225,y-.17,z,x+.225,y-.08,z+1.21);
   box(m,b,l,0x8d9f80,x-.22,y-.08,z+.02,x+.22,y,z+.99);
   box(m,b,l,0xc8d2bd,x-.22,y,z+.99,x+.22,y+.055,z+1.20);
   box(m,b,0xf000f0,i<sleepers.length&&sleepers[i]>=0?0xeab05b:0x96d9aa,x-.07,y-.14,z-.012,x+.07,y-.10,z+.008);
  }
  for(double x:new double[]{-3.10,-2.68,-2.10,-1.66})for(double z:new double[]{2.83,4.04})box(m,b,l,0x76877c,x-.018,1.45,z-.018,x+.018,2.90,z+.018);
  // Shower stall, water tank and purifier panel.
  box(m,b,l,0x9faea7,-3.12,1.45,4.29,-2.78,1.53,4.60);
  box(m,b,l,0x829b9a,-3.09,1.53,4.31,-3.05,2.88,4.60);
  box(m,b,l,0xc0c9bf,-3.03,2.66,4.40,-2.82,2.72,4.49);
  box(m,b,l,0x496862,-1.63,1.45,3.85,-1.28,2.51,4.38);
  box(m,b,0xf000f0,0x76c9dd,-1.275,1.54,3.94,-1.26,1.54+Math.max(.02,state.getInt("Water259")*.05),4.29);
  // Real equipment inventory and magazine have separate cabinet faces.
  for(int i=0;i<3;i++){double z=3.33+i*.37;box(m,b,l,0x77877a,2.60,1.45,z,2.84,2.69,z+.31);box(m,b,l,0xb0bbaa,2.58,2.08,z+.10,2.61,2.16,z+.19);}
  box(m,b,l,0x36483c,2.56,1.45,2.57,2.83,1.98,3.09);
  box(m,b,l,0xa8a06d,2.55,1.93,2.60,2.57,1.97,3.06);
  // Seat bases and backrests for living, dining and observation chairs.
  for(double[] a:BaseRules259.FURNITURE){double x=a[0],y=a[1],z=a[2];
   box(m,b,l,0x536a55,x-.18,y-.05,z-.17,x+.18,y+.09,z+.17);box(m,b,l,0x6e826d,x-.18,y+.09,z+.14,x+.18,y+.45,z+.19);
  }
  // Distributed oxygen lines, ceiling trunk and branches to the rooms.
  box(m,b,l,0x678f9a,-.08,2.98,-2.15,.08,3.04,4.51);
  for(double z:new double[]{-.25,.65,1.76,2.94,4.03})box(m,b,l,0x678f9a,-2.78,2.98,z-.045,2.63,3.04,z+.045);
  for(double x:new double[]{-2.78,-1.18,1.18,2.63})box(m,b,l,0x678f9a,x-.04,2.55,1.72,x+.04,3.04,1.80);
  int[] fs=state.getIntArray("Floods259");
  for(int i=0;i<BaseRules259.ROOMS;i++){double[] q=positions(i);boolean on=(lights&(1<<i))!=0;int damage=i<fs.length?fs[i]:0;
   box(m,b,on?0xf000f0:l,on?(damage>=70?0xd86955:0xc1e7c2):0x47544b,q[0]-.12,3.014,q[1]-.09,q[0]+.12,3.028,q[1]+.09);
  }
  int breaker=state.getInt("Breakers257");
  for(int i=0;i<4;i++){double z=1.42+i*.20;box(m,b,l,0x343e37,-1.29,2.59,z-.078,-1.22,2.78,z+.078);
   box(m,b,0xf000f0,(breaker&(1<<i))==0?0x90d49a:0xd56551,-1.215,2.61,z-.055,-1.205,2.76,z+.055);
  }
  // Search camera rotates with live aim direction; wiring and sparking panel visual.
  float rot=(float)Math.toDegrees(state.getFloat("LightYaw257"));
  m.push();m.translate(1.5,2.93,-.75);m.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(rot));box(m,b,l,0x63766a,-.08,-.10,-.12,.08,.02,.12);box(m,b,0xf000f0,0x8ccfcd,-.055,-.07,-.135,.055,-.01,-.12);m.pop();
  if(state.getInt("Alarm259")>0&&p.age%6<3){box(m,b,0xf000f0,0xffb85c,-1.22,2.36,1.73,-1.18,2.39,1.77);}
 }
 static double[] positions(int i){return switch(i){case 0->new double[]{0,-1.8};case 1->new double[]{0,.8};case 2->new double[]{-.95,1.74};case 3->new double[]{.95,1.74};case 4->new double[]{-.95,3.45};case 5->new double[]{.95,2.94};case 6->new double[]{.95,4.08};case 7->new double[]{-2.25,.1};case 8->new double[]{-2.25,1.74};case 9->new double[]{2.25,.1};case 10->new double[]{2.25,1.74};case 11->new double[]{-2.4,3.45};default->new double[]{2.25,3.45};};}
 static void labels(MatrixStack m,VertexConsumerProvider c){
  JetCockpit253.text(m,c,"CREW BERTHS",-2.4,1.47,2.73,.5f,0xffe3ecd9);JetCockpit253.text(m,c,"EQUIPMENT / AMMO",2.22,1.47,3.39,.5f,0xffe3ecd9);
 }
}
