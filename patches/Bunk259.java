package dev.arachnid;
import java.util.*;
import net.minecraft.entity.Entity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.GameRules;

/** Six exclusive, moving vehicle berths; transient occupants, persistent opt-in respawn binding. */
final class Bunk259 {
 final MechEntity m;
 final UUID[] occupants=new UUID[6];
 final int[] starts=new int[6];
 final float[] health=new float[6];
 Bunk259(MechEntity m){this.m=m;}
 static int slot(MechEntity m,Entity e){
  if(e==null)return -1;
  if(m.getWorld().isClient){int[] ids=m.oxygenView256().getIntArray("Sleepers259");for(int i=0;i<Math.min(6,ids.length);i++)if(ids[i]==e.getId())return i;return -1;}
  for(int i=0;i<6;i++)if(e.getUuid().equals(m.systems257.bunk.occupants[i]))return i;return -1;
 }
 static boolean sleeping(MechEntity m,Entity e){return slot(m,e)>=0;}
 boolean safe(){return m.isAlive()&&!m.frozen()&&!OrbitalDrop.active(m)&&m.systems257.flood<70&&(!m.life256.submerged()||m.life256.online);}
 static boolean aimed(MechEntity m,PlayerEntity p){return aim(m,p)>=0;}
 static int aim(MechEntity m,PlayerEntity p){
  double[] a=Cabin254.pos(m,p);if(a==null)return -1;
  Vec3d eye=WalkerMotion250.local(m,p.getEyePos()),d=p.getRotationVec(1).rotateY((float)Math.toRadians(m.getYaw()-180));
  int selected=-1;double near=Double.POSITIVE_INFINITY;
  for(int i=0;i<6;i++){if(!BaseRules259.bunkNear(i,a[0],a[1]))continue;double[] b=BaseRules259.BUNKS[i];
   double t=LeverLayout252.intersect(eye.x,eye.y,eye.z,d.x,d.y,d.z,b[0]-.23,b[1]-.17,b[2],b[0]+.23,b[1]+.07,b[2]+1.21);
   if(t<near){selected=i;near=t;}}
  return selected;
 }
 void toggle(ServerPlayerEntity p){
  if(sleeping(m,p)){wake(p,"Awake.");return;}
  if(!Cabin254.valid(m,p)||!safe())return;
  double[] pos=Cabin254.pos(m,p);if(pos==null)return;int i=aim(m,p);
  if(i<0){for(int j=0;j<6;j++)if(occupants[j]==null&&BaseRules259.bunkNear(j,pos[0],pos[1])){i=j;break;}}
  if(i<0||occupants[i]!=null){PilotMod.say(p,"Choose a free bunk near you.");return;}
  occupants[i]=p.getUuid();starts[i]=m.age;health[i]=p.getHealth();
  m.systems257.camera.remove(p.getUuid());p.closeHandledScreen();m.life256.sync();
  PilotMod.say(p,"Bunk "+(i+1)+"/6 — Space or right-click to wake.");
 }
 void wake(ServerPlayerEntity p,String message){int i=slot(m,p);if(i<0)return;occupants[i]=null;m.life256.sync();PilotMod.say(p,message);}
 boolean rested(ServerPlayerEntity p){int i=slot(m,p);return i>=0&&m.age-starts[i]>=100&&safe();}
 void tick(ServerWorld w){
  for(int i=0;i<6;i++){UUID id=occupants[i];if(id==null)continue;ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(id);
   if(p==null||p.getVehicle()!=m){occupants[i]=null;continue;}
   if(!Cabin254.valid(m,p)||!safe()||p.getHealth()<health[i]){wake(p,"Emergency wake.");continue;}
   health[i]=p.getHealth();
  }
 }
 void snapshot(NbtCompound n){int[] ids=new int[6];Arrays.fill(ids,-1);for(Entity e:m.getPassengerList()){int i=slot(m,e);if(i>=0)ids[i]=e.getId();}n.putIntArray("Sleepers259",ids);}
 static Vec3d feet(MechEntity m,Entity e){int i=Math.max(0,slot(m,e));double[] a=BaseRules259.BUNKS[i];return m.getPos().add(PassengerTurrets.worldVector(m,new Vec3d(a[0]*1.5,a[1]*1.5,a[2]*1.5)));}
 static Vec3d camera(MechEntity m,Entity e){int i=Math.max(0,slot(m,e));double[] a=BaseRules259.BUNKS[i];return m.getPos().add(PassengerTurrets.worldVector(m,new Vec3d(a[0]*1.5,(a[1]+.16)*1.5,(a[2]+1.03)*1.5)));}
 static void bind(MechEntity m,ServerPlayerEntity p){
  if(!Cabin254.valid(m,p)||!m.systems257.bunk.safe()||!sleeping(m,p))return;
  NbtCompound n=PilotAbilities.data(p);n.putUuid("BunkMech259",m.getUuid());n.putString("BunkWorld259",m.getWorld().getRegistryKey().getValue().toString());PilotAbilities.dirty(p);PilotMod.say(p,"Moving respawn bound to this walker.");
 }
 static void copy(ServerPlayerEntity old,ServerPlayerEntity p,boolean alive){NbtCompound src=PilotAbilities.data(old),dst=PilotAbilities.data(p);if(src.containsUuid("BunkMech259")){dst.putUuid("BunkMech259",src.getUuid("BunkMech259"));dst.putString("BunkWorld259",src.getString("BunkWorld259"));}}
 static void respawn(ServerPlayerEntity p){
  NbtCompound n=PilotAbilities.data(p);ServerWorld w=p.getServerWorld();
  if(!n.containsUuid("BunkMech259")||!w.getRegistryKey().getValue().toString().equals(n.getString("BunkWorld259")))return;
  if(!(w.getEntity(n.getUuid("BunkMech259")) instanceof MechEntity m)||!m.authorized(p)||!m.systems257.bunk.safe()||m.getPassengerList().size()>=6)return;
  if(p.startRiding(m)){int seat=WalkerMotion250.slot(m,p);if(seat<0){p.stopRiding();return;}m.cabin254.walkers.put(p.getUuid(),new double[]{.93,1.6});m.cabin254.sync();PilotMod.say(p,"Respawned aboard your walker.");}
 }
 static void night(ServerWorld w){
  if(!w.getGameRules().getBoolean(GameRules.DO_DAYLIGHT_CYCLE)||!w.isNight()||w.getTime()%20!=0)return;
  int total=0,ready=0,mobile=0;for(ServerPlayerEntity p:w.getPlayers()){if(p.isSpectator())continue;total++;if(p.getVehicle() instanceof MechEntity m&&m.systems257.bunk.rested(p)){ready++;mobile++;}else if(p.isSleeping()&&p.getSleepTimer()>=100)ready++;}
  int percentage=w.getGameRules().getInt(GameRules.PLAYERS_SLEEPING_PERCENTAGE);
  if(mobile>0&&ready>=Math.max(1,(int)Math.ceil(total*percentage/100d))){long now=w.getTimeOfDay();w.setTimeOfDay(now+24000-Math.floorMod(now,24000));for(ServerPlayerEntity p:w.getPlayers()){if(p.getVehicle() instanceof MechEntity m&&sleeping(m,p))m.systems257.bunk.wake(p,"Morning.");else if(p.isSleeping())p.wakeUp(false,false);}}
 }
}
