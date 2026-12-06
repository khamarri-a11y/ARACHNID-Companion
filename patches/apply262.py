from pathlib import Path
import shutil,re
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
for name in ('BalanceRules262.java','Balance262.java'):
 shutil.copyfile('../patches/'+name,root/name)
# Runtime state and legacy room migration.
edit('MechEntity.java','final BaseServices259 base259=new BaseServices259(this);','final BaseServices259 base259=new BaseServices259(this);final Balance262 balance262=new Balance262(this);')
edit('MechEntity.java','systems257.bunk.tick(w);','balance262.tick();systems257.bunk.tick(w);')
edit('MechEntity.java','base259.write(n);','base259.write(n);balance262.snapshot(n);')
edit('MechEntity.java','base259.read(n);','base259.read(n);balance262.read(n);')
edit('Systems257.java','m.base259.snapshot(n);','m.base259.snapshot(n);m.balance262.snapshot(n);')
# Damage: the preexisting armor and piercing rules remain.
edit('MechEntity.java','s.shorted=60;amount*=1.5f;','s.shorted=Math.max(s.shorted,60);amount*=1.25f;')
edit('MechEntity.java','if(v.y<-.8){amount*=1.4f;','if(v.y<-.8){amount*=1.25f;')
edit('MechEntity.java','base259.impact(from,amount);','base259.impact(from,amount);balance262.hurt();')
# 60/70 HP cap already exists; do not alter the titanium module.
edit('MechEntity.java','s.energy<=0||s.mode==0||shutdown>0||frozen()','s.parts[0]<=0||s.energy<=0||s.mode==0||shutdown>0||frozen()')
edit('MechEntity.java','||base259!=null&&base259.anchor;}','||base259!=null&&base259.anchor||destroyedLegs262()>=4;}\n int destroyedLegs262(){int n=0;for(int i=3;i<9;i++)if(s.parts[i]<=0)n++;return n;}')
edit('MechEntity.java','(1-Math.min(.5,failed()*.1))','BalanceRules262.movement(destroyedLegs262())*(1-Math.min(.5,failed()*.1))')
edit('WalkerMotion250.java','SystemsRules257.crawl(6-Integer.bitCount(broken&63))','BalanceRules262.movement(Integer.bitCount(broken&63))')
# Movement multiplier is applied on the entity speed attribute, not again on input.
edit('WalkerMotion250.java','double f=terrain(mech)*BalanceRules262.movement(Integer.bitCount(broken&63));','double f=terrain(mech);if(Integer.bitCount(broken&63)>=4){inputX=inputZ=0;return Vec3d.ZERO;}')
edit('MechEntity.java','-9f,9f','-2.5f,2.5f')
edit('MechEntity.java','setYaw(yaw);setBodyYaw(yaw);movement=new Vec3d(0,0,BaseRules259.cruise(base259.cruise));','float diff=MathHelper.wrapDegrees(yaw-getYaw());yaw=getYaw()+MathHelper.clamp(diff,-2.5f,2.5f);setYaw(yaw);setBodyYaw(yaw);movement=new Vec3d(0,0,Math.abs(diff)>35?0:BaseRules259.cruise(base259.cruise));')
edit('MechEntity.java','if(moving&&!blocked())s.energy=Math.max(0,s.energy-(isTouchingWater()?(s.on("insul")?.12:.15):.1)*(failed()>0?1.25:1));','s.energy=Math.max(0,s.energy-BalanceRules262.drain(s.mode!=0&&s.parts[0]>0&&shutdown==0,moving&&!blocked(),isTouchingWater()));')
# Shared reactor payments, including optional auxiliary systems. Emergency repair is a material-only manual operation.
edit('MechState.java','if(cost<0||energy+1e-6<cost)return false;','if(parts[0]<=0||!Double.isFinite(cost)||cost<0||energy+1e-6<cost)return false;')
edit('Systems257.java','return allowed(system)&&m.s.energy>SystemsRules257.reserve(mode);','return m.s.parts[0]>0&&m.s.shorted==0&&allowed(system)&&m.s.energy>SystemsRules257.reserve(mode);')
edit('MechEntity.java','s.energy=Math.min(s.capEnergy(),s.energy+regen);if(s.fuel>0','if(s.parts[0]>0)s.energy=Math.min(s.capEnergy(),s.energy+regen);if(s.parts[0]>0&&s.fuel>0')
edit('MechEntity.java','void repair(ServerPlayerEntity p){if(!engineer(p)','void repair(ServerPlayerEntity p){if(engineer(p)&&balance262.stationary()&&s.parts[0]<=0&&s.hurtDelay==0&&PilotMod.take(p,PilotMod.SPARE,1)){s.parts[0]=25;s.repairDelay=300;PilotMod.say(p,"Emergency manual reactor repair: 25% integrity.");sync();return;}if(!balance262.stationary()||!engineer(p)')
edit('MechEntity.java','if(age%cadence==0&&getHealth()<getMaxHealth()&&s.pay(s.on("base_repair")?4:5))heal(1);','if(balance262.stationary()&&age%cadence==0&&getHealth()<getMaxHealth()&&s.kits>0&&s.repairDelay==0&&s.pay(s.on("base_repair")?4:5)){s.kits--;heal(1);s.repairDelay=300;}')
edit('Workshop250.java','if(m.s.kits>0&&m.s.repairDelay==0','if(m.balance262.stationary()&&m.s.kits>0&&m.s.repairDelay==0')
edit('WalkerSystems.java','if(d.getBoolean("gantry249")&&','if(m.balance262.stationary()&&d.getBoolean("gantry249")&&')
edit('Expansion.java','static void repair(MechEntity m){if(m.hasPassengers()','static void repair(MechEntity m){if(!m.balance262.stationary()||m.hasPassengers()')
# Backup power may pay for pumps and powered doors; mechanical emergency release remains possible.
edit('BaseServices259.java','BaseRules259.canPump(seals[i],flood[i])&&m.s.pay(1)','BaseRules259.canPump(seals[i],flood[i])&&m.systems257.payLife(1)')
edit('Systems257.java','if(i==8&&(airlockUser!=null||airlockDoor>0))return false;return (manual&(1<<i))!=0||near&&(locks&(1<<i))==0;','if(!BalanceRules262.unlocked(m.balance262.rooms,BalanceRules262.doorRoom(i)))return false;if(i==8&&(airlockUser!=null||airlockDoor>0))return false;return (manual&(1<<i))!=0||near&&(locks&(1<<i))==0&&(m.s.parts[0]>0&&m.s.energy>0||backup>0);')
# Server movement and interaction enforce locked rooms, even if a player tries to send an invalid command.
edit('Systems257.java','if(airlockUser==null)return true;','if(!m.balance262.entry(a,q))return false;if(airlockUser==null)return true;')
edit('Systems257.java','return a!=null&&name.equals(CabinLayout254.room(a[0],a[1]));','return a!=null&&name.equals(CabinLayout254.room(a[0],a[1]))&&(m.getWorld().isClient||m.balance262.room(name));')
edit('Cabin254.java','String room=CabinLayout254.room(a[0],a[1]);','String room=CabinLayout254.room(a[0],a[1]);if(!m.balance262.room(room)){PilotMod.say(p,"Construct this expansion through the terminal first.");return;}')
# A single shared heat pool includes pilot, automatic fire and all crew guns.
edit('PassengerTurrets.java','-12f,12f','-4.5f,4.5f')
edit('PassengerTurrets.java','-8f,8f','-4.5f,4.5f')
edit('MechEntity.java','aimYaw=p.getYaw();aimPitch=p.getPitch();','aimYaw+=MathHelper.clamp(MathHelper.wrapDegrees(p.getYaw()-aimYaw),-4.5f,4.5f);aimPitch+=MathHelper.clamp(p.getPitch()-aimPitch,-4.5f,4.5f);')
edit('MechEntity.java','aimYaw=(float)(Math.toDegrees(Math.atan2(-dir.x,dir.z)));aimPitch=(float)-Math.toDegrees(Math.asin(dir.y));','aimYaw+=MathHelper.clamp(MathHelper.wrapDegrees((float)Math.toDegrees(Math.atan2(-dir.x,dir.z))-aimYaw),-4.5f,4.5f);aimPitch+=MathHelper.clamp((float)-Math.toDegrees(Math.asin(dir.y))-aimPitch,-4.5f,4.5f);')
edit('MechEntity.java','int slot=w<6?0:w==6?1:2,n=','''if(w<6&&Balance262.closeTarget(this,world,muzzle(),dir))return false;
 if(w<6&&Vec3d.fromPolar(aimPitch,aimYaw).dotProduct(dir.normalize())<Math.cos(Math.toRadians(5)))return false;
 double heatNeeded=(w<6?15:w==6?8:18)*(w<6&&s.on("barrelcool")?.8:w==6&&s.on("mgcool")?.7:1);
 if(!BalanceRules262.heat(s.heat,heatNeeded,s.thermalCap()))return false;
 int slot=w<6?0:w==6?1:2,n=''')
