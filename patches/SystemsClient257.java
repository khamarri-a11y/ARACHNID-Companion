package dev.arachnid;
import net.minecraft.client.MinecraftClient;
import net.minecraft.entity.Entity;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.RaycastContext;
import net.minecraft.util.hit.HitResult;
public final class SystemsClient257 {
 private SystemsClient257(){}
 public static boolean walking(Entity e){return e!=null&&e.getVehicle() instanceof MechEntity m&&Cabin254.walking(m,e);}
 static int view(MechEntity m,Entity p){return m.oxygenView256().getCompound("Cameras257").getInt(Integer.toString(p.getId()));}
 public static boolean dry(){var c=MinecraftClient.getInstance();return c.player!=null&&c.options.getPerspective().isFirstPerson()&&c.player.getVehicle() instanceof MechEntity m&&Systems257.dry(m)&&view(m,c.player)==0&&(walking(c.player)||WalkerMotion250.slot(m,c.player)==0);}
 public static Vec3d camera(Entity e,boolean third){if(third||!(e.getVehicle() instanceof MechEntity m))return null;int i=view(m,e);if(i==0)return null;
  Vec3d offset=switch(i){case 1->new Vec3d(0,4.9,-3.7);case 2->new Vec3d(0,4.9,7.3);case 3->new Vec3d(0,5.7,.5);default->new Vec3d(0,.35,-.5);};
  Vec3d target=m.getPos().add(PassengerTurrets.worldVector(m,offset));var hit=m.getWorld().raycast(new RaycastContext(e.getEyePos(),target,RaycastContext.ShapeType.COLLIDER,RaycastContext.FluidHandling.NONE,e));return hit.getType()==HitResult.Type.MISS?target:null;
 }
}
