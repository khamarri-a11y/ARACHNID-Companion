from pathlib import Path
import re
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))

# Origin binding issues the starter kit once and stores the chassis in the
# authoritative ledger. No entity is spawned until the pilot requests a pod.
p=root/'PilotMod.java';s=p.read_text();a=s.index(' static void bind(');b=s.index('\n',a);line=s[a:b];line,n=re.subn(r'MechEntity m=spawnNear\(p\);if\(m==null\)\{[^}]*\}', 'MechEntity m=MECH.create(p.getServerWorld());if(m==null)return;',line,count=1);assert n==1,line;p.write_text(s[:a]+line+s[b:])
edit('PilotMod.java','if(!p.getServerWorld().spawnEntity(m))return;e.issued=true;e.id=m.getUuid();e.status="live";m.locate();l.markDirty();','m.secure();NbtCompound starter=new NbtCompound();m.writeNbt(starter);e.packed=starter;e.issued=true;e.id=null;e.token=null;e.status="orbital";e.pilotData.putBoolean("FirstOrbital2611",true);l.markDirty();')
edit('PilotMod.java','say(p,legacy?"Legacy supplies transferred; no duplicate starter coal.":"Your A.R.A.C.H.N.I.D. has arrived.");','say(p,"Your A.R.A.C.H.N.I.D. is in orbital storage. Press G and choose Call orbital pod.");')
# All legacy commands/buttons that create a chassis now use orbital delivery.
p=root/'PilotMod.java';s=p.read_text();a=s.index(' static void deploy(');b=s.index('\n',a)
s=s[:a]+''' static void deploy(ServerPlayerEntity p,boolean replacement){
  if(!OrbitalDrop.allowed(p))return;
  MechLedger.Entry e=MechLedger.get(p.getServer()).entry(p.getUuid());
  if(replacement){if("destroyed".equals(e.status))OrbitalDrop.request(p);return;}
  if("new".equals(e.status)||"orbital".equals(e.status)){OrbitalDrop.request(p);return;}
  if(!"packed".equals(e.status))return;
  ItemStack hand=held(p,CAPSULE);
  if(!hand.isOf(CAPSULE)||hand.getNbt()==null||!hand.getNbt().containsUuid("MechToken")||!hand.getNbt().getUuid("MechToken").equals(e.token)||e.packed==null){say(p,"Hold the linked deployment capsule to request orbital delivery.");return;}
  OrbitalDrop.restorePacked(p,e,hand);
 }'''+s[b:]
# No direct spawn helper remains.
a=s.index(' static MechEntity spawnNear(');b=s.index('\n',a);s=s[:a]+s[b:]
assert 'spawnNear(' not in s
s=s.replace('if(a.equals("deploy")||a.equals("replace")){','if(a.equals("orbital")||a.equals("call")){OrbitalDrop.request(p);return;}if(a.equals("deploy")||a.equals("replace")){',1)
p.write_text(s)
# Reuse the same checked descent and pod renderer for starter, stored, and
# capsule-owned walkers; preserve the payload and token on any failed attempt.
edit('OrbitalDrop.java','if("destroyed".equals(e.status)){respawn(p,e);return;}if("orbital".equals(e.status)){restore(p,e);return;}','if("new".equals(e.status)){PilotMod.bind(p);}if("destroyed".equals(e.status)){respawn(p,e);return;}if("orbital".equals(e.status)){restore(p,e);return;}if("packed".equals(e.status)){PilotMod.deploy(p,false);return;}')
edit('OrbitalDrop.java','private static void restore(ServerPlayerEntity p,MechLedger.Entry e){','''private static void restore(ServerPlayerEntity p,MechLedger.Entry e){deliverStored(p,e,null);}
 static void restorePacked(ServerPlayerEntity p,MechLedger.Entry e,net.minecraft.item.ItemStack capsule){deliverStored(p,e,capsule);}
 private static void deliverStored(ServerPlayerEntity p,MechLedger.Entry e,net.minecraft.item.ItemStack capsule){''')
