package dev.arachnid.mixin;
import dev.arachnid.MechEntity;
import dev.arachnid.HullPhysics268;
import net.minecraft.entity.Entity;
import net.minecraft.util.math.Vec3d;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
@Mixin(Entity.class)
public abstract class SectionCollision268{
 @Inject(method="adjustMovementForCollisions(Lnet/minecraft/util/math/Vec3d;)Lnet/minecraft/util/math/Vec3d;",at=@At("HEAD"),cancellable=true)
 private void arachnidSections(Vec3d desired,CallbackInfoReturnable<Vec3d> ci){
  if((Object)this instanceof MechEntity m&&HullPhysics268.active(m))ci.setReturnValue(HullPhysics268.resolve(m,desired));
 }
}
