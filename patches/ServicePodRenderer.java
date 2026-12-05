package dev.arachnid;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.render.entity.*;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.Identifier;
public final class ServicePodRenderer extends EntityRenderer<ServicePod>{
 private static final Identifier WHITE=new Identifier("arachnid_companion","textures/white.png");
 public ServicePodRenderer(EntityRendererFactory.Context ctx){super(ctx);shadowRadius=.8f;}
 @Override public Identifier getTexture(ServicePod p){return WHITE;}
 @Override public void render(ServicePod p,float yaw,float delta,MatrixStack m,VertexConsumerProvider consumers,int light){
  m.push();if(p.kind()!=ServicePod.CARRIER)m.scale(.26f,.26f,.26f);OrbitalPodRenderer.render(m,consumers,light,WHITE,p.opening()/40f);m.pop();super.render(p,yaw,delta,m,consumers,light);
 }
}
