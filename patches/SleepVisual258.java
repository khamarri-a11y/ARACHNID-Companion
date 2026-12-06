package dev.arachnid;
import net.minecraft.entity.LivingEntity;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.math.RotationAxis;
public final class SleepVisual258 {
 public static void lieDown(LivingEntity e,MatrixStack m,float bodyYaw){
  if(!(e.getVehicle() instanceof MechEntity mech)||!Bunk258.sleeping(mech,e))return;
  m.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(bodyYaw-mech.getYaw()));
  m.multiply(RotationAxis.POSITIVE_X.rotationDegrees(90));
 }
}
