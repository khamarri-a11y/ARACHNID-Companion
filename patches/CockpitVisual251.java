package dev.arachnid;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.font.TextRenderer;
import net.minecraft.client.render.VertexConsumer;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.math.RotationAxis;

/** Labelled, raised console keys. Geometry and clickable regions share CockpitLayout251. */
final class CockpitVisual251 {
 static int hover(MechEntity m){var c=MinecraftClient.getInstance();return c.player==null?-1:CockpitControls251.hit(m,c.player.getEyePos(),c.player.getRotationVec(1));}
 static boolean live(){return CombatHud.valid()&&CombatHud.b("mounted")&&CombatHud.n("seat")==0;}
 static int arm(){return live()&&CombatHud.data.contains("cockpitArm251")?CombatHud.n("cockpitArm251"):-1;}
 static boolean active(MechEntity m,int i){if(!live())return false;return switch(i){
  case 0,1,2,3,4,5->CombatHud.n("cockpitSelection251")==i;
  case 6->arm()>=0;case 7->arm()==6;case 8->arm()==7;
  case 9->CombatHud.at("reload",0)>0||CombatHud.at("reload",1)>0||CombatHud.at("reload",2)>0;
  case 12->CombatHud.n("mode")!=0;case 13->CombatHud.b("cockpitEco251");case 14->CombatHud.b("cockpitCounter251");
  case 15->CombatHud.b("anchored");case 16->m.motionView250().getBoolean("Crouch");case 17->m.motionView250().getBoolean("Lock");
  case 26->CombatHud.b("cockpitAuto251")||CombatHud.b("cockpitAutoRunning251");case 29->CombatHud.b("cockpitEject251");case 35->CombatHud.b("maintenance");default->false;};}
 static void render(MechEntity mech,MatrixStack m,VertexConsumerProvider consumers,net.minecraft.util.Identifier tex,int light){
  VertexConsumer b=consumers.getBuffer(net.minecraft.client.render.RenderLayer.getEntitySolid(tex));int hit=hover(mech);
  for(int i=0;i<CockpitLayout251.COUNT;i++){
   float x=(float)CockpitLayout251.x(i),z=(float)CockpitLayout251.z(i),dx=(float)CockpitLayout251.DX,dz=(float)CockpitLayout251.DZ;
   int color=active(mech,i)?0x9ddf84:CockpitLayout251.COLOR[i];
   WalkerClient.box(m,b,light,0x303b31,x-dx*.47f,1.727f,z-dz*.46f,x+dx*.47f,1.753f,z+dz*.46f);
   WalkerClient.box(m,b,hit==i?0xf000f0:light,hit==i?0xf7df9c:color,x-dx*.43f,1.752f,z-dz*.39f,x+dx*.43f,1.777f,z+dz*.39f);
   if(active(mech,i))WalkerClient.box(m,b,0xf000f0,i==6||i==29?0xef7555:0x82e6a1,x-dx*.37f,1.778f,z+dz*.27f,x+dx*.37f,1.783f,z+dz*.33f);
  }
  TextRenderer tr=MinecraftClient.getInstance().textRenderer;
  for(int i=0;i<CockpitLayout251.COUNT;i++){
   String label=CockpitLayout251.LABEL[i];int width=tr.getWidth(label);float sc=Math.min(.0065f,.145f/Math.max(1,width));
   m.push();m.translate(CockpitLayout251.x(i),1.784,CockpitLayout251.z(i));m.multiply(RotationAxis.POSITIVE_X.rotationDegrees(90));m.scale(sc,sc,sc);
   tr.draw(label,-width/2f,-4,0xff18201b,false,m.peek().getPositionMatrix(),consumers,TextRenderer.TextLayerType.NORMAL,0,0xf000f0);m.pop();
  }
 }
 static void hud(net.minecraft.client.gui.DrawContext d,float delta){
  var c=MinecraftClient.getInstance();if(c.player==null||c.options.hudHidden||c.currentScreen!=null||!c.options.getPerspective().isFirstPerson()||!(c.player.getVehicle() instanceof MechEntity m)||m.getFirstPassenger()!=c.player)return;
  int i=hover(m),x=c.getWindow().getScaledWidth()/2,y=c.getWindow().getScaledHeight()/2;
  if(i>=0){String label="Right-click: "+CockpitLayout251.LABEL[i];int w=c.textRenderer.getWidth(label);d.fill(x-w/2-4,y+31,x+w/2+4,y+45,0xa51b281c);d.drawCenteredTextWithShadow(c.textRenderer,label,x,y+34,0xffd8edba);}
  else if(live()){String label=CombatHud.b("cockpitAuto251")?"Aim at ground · right-click to set route":arm()>=0?"ARMED · left-click to fire":"SAFE · use cockpit ARM";d.drawCenteredTextWithShadow(c.textRenderer,label,x,y+35,arm()>=0?0xffffbb7e:0xffc8dfa0);}
 }
}
