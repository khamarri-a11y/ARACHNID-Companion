package dev.arachnid.mixin;
import dev.arachnid.WalkerClient;
import net.minecraft.client.render.Camera;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
@Mixin(Camera.class)
public abstract class WalkerCameraMixin {
 @ModifyArg(method="update",at=@At(value="INVOKE",target="Lnet/minecraft/client/render/Camera;clipToSpace(D)D"),index=0,require=0)
 private double arachnidDistance(double original){return WalkerClient.mounted()?Math.max(original,9.0):original;}
}
