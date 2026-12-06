package dev.arachnid.mixin;
import dev.arachnid.SleepVisual258;
import net.minecraft.client.render.entity.LivingEntityRenderer;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(LivingEntityRenderer.class)
public abstract class SleepRenderer258 {
 @Inject(method="setupTransforms",at=@At("RETURN"),require=0)
 private void arachnidBunk(LivingEntity e,MatrixStack m,float animation,float bodyYaw,float dt,CallbackInfo ci){SleepVisual258.lieDown(e,m,bodyYaw);}
}
