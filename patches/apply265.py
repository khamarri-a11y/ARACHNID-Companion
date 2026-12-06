from pathlib import Path
import shutil
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
for name in ('CargoRecovery265.java','CargoSmoke265.java'):
 shutil.copyfile('../patches/'+name,root/name)
# Only the authoritative live entity may deposit its cargo. Close screens before
# capturing inventories, then clear every retained inventory before death drops.
p=root/'MechEntity.java';s=p.read_text()
a=s.index('@Override public void onDeath(DamageSource source){')
b=s.index('super.onDeath(source);}',a)+len('super.onDeath(source);}')
old=s[a:b]
assert 'OrbitalDrop.destroyed(this,w,e)' in old and 'Workshop250.death(this)' in old and 'dropStack(cargo.removeStack(i))' in old,old
s=s[:a]+'''@Override public void onDeath(DamageSource source){
 if(!getWorld().isClient&&getWorld() instanceof ServerWorld w&&owner!=null){
  for(Entity rider:new java.util.ArrayList<>(getPassengerList()))if(rider instanceof ServerPlayerEntity p)p.closeHandledScreen();
  // Close even remote cargo screens before taking the snapshot.
  for(ServerPlayerEntity p:w.getServer().getPlayerManager().getPlayerList())if(p.getVehicle()!=this&&engineer(p)&&p.squaredDistanceTo(this)<=36)p.closeHandledScreen();
  evacuate();LegContact250.clear(this);shots.clear();
  MechLedger l=MechLedger.get(w.getServer());MechLedger.Entry e=l.entry(owner);
  if(CargoRecovery265.save(this,e)){
   e.status="destroyed";OrbitalDrop.destroyed(this,w,e);e.pilotData.remove("remoteOrder");e.pilotData.remove("ai24");e.id=null;e.packed=null;e.token=null;l.markDirty();
   OrbitalDrop.notify(this,w,"Walker destroyed. Cargo secured for your next replacement.");
   dropItem(Items.IRON_INGOT,4);PilotAbilities.salvage(this,source);
  }else CargoRecovery265.clear(this);
 }
 super.onDeath(source);
}'''+s[b:];p.write_text(s)
# Stage recovery on the new entity BEFORE spawn. Keep the ledger snapshot if a
# spawn fails; consume it only after success. Existing orbital recalls use their own packed NBT.
edit('OrbitalDrop.java','m.owner=p.getUuid();m.s.energy=250;m.setHealth(m.getMaxHealth());','m.owner=p.getUuid();m.s.energy=250;m.setHealth(m.getMaxHealth());CargoRecovery265.restore(m,e);')
edit('OrbitalDrop.java','e.id=m.getUuid();e.status="live";e.token=null;e.packed=null;e.pilotData.remove("orbitalDestroyedReady");finish(p,m,target);','e.id=m.getUuid();e.status="live";e.token=null;e.packed=null;e.pilotData.remove("orbitalDestroyedReady");CargoRecovery265.consume(e);MechLedger.get(p.getServer()).markDirty();finish(p,m,target);')
edit('OrbitalDrop.java','Replacement pod inbound. Fresh chassis; lost cargo, supplies and modules are not restored.','Replacement pod inbound. Stored cargo and storage access restored when available; other modules and loaded supplies are not restored.')
edit('PilotMod.java','else{m.s.energy=250;m.setHealth(30);}','else{m.s.energy=250;m.setHealth(30);CargoRecovery265.restore(m,e);}')
# Guard both paths with the same authoritative empty-ID requirement.
edit('PilotMod.java','!e.status.equals("destroyed")||!hand.isOf(FRAME)','!e.status.equals("destroyed")||e.id!=null||!hand.isOf(FRAME)')
edit('PilotMod.java','e.status="live";e.pilotData.remove("orbitalDestroyedReady");e.pilotData.remove("remoteOrder");','e.status="live";if(replacement)CargoRecovery265.consume(e);e.pilotData.remove("orbitalDestroyedReady");e.pilotData.remove("remoteOrder");')
edit('PilotMod.java','SERVER_STARTED.register(RepairSmoke263::run);','SERVER_STARTED.register(RepairSmoke263::run);if(Boolean.getBoolean("arachnid.test265"))net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents.SERVER_STARTED.register(CargoSmoke265::run);')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.4-preview','2.6.5-preview'))
print('V2.6.5: one-time cargo recovery attached to both replacement paths.')
