package dev.arachnid.mixin;
import dev.arachnid.FluidRender268;
import net.minecraft.client.render.GameRenderer;
import net.minecraft.client.gl.ShaderProgram;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
@Mixin(GameRenderer.class)
public abstract class TerrainProgram268{
 @Inject(method="getRenderTypeTranslucentProgram",at=@At("HEAD"),cancellable=true)
 private static void arachnidTranslucent(CallbackInfoReturnable<ShaderProgram> ci){var p=FluidRender268.program(true);if(p!=null)ci.setReturnValue(p);}
 @Inject(method="getRenderTypeSolidProgram",at=@At("HEAD"),cancellable=true)
 private static void arachnidSolid(CallbackInfoReturnable<ShaderProgram> ci){var p=FluidRender268.program(false);if(p!=null)ci.setReturnValue(p);}
}
