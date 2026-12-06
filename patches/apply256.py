from pathlib import Path
import shutil,json
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
for name in ('OxygenRules256.java','LifeSupport256.java'):
 shutil.copyfile('../patches/'+name,root/name)
edit('PilotMod.java','public static final Block GARAGE=','public static final Item OXYGEN256=item("oxygen_canister",new Item(new Item.Settings().maxCount(16)));\n public static final Block GARAGE=')
edit('MechEntity.java','final PoweredWorkshop255 workshop255=new PoweredWorkshop255(this);','final PoweredWorkshop255 workshop255=new PoweredWorkshop255(this);final LifeSupport256 life256=new LifeSupport256(this);')
edit('MechEntity.java','private static final TrackedData<NbtCompound> CABIN254=','private static final TrackedData<NbtCompound> OXYGEN256=DataTracker.registerData(MechEntity.class,TrackedDataHandlerRegistry.NBT_COMPOUND);NbtCompound oxygenView256(){return dataTracker.get(OXYGEN256);}void oxygenView256(NbtCompound n){dataTracker.set(OXYGEN256,n);}\n private static final TrackedData<NbtCompound> CABIN254=')
edit('MechEntity.java','dataTracker.startTracking(CABIN254,new NbtCompound());','dataTracker.startTracking(OXYGEN256,new NbtCompound());dataTracker.startTracking(CABIN254,new NbtCompound());')
edit('MechEntity.java','workshop255.tick(w);','workshop255.tick(w);life256.tick();')
edit('MechEntity.java','workshop255.write(n);','workshop255.write(n);life256.write(n);')
edit('MechEntity.java','workshop255.read(n);','workshop255.read(n);life256.read(n);')
# Use an explicit downward ballast force in water. Retain vanilla land travel and all existing movement gates.
edit('MechEntity.java','@Override public boolean shouldDismountUnderwater(){return false;}','''@Override public boolean shouldDismountUnderwater(){return false;}
 @Override public boolean canBreatheInWater(){return true;}
 @Override public boolean isPushedByFluids(){return false;}
 @Override public void travel(Vec3d movement){
  if(!isTouchingWater()||OrbitalDrop.active(this)){super.travel(movement);return;}
  if(isLogicalSideForUpdatingMovement()){
   boolean stopped=getWorld().isClient?(stateView()&1)!=0:blocked();
   if(stopped)setVelocity(0,getVelocity().y,0);
   else updateVelocity(getMovementSpeed()*.75f,new Vec3d(movement.x,0,movement.z));
   Vec3d v=getVelocity();setVelocity(v.x,Math.max(-.30,Math.min(-.06,v.y-.06)),v.z);
   move(MovementType.SELF,getVelocity());
   v=getVelocity();setVelocity(v.x*.72,isOnGround()?0:v.y*.82,v.z*.72);
  }
 }
 ''')
# Use the same terrain contacts on the seabed; raycasts already ignore fluid.
edit('WalkerMotion250.java','&&mech.isOnGround()&&!mech.isTouchingWater()','&&mech.isOnGround()')
edit('WalkerMotion250.java','||OrbitalDrop.active(mech)||mech.isTouchingWater())','||OrbitalDrop.active(mech))')
edit('ControlPanelServer.java','if(Workshop250.execute(p,a,k)||','if(LifeSupport256.execute(p,a,k)||Workshop250.execute(p,a,k)||')
edit('ControlPanelServer.java','Workshop250.snapshot(p,n);','LifeSupport256.snapshot(p,n);Workshop250.snapshot(p,n);')
edit('ControlPanelScreen.java','if(tab==0&&mounted()){e.add(entry("Emergency eject"','''if(tab==1&&mounted()){e.add(entry(()->"Oxygen "+n("air256")+"/1200"+(b("wet256")?(b("life256")?" SEALED":" OFFLINE"):" SURFACE"),"diagnostics","",this::mounted));e.add(entry(()->"Surface compressor: "+on(b("compressor256")),"v256_compressor","",this::engineer));e.add(entry("Load oxygen canister (+300)","v256_refill","",this::engineer));}
 if(tab==0&&mounted()){e.add(entry("Emergency eject"''')
# Dedicated HUD on all onboard positions, including walking crew.
edit('CabinClient254.java','d.drawCenteredTextWithShadow(c.textRenderer,s,x,y,0xffd4e4c7);','''d.drawCenteredTextWithShadow(c.textRenderer,s,x,y,0xffd4e4c7);
   var o=m.oxygenView256();if(o.contains("Air")){int air=o.getInt("Air"),crew=Math.max(1,o.getInt("Crew"));boolean wet=o.getBoolean("Wet"),on=o.getBoolean("Online");
    int time=air/(crew*Math.max(1,o.getInt("Leak")));String label="O2 "+air+"/1200 | "+(wet?(on?String.format(java.util.Locale.ROOT,"%d:%02d remaining",time/60,time%60):"LIFE SUPPORT OFFLINE"):(o.getBoolean("Compressor")?"SURFACE / COMPRESSOR":"SURFACE"));
    d.drawCenteredTextWithShadow(c.textRenderer,label,x,y-25,wet&&(!on||air<120)?0xffff795d:0xffa2dcdf);
   }''')
# Engine room visible oxygen bank. Keep floor plan intact; pipes and tanks mounted on reactor-side wall.
edit('CabinVisual254.java','// Separate living compartment:','''for(int tank=0;tank<3;tank++){double z=1.42+tank*.26;box(m,b,l,0x536f7a,-1.31,2.40,z,-1.22,2.75,z+.21);box(m,b,0xf000f0,p.oxygenView256().getInt("Air")>120?0x8cd5d1:0xe59b63,-1.215,2.60,z+.05,-1.205,2.66,z+.16);}
  // Separate living compartment:''')
# Vanilla recipe and generated item icon; no separate resource pack.
res=Path('src/main/resources')
(res/'data/arachnid_pilot/recipes/oxygen_canister.json').write_text(json.dumps({"type":"minecraft:crafting_shapeless","ingredients":[{"item":"minecraft:iron_ingot"}]*4+[{"item":"minecraft:copper_ingot"},{"item":"minecraft:glass_bottle"}],"result":{"item":"arachnid_pilot:oxygen_canister","count":1}},indent=2))
(res/'assets/arachnid_pilot/models/item/oxygen_canister.json').write_text(json.dumps({"parent":"minecraft:item/generated","textures":{"layer0":"minecraft:item/honey_bottle"}},indent=2))
p=res/'assets/arachnid_pilot/lang/en_us.json';j=json.loads(p.read_text());j['item.arachnid_pilot.oxygen_canister']='Compressed Oxygen Canister';p.write_text(json.dumps(j,indent=2))
for p in (Path('build.gradle'),res/'fabric.mod.json'):
 p.write_text(p.read_text().replace('2.5.5-preview','2.5.6-preview'))
print('V2.5.6 seabed travel and finite shared oxygen life support integrated.')
