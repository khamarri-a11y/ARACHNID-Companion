package dev.arachnid;
import java.util.*;
import net.fabricmc.fabric.api.networking.v1.*;
import net.minecraft.entity.Entity;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.Vec3d;

/** Passengers remain attached to the moving hull, with bounded server-owned local walking coordinates. */
final class Cabin254 {
 static final Identifier INPUT=PilotMod.id("cabin254");
 final MechEntity m;final Map<UUID,double[]> walkers=new HashMap<>();
 final Map<UUID,Integer> last=new HashMap<>();
 Cabin254(MechEntity m){this.m=m;}
 static double[] pos(MechEntity m,Entity e){
  if(!m.getWorld().isClient)return m.cabin254.walkers.get(e.getUuid());
  NbtCompound n=m.cabinView254();String k=Integer.toString(e.getId());if(!n.contains(k))return null;
  int[] v=n.getIntArray(k);return v.length==2?new double[]{v[0]/1000d,v[1]/1000d}:null;
 }
 static boolean walking(MechEntity m,Entity e){return e!=null&&pos(m,e)!=null;}
 static boolean valid(MechEntity m,ServerPlayerEntity p){return p.isAlive()&&!p.isSpectator()&&p.getVehicle()==m&&m.authorized(p)&&!m.frozen()&&!OrbitalDrop.active(m)&&!p.getCommandTags().contains("ar18_frozen");}
 static void register(){ServerPlayNetworking.registerGlobalReceiver(INPUT,(server,p,h,b,s)->{
  int a,v;try{a=b.readUnsignedByte();v=b.readUnsignedByte();if(b.isReadable()||a>2||v>15||a!=1&&v!=0)return;}catch(RuntimeException ex){return;}
  server.execute(()->{if(!(p.getVehicle() instanceof MechEntity m)||!valid(m,p))return;Cabin254 c=m.cabin254;int now=server.getTicks();
   if(c.last.getOrDefault(p.getUuid(),-1)==now)return;c.last.put(p.getUuid(),now);
   if(a==0)c.toggle(p);else if(a==1)c.move(p,v);else c.service(p);
  });
 });}
 void sync(){NbtCompound n=new NbtCompound();for(Entity e:m.getPassengerList()){double[] a=walkers.get(e.getUuid());if(a!=null)n.putIntArray(Integer.toString(e.getId()),new int[]{(int)Math.round(a[0]*1000),(int)Math.round(a[1]*1000)});}m.cabinView254(n);}
 void tick(){boolean changed=walkers.keySet().removeIf(id->m.getPassengerList().stream().noneMatch(e->e.getUuid().equals(id)));last.keySet().removeIf(id->m.getPassengerList().stream().noneMatch(e->e.getUuid().equals(id)));if(changed)sync();}
 void toggle(ServerPlayerEntity p){
  int seat=WalkerMotion250.slot(m,p);if(seat<0||seat>=6)return;double[] a=walkers.get(p.getUuid());
  if(a==null){double[] start=CabinLayout254.ACCESS[seat];if(!CabinLayout254.free(start[0],start[1]))return;walkers.put(p.getUuid(),start.clone());
   if(seat==0){m.auto250=null;m.getNavigation().stop();m.setVelocity(Vec3d.ZERO);m.s.charge=-1;m.motion250.inputX=m.motion250.inputZ=0;CockpitControls251.clear(p);}
   PilotMod.say(p,"Interior walking: WASD. Space near a seat to sit. Shift exits walker.");
  }else{
   int next=CabinLayout254.nearby(a[0],a[1]);if(next<0||seat==0&&next!=0||seat!=0&&next==0){PilotMod.say(p,"Approach your pilot seat or an available crew station.");return;}
   UUID occupant=m.motion250.seats[next];if(occupant!=null&&!occupant.equals(p.getUuid())&&m.getPassengerList().stream().anyMatch(e->e.getUuid().equals(occupant))){PilotMod.say(p,"That station is occupied.");return;}
   if(next!=seat){m.motion250.seats[seat]=null;m.motion250.seats[next]=p.getUuid();}
   walkers.remove(p.getUuid());PilotMod.say(p,next==0?"Pilot controls restored.":"Gunner station "+next+" seated.");
  }sync();
 }
 void move(ServerPlayerEntity p,int mask){
  double[] a=walkers.get(p.getUuid());if(a==null||mask==0)return;
  double f=((mask&1)!=0?1:0)-((mask&2)!=0?1:0),r=((mask&8)!=0?1:0)-((mask&4)!=0?1:0);
  Vec3d forward=Vec3d.fromPolar(0,p.getYaw()).rotateY((float)Math.toRadians(m.getYaw()-180));
  double[] q=CabinLayout254.step(a[0],a[1],(forward.x*f-forward.z*r)*.055,(forward.z*f+forward.x*r)*.055);
  if(q[0]!=a[0]||q[1]!=a[1]){walkers.put(p.getUuid(),q);sync();}
 }
 void service(ServerPlayerEntity p){double[] a=walkers.get(p.getUuid());if(a==null)return;String room=CabinLayout254.room(a[0],a[1]);
  if(room.equals("ENGINE ROOM")&&m.engineer(p)){ControlPanelServer.openCockpit251(p,1,false);}
  else if(room.equals("LIVING ROOM"))Workshop250.inventory(m,p,false);
 }
}