edit('OrbitalDrop.java','if(!Rules250.restore(e.status,e.id,e.packed!=null)||remaining(p)>0)return;','''if(!allowed(p)||remaining(p)>0||!e.issued||e.packed==null)return;
  boolean packed=capsule!=null;
  if(packed){if(!"packed".equals(e.status)||!capsule.isOf(PilotMod.CAPSULE)||capsule.getNbt()==null||!capsule.getNbt().containsUuid("MechToken")||!capsule.getNbt().getUuid("MechToken").equals(e.token))return;}
  else if(!Rules250.restore(e.status,e.id,true))return;
  boolean first=e.pilotData.getBoolean("FirstOrbital2611");''')
edit('OrbitalDrop.java','if(!m.s.pay(COST)){PilotMod.say(p,"Stored walker needs 100 energy; extraction reserve unavailable.");return;}','if(!first&&!packed&&!m.s.pay(COST)){PilotMod.say(p,"Stored walker needs 100 energy; extraction reserve unavailable.");return;}')
edit('OrbitalDrop.java','if(!p.getServerWorld().spawnEntity(m))return;e.id=m.getUuid();e.status="live";e.token=null;e.packed=null;finish(p,m,target);','if(!p.getServerWorld().spawnEntity(m))return;e.id=m.getUuid();e.status="live";e.token=null;e.packed=null;e.pilotData.remove("FirstOrbital2611");if(packed)capsule.decrement(1);MechLedger.get(p.getServer()).markDirty();finish(p,m,target);')
# An obstructed first landing must not charge a free delivery or generate energy
# through the older refund path. Restore first-delivery marker on abort.
edit('OrbitalDrop.java','m.orbitCorrected250=false;m.orbitPhase=1;m.orbitGround=target.base.y;', 'm.orbitCorrected250=false;m.orbitPhase=1;m.orbitGround=target.base.y;') # anchor checked
edit('OrbitalDrop.java','boolean first=e.pilotData.getBoolean("FirstOrbital2611");','boolean first=e.pilotData.getBoolean("FirstOrbital2611");')
# Only refund a paid stored delivery. The marker lives in ledger pilot data and
# is cleared when the doors open. Old in-flight pods retain their prior refund.
edit('OrbitalDrop.java','e.pilotData.remove("FirstOrbital2611");if(packed)capsule.decrement(1);','e.pilotData.remove("FirstOrbital2611");e.pilotData.putBoolean("FreeDrop2611",first||packed);if(packed)capsule.decrement(1);')
edit('OrbitalDrop.java','m.s.energy=Math.min(m.s.capEnergy(),m.s.energy+(m.s.reactor249==3?90:COST));','if(!e.pilotData.getBoolean("FreeDrop2611"))m.s.energy=Math.min(m.s.capEnergy(),m.s.energy+(m.s.reactor249==3?90:COST));else e.pilotData.putBoolean("FirstOrbital2611",true);e.pilotData.remove("FreeDrop2611");')
edit('OrbitalDrop.java','ServicePod.cleanup(m);m.s.mode=0;','ServicePod.cleanup(m);e.pilotData.remove("FreeDrop2611");l.markDirty();m.s.mode=0;')
# UI enablement is based on the persisted status, even when no walker is loaded.
p=root/'ControlPanelServer.java';s=p.read_text();s=s.replace('Set.of("live","destroyed").contains(MechLedger.get(p.getServer()).entry(p.getUuid()).status)','Set.of("new","live","destroyed","orbital","packed").contains(MechLedger.get(p.getServer()).entry(p.getUuid()).status)').replace('Set.of("live","destroyed","orbital").contains(MechLedger.get(p.getServer()).entry(p.getUuid()).status)','Set.of("new","live","destroyed","orbital","packed").contains(MechLedger.get(p.getServer()).entry(p.getUuid()).status)')
assert 'Set.of("new","live","destroyed","orbital","packed")' in s
p.write_text(s)
p=root/'ControlPanelScreen.java';s=p.read_text().replace('Deploy (offhand capsule)','Deploy capsule by orbital pod').replace('Replace (offhand frame)','Request orbital replacement').replace('Hold capsule/frame in offhand. Locate does not load chunks.','Call orbital pod in open terrain. Hold linked capsule if packed.')
p.write_text(s)
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.10-preview','2.6.11-preview'))
assert 'spawnEntity(m)' not in (root/'PilotMod.java').read_text().split(' static void bind(')[1].split('\n')[0]
print('V2.6.11: starter stored in orbit, orbital-only chassis delivery and safe legacy capsule migration.')
