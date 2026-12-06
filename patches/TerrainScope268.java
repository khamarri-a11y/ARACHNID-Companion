package dev.arachnid.mixin;
import dev.arachnid.FluidRender268;
import net.minecraft.client.render.WorldRenderer;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.client.util.math.MatrixStack;
import org.joml.Matrix4f;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(WorldRenderer.class)
public abstract class TerrainScope268{
 @Inject(method="renderLayer",at=@At("HEAD"))
 private void arachnidScope(RenderLayer layer,MatrixStack matrices,double x,double y,double z,Matrix4f projection,CallbackInfo ci){FluidRender268.begin(layer,x,y,z);}
 @Inject(method="renderLayer",at=@At("RETURN"))
 private void arachnidEnd(RenderLayer layer,MatrixStack matrices,double x,double y,double z,Matrix4f projection,CallbackInfo ci){FluidRender268.end();}
}
