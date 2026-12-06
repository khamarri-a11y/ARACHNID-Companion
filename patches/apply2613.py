from pathlib import Path
import re,json,struct,zlib
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
# Genuine registered armour items, same protection as leather, no vanilla
# armour texture replacement. The material name is a unique vanilla atlas key.
(root/'PilotGear2613.java').write_text('''package dev.arachnid;
import net.minecraft.item.*;
import net.minecraft.recipe.Ingredient;
import net.minecraft.sound.*;
import net.minecraft.entity.EquipmentSlot;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
final class PilotGear2613 {
 static final ArmorMaterial MATERIAL=new ArmorMaterial(){
  public int getDurability(ArmorItem.Type t){return ArmorMaterials.LEATHER.getDurability(t);}
  public int getProtection(ArmorItem.Type t){return ArmorMaterials.LEATHER.getProtection(t);}
  public int getEnchantability(){return 15;}
  public SoundEvent getEquipSound(){return SoundEvents.ITEM_ARMOR_EQUIP_LEATHER;}
  public Ingredient getRepairIngredient(){return Ingredient.ofItems(Items.LEATHER);}
  public String getName(){return "arachnid_pilot_suit";}
  public float getToughness(){return 0;}
  public float getKnockbackResistance(){return 0;}
 };
 static final Item HELMET=armor("pilot_helmet",ArmorItem.Type.HELMET),CHEST=armor("pilot_jacket",ArmorItem.Type.CHESTPLATE),LEGS=armor("pilot_trousers",ArmorItem.Type.LEGGINGS),BOOTS=armor("pilot_boots",ArmorItem.Type.BOOTS);
 private static Item armor(String id,ArmorItem.Type t){return PilotMod.item(id,new ArmorItem(MATERIAL,t,new Item.Settings()));}
 static void register(){}
 static boolean goggles(ServerPlayerEntity p){return p.getEquippedStack(EquipmentSlot.HEAD).isOf(HELMET)||PilotAbilities.has(p,PilotAbilities.GOGGLES);}
 static boolean stock(MechEntity m,MechLedger.Entry e){
  if(e.pilotData.getBoolean("PilotSuit2613"))return false;
  int[] free=new int[4];int n=0;for(int i=0;i<Math.min(27,m.cargo.size())&&n<4;i++)if(m.cargo.getStack(i).isEmpty())free[n++]=i;
  if(n<4)return false;
  Item[] items={HELMET,CHEST,LEGS,BOOTS};for(int i=0;i<4;i++)m.cargo.setStack(free[i],new ItemStack(items[i]));
  return true;
 }
 static void tick(MechEntity m,ServerWorld w){
  if(m.age%20!=0||m.owner==null||!Authority268.live(m)||OrbitalDrop.active(m))return;
  var ledger=MechLedger.get(w.getServer());var e=ledger.entry(m.owner);
  if(stock(m,e)){e.pilotData.putBoolean("PilotSuit2613",true);ledger.markDirty();OrbitalDrop.notify(m,w,"Pilot suit delivered to your mech cargo locker.");}
 }
}''')
edit('PilotMod.java','@Override public void onInitialize(){','@Override public void onInitialize(){PilotGear2613.register();')
# New pilots retain key and tools, not loose goggles or vanilla armour.
edit('PilotMod.java','Items.LEATHER_HELMET,Items.LEATHER_CHESTPLATE,Items.LEATHER_LEGGINGS,Items.LEATHER_BOOTS,PilotAbilities.GOGGLES,PilotAbilities.SIDEARM,Expansion.BATTERY','PilotAbilities.SIDEARM,Expansion.BATTERY')
edit('PilotMod.java','new Item[]{PilotAbilities.GOGGLES,PilotAbilities.SIDEARM,Expansion.BATTERY}','new Item[]{PilotAbilities.SIDEARM,Expansion.BATTERY}')
# Supply new chassis before serializing, and provide an idempotent migration
# for live or stored existing walkers. Full cargo defers the grant.
edit('PilotMod.java','m.secure();NbtCompound starter=new NbtCompound();m.writeNbt(starter);','m.secure();boolean suit=PilotGear2613.stock(m,e);NbtCompound starter=new NbtCompound();m.writeNbt(starter);if(suit)e.pilotData.putBoolean("PilotSuit2613",true);')
edit('MechEntity.java','HullProxy268.update(this,w);','HullProxy268.update(this,w);PilotGear2613.tick(this,w);')
# Integrated helmet supplies the existing optional night-vision function.
p=root/'PilotAbilities.java';s=p.read_text();assert 'has(p,GOGGLES)' in s;s=s.replace('has(p,GOGGLES)','PilotGear2613.goggles(p)');p.write_text(s)
# Terrain-adaptive landing. Inspect terrain surface heights below six feet,
# choose a stable support polygon and test actual hull/keel clearances. No
# block removal, terrain flattening or unsafe landing over lava.
p=root/'OrbitalDrop.java';s=p.read_text()
a=s.index(' private static boolean solidFloor(');b=s.index(' private static void launch(',a)
s=s[:a]+''' static final double LANDING_SPREAD=2.5;
 static boolean safeFoot(ServerWorld w,BlockPos b){return w.isChunkLoaded(b)&&w.getFluidState(b).isEmpty()&&w.getFluidState(b.down()).isEmpty()&&w.getBlockState(b.down()).isSolidBlock(w,b.down());}
 static Site terrainSite(ServerWorld w,MechEntity m,int x,int z,float yaw,double nearY){
  Vec3d horizontal=new Vec3d(x+.5,0,z+.5);
  if(!loaded(w,new Box(x-8,w.getBottomY(),z-8,x+9,w.getTopY(),z+9)))return null;
  double[] heights=new double[6];java.util.Arrays.fill(heights,Double.NaN);
  for(int i=0;i<6;i++)if(HullPhysics268.intact(m,i)){
   Vec3d f=HullPhysics268.foot(m,horizontal,yaw,i);int fx=MathHelper.floor(f.x),fz=MathHelper.floor(f.z);
   int y=w.getTopY(net.minecraft.world.Heightmap.Type.MOTION_BLOCKING_NO_LEAVES,fx,fz);
   if(safeFoot(w,new BlockPos(fx,y,fz)))heights[i]=y;
  }
  // Use the highest valid support plane, but require every intact foot's
  // surface within reach; isolated spikes and unsupported cliff edges fail.
  double floor=landingFloor(heights);
  if(!Double.isFinite(floor)||Math.abs(floor-nearY)>32)return null;
  int mid=w.getTopY(net.minecraft.world.Heightmap.Type.MOTION_BLOCKING_NO_LEAVES,x,z);
  if(!safeFoot(w,new BlockPos(x,mid,z))||mid>floor+.01||floor-mid>1.6)return null;
  Vec3d v=new Vec3d(x+.5,floor,z+.5);
  double h=Math.min(64,w.getTopY()-14-floor);
  if(h<20||floor<w.getBottomY()+1)return null;
  if(!HullPhysics268.clear(m,v,yaw)||!Double.isFinite(HullPhysics268.support(m,v,yaw)))return null;
  // The lower 1.5 blocks may contain harmless uneven ground below the shell.
  // Check the entire actual hull/leg footprint above that zone.
  Box column=new Box(v.x-8,v.y+1.5,v.z-8,v.x+8,v.y+h+12,v.z+8);
  if(!Repair263.safeBox(m,column))return null;
  if(!w.getOtherEntities(m,new Box(v.x-8,v.y,v.z-8,v.x+8,v.y+12,v.z+8),e->e instanceof LivingEntity&&e.isAlive()).isEmpty())return null;
  return new Site(v,h);
 }
 static double landingFloor(double[] h){
  if(h.length!=6)return Double.NaN;
  double best=Double.NaN;
  for(double candidate:h){
   if(!Double.isFinite(candidate))continue;
   int mask=0;boolean valid=true;
   for(int i=0;i<6;i++)if(Double.isFinite(h[i])){
    if(h[i]>candidate+PhysicsRules268.COMPRESSION||h[i]<candidate-PhysicsRules268.REACH){valid=false;break;}
    if(h[i]>=candidate)mask|=1<<i;
   }
   if(valid&&PhysicsRules268.supportsMask(mask)&&(!Double.isFinite(best)||candidate>best))best=candidate;
  }
  return best;
 }
 private static Site site(ServerPlayerEntity p,MechEntity m){
  ServerWorld w=p.getServerWorld();NbtCompound d=PilotAbilities.data(p);
  if(d.contains("landing249")&&d.getString("landingDim249").equals(w.getRegistryKey().getValue().toString())){
   BlockPos b=BlockPos.fromLong(d.getLong("landing249"));Site s=p.squaredDistanceTo(b.getX()+.5,b.getY(),b.getZ()+.5)<=4096?terrainSite(w,m,b.getX(),b.getZ(),p.getYaw(),p.getY()):null;
   if(s!=null)return s;
   d.remove("landing249");d.remove("landingDim249");PilotAbilities.dirty(p);
   PilotMod.say(p,"Beacon unsuitable; searching for a nearby stable landing.");
  }
  for(int radius:new int[]{12,16,20,24,30,36,44,52})for(int a=0;a<16;a++){
   double angle=Math.toRadians(p.getYaw()+a*22.5);
   int x=MathHelper.floor(p.getX()-Math.sin(angle)*radius),z=MathHelper.floor(p.getZ()+Math.cos(angle)*radius);
   Site s=terrainSite(w,m,x,z,p.getYaw(),p.getY());if(s!=null)return s;
  }
  return null;
 }
 '''+s[b:]
