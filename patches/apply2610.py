from pathlib import Path
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))

# The projected centre of mass must be strictly within the support polygon.
# Choose the highest contact elevation at which a stable subset exists.
p=root/'PhysicsRules268.java';s=p.read_text();a=s.index(' static double support(');b=s.index(' static double supportedDelta(',a)
s=s[:a]+''' static final double[] ANGLES=new double[6];
 static{for(int i=0;i<6;i++)ANGLES[i]=Math.atan2((i/2-1)*4.15,(i%2==0?-1:1)*5.23);}
 static boolean supportsMask(int mask){
  if(Integer.bitCount(mask&63)<3)return false;
  double[] a=new double[Integer.bitCount(mask&63)];int n=0;
  for(int i=0;i<6;i++)if((mask&(1<<i))!=0)a[n++]=ANGLES[i];
  Arrays.sort(a);
  double max=a[0]+2*Math.PI-a[a.length-1];
  for(int i=1;i<a.length;i++)max=Math.max(max,a[i]-a[i-1]);
  return max<Math.PI-1e-7;
 }
 static double support(double[] heights,double current){
  if(heights.length!=6||!Double.isFinite(current))return Double.NaN;
  double best=Double.NaN;
  for(int i=0;i<6;i++){
   double h=heights[i];if(!Double.isFinite(h)||Math.abs(h-current)>REACH)continue;
   int mask=0;for(int j=0;j<6;j++)if(Double.isFinite(heights[j])&&Math.abs(heights[j]-current)<=REACH&&heights[j]>=h)mask|=1<<j;
   if(supportsMask(mask)&&(!Double.isFinite(best)||h>best))best=h;
  }
  return best;
 }
 // Separating-axis test on both oriented rectangles. Touching is not penetration.
 static boolean overlap(double ax,double az,double ahx,double ahz,double aa,double bx,double bz,double bhx,double bhz,double ba){
  double dx=bx-ax,dz=bz-az;
  for(double axis:new double[]{aa,aa+Math.PI/2,ba,ba+Math.PI/2}){
   double distance=Math.abs(dx*Math.cos(axis)+dz*Math.sin(axis));
   double ra=ahx*Math.abs(Math.cos(axis-aa))+ahz*Math.abs(Math.sin(axis-aa));
   double rb=bhx*Math.abs(Math.cos(axis-ba))+bhz*Math.abs(Math.sin(axis-ba));
   if(distance>=ra+rb-1e-7)return false;
  }return true;
 }
'''+s[b:];p.write_text(s)

# Test actual oriented shell volumes for two nearby walkers during translation
# and turning. The existing seven section block sweep remains in charge of terrain.
p=root/'HullPhysics268.java';s=p.read_text();i=s.index(' static Vec3d foot(')
s=s[:i]+''' static boolean sectionsOverlap(Vec3d a,float ay,Vec3d b,float by){
  double aa=Math.toRadians(ay-180),ba=Math.toRadians(by-180);
  for(double[] x:Hull267.SECTIONS)for(double[] z:Hull267.SECTIONS){
   if(a.y+x[4]*1.5<=b.y+z[1]*1.5||b.y+z[4]*1.5<=a.y+x[1]*1.5)continue;
   Vec3d ca=a.add(new Vec3d((x[0]+x[3])*.75,0,(x[2]+x[5])*.75).rotateY((float)-aa));
   Vec3d cb=b.add(new Vec3d((z[0]+z[3])*.75,0,(z[2]+z[5])*.75).rotateY((float)-ba));
   if(PhysicsRules268.overlap(ca.x,ca.z,(x[3]-x[0])*.75,(x[5]-x[2])*.75,aa,cb.x,cb.z,(z[3]-z[0])*.75,(z[5]-z[2])*.75,ba))return true;
  }return false;
 }
 static boolean otherWalkersClear(MechEntity m,Vec3d at,float yaw){
  Box scan=new Box(at.x-24,at.y-12,at.z-24,at.x+24,at.y+12,at.z+24);
  for(MechEntity other:m.getWorld().getEntitiesByClass(MechEntity.class,scan,e->e!=m&&active(e))){
   // A pre-existing overlap must not trap both walkers forever: allow a
   // separating move only if the distance increases, but never new overlap.
   if(sectionsOverlap(at,yaw,other.getPos(),other.getYaw())){
    if(!sectionsOverlap(m.getPos(),m.getYaw(),other.getPos(),other.getYaw())||at.squaredDistanceTo(other.getPos())<=m.getPos().squaredDistanceTo(other.getPos())+1e-7)return false;
   }
  }return true;
 }
'''+s[i:];p.write_text(s)
edit('Hull267.java','  }return true;\n }\n static boolean sweep','  }return HullPhysics268.otherWalkersClear(m,at,yaw);\n }\n static boolean sweep')

