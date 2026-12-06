from pathlib import Path
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
# Restore the original V2.6.1 replacement flow, including the original
# ledger ownership checks, 4-minute orbital cooldown, and frame deployment path.
edit('OrbitalDrop.java','if(!allowed(p)||!"destroyed".equals(e.status)||e.id!=null||!e.issued||remaining(p)>0)return;if(!Balance262.replacement(p)){Balance262.replacementMessage(p);return;}','if(!allowed(p)||!"destroyed".equals(e.status)||e.id!=null||!e.issued||remaining(p)>0)return;')
edit('OrbitalDrop.java','Balance262.consumeReplacement(p,true);e.id=m.getUuid();','e.id=m.getUuid();')
edit('PilotMod.java','if(replacement&&!Balance262.replacement(p)){Balance262.replacementMessage(p);return;}MechEntity m=spawnNear(p);','MechEntity m=spawnNear(p);')
edit('PilotMod.java','hand.decrement(1);if(replacement)Balance262.consumeReplacement(p,false);m.locate();','hand.decrement(1);m.locate();')
# Remove obsolete replacement-cost helpers so there is no hidden alternate charge.
p=root/'Balance262.java';s=p.read_text();a=s.index(' static boolean replacement(');b=s.index(' static boolean execute(',a);s=s[:a]+s[b:];p.write_text(s)
# Make the upper stair landing a public access corridor. A locked bunk room
# must not prevent a new walker from reaching the rest of its upper deck.
edit('Deck260.java','{-.59,3.38,-.53,4.62}','{-.59,3.38,-.53,3.88}')
edit('Deck260.java','if(x<-.55)return a<1.18?"KITCHEN":"CREW BERTHS";','if(x<-.55)return a>=4.10?"UPPER WALKWAY":a<1.18?"KITCHEN":"CREW BERTHS";')
# Airlock boarding is possible underwater when stationary, even if not grounded.
edit('MechEntity.java','||frozen()||!isOnGround()||getVelocity().horizontalLengthSquared()>.005','||frozen()||OrbitalDrop.active(this)||(!isOnGround()&&!isTouchingWater())||Math.abs(getVelocity().y)>.06||getVelocity().horizontalLengthSquared()>.005')
# Every open workshop screen must remain in an unlocked, safe room.
edit('PoweredWorkshop255.java','return a!=null&&(room.equals(CabinLayout254.room(a[0],a[1]))||room.equals("CRAFTING ROOM")&&"KITCHEN".equals(CabinLayout254.room(a[0],a[1])));','return a!=null&&m.base259.roomSafe(p)&&m.balance262.room(CabinLayout254.room(a[0],a[1]))&&(room.equals(CabinLayout254.room(a[0],a[1]))||room.equals("CRAFTING ROOM")&&"KITCHEN".equals(CabinLayout254.room(a[0],a[1])));')
# An airlock undergoing pressure equalisation is not a dry sealed room.
edit('BaseServices259.java','boolean roomSafe(Entity p){return flood[room(m,p)]<70;}','boolean roomSafe(Entity p){int i=room(m,p);return flood[i]<70&&!(i==10&&m.life256.wet&&(m.systems257.airlockUser!=null||m.systems257.airlockDoor>0));}')
edit('SystemsClient257.java','return a.length<=i||a[i]<70;','return (a.length<=i||a[i]<70)&&!(i==10&&m.oxygenView256().getInt("AirlockDoor257")>0);')
# Retain existing collision dimensions and rendering behavior; no unsafe
# global fluid hiding or speculative multipart entity replacement.
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.3-preview','2.6.4-preview'))
# Verify both actual source call sites no longer contain the surcharge.
for name in ('OrbitalDrop.java','PilotMod.java'):
 s=(root/name).read_text();assert 'Balance262.replacement(' not in s and 'Balance262.consumeReplacement(' not in s,name
print('V2.6.4: original replacement restored, upper landing and pressure/workshop access repaired.')
