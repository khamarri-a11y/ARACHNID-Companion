package dev.arachnid;
import net.fabricmc.fabric.api.client.rendering.v1.CoreShaderRegistrationCallback;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gl.ShaderProgram;
import net.minecraft.client.gl.GlUniform;
import net.minecraft.client.render.*;
import net.minecraft.client.texture.SpriteAtlasTexture;
import net.minecraft.client.texture.Sprite;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.*;
import net.minecraft.nbt.NbtCompound;
/** Scoped vanilla-compatible shader substitution only for terrain layer rendering. */
public final class FluidRender268{
 static ShaderProgram translucent,solid;
 static boolean scoped;static int frames;
 static void register(){
  CoreShaderRegistrationCallback.EVENT.register(ctx->{
   ctx.register(PilotMod.id("hull_translucent268"),VertexFormats.POSITION_COLOR_TEXTURE_LIGHT_NORMAL,s->translucent=s);
   ctx.register(PilotMod.id("hull_solid268"),VertexFormats.POSITION_COLOR_TEXTURE_LIGHT_NORMAL,s->solid=s);
  });
  if(Boolean.getBoolean("arachnid.test268.client"))ClientTickEvents.END_CLIENT_TICK.register(c->{if(translucent!=null&&solid!=null&&c.currentScreen!=null&&++frames==40){
   if(translucent.getUniform("DryBits")==null||solid.getUniform("LampBits")==null)throw new IllegalStateException("Missing hull shader uniforms");
   System.out.println("ARACHNID_V268_CLIENT_SHADER_PASS: graphical client and both terrain shader programs initialized.");c.scheduleStop();
  }});
 }
 static void set(ShaderProgram p,String name,int v){GlUniform u=p.getUniform(name);if(u!=null)u.set(v);}
 static void set(ShaderProgram p,String name,float x,float y){GlUniform u=p.getUniform(name);if(u!=null)u.set(x,y);}
 static void set(ShaderProgram p,String name,float x,float y,float z){GlUniform u=p.getUniform(name);if(u!=null)u.set(x,y,z);}
 static void sprite(ShaderProgram p,String name,Sprite s){GlUniform u=p.getUniform(name);if(u!=null)u.set(s.getMinU(),s.getMinV(),s.getMaxU(),s.getMaxV());}
 public static void begin(RenderLayer layer,double x,double y,double z){
  scoped=false;var c=MinecraftClient.getInstance();if(c.player==null||!(c.player.getVehicle() instanceof MechEntity m)||!c.options.getPerspective().isFirstPerson()||SystemsClient257.view(m,c.player)!=0)return;
  if(layer!=RenderLayer.getTranslucent()&&layer!=RenderLayer.getSolid())return;
  ShaderProgram p=layer==RenderLayer.getTranslucent()?translucent:solid;if(p==null)return;
  var n=m.oxygenView256();int[] floods=n.getIntArray("Floods259"),seals=n.getIntArray("Seals259");
  if(floods.length<15||seals.length<15)return;int bits=0;
  for(int i=0;i<15;i++)if(floods[i]<70&&seals[i]>=50&&(i!=10||n.getInt("AirlockDoor257")==0))bits|=1<<i;
  double[] cabin=Cabin254.pos(m,c.player);if(cabin!=null&&AccessRules267.exterior(cabin[0],cabin[1]))bits=0;
  float t=c.getTickDelta(),yaw=MathHelper.lerpAngleDegrees(t,m.prevYaw,m.getYaw());Vec3d a=m.getLerpedPos(t);
  double angle=Math.toRadians(yaw-180);
  set(p,"HullOrigin",(float)(a.x-x),(float)(a.y-y),(float)(a.z-z));set(p,"HullRotation",(float)Math.cos(angle),(float)Math.sin(angle));
  set(p,"DryBits",layer==RenderLayer.getTranslucent()?bits:0);
  set(p,"LampBits",n.getBoolean("CabinPowered268")?n.getInt("Lights259"):0);
  set(p,"SearchOn",n.getBoolean("Lights257")&&m.energyView()>0?1:0);
  float aim=n.getFloat("LightYaw257");set(p,"SearchDir",(float)Math.sin(aim),(float)-Math.cos(aim));
  if(layer==RenderLayer.getTranslucent()){
   var atlas=c.getSpriteAtlas(SpriteAtlasTexture.BLOCK_ATLAS_TEXTURE);
   sprite(p,"WaterStill",atlas.apply(new Identifier("minecraft","block/water_still")));
   sprite(p,"WaterFlow",atlas.apply(new Identifier("minecraft","block/water_flow")));
   sprite(p,"WaterOverlay",atlas.apply(new Identifier("minecraft","block/water_overlay")));
  }scoped=true;
 }
 public static void end(){scoped=false;}
 public static ShaderProgram program(boolean water){return scoped?(water?translucent:solid):null;}
}
