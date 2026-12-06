package dev.arachnid;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.RotationAxis;

final class RoomsVisual255 {
 static void box(MatrixStack m,VertexConsumer b,int l,int c,double x,double y,double z,double X,double Y,double Z){CabinVisual254.box(m,b,l,c,x,y,z,X,Y,Z);}
 static void render(MechEntity p,MatrixStack m,VertexConsumer b,int light){
  int lamp=p.energyView()>0?0x95dca2:0xe8ab61;
  for(double[] a:Rooms255.WALLS)box(m,b,light,0x687363,a[0],1.45,a[1],a[2],3.08,a[3]);
  for(double z:new double[]{2.75,3.45,4.2}){
   box(m,b,0xf000f0,lamp,-.22,3.00,z-.12,.22,3.02,z+.12);
   for(int s:new int[]{-1,1})box(m,b,light,0x9da76d,s*.47-.018,1.452,z-.3,s*.47+.018,1.458,z+.3);
  }
  int[] state=p.cabinView254().getIntArray("Doors255");
  for(int i=0;i<Rooms255.DOORS.length;i++){double[] a=Rooms255.DOORS[i];double x=a[0]*.57,z=a[1],r=a[2];double f=state.length==Rooms255.DOORS.length?Math.max(0,Math.min(1,state[i]/10d)):0;
   box(m,b,light,0x3e5044,x-.09,1.45,z-r-.06,x+.09,3.08,z-r);
   box(m,b,light,0x3e5044,x-.09,1.45,z+r,x+.09,3.08,z+r+.06);
   box(m,b,light,0x596c5b,x-.09,2.91,z-r,x+.09,3.08,z+r);
   if(f<1){double extent=r*(1-f);
    box(m,b,light,0x778879,x-.045,1.45,z-r,x+.045,2.91,z-r+extent);
    box(m,b,light,0x778879,x-.045,1.45,z+r-extent,x+.045,2.91,z+r);
   }
   box(m,b,0xf000f0,f>=.8?0x8fdf99:0xe2b46c,x-.10,2.94,z-.08,x+.10,2.97,z+.08);
  }
  // Thirteen separate workstation faces on the workshop wall.
  for(int i=0;i<Rooms255.STATIONS.length;i++){
   int row=i/7,col=i%7;double z=2.5+(col+.5)*.29,y=1.68+(row+.5)*.40;
   int color=i==7?0x856696:i>=8?0x777f76:0x97845c;
   box(m,b,light,0x323e35,-1.65,y-.16,z-.13,-1.60,y+.16,z+.13);
   box(m,b,light,color,-1.60,y-.13,z-.115,-1.575,y+.13,z+.115);
   box(m,b,0xf000f0,lamp,-1.574,y+.092,z-.092,-1.565,y+.112,z+.092);
  }
  // Supply cabinets, medical monitor and recessed treatment couch.
  for(int i=0;i<3;i++){double z=2.57+i*.27;box(m,b,light,0x637568,1.40,1.47,z,1.65,2.69,z+.24);box(m,b,light,0xb2b9a7,1.39,2.1,z+.09,1.41,2.16,z+.15);}
  box(m,b,light,0x737e71,1.40,1.45,3.68,1.65,1.82,4.52);
  box(m,b,light,0xb6c5b6,1.40,1.82,3.72,1.65,1.91,4.49);
  box(m,b,light,0x3e5148,1.53,2.11,3.95,1.64,2.60,4.30);
  box(m,b,0xf000f0,0x9ee5af,1.52,2.32,4.02,1.53,2.37,4.23);
  box(m,b,0xf000f0,0x9ee5af,1.52,2.24,4.10,1.53,2.45,4.15);
 }
 static void labels(MatrixStack m,VertexConsumerProvider c){
  for(int i=0;i<Rooms255.STATIONS.length;i++){int row=i/7,col=i%7;double z=2.5+(col+.5)*.29,y=1.68+(row+.5)*.40;
   m.push();m.translate(-1.568,y,z);m.multiply(RotationAxis.POSITIVE_Z.rotationDegrees(-90));JetCockpit253.text(m,c,Rooms255.STATIONS[i],0,0,0,.22f,0xffe2e9d4);m.pop();
  }
  JetCockpit253.text(m,c,"WORKSHOP",-.98,1.465,3.45,.44f,0xffe1ead4);
  JetCockpit253.text(m,c,"STORAGE",.98,1.465,2.95,.44f,0xffe1ead4);
  JetCockpit253.text(m,c,"MEDICAL",.98,1.465,4.08,.44f,0xffe1ead4);
 }
}
