package dev.arachnid;
import net.minecraft.nbt.NbtCompound;
final class InteriorLight268{
 static final ThreadLocal<MechEntity> ACTIVE=new ThreadLocal<>();
 static int sample(int packed,double x,double y,double z){
  MechEntity m=ACTIVE.get();if(m==null||packed==0xf000f0)return packed;
  NbtCompound n=m.oxygenView256();if(!n.getBoolean("CabinPowered268"))return packed;
  int room=PhysicsRules268.room(x,Math.max(1.46,Math.min(4.96,y)),z);
  if(room<0||(n.getInt("Lights259")&(1<<room))==0)return packed;
  double ceiling=y>=3.30?4.90:3.00,dist=Math.abs(ceiling-y)*1.5;
  return PhysicsRules268.light(packed,(int)Math.round(14-dist*2.4));
 }
}