# Preserve per-shot muzzle position and defer artillery detonation by exactly forty ticks after a fixed warning marker.
edit('MechEntity.java','Vec3d pos,vel,origin;','Vec3d pos,vel,origin,start;Vec3d warning262;int fuse262;')
edit('MechEntity.java','pos=p;vel=v;left=r;','pos=p;start=p;vel=v;left=r;')
edit('MechEntity.java','Shot a=it.next();if(a.delay>0)','Shot a=it.next();if(a.warning262!=null){if(!w.isChunkLoaded(BlockPos.ofFloored(a.warning262))){it.remove();continue;}if(--a.fuse262<=0){impact(w,a,a.warning262,null);it.remove();}else if(a.fuse262%5==0)Balance262.warning(w,a.warning262);continue;}if(a.delay>0)')
edit('MechEntity.java','impact(w,a,stop,victim);it.remove();','if(a.weapon<6&&!BalanceRules262.range(a.start.squaredDistanceTo(stop))){it.remove();continue;}if(a.weapon==4){a.warning262=stop;a.fuse262=BalanceRules262.WARNING;Balance262.warning(w,stop);}else{impact(w,a,stop,victim);it.remove();}')
edit('MechEntity.java','void hit(Shot a,LivingEntity e){float d=a.hp;','void hit(Shot a,LivingEntity e){if(a.weapon<6&&!BalanceRules262.range(a.start.squaredDistanceTo(e.getBoundingBox().getCenter())))return;float d=a.hp;')
edit('MechEntity.java','if(s.loaded[1]>0&&s.pay(3)){s.loaded[1]--;','if(BalanceRules262.heat(s.heat,1,s.thermalCap())&&s.loaded[1]>0&&s.pay(3)){s.heat+=1;s.loaded[1]--;')
# Respawn and mobile sleep: combat is independent of whether the pilot is driving.
edit('Bunk259.java','boolean safe(){return m.isAlive()','boolean safe(){return m.balance262.damageLock<=0&&m.combatTicks<=0&&m.isAlive()')
edit('Bunk259.java','if(!Cabin254.valid(m,p)||!safe())return;','if(!Cabin254.valid(m,p)||!safe())return;')
edit('Bunk259.java','if(!BaseRules259.bunkNear(i,a[0],a[1]))continue;','if(!BaseRules259.bunkNear(i,a[0],a[1])||i>0&&!m.getWorld().isClient&&!m.balance262.room("CREW BERTHS"))continue;')
edit('Bunk259.java','if(i<0||occupants[i]!=null)','if(i<0||occupants[i]!=null||i>0&&!m.balance262.room("CREW BERTHS"))')
# Replacement costs must be charged only after a successful spawn. Packed/orbital recall is not a replacement.
edit('OrbitalDrop.java','if(!allowed(p)||!"destroyed".equals(e.status)||e.id!=null||!e.issued||remaining(p)>0)return;','if(!allowed(p)||!"destroyed".equals(e.status)||e.id!=null||!e.issued||remaining(p)>0)return;if(!Balance262.replacement(p)){Balance262.replacementMessage(p);return;}')
edit('OrbitalDrop.java','e.id=m.getUuid();e.status="live";e.token=null;e.packed=null;e.pilotData.remove("orbitalDestroyedReady");','Balance262.consumeReplacement(p,true);e.id=m.getUuid();e.status="live";e.token=null;e.packed=null;e.pilotData.remove("orbitalDestroyedReady");')
edit('PilotMod.java','MechEntity m=spawnNear(p);if(m==null){say(p,"No safe deployment space.");return;}','if(replacement&&!Balance262.replacement(p)){Balance262.replacementMessage(p);return;}MechEntity m=spawnNear(p);if(m==null){say(p,"No safe deployment space.");return;}')
edit('PilotMod.java','hand.decrement(1);m.locate();say(p,"Mech deployed.");','hand.decrement(1);if(replacement)Balance262.consumeReplacement(p,false);m.locate();say(p,"Mech deployed.");')
# Room construction menu uses existing terminal. Existing saves without the field are grandfathered.
edit('ControlPanelServer.java','if(BaseServices259.execute(p,a,k)||','if(Balance262.execute(p,a,k)||BaseServices259.execute(p,a,k)||')
edit('ControlPanelScreen.java','if(tab==3&&mounted()){\n  e.add(entry("Bind respawn to walker','''if(tab==3&&mounted()){
  for(int i=0;i<6;i++){final int q=i;e.add(entry(()->((n("Rooms262")&(1<<q))!=0?"Built: ":"Construct: ")+BalanceRules262.ROOMS[q]+" ("+BalanceRules262.IRON[q]+" iron, "+BalanceRules262.COPPER[q]+" copper, 1 spare)","v262_build",""+q,this::owner));}
 }
 if(tab==3&&mounted()){
  e.add(entry("Bind respawn to walker''')
# Mark locked expansion doors visibly without changing the physical shell.
edit('SideVisual257.java','int locked=p.oxygenView256().getInt("Locks257");','int locked=p.oxygenView256().getInt("Locks257");if(p.oxygenView256().contains("Rooms262")&&!BalanceRules262.unlocked(p.oxygenView256().getInt("Rooms262"),BalanceRules262.doorRoom(i)))locked|=1<<i;')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.1-preview','2.6.2-preview'))
print('V2.6.2 balance integration applied.')