# During the descent retain exact shell/foot checks rather than demanding
# the space under the pod be level. Keep the old obstruction recovery.
a=s.index('Vec3d next=m.getPos().add(0,-step,0);');b=s.index('if(++m.orbitBlocked',a)
s=s[:a]+'''Vec3d next=m.getPos().add(0,-step,0);Box envelope=new Box(next.x-8,next.y+1.5,next.z-8,next.x+8,next.y+12,next.z+8);
   if(!loaded(w,envelope)){m.sync();return true;}
   if(!Repair263.safeBox(m,envelope)||!HullPhysics268.clear(m,next,m.getYaw())||(gap<=step+.001&&!Double.isFinite(HullPhysics268.support(m,next,m.getYaw())))||!w.getOtherEntities(m,envelope.expand(0,1.5,0),a->a instanceof LivingEntity&&a.isAlive()).isEmpty()){
    '''+s[b:]
s=s.replace('No safe open-sky 11x11 landing zone nearby. Move outside.','No stable open-sky landing found. Try a nearby clearing or less steep slope.').replace('No safe open-sky 8x8 landing zone nearby. Move outside.','No stable open-sky landing found. Try a nearby clearing or less steep slope.')
# Add migration to delivery; commit the grant only after spawn succeeds.
s=s.replace('boolean first=e.pilotData.getBoolean("FirstOrbital2611");','boolean first=e.pilotData.getBoolean("FirstOrbital2611");',1)
a=s.index(' private static void deliverStored(');b=s.index(' static final double LANDING_SPREAD',a) if s.index(' static final double LANDING_SPREAD')>a else len(s)
part=s[a:b];old='if(!p.getServerWorld().spawnEntity(m))return;e.id=m.getUuid();'
assert old in part
part=part.replace(old,'boolean suit=PilotGear2613.stock(m,e);if(!p.getServerWorld().spawnEntity(m))return;if(suit)e.pilotData.putBoolean("PilotSuit2613",true);e.id=m.getUuid();',1)
s=s[:a]+part+s[b:];p.write_text(s)
# Real-world smoke checks for non-flat terrain and one-time cargo.
edit('PhysicsSmoke268.java','check(Math.abs(HullPhysics268.support(m,m.getPos(),180)-100)<.01,"six feet on support");','''check(Math.abs(HullPhysics268.support(m,m.getPos(),180)-100)<.01,"six feet on support");
  check(Double.isFinite(OrbitalDrop.landingFloor(new double[]{100,101,100,101,100,101})),"stepped terrain accepted");
  check(!Double.isFinite(OrbitalDrop.landingFloor(new double[]{100,103,100,103,100,103})),"steep unsupported terrain rejected");
  check(!Double.isFinite(OrbitalDrop.landingFloor(new double[]{100,Double.NaN,100,Double.NaN,100,Double.NaN})),"one-sided landing rejected");
  var kitLedger=MechLedger.get(server);var kitEntry=kitLedger.entry(m.owner);
  check(PilotGear2613.stock(m,kitEntry),"pilot armour stocked");
  check(m.cargo.getStack(0).isOf(PilotGear2613.HELMET)&&m.cargo.getStack(3).isOf(PilotGear2613.BOOTS),"four genuine armour items in cargo");
  kitEntry.pilotData.putBoolean("PilotSuit2613",true);
  check(!PilotGear2613.stock(m,kitEntry),"no duplicated pilot suit");''')
