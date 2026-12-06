package dev.arachnid;
import net.minecraft.entity.Entity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.registry.tag.FluidTags;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Vec3d;

/** Shared finite life support, without granting persistent effects to dismounted players. */
final class LifeSupport256 {
 final MechEntity m;
 int air=OxygenRules256.CAPACITY;
 boolean wet,online,compressor=true;
 int crew,clock;
 LifeSupport256(MechEntity m){this.m=m;}
 static boolean wetAt(MechEntity m,Vec3d pos){return m.getWorld().getFluidState(BlockPos.ofFloored(pos)).isIn(FluidTags.WATER);}
 boolean submerged(){
  if(wetAt(m,m.getPos().add(0,3.8,0)))return true;
  for(Entity e:m.getPassengerList())if(e instanceof PlayerEntity&&wetAt(m,e.getEyePos()))return true;
  return false;
 }
 boolean canRun(){return !m.frozen()&&!OrbitalDrop.active(m)&&m.s.shorted==0&&m.s.parts[0]>0&&m.s.parts[2]>0;}
 void tick(){
  if(m.getWorld().isClient)return;
  wet=submerged();crew=0;for(Entity e:m.getPassengerList())if(e instanceof ServerPlayerEntity p&&p.isAlive()&&!p.isSpectator()&&m.authorized(p))crew++;
  if(!canRun()||!wet||crew==0)online=false;
  if(clock++%20==0){
   if(wet){int need=OxygenRules256.demand(crew,m.s.parts[2]);
    online=canRun()&&OxygenRules256.canSupply(air,crew,m.s.parts[2],m.s.energy)&&m.s.pay(OxygenRules256.power(crew));
    if(online)air=OxygenRules256.consume(air,need);
    if(crew>0&&!online)WalkerSystems.crew(m,"LIFE SUPPORT OFFLINE — return to the surface!");
    else if(crew>0&&air<120&&m.age%100<20)WalkerSystems.crew(m,"LOW OXYGEN: "+air+" crew-seconds remaining.");
   }else if(compressor&&canRun()&&air<OxygenRules256.CAPACITY&&!wetAt(m,m.getPos().add(0,5.1,0))&&m.s.energy>=3&&m.s.pay(3))air=OxygenRules256.fill(air,OxygenRules256.REFILL);
  }
  if(online&&wet)for(Entity e:m.getPassengerList())if(e instanceof ServerPlayerEntity p&&p.isAlive()&&m.authorized(p))p.setAir(p.getMaxAir());
  if(m.age%5==0)sync();
 }
 void sync(){NbtCompound n=new NbtCompound();n.putInt("Air",air);n.putInt("Crew",crew);n.putBoolean("Wet",wet);n.putBoolean("Online",online);n.putBoolean("Compressor",compressor);n.putInt("Leak",m.s.parts[2]<50?2:1);m.oxygenView256(n);}
 void write(NbtCompound n){n.putInt("Oxygen256",air);n.putBoolean("Compressor256",compressor);}
 void read(NbtCompound n){air=n.contains("Oxygen256")?OxygenRules256.clamp(n.getInt("Oxygen256")):OxygenRules256.CAPACITY;compressor=!n.contains("Compressor256")||n.getBoolean("Compressor256");online=false;clock=0;}
 static boolean execute(ServerPlayerEntity p,String a,String k){
  if(!a.startsWith("v256_"))return false;MechEntity m=ControlPanelServer.resolve(p);
  if(m==null||!Cabin254.valid(m,p)||!m.engineer(p))return true;
  LifeSupport256 l=m.life256;
  switch(a){
   case "v256_compressor"->{l.compressor=!l.compressor;PilotMod.say(p,"Surface oxygen compressor "+(l.compressor?"enabled":"disabled"));}
   case "v256_refill"->{if(l.air>OxygenRules256.CAPACITY-OxygenRules256.CANISTER){PilotMod.say(p,"Tank needs at least 300 units of empty capacity.");break;}
    if(PilotMod.count(p,PilotMod.OXYGEN256)<1){PilotMod.say(p,"Craft and carry an oxygen canister.");break;}
    PilotMod.take(p,PilotMod.OXYGEN256,1);l.air=OxygenRules256.fill(l.air,OxygenRules256.CANISTER);PilotMod.say(p,"Oxygen canister loaded: +300 crew-seconds.");}
   default->{}
  }l.sync();return true;
 }
 static void snapshot(ServerPlayerEntity p,NbtCompound n){MechEntity m=ControlPanelServer.resolve(p);if(m!=null){n.putInt("air256",m.life256.air);n.putBoolean("compressor256",m.life256.compressor);n.putBoolean("wet256",m.life256.wet);n.putBoolean("life256",m.life256.online);}}
}
