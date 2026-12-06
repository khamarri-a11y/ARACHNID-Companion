from pathlib import Path
import shutil,re,json
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
for name in ('RepairRules263.java','Repair263.java','RepairSmoke263.java'):
 shutil.copyfile('../patches/'+name,root/name)
edit('MechEntity.java','final Balance262 balance262=new Balance262(this);','final Balance262 balance262=new Balance262(this);final Repair263 repair263=new Repair263(this);')
edit('MechEntity.java','balance262.tick();systems257.bunk.tick(w);','balance262.tick();repair263.tick();systems257.bunk.tick(w);')
# No free fuel from merely carrying a stack. Keep renewable modules with output below operating cost.
p=root/'MechEntity.java';s=p.read_text()
a=s.index('boolean fuelAvailable=s.fuel>0;');b=s.index('if(s.parts[0]>0&&s.fuel>0',a)
s=s[:a]+'''double regen=RepairRules263.renewable(s.on("kinetic"),moving,isTouchingWater(),w.isDay()&&!w.isRaining()&&w.isSkyVisible(getBlockPos().up(8))&&combatTicks==0);
 if(s.parts[0]>0&&s.shorted==0&&shutdown==0&&s.mode!=0)s.energy=Math.min(s.capEnergy(),s.energy+regen);'''+s[b:]
s=s.replace('if(s.parts[0]>0&&s.fuel>0&&s.energy<s.capEnergy()*.15)','if(s.parts[0]>0&&s.shorted==0&&shutdown==0&&s.mode!=0&&s.fuel>0&&s.energy<s.capEnergy()*.15)')
s=s.replace('value*(s.on("fuelproc")?1.25:1)','RepairRules263.fuelValue(value,s.on("fuelproc"),s.on("gen"))*(s.parts[0]<=25?(s.on("aux")?.75:.5):1)')
s=s.replace('if(age%(fieldMaintenance?60:100)==0&&s.kits>0','if(balance262.stationary()&&age%(fieldMaintenance?60:100)==0&&s.kits>0')
s=s.replace('if(s.on("autorepair")&&s.armor<100)','if(balance262.stationary()&&s.parts[0]>0&&s.on("autorepair")&&s.armor<100)')
s=s.replace('if(i.isOf(PilotMod.SPARE)&&s.parts[s.weakest()]<=25)','if(i.isOf(PilotMod.SPARE)&&balance262.stationary()&&s.parts[s.weakest()]<=25)')
s=s.replace('if(i.isOf(Items.IRON_BLOCK)&&s.armor<100&&s.energy>=20','if(i.isOf(Items.IRON_BLOCK)&&balance262.stationary()&&s.parts[0]>0&&s.armor<100&&s.energy>=20')
s=s.replace('if(s.loaded[1]>0&&s.pay(3))','if(s.loaded[1]>0&&s.pay(3))') # already patched in V2.6.2
s=s.replace('if(age%4==0&&s.mode!=0&&s.shorted==0&&intercept==0)','if(age%4==0&&systems257.power(SystemsRules257.WEAPON)&&s.mode!=0&&s.shorted==0&&intercept==0)')
s=s.replace('if(src.isOf(DamageTypes.LIGHTNING_BOLT)||src.isIn(TagKeys.ELECTRICAL))','if(Repair263.electrical(src))')
# Fully enforce main cannon minimum distance on every entity hit, including splash.
s=s.replace('a.start.squaredDistanceTo(e.getBoundingBox().getCenter())','a.start.squaredDistanceTo(new Vec3d(MathHelper.clamp(a.start.x,e.getBoundingBox().minX,e.getBoundingBox().maxX),MathHelper.clamp(a.start.y,e.getBoundingBox().minY,e.getBoundingBox().maxY),MathHelper.clamp(a.start.z,e.getBoundingBox().minZ,e.getBoundingBox().maxZ)))')
# Warn again for two seconds if a target chunk temporarily unloads. Bound pending shots.
s=s.replace('int fuse262;','int fuse262,wait263;')
s=s.replace('if(!w.isChunkLoaded(BlockPos.ofFloored(a.warning262))){it.remove();continue;}','if(!w.isChunkLoaded(BlockPos.ofFloored(a.warning262))){a.fuse262=BalanceRules262.WARNING;if(++a.wait263>=RepairRules263.WARNING_TIMEOUT)it.remove();continue;}if(a.wait263>0){a.wait263=0;Balance262.warning(w,a.warning262);}')
# Restore two seconds of marker visibility after a chunk returns.
s=s.replace('if(--a.fuse262<=0)','if(--a.fuse262<=0)')
# Close any mounted crew screen before evacuating/dropping inventory. Drop methods already clear slots.
s=s.replace('evacuate();LegContact250.clear(this);Workshop250.death(this);','for(Entity rider:new java.util.ArrayList<>(getPassengerList()))if(rider instanceof ServerPlayerEntity p)p.closeHandledScreen();evacuate();LegContact250.clear(this);Workshop250.death(this);')
p.write_text(s)
# Avoid free automatic aim snapping; autonomy tick already moves aim gradually.
edit('Expansion.java','m.aimYaw=(float)Math.toDegrees(Math.atan2(-dir.x,dir.z));m.aimPitch=(float)-Math.toDegrees(Math.asin(dir.y));','if(Vec3d.fromPolar(m.aimPitch,m.aimYaw).dotProduct(dir)<Math.cos(Math.toRadians(5)))return false;')
# Prevent workshop/module payment from being ignored on a dead reactor; use already calculated cost.
edit('MechEntity.java','for(var c:costs.entrySet())PilotMod.take(p,c.getKey(),c.getValue());s.pay(energy);','if(!s.pay(energy))return;for(var c:costs.entrySet())PilotMod.take(p,c.getKey(),c.getValue());')
# Door cost applies to start of powered opening, no charge for mechanical release or obstruction protection.
edit('Systems257.java','return (manual&(1<<i))!=0||near&&(locks&(1<<i))==0&&(m.s.parts[0]>0&&m.s.energy>0||backup>0);','if((manual&(1<<i))!=0)return true;if(!near||(locks&(1<<i))!=0)return false;return m.cabin254.doors[i]>0||m.repair263.payDoor();')
# A dead reactor never recharges from an external garage until repaired. Prevent reload without reactor.
edit('Expansion.java','int gain=Math.min(20,Math.min(charge,(int)(m.s.capEnergy()-m.s.energy)));','int gain=m.s.parts[0]>0?Math.min(20,Math.min(charge,(int)(m.s.capEnergy()-m.s.energy))):0;')
edit('MechState.java','if(reload[i]==0&&loaded[i]<mag(i)&&reserve[i]>0)','if(parts[0]>0&&shorted==0&&reload[i]==0&&loaded[i]<mag(i)&&reserve[i]>0)')
edit('MechState.java','public void finishReload(int i){int n=','public void finishReload(int i){if(parts[0]<=0||shorted>0)return;int n=')
# Sleep lock is ordinary combat timer; respawn separately respects full 60 s.
edit('Bunk259.java','return m.balance262.damageLock<=0&&m.combatTicks<=0&&m.isAlive()','return m.combatTicks<=0&&m.isAlive()')
edit('Bunk259.java','||!m.systems257.bunk.safe()||m.getPassengerList().size()>=6','||m.balance262.damageLock>0||!m.systems257.bunk.safe()||m.getPassengerList().size()>=6')
edit('Balance262.java','if(m.combatTicks>0||damageLock>0)for','if(m.combatTicks>0)for')
# Furniture and sleep camera still get local sealed-compartment fog suppression.
edit('SystemsClient257.java','(walking(c.player)||WalkerMotion250.slot(m,c.player)==0)','(Cabin254.walking(m,c.player)||WalkerMotion250.slot(m,c.player)==0)')
# Reject overlapping walking positions (while permitting players initially sharing a seat exit to separate).
edit('Cabin254.java','if(!Rooms255.through(q[0],q[1],doors)||!m.systems257.canMove(p,a,q))return;','''if(!Rooms255.through(q[0],q[1],doors)||!m.systems257.canMove(p,a,q))return;
  for(var other:walkers.entrySet()){if(other.getKey().equals(p.getUuid()))continue;double[] b=other.getValue();double before=Math.hypot(a[0]-b[0],a[1]-b[1]),after=Math.hypot(q[0]-b[0],q[1]-b[1]);if(after<.44&&after<before)return;}''')
