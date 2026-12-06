package dev.arachnid;
import net.minecraft.client.render.*;
import net.minecraft.client.util.math.MatrixStack;

/** Roof-mounted accommodation deck and aft staircase. */
final class DeckVisual260 {
 static void box(MatrixStack m,VertexConsumer b,int l,int c,double x,double y,double z,double X,double Y,double Z){CabinVisual254.box(m,b,l,c,x,y,z,X,Y,Z);}
 static void shell(MechEntity p,MatrixStack m,VertexConsumer b,int l){
  int wall=0x61715e,frame=0x879681;
  // Upper deck floor has a genuine opening over the stairs.
  box(m,b,l,frame,-1.65,3.18,1.38,2.91,3.30,4.68);
  box(m,b,l,frame,-2.91,3.18,1.38,-1.65,3.30,2.20);
  box(m,b,l,frame,-2.91,3.18,4.10,-1.65,3.30,4.68);
  box(m,b,l,wall,-2.91,3.30,1.38,-2.85,4.98,4.68);
  box(m,b,l,wall,2.85,3.30,1.38,2.91,4.98,4.68);
  box(m,b,l,wall,-2.91,3.30,1.38,2.91,4.98,1.44);
  box(m,b,l,wall,-2.91,3.30,4.62,2.91,4.98,4.68);
  box(m,b,l,frame,-2.91,4.98,1.38,2.91,5.08,4.68);
  // Lower staircase tower is sealed from the ocean.
  box(m,b,l,wall,-2.91,1.30,2.42,-1.65,1.45,4.68);
  box(m,b,l,wall,-2.91,1.45,2.42,-2.85,3.30,4.68);
  box(m,b,l,wall,-2.91,1.45,4.62,-1.65,3.30,4.68);
  box(m,b,l,wall,-2.91,1.45,2.42,-2.68,3.08,2.48);
  box(m,b,l,wall,-1.82,1.45,2.42,-1.65,3.08,2.48);
  // Continuous rise, approximately 0.14 blocks per tread.
  for(int i=0;i<20;i++){double a=Deck260.STAIR_START+i*(Deck260.STAIR_END-Deck260.STAIR_START)/20,bz=Deck260.STAIR_START+(i+1)*(Deck260.STAIR_END-Deck260.STAIR_START)/20;
   double y=Deck260.floor(-2.25,bz);box(m,b,l,0x748470,-2.66,1.45,a,-1.84,y,bz);box(m,b,l,0xaeb99e,-2.66,y-.016,a,-1.84,y,bz);}
  box(m,b,l,frame,-2.80,3.30,2.20,-2.72,4.05,4.10);
 }
 static void interior(MechEntity p,MatrixStack m,VertexConsumer b,int l){
  shell(p,m,b,l);var state=p.oxygenView256();
  for(double[] w:Deck260.WALLS)box(m,b,l,0x748273,w[0],3.30,w[1],w[2],4.98,w[3]);
  int[] sleepers=state.getIntArray("Sleepers259");
  for(int i=1;i<6;i++){double[] a=BaseRules259.BUNKS[i];double x=a[0],y=a[1],z=a[2];
   box(m,b,l,0x546757,x-.225,y-.17,z,x+.225,y-.08,z+1.21);
   box(m,b,l,0x8d9f80,x-.22,y-.08,z+.02,x+.22,y,z+.99);
   box(m,b,l,0xc8d2bd,x-.22,y,z+.99,x+.22,y+.055,z+1.20);
   box(m,b,0xf000f0,i<sleepers.length&&sleepers[i]>=0?0xeab05b:0x96d9aa,x-.07,y-.14,z-.012,x+.07,y-.10,z+.008);
  }
  // Upper shower and water service bank.
  box(m,b,l,0x9faea7,2.13,3.30,1.53,2.84,3.38,2.59);
  box(m,b,l,0x829b9a,2.78,3.38,1.53,2.84,4.90,2.59);
  box(m,b,l,0xc0c9bf,2.48,4.61,1.75,2.82,4.68,1.86);
  box(m,b,l,0x496862,2.17,3.38,2.62,2.84,4.65,2.85);
  box(m,b,0xf000f0,0x76c9dd,2.16,3.49,2.65,2.17,3.49+Math.max(.02,state.getInt("Water259")*.05),2.81);
  // Separate equipment and magazine cabinets.
  for(int i=0;i<3;i++){double z=3.16+i*.40;box(m,b,l,0x77877a,2.32,3.30,z,2.84,4.54,z+.35);box(m,b,l,0xb0bbaa,2.30,3.94,z+.11,2.33,4.02,z+.19);}
  box(m,b,l,0xa8a06d,.95,3.30,4.42,2.16,4.02,4.60);
  // Oxygen trunk and lighting run along the upper ceiling, not across the stairs.
  box(m,b,l,0x678f9a,-.08,4.88,1.48,.08,4.94,4.52);
  for(double z:new double[]{2.0,3.75})box(m,b,l,0x678f9a,-1.45,4.88,z-.035,2.63,4.94,z+.035);
  for(double x:new double[]{-.95,0,1.55})for(double z:new double[]{2.0,3.75})box(m,b,0xf000f0,0xb8d9b5,x-.12,4.91,z-.10,x+.12,4.94,z+.10);
 }
 static void labels(MatrixStack m,VertexConsumerProvider c){
  JetCockpit253.text(m,c,"CREW BERTHS",-.95,3.32,2.95,.40f,0xffe3ecd9);
  JetCockpit253.text(m,c,"SHOWER",1.4,3.32,2.18,.48f,0xffe3ecd9);
  JetCockpit253.text(m,c,"EQUIPMENT / AMMO",1.4,3.32,3.76,.48f,0xffe3ecd9);
  JetCockpit253.text(m,c,"STAIRS DOWN",-2.25,3.32,4.36,.55f,0xffe3ecd9);
 }
}
