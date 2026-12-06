package dev.arachnid;
import java.util.*;
import net.minecraft.entity.Entity;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.util.math.*;
import net.minecraft.nbt.NbtCompound;

/** Physical control switches invoke the same authorised actions as the existing terminal. */
final class CockpitControls251 {
 private record Armed(UUID mech,int weapon){}
 private static final Map<ServerPlayerEntity,Armed> ARMED=new WeakHashMap<>();
 static int hit(MechEntity m,Vec3d eye,Vec3d dir){
  float yaw=(float)Math.toRadians(m.getYaw()-180);
  Vec3d s=eye.subtract(m.getPos()).rotateY(yaw).multiply(2d/3),d=dir.rotateY(yaw);
  return CockpitLayout251.ray(s.x,s.y,s.z,d.x,d.y,d.z);
 }
 static boolean driver(MechEntity m,ServerPlayerEntity p){return p.isAlive()&&!p.isSpectator()&&p.getVehicle()==m&&m.getControllingPassenger()==p&&m.canOperate(p)&&!m.frozen()&&!OrbitalDrop.active(m)&&!p.getCommandTags().contains("ar18_frozen");}
 static int armed(MechEntity m,ServerPlayerEntity p){Armed a=ARMED.get(p);if(a==null)return -1;if(!a.mech.equals(m.getUuid())||!driver(m,p)){ARMED.remove(p);return -1;}return a.weapon;}
 static void clear(ServerPlayerEntity p){ARMED.remove(p);}
 static void snapshot(MechEntity m,ServerPlayerEntity p,NbtCompound n){n.putInt("cockpitArm251",armed(m,p));}
 static void arm(MechEntity m,ServerPlayerEntity p,int weapon){
  int previous=armed(m,p);if(previous==weapon){clear(p);m.s.charge=-1;PilotMod.say(p,"Cockpit weapon safety ON.");}
  else{ARMED.put(p,new Armed(m.getUuid(),weapon));m.s.charge=-1;PilotMod.say(p,"Weapon armed. Aim outside and left-click. Press ARM again to safe.");}
 }
 static void fire(MechEntity m,ServerPlayerEntity p){
  if(!driver(m,p)||hit(m,p.getEyePos(),p.getRotationVec(1))>=0)return;
  int w=armed(m,p);if(w<0)return;
  if(w==6||w==7)ControlPanelServer.execute(p,w==6?"mg":"missile","");
  else ControlPanelServer.execute(p,"fire","");
 }
 static void act(MechEntity m,ServerPlayerEntity p,int index){
  if(!driver(m,p)||index<0||index>=CockpitLayout251.COUNT)return;
  if(index<6){ControlPanelServer.execute(p,"select",String.valueOf(index));if(armed(m,p)>=0)ARMED.put(p,new Armed(m.getUuid(),index));return;}
  switch(index){
   case 6->arm(m,p,m.s.selection);
   case 7->arm(m,p,6);
   case 8->arm(m,p,7);
   case 9->ControlPanelServer.execute(p,"reload","all");
   case 10->ControlPanelServer.execute(p,"vent","");
   case 11->ControlPanelServer.execute(p,"repair","");
   case 12->{clear(p);ControlPanelServer.execute(p,m.s.mode==0?"resume":"standby","");}
   case 13->ControlPanelServer.execute(p,"economy","");
   case 14->ControlPanelServer.execute(p,"counterfire","");
   case 15->ControlPanelServer.execute(p,"siege","");
   case 16->ControlPanelServer.execute(p,"v250_crouch","");
   case 17->ControlPanelServer.execute(p,"v250_leglock","");
   case 18->ControlPanelServer.execute(p,"radar","");
   case 19->ControlPanelServer.openCockpit251(p,0,true);
   case 20->ControlPanelServer.openCockpit251(p,1,false);
   case 21->ControlPanelServer.execute(p,"cargo","");
   case 22->ControlPanelServer.execute(p,"craft","");
   case 23->ControlPanelServer.openCockpit251(p,2,false);
   case 24->ControlPanelServer.openCockpit251(p,3,false);
   case 25->ControlPanelServer.openCockpit251(p,4,false);
   case 26->ControlPanelServer.openCockpit251(p,0,false);
   case 27->ControlPanelServer.openCockpit251(p,0,false);
   case 28->ControlPanelServer.execute(p,"v250_crewstock","");
   case 29->{clear(p);ControlPanelServer.openCockpit251(p,2,false);}
   default->{}
  }
  m.sync();
 }
}