# Safer local routing with three probes and explicit no-progress stop. Keep conservative collision until multipart physics can be verified.
p=root/'BaseServices259.java';s=p.read_text();a=s.index(' static boolean routeClear(');b=s.index(' Vec3d heading(',a);s=s[:a]+''' static boolean routeClear(MechEntity m,Vec3d d){return Repair263.routeClear(m,d);}
'''+s[b:];p.write_text(s)
# Lower water compressor intake stays above the upper roof. Local oxygen protection requires a genuine powered supply.
edit('LifeSupport256.java','if(crew>0&&!online)WalkerSystems.crew','if(crew>0&&!online&&m.age%100<20)WalkerSystems.crew')
# Add interoperable optional damage-type entries. Other packs must actually emit a tagged damage source.
p=Path('src/main/resources/data/arachnid/tags/damage_type/electrical.json');p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():j=json.loads(p.read_text())
else:j={'replace':False,'values':[]}
for entry in ['minecraft:lightning_bolt',{'id':'arachnid:electrical','required':False}]:
 if entry not in j['values']:j['values'].append(entry)
p.write_text(json.dumps(j,indent=2))
# CI runtime tests are opt-in; add them to the existing real server smoke test.
edit('PilotMod.java','SERVER_STARTED.register(BaseSmoke259::run);','SERVER_STARTED.register(BaseSmoke259::run);if(Boolean.getBoolean("arachnid.test263"))net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents.SERVER_STARTED.register(RepairSmoke263::run);')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.2-preview','2.6.3-preview'))
print('V2.6.3 focused reliability repairs integrated; conservative hull and fluid mesh limitations retained.')
