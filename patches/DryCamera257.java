package dev.arachnid.mixin;
import dev.arachnid.SystemsClient257;
import net.minecraft.client.render.Camera;
import net.minecraft.client.render.CameraSubmersionType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
@Mixin(Camera.class)
public abstract class DryCamera257 {
 @Inject(method="getSubmersionType",at=@At("RETURN"),cancellable=true)
 private void arachnidDry(CallbackInfoReturnable<CameraSubmersionType> ci){if(ci.getReturnValue()==CameraSubmersionType.WATER&&SystemsClient257.dry())ci.setReturnValue(CameraSubmersionType.NONE);}
}
