package dev.arachnid;

import java.util.UUID;
import net.minecraft.entity.Entity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.Vec3d;

/** A mobile bunk is a vehicle-local sleeping station, not a world bed block. */
final class Bunk258 {
 final MechEntity m;
 UUID occupant;
 float lastHealth;
 int start;
 boolean rested;
 Bunk258(MechEntity m){this.m=m;}
 static boolean sleeping(MechEntity m,Entity e){
  if(e==null)return false;
  if(m.getWorld().isClient){NbtCompound n=m.oxygenView256();return n.contains("Sleeper258")&&n.getInt("Sleeper258")==e.getId();}
  return e.getUuid().equals(m.systems257.bunk.occupant);
 }
 boolean safe(){return m.isAlive()&&!m.frozen()&&!OrbitalDrop.active(m)&&m.systems257.flood<70&&(!m.life256.submerged()||m.life256.online);}
 static boolean aimed(MechEntity m,PlayerEntity p){
  double[] a=Cabin254.pos(m,p);if(a==null||!BunkRules258.near(a[0],a[1]))return false;
  Vec3d eye=WalkerMotion250.local(m,p.getEyePos()),d=p.getRotationVec(1).rotateY((float)Math.toRadians(m.getYaw()-180));
  return Double.isFinite(LeverLayout252.intersect(eye.x,eye.y,eye.z,d.x,d.y,d.z,1.22,1.45,1.16,1.65,1.94,2.37));
 }
 void toggle(ServerPlayerEntity p){
  if(sleeping(m,p)){wake(p,"Awake.");return;}
  double[] a=Cabin254.pos(m,p);
  if(!BunkRules258.canSleep(p.getVehicle()==m,m.authorized(p),a!=null&&BunkRules258.near(a[0],a[1]),occupant!=null,safe())){PilotMod.say(p,"Approach the bunk; it must be free and the cabin safe.");return;}
  if(!Cabin254.valid(m,p))return;
  occupant=p.getUuid();lastHealth=p.getHealth();start=m.age;rested=false;
  m.systems257.camera.remove(p.getUuid());p.closeHandledScreen();m.life256.sync();
  PilotMod.say(p,"Sleeping in the mobile bunk. Space or right-click to wake.");
 }
 void wake(ServerPlayerEntity p,String message){
  if(!sleeping(m,p))return;occupant=null;rested=false;m.life256.sync();PilotMod.say(p,message);
 }
 void tick(ServerWorld w){
  if(occupant==null)return;
  ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(occupant);
  if(p==null||p.getVehicle()!=m){occupant=null;rested=false;m.life256.sync();return;}
  boolean safe=safe(),hurt=p.getHealth()<lastHealth;
  if(!BunkRules258.canRemain(Cabin254.valid(m,p),m.authorized(p),safe,hurt)){wake(p,hurt?"Woken by damage.":"Emergency wake: cabin unsafe.");return;}
  lastHealth=p.getHealth();
  if(!rested&&m.age-start>=200){rested=true;PilotMod.say(p,"Rested. You can remain in the bunk while travelling.");}
 }
 void snapshot(NbtCompound n){int id=-1;for(Entity e:m.getPassengerList())if(e.getUuid().equals(occupant)){id=e.getId();break;}n.putInt("Sleeper258",id);}
 static Vec3d feet(MechEntity m){return m.getPos().add(PassengerTurrets.worldVector(m,new Vec3d(BunkRules258.X*1.5,BunkRules258.Y*1.5,1.17*1.5)));}
 static Vec3d camera(MechEntity m){return m.getPos().add(PassengerTurrets.worldVector(m,new Vec3d(BunkRules258.X*1.5,2.08*1.5,2.18*1.5)));}
}
