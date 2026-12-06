package dev.arachnid.mixin;
import dev.arachnid.SystemsClient257;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.hud.InGameOverlayRenderer;
import net.minecraft.client.util.math.MatrixStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(InGameOverlayRenderer.class)
public abstract class DryOverlay257 {
 @Inject(method="renderUnderwaterOverlay",at=@At("HEAD"),cancellable=true)
 private static void arachnidDry(MinecraftClient c,MatrixStack m,CallbackInfo ci){if(SystemsClient257.dry())ci.cancel();}
}