# Searchlight rendering is not restricted to the pilot. A bounded, cached
# nearby-emitter selection runs on the client tick, not once per chunk.
# Never expose sealed room water masks outside first-person internal views.
p=root/'FluidRender268.java';s=p.read_text()
s=s.replace('static boolean scoped;static int frames;','static boolean scoped;static int frames;static MechEntity nearby;')
i=s.index('  if(Boolean.getBoolean("arachnid.test268.client"))')
s=s[:i]+'''  ClientTickEvents.END_CLIENT_TICK.register(c->{
   if(c.world==null||c.player==null){nearby=null;return;}
   if(c.player.age%5!=0&&nearby!=null&&nearby.getWorld()==c.world&&nearby.isAlive())return;
   nearby=null;double best=32*32;
   for(MechEntity candidate:c.world.getEntitiesByClass(MechEntity.class,c.player.getBoundingBox().expand(32),m->m.isAlive()&&m.energyView()>0&&m.oxygenView256().getBoolean("Lights257"))){
    double distance=c.player.squaredDistanceTo(candidate);if(distance<best){best=distance;nearby=candidate;}
   }
  });
'''+s[i:]
old='''scoped=false;var c=MinecraftClient.getInstance();if(c.player==null||!(c.player.getVehicle() instanceof MechEntity m)||!c.options.getPerspective().isFirstPerson()||SystemsClient257.view(m,c.player)!=0)return;'''
new='''scoped=false;var c=MinecraftClient.getInstance();if(c.player==null||c.world==null)return;
  MechEntity mounted=c.player.getVehicle() instanceof MechEntity walker?walker:null;
  boolean inside=mounted!=null&&c.options.getPerspective().isFirstPerson()&&SystemsClient257.view(mounted,c.player)==0;
  if(inside){double[] cabin=Cabin254.pos(mounted,c.player);inside=cabin==null||!AccessRules267.exterior(cabin[0],cabin[1]);}
  MechEntity m=inside?mounted:mounted!=null&&mounted.energyView()>0&&mounted.oxygenView256().getBoolean("Lights257")?mounted:nearby;
  if(m==null||!m.isAlive()||m.getWorld()!=c.world||c.player.squaredDistanceTo(m)>32*32)return;
  if(!inside&&(!m.oxygenView256().getBoolean("Lights257")||m.energyView()<=0))return;'''
assert old in s;s=s.replace(old,new,1)
s=s.replace('if(floods.length<15||seals.length<15)return;int bits=0;','int bits=0;')
s=s.replace('for(int i=0;i<15;i++)if(floods[i]<70&&seals[i]>=50','if(inside&&floods.length>=15&&seals.length>=15)for(int i=0;i<15;i++)if(floods[i]>=0&&floods[i]<70&&seals[i]>=50')
s=s.replace('n.getBoolean("CabinPowered268")?n.getInt("Lights259"):0','inside&&n.getBoolean("CabinPowered268")?n.getInt("Lights259"):0')
p.write_text(s)
# Existing V2.6.9 test is updated for the stricter support rule. Compare against
# an independent triangle-area test and enumerate every possible leg mask.
p=Path('Test269.java');s=p.read_text()
s=s.replace(' static void check(',''' static boolean expected(int mask){
  if(Integer.bitCount(mask)<3)return false;
  // A point on the boundary is unstable; a line through the origin
  // cannot leave all active feet on one closed side.
  double[] x={-5.23,5.23,-5.23,5.23,-5.23,5.23},z={-4.15,-4.15,0,0,4.15,4.15};
  for(int i=0;i<6;i++)if((mask&(1<<i))!=0){
   boolean positive=false,negative=false;
   for(int j=0;j<6;j++)if((mask&(1<<j))!=0){double cross=x[i]*z[j]-z[i]*x[j];positive|=cross>1e-7;negative|=cross< -1e-7;}
   if(!positive||!negative)return false;
  }return true;
 }
 static void check(''',1)
