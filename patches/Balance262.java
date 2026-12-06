package dev.arachnid;
import net.minecraft.entity.*;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.*;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.*;
import java.util.*;

final class Balance262 {
 final MechEntity m;
 int rooms,damageLock;
 Balance262(MechEntity m){this.m=m;}
 boolean room(String name){return BalanceRules262.unlocked(rooms,BalanceRules262.room(name));}
 boolean entry(double[] from,double[] to){String a=CabinLayout254.room(from[0],from[1]),b=CabinLayout254.room(to[0],to[1]);return a.equals(b)||room(b);}
 boolean stationary(){return m.getVelocity().horizontalLengthSquared()<.0004&&Math.abs(m.getVelocity().y)<.05&&m.auto250==null&&!OrbitalDrop.active(m);}
 void hurt(){damageLock=BalanceRules262.COMBAT_LOCK;}
 void tick(){if(damageLock>0)damageLock--;if(m.combatTicks>0||damageLock>0)for(Entity e:m.getPassengerList())if(e instanceof ServerPlayerEntity p&&Bunk259.sleeping(m,p))m.systems257.bunk.wake(p,"Combat alert — awakened.");}
 static boolean closeTarget(MechEntity m,ServerWorld w,Vec3d start,Vec3d dir){
  Vec3d end=start.add(dir.normalize().multiply(4));
  for(LivingEntity e:w.getEntitiesByClass(LivingEntity.class,new Box(start,end).expand(.4),v->v.isAlive()&&!m.friendly(v)))if(e.getBoundingBox().expand(.15).raycast(start,end).isPresent())return true;
  return false;
 }
 static void warning(ServerWorld w,Vec3d pos){
  for(int i=0;i<16;i++){double a=i*Math.PI/8;w.spawnParticles(ParticleTypes.FLAME,pos.x+Math.cos(a)*2.5,pos.y+.12,pos.z+Math.sin(a)*2.5,1,0,0,0,0);}
  w.spawnParticles(ParticleTypes.END_ROD,pos.x,pos.y+.3,pos.z,6,.15,.25,.15,.02);
 }
 static boolean replacement(ServerPlayerEntity p){
  return PilotMod.count(p,PilotMod.FRAME)>=1&&PilotMod.count(p,Items.IRON_BLOCK)>=8&&PilotMod.count(p,Items.REDSTONE_BLOCK)>=2&&PilotMod.count(p,Items.DIAMOND)>=4;
 }
 static void consumeReplacement(ServerPlayerEntity p,boolean frame){
  if(frame)PilotMod.take(p,PilotMod.FRAME,1);PilotMod.take(p,Items.IRON_BLOCK,8);PilotMod.take(p,Items.REDSTONE_BLOCK,2);PilotMod.take(p,Items.DIAMOND,4);
 }
 static void replacementMessage(ServerPlayerEntity p){PilotMod.say(p,"Replacement requires 1 frame, 8 iron blocks, 2 redstone blocks and 4 diamonds.");}
 static boolean execute(ServerPlayerEntity p,String a,String k){
  if(!a.equals("v262_build"))return false;MechEntity m=ControlPanelServer.resolve(p);if(m==null||!m.isOwner(p)||!Cabin254.valid(m,p)||!m.balance262.stationary()||m.balance262.damageLock>0||m.combatTicks>0)return true;
  int i;try{i=Integer.parseInt(k);}catch(NumberFormatException e){return true;}
  if(i<0||i>=6||(m.balance262.rooms&(1<<i))!=0)return true;
  if(PilotMod.count(p,Items.IRON_INGOT)<BalanceRules262.IRON[i]||PilotMod.count(p,Items.COPPER_INGOT)<BalanceRules262.COPPER[i]||PilotMod.count(p,PilotMod.SPARE)<1){PilotMod.say(p,"Missing expansion materials.");return true;}
  PilotMod.take(p,Items.IRON_INGOT,BalanceRules262.IRON[i]);PilotMod.take(p,Items.COPPER_INGOT,BalanceRules262.COPPER[i]);PilotMod.take(p,PilotMod.SPARE,1);m.balance262.rooms|=1<<i;m.life256.sync();PilotMod.say(p,BalanceRules262.ROOMS[i]+" constructed upstairs.");return true;
 }
 void snapshot(NbtCompound n){n.putInt("Rooms262",rooms);n.putInt("DamageLock262",damageLock);}
 void read(NbtCompound n){rooms=BalanceRules262.loadMask(n.contains("Rooms262"),n.getInt("Rooms262"));damageLock=Math.max(0,Math.min(1200,n.getInt("DamageLock262")));}
}