# Pixel art textures for every custom item (no vanilla item aliases). Standard
# library PNG writer, deterministic assets, no external image dependencies.
assets=Path('src/main/resources/assets/arachnid_pilot')
tex=assets/'textures/item';tex.mkdir(parents=True,exist_ok=True)
palette={'k':(27,33,38,255),'d':(57,67,73,255),'s':(105,120,126,255),'h':(180,194,192,255),'g':(79,109,85,255),'b':(213,167,77,255),'c':(77,205,224,255),'r':(211,74,62,255),'o':(239,127,53,255),'w':(230,237,229,255),'v':(150,111,218,255),'t':(0,0,0,0)}
def png(path,pixels):
 h=len(pixels);w=len(pixels[0]);assert all(len(r)==w for r in pixels)
 def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
 raw=b''.join(b'\0'+b''.join(bytes(palette[c]) for c in row) for row in pixels)
 path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
def canvas(w=16,h=16):return [['t']*w for _ in range(h)]
def box(p,x,y,X,Y,c):
 for j in range(y,Y+1):
  for i in range(x,X+1):p[j][i]=c
def panel(p,x,y,X,Y,c):
 box(p,x,y,X,Y,'k');box(p,x+1,y+1,X-1,Y-1,c);box(p,x+1,y+1,X-1,y+1,'h')
