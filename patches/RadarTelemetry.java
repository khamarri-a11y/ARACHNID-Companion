package dev.arachnid;

import java.util.*;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.Vec3d;

/** Private, bounded, server-validated radar telemetry. Never sends hidden contacts. */
final class RadarTelemetry {
 static final Identifier PACKET=PilotMod.id("radar_hud");
 static final int MAX_CONTACTS=32;
 private static final Map<ServerPlayerEntity,Boolean> CREW_OFF=new WeakHashMap<>();
 private static final Set<ServerPlayerEntity> SENT=Collections.newSetFromMap(new WeakHashMap<>());
 private record Contact(float dx,float dz,float dy,int kind){}
 private record Scan(int range,List<Contact> contacts){}
 static boolean eligible(ServerPlayerEntity p){
  return p.isAlive()&&!p.isSpectator()&&(PilotMod.pilot(p)||p.getVehicle() instanceof MechEntity m&&m.authorized(p));
 }
 static boolean enabled(ServerPlayerEntity p){
  return PilotMod.pilot(p)?!PilotAbilities.data(p).getBoolean("radarHudOff244"):!CREW_OFF.getOrDefault(p,false);
 }
 static void toggle(ServerPlayerEntity p){
  if(!eligible(p))return;
  boolean off=enabled(p);
  if(PilotMod.pilot(p)){NbtCompound n=PilotAbilities.data(p);n.putBoolean("radarHudOff244",off);PilotAbilities.dirty(p);}
  else CREW_OFF.put(p,off);
  PilotMod.say(p,off?"Radar HUD disabled.":"Radar HUD enabled.");
  if(off)hide(p);
 }
 static void hide(ServerPlayerEntity p){
  if(!SENT.remove(p)||!ServerPlayNetworking.canSend(p,PACKET))return;
  var b=PacketByteBufs.create();b.writeByte(0);ServerPlayNetworking.send(p,PACKET,b);
 }
 static Scan scan(MechEntity m,ServerWorld w){
  int range=m.s.on("radar")?96:64;
  Vec3d pos=m.getPos(),eye=m.muzzle();
  var candidates=w.getEntitiesByClass(LivingEntity.class,m.getBoundingBox().expand(range),e->
   e!=m&&e.isAlive()&&!e.isSpectator()&&!m.hasPassenger(e)&&!e.isInvisible()&&!e.getCommandTags().contains("ar18_concealed")&&e.squaredDistanceTo(m)<=range*range);
  candidates.sort(Comparator.comparingDouble(m::squaredDistanceTo));
  List<Contact> contacts=new ArrayList<>();int checked=0;
  for(LivingEntity e:candidates){
   if(++checked>96||contacts.size()>=MAX_CONTACTS)break;
   if(!m.visible(e,eye))continue;
   Vec3d d=e.getPos().subtract(pos);
   int kind=m.friendly(e)?3:e instanceof PlayerEntity?2:e instanceof HostileEntity?1:0;
   contacts.add(new Contact((float)d.x,(float)d.z,(float)d.y,kind));
  }
  return new Scan(range,contacts);
 }
 static void register(){
  ServerTickEvents.END_SERVER_TICK.register(server->{
   if(server.getTicks()%10!=0)return;
   Map<MechEntity,Scan> cache=new IdentityHashMap<>();
   for(ServerPlayerEntity p:server.getPlayerManager().getPlayerList()){
    if(!ServerPlayNetworking.canSend(p,PACKET)){SENT.remove(p);continue;}
    if(!eligible(p)||!enabled(p)){hide(p);continue;}
    MechEntity m=ControlPanelServer.resolve(p);
    int state=m==null?2:OrbitalDrop.active(m)?3:m.frozen()||p.getCommandTags().contains("ar18_frozen")?4:m.s.energy<=0||m.s.shorted>0?5:1;
    var b=PacketByteBufs.create();b.writeByte(state);
    if(state==1&&m.getWorld() instanceof ServerWorld w){
     Scan s=cache.computeIfAbsent(m,mm->scan(mm,w));
     b.writeBoolean(p.getVehicle()==m);b.writeFloat(m.getYaw());b.writeInt(s.range());
     b.writeInt(s.contacts().size());
     for(Contact c:s.contacts()){b.writeFloat(c.dx());b.writeFloat(c.dz());b.writeFloat(c.dy());b.writeByte(c.kind());}
    }
    ServerPlayNetworking.send(p,PACKET,b);SENT.add(p);
   }
  });
 }
}
