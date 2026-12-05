package dev.arachnid.mixin;
import dev.arachnid.WalkerClient;
import net.minecraft.client.MinecraftClient;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
@Mixin(MinecraftClient.class)
public abstract class WalkerInputMixin {
 @Inject(method="doAttack",at=@At("HEAD"),cancellable=true)
 private void arachnidAttack(CallbackInfoReturnable<Boolean> ci){if(WalkerClient.input(0))ci.setReturnValue(false);}
 @Inject(method="doItemUse",at=@At("HEAD"),cancellable=true)
 private void arachnidUse(CallbackInfo ci){if(WalkerClient.input(1))ci.cancel();}
}