def sprite(name):
 p=canvas()
 if name in ('shell','he_shell','incendiary_shell','artillery_shell','precision_shell','missile'):
  accent={'shell':'b','he_shell':'r','incendiary_shell':'o','artillery_shell':'g','precision_shell':'c','missile':'w'}[name]
  width=4 if name=='artillery_shell' else 3
  box(p,7,1,8,2,'k');box(p,6,3,9,4,accent);panel(p,8-width,5,7+width,13,'s');box(p,8-width,7,7+width,8,accent);box(p,8-width,13,7+width,14,'b')
  if name=='missile':box(p,2,11,5,13,'r');box(p,10,11,13,13,'r')
 elif name=='round_bundle':
  for x in (3,7,11):panel(p,x,3,x+2,12,'b');box(p,x,2,x+2,3,'h')
  box(p,2,7,14,9,'d')
 elif name in ('repair_kit','advanced_repair_kit','medical_kit','engineering_toolkit'):
  panel(p,1,4,14,13,'w' if name=='medical_kit' else 'd');panel(p,5,1,10,4,'s')
  a='r' if name=='medical_kit' else 'c' if name=='advanced_repair_kit' else 'b'
  box(p,7,6,8,11,a);box(p,5,8,10,9,a);box(p,3,11,4,12,'h');box(p,11,11,12,12,'h')
 elif name in ('pilot_helmet','engineering_goggles'):
  if name=='pilot_helmet':panel(p,3,2,12,13,'g');box(p,5,2,10,3,'s')
  box(p,1,6,14,10,'k');box(p,3,7,6,9,'c');box(p,9,7,12,9,'c');box(p,3,7,4,7,'w');box(p,9,7,10,7,'w')
 elif name in ('pilot_jacket','pilot_exoskeleton'):
  panel(p,4,2,11,13,'g' if name=='pilot_jacket' else 's');panel(p,1,4,4,11,'d');panel(p,11,4,14,11,'d');box(p,5,5,6,10,'k');box(p,9,5,10,10,'k');box(p,6,7,9,9,'c');box(p,4,12,11,12,'b')
 elif name=='pilot_trousers':
  panel(p,3,2,12,7,'g');panel(p,3,7,7,14,'d');panel(p,8,7,12,14,'d');box(p,4,9,6,11,'s');box(p,9,9,11,11,'s');box(p,3,3,12,3,'b')
 elif name=='pilot_boots':
  for x in (2,9):panel(p,x,4,x+4,12,'d');box(p,x-1,12,x+4,14,'k');box(p,x,8,x+4,8,'s')
 elif name=='pilot_sidearm':
  panel(p,2,3,14,6,'s');panel(p,5,6,9,13,'d');box(p,10,4,13,4,'c')
 elif name=='access_key':
  panel(p,1,3,8,10,'b');box(p,3,5,5,7,'k');box(p,7,6,14,8,'b');box(p,12,8,13,10,'b')
 elif name=='pilot_parachute':
  panel(p,1,2,14,7,'r');box(p,7,7,8,13,'w');box(p,3,7,3,10,'w');box(p,12,7,12,10,'w');panel(p,5,11,10,14,'d')
 elif name=='maintenance_drone':
  panel(p,4,4,11,11,'s');box(p,6,6,9,9,'c');box(p,1,7,4,8,'d');box(p,11,7,14,8,'d');box(p,7,1,8,4,'d');box(p,7,11,8,14,'d')
 elif name=='replacement_frame':
  panel(p,2,1,13,14,'s');box(p,5,4,10,11,'t');box(p,7,4,8,11,'s')
 elif name in ('pilot_battery','oxygen_canister','deployment_capsule'):
  panel(p,4,2,11,14,'s');box(p,6,1,9,3,'d');box(p,6,5,9,10,{'pilot_battery':'g','oxygen_canister':'c','deployment_capsule':'b'}[name]);box(p,5,12,10,12,'k')
 else:
  panel(p,2,3,13,12,'d');panel(p,5,5,10,10,'v' if name=='recall_module' else 's');box(p,6,6,9,7,'c')
 return p
