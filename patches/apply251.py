from pathlib import Path
import shutil
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
    p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
for name in ('CockpitLayout251.java','CockpitControls251.java','CockpitVisual251.java'):
    shutil.copyfile('../patches/'+name,root/name)
# Route identical client/server hit tests through existing server-authoritative actions.
edit('WalkerSystems.java','if(!Rules250.input(action,b.isReadable()))return;','if(!CockpitLayout251.validInput(action,b.isReadable()))return;')
p=root/'WalkerSystems.java';s=p.read_text();a=s.index('   if(m.getControllingPassenger()!=p)return;');b=s.index('  });});',a)
s=s[:a]+'''   if(!CockpitControls251.driver(m,p))return;
   if(action==2){CockpitControls251.fire(m,p);return;}
   if(action==3){CockpitControls251.autoAim(m,p);return;}
   int control=CockpitControls251.hit(m,p.getEyePos(),p.getRotationVec(1));
   CockpitControls251.act(m,p,control);
'''+s[b:]
s=s.replace('ServerTickEvents.END_SERVER_TICK.register(server->{if(server.getTicks()%20!=0)return;','ServerTickEvents.END_SERVER_TICK.register(server->{CockpitControls251.tick(server);if(server.getTicks()%20!=0)return;',1)
p.write_text(s)
edit('ControlPanelServer.java','static void send(ServerPlayerEntity p,boolean open,String note){','''static void openCockpit251(ServerPlayerEntity p,int tab,boolean hud){if(!eligible(p))return;PilotAbilities.endCamera(p);SESSION.put(p,p.getServer().getTicks());send(p,true,"",tab,hud);}
 static void send(ServerPlayerEntity p,boolean open,String note){send(p,open,note,0,false);}
 static void send(ServerPlayerEntity p,boolean open,String note,int tab,boolean hud){''')
edit('ControlPanelServer.java','NbtCompound n=new NbtCompound();MechEntity m=resolve(p);','NbtCompound n=new NbtCompound();if(open){n.putInt("cockpitTab251",tab);n.putBoolean("cockpitHud251",hud);}MechEntity m=resolve(p);')
edit('ControlPanelScreen.java','this.state=state;}','this.state=state;this.tab=Math.max(0,Math.min(tabs().length-1,state.getInt("cockpitTab251")));}')
edit('ControlPanelScreen.java','if(open)client.setScreen(new ControlPanelScreen(n));','if(open){ControlPanelScreen screen=new ControlPanelScreen(n);client.setScreen(n.getBoolean("cockpitHud251")?new CombatHud.Settings(screen):screen);}')
# Use the same telemetry for button lights and the gunner / main weapon HUD.
edit('CombatHudData.java','if(m==null)return n;','if(m==null)return n;CockpitControls251.snapshot(m,p,n);')
edit('CombatHudData.java','n.putInt("weapon",mounted&&seat>=0?6:s.selection);','int armed=CockpitControls251.armed(m,p);n.putInt("weapon",mounted&&seat>=0?6:armed>=0?armed:s.selection);')
# Preserve the passenger input path. Pilot mouse firing is explicitly armed.
p=root/'WalkerClient.java';s=p.read_text();a=s.index(' public static boolean input(int action)');b=s.index(' static void box(',a)
s=s[:a]+''' private static boolean useLatched251;
 public static boolean input(int action){
  var c=MinecraftClient.getInstance();
  if(c.player==null||c.currentScreen!=null||!(c.player.getVehicle() instanceof MechEntity m)||!ClientPlayNetworking.canSend(WalkerSystems.INPUT))return false;
  boolean pilot=m.getFirstPassenger()==c.player;
  if(action==0){
   if(!pilot){if(PassengerTurrets.slot(m,c.player)<0)return false;}
   else{if(CockpitVisual251.arm()<0)return false;if(CockpitVisual251.hover(m)>=0||c.player.getPitch()>55)return true;action=2;}
  }else if(action==1){
   if(!pilot||!c.options.getPerspective().isFirstPerson())return false;
   if(CockpitVisual251.hover(m)<0){if(!CockpitVisual251.live()||!CombatHud.b("cockpitAuto251"))return false;action=3;}
   if(useLatched251)return true;useLatched251=true;
  }else return false;
  var packet=PacketByteBufs.create();packet.writeByte(action);ClientPlayNetworking.send(WalkerSystems.INPUT,packet);return true;
 }
'''+s[b:]
s=s.replace('public static void register(){WorldRenderEvents.LAST.register','public static void register(){net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents.END_CLIENT_TICK.register(c->{if(!c.options.useKey.isPressed()||c.player==null||c.currentScreen!=null)useLatched251=false;});net.fabricmc.fabric.api.client.rendering.v1.HudRenderCallback.EVENT.register(CockpitVisual251::hud);WorldRenderEvents.LAST.register',1)
s=s.replace('box(m,b,light,metal,-.45f,1.52f,-1.96f,.45f,1.72f,-1.61f);','box(m,b,light,metal,-.60f,1.52f,-2.07f,.60f,1.72f,-1.30f);')
s=s.replace('box(m,b,light,edge,-.44f,1.72f,-1.96f,.44f,1.74f,-1.61f);','box(m,b,light,edge,-.59f,1.72f,-2.06f,.59f,1.74f,-1.30f);')
a=s.index('  for(int i=0;i<3;i++){float x=-.28f');b=s.index('  for(int s:new int[]{-1,1})',a)
s=s[:a]+s[b:]
s=s.replace('float x=s*.46f;','float x=s*.63f;',1)
s=s.replace('WalkerVisual250.cockpit(p,m,b,light);','WalkerVisual250.cockpit(p,m,b,light);CockpitVisual251.render(p,m,consumers,tex,light);',1)
# Renderer should reacquire the solid consumer before drawing geometry after glyph rendering.
p.write_text(s)
# Move existing monitors and joystick away from the control plane, retaining actual telemetry.
p=root/'WalkerVisual250.java';s=p.read_text();a=s.index('  for(int i=0;i<10;i++)');b=s.index('  var c=MinecraftClient.getInstance();',a)
s=s[:a]+'''  for(int i=0;i<10;i++){int color=i<ratio*10?col:0x34483a;box(m,b,0xf000f0,color,-.41f+i*.025f,1.84f,-2.021f,-.39f+i*.025f,1.89f,-2.009f);}
  for(int i=0;i<3;i++){int ammo=live?CombatHud.at("loaded",i):0;for(int j=0;j<4;j++)box(m,b,0xf000f0,j<ammo?0x92cddd:0x3d4d49,.16f+j*.052f,1.82f+i*.039f,-2.021f,.20f+j*.052f,1.85f+i*.039f,-2.009f);}
'''+s[b:];s=s.replace('m.translate(0,1.70,-1.48)','m.translate(0,1.50,-1.24)',1);p.write_text(s)
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
    p.write_text(p.read_text().replace('2.5.0-preview','2.5.1-preview'))
print('36 physical cockpit buttons, shared hit testing, menu routing and armed controls integrated.')
