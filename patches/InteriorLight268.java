package dev.arachnid;
import net.minecraft.nbt.NbtCompound;
final class InteriorLight268{
 static final ThreadLocal<MechEntity> ACTIVE=new ThreadLocal<>();
 static void component(MechEntity m,net.minecraft.client.util.math.MatrixStack matrices,net.minecraft.client.render.VertexConsumer vertices,int light){
  var n=m.oxygenView256();int t=n.getInt("RepairTicks267"),part=n.getInt("RepairPart267");if(t<=0||part<0||part>=9)return;
  double slide=.52*Math.max(0,1-Math.abs(t-20)/20d);
  double y=1.75+(part%3)*.24,z=1.50+(part/3)*.22;
  int color=t>20?0x765d51:0xb8c4ad;
  CabinVisual254.box(matrices,vertices,light,0x36433a,-1.29,y,z,-1.23,y+.20,z+.18);
  CabinVisual254.box(matrices,vertices,light,color,-1.24+slide,y+.018,z+.02,-1.07+slide,y+.18,z+.16);
 }
 static int sample(int packed,double x,double y,double z){
  MechEntity m=ACTIVE.get();if(m==null||packed==0xf000f0)return packed;
  NbtCompound n=m.oxygenView256();if(!n.getBoolean("CabinPowered268"))return packed;
  int room=PhysicsRules268.room(x,Math.max(1.46,Math.min(4.96,y)),z);
  if(room<0||(n.getInt("Lights259")&(1<<room))==0)return packed;
  double ceiling=y>=3.30?4.90:3.00,dist=Math.abs(ceiling-y)*1.5;
  return PhysicsRules268.light(packed,(int)Math.round(14-dist*2.4));
 }
}