models=assets/'models/item'
lang=assets/'lang/en_us.json';names=json.loads(lang.read_text())
for name,title in [('pilot_helmet','Pilot Helmet with Integrated Goggles'),('pilot_jacket','Pilot Flight Jacket'),('pilot_trousers','Pilot Flight Trousers'),('pilot_boots','Pilot Combat Boots')]:
 names['item.arachnid_pilot.'+name]=title
 (models/(name+'.json')).write_text(json.dumps({'parent':'minecraft:item/generated','textures':{'layer0':'arachnid_pilot:item/'+name}},indent=2))
lang.write_text(json.dumps(names,indent=2))
for model in models.glob('*.json'):
 if model.stem=='garage_station':continue
 j=json.loads(model.read_text());j['textures']={'layer0':'arachnid_pilot:item/'+model.stem};model.write_text(json.dumps(j,indent=2));png(tex/(model.stem+'.png'),sprite(model.stem))
# Correct 64x32 biped UV regions. Unique material key, no vanilla overrides.
armor=Path('src/main/resources/assets/minecraft/textures/models/armor')
for layer in (1,2):
 p=canvas(64,32)
 if layer==1:
  box(p,0,0,31,15,'g')
  box(p,8,8,15,15,'d');box(p,0,10,31,12,'k')
  box(p,8,10,10,11,'c');box(p,13,10,15,11,'c');box(p,8,10,8,10,'w');box(p,13,10,13,10,'w')
  box(p,16,16,39,31,'g');box(p,40,16,55,31,'g')
  box(p,20,20,27,31,'d');box(p,21,21,22,27,'k');box(p,25,21,26,27,'k');box(p,22,24,25,25,'c');box(p,20,29,27,30,'b')
  box(p,0,16,15,31,'d');box(p,0,28,15,31,'k');box(p,40,28,55,31,'d')
 else:
  box(p,16,16,39,31,'g');box(p,0,16,15,31,'d');box(p,4,21,7,24,'s');box(p,0,19,15,20,'g');box(p,16,20,39,21,'b')
 png(armor/('arachnid_pilot_suit_layer_'+str(layer)+'.png'),p)
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.12-preview','2.6.13-preview'))
print('V2.6.13: genuine pilot suit in cargo, integrated goggles, custom item textures, adaptive orbital landing.')
