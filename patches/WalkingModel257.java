package dev.arachnid.mixin;
import dev.arachnid.SystemsClient257;
import net.minecraft.client.render.entity.model.BipedEntityModel;
import net.minecraft.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(BipedEntityModel.class)
public abstract class WalkingModel257{
 @Inject(method="setAngles(Lnet/minecraft/entity/LivingEntity;FFFFF)V",at=@At("HEAD"),require=0)
 private void arachnidStanding(LivingEntity e,float a,float b,float c,float d,float f,CallbackInfo ci){if(SystemsClient257.walking(e))((BipedEntityModel<?>)(Object)this).riding=false;}
}