s=s.replace('(Integer.bitCount(mask)>=3)','expected(mask)')
s=s.replace('  check(PhysicsRules268.supportedDelta','''  check(!PhysicsRules268.supportsMask(21),"one-sided tripod");
  check(PhysicsRules268.supportsMask(25),"alternating tripod");
  check(PhysicsRules268.supportsMask(38),"other alternating tripod");
  check(!PhysicsRules268.supportsMask(3),"two feet");
  java.util.Random rng=new java.util.Random(2610);
  for(int k=0;k<10000;k++){
   for(int i=0;i<6;i++)a[i]=rng.nextBoolean()?Double.NaN:100+rng.nextDouble()*4-2;
   double h=PhysicsRules268.support(a,100);if(Double.isFinite(h)){int mask=0;for(int i=0;i<6;i++)if(Double.isFinite(a[i])&&Math.abs(a[i]-100)<=PhysicsRules268.REACH&&a[i]>=h)mask|=1<<i;check(expected(mask),"random support polygon");}
  }
  check(PhysicsRules268.overlap(0,0,1,1,0,0,0,1,1,.78),"rotated overlap");
  check(!PhysicsRules268.overlap(0,0,1,1,0,3,0,1,1,.78),"separated rectangles");
  check(!PhysicsRules268.overlap(0,0,1,1,0,2,0,1,1,0),"touching rectangles");
  check(PhysicsRules268.supportedDelta''',1)
p.write_text(s)
edit('PhysicsSmoke268.java','check(Math.abs(HullPhysics268.support(m,m.getPos(),180)-100)<.01,"six feet on support");','''check(Math.abs(HullPhysics268.support(m,m.getPos(),180)-100)<.01,"six feet on support");
  for(int i=0;i<6;i++)m.s.parts[3+i]=i%2==0?100:0;
  check(!Double.isFinite(HullPhysics268.support(m,m.getPos(),180)),"one-sided legs do not support chassis");
  for(int i=0;i<6;i++)m.s.parts[3+i]=100;
  check(HullPhysics268.sectionsOverlap(m.getPos(),180,m.getPos(),45),"rotated walker shell overlap");
  check(!HullPhysics268.sectionsOverlap(m.getPos(),180,m.getPos().add(24,0,0),45),"separated walker shells");
  check(!HullPhysics268.sectionsOverlap(m.getPos(),180,m.getPos().add(0,12,0),45),"vertical separation");''')
edit('PhysicsSmoke268.java','HullProxy268.update(m,w);check(HullProxy268.ready(m)&&!m.isCollidable(),"section proxies replace broad body collision");','''HullProxy268.update(m,w);check(HullProxy268.ready(m)&&!m.isCollidable(),"section proxies replace broad body collision");
  MechEntity other=PilotMod.MECH.create(w);check(other!=null,"second walker");
  other.s.starter();other.refreshPositionAndAngles(15.5,100,.5,45,0);check(w.spawnEntity(other),"second walker spawn");
  check(HullPhysics268.otherWalkersClear(m,m.getPos(),180),"separated loaded walkers");
  check(!HullPhysics268.otherWalkersClear(m,other.getPos(),180),"reject collision with another loaded walker");
  other.discard();''')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.9-preview','2.6.10-preview'))
print('V2.6.10 stable support polygon, walker-to-walker shell collision and outside searchlight rendering integrated.')
