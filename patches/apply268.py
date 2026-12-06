from pathlib import Path
root=Path('src/main/java/dev/arachnid')
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))

# Keep the existing conservative vanilla hull until multipart interaction tests exist.
# Sweep the actual oriented shell along the requested path, not just its endpoint.
p=root/'Hull267.java';s=p.read_text();a=s.index(' static Vec3d constrain(')
s=s[:a]+''' static boolean sweep(MechEntity m,Vec3d from,Vec3d v,float yaw){
  int steps=MotionRules268.steps(v.x,v.y,v.z);
  if(steps==0)return false;
  for(int i=1;i<=steps;i++)if(!clear(m,from.add(v.multiply((double)i/steps)),yaw))return false;
  return true;
 }
 static boolean tryYaw(MechEntity m,float yaw){
  if(!Float.isFinite(yaw))return false;
  if(m.getWorld().isClient||OrbitalDrop.active(m)){m.setYaw(yaw);m.setBodyYaw(yaw);return true;}
  if(m.access267.open)return false;
  float old=m.getYaw(),d=MathHelper.wrapDegrees(yaw-old);
  if(Math.abs(d)<.001)return true;
  int n=Math.max(1,(int)Math.ceil(Math.abs(d)/2));
  for(int i=1;i<=n;i++)if(!clear(m,m.getPos(),old+d*i/n))return false;
  m.setYaw(yaw);m.setBodyYaw(yaw);return true;
 }
 static Vec3d constrain(MechEntity m,Vec3d v){
  if(!Double.isFinite(v.x)||!Double.isFinite(v.y)||!Double.isFinite(v.z))return Vec3d.ZERO;
  if(m.getWorld().isClient||OrbitalDrop.active(m)||v.horizontalLengthSquared()<.000001)return v;
  if(m.access267.open)return new Vec3d(0,v.y,0);
  Vec3d at=m.getPos();
  if(sweep(m,at,v,m.getYaw()))return v;
  Vec3d x=new Vec3d(v.x,v.y,0),z=new Vec3d(0,v.y,v.z);
  if(Math.abs(v.x)>=Math.abs(v.z)){if(x.horizontalLengthSquared()>0&&sweep(m,at,x,m.getYaw()))return x;if(z.horizontalLengthSquared()>0&&sweep(m,at,z,m.getYaw()))return z;}
  else{if(z.horizontalLengthSquared()>0&&sweep(m,at,z,m.getYaw()))return z;if(x.horizontalLengthSquared()>0&&sweep(m,at,x,m.getYaw()))return x;}
  return new Vec3d(0,Math.min(0,v.y),0);
 }
}
''';p.write_text(s)
edit('MechEntity.java','setYaw(yaw);setBodyYaw(yaw);movement=new Vec3d(0,0,Math.abs(diff)>35?0:BaseRules259.cruise(base259.cruise));','boolean turned=Hull267.tryYaw(this,yaw);movement=new Vec3d(0,0,!turned||Math.abs(diff)>35?0:BaseRules259.cruise(base259.cruise));')
edit('MechEntity.java','setYaw(yaw);setBodyYaw(yaw);}', 'Hull267.tryYaw(this,yaw);}')
edit('MechEntity.java','super.move(type,Hull267.constrain(this,v));','super.move(type,Hull267.constrain(this,motion250==null?v:motion250.support268(v)));')

# Independently weighted grounded contact heights produce bounded chassis lift.
# Never replace vanilla gravity or lift an airborne/underwater/locked walker.
p=root/'WalkerMotion250.java';s=p.read_text()
s=s.replace('boolean replant=current==null||current.squaredDistanceTo(ideal)>1.5||contact(mech,current)==null;', '''Vec3d verified=current==null?null:contact(mech,current);
    boolean replant=current==null||current.squaredDistanceTo(ideal)>1.5||verified==null||Math.abs(verified.y-current.y)>.08;
    if(lock&&replant){feet[i]=null;lastLocal[i]=null;continue;}''',1)
assert 'Vec3d verified=' in s
s=s.replace(' static double terrain(', ''' Vec3d support268(Vec3d v){
  if(mech.getWorld().isClient||OrbitalDrop.active(mech)||!mech.isOnGround()||mech.isTouchingWater()||lock||mech.access267.open||v.horizontalLengthSquared()<.000001||v.y>.01)return v;
  double[] heights=new double[6],weights=new double[6];
  for(int i=0;i<6;i++){Vec3d f=feet[i];if(f!=null&&f.squaredDistanceTo(ideal(mech,i))<2.25&&mech.s.parts[3+i]>0){heights[i]=f.y-mech.getY();weights[i]=mech.s.parts[3+i]/100d;}}
  double lift=MotionRules268.lift(heights,weights);
  return lift>0?new Vec3d(v.x,Math.max(v.y,lift),v.z):v;
 }
 static double terrain(''',1)
assert 'Vec3d support268(' in s;p.write_text(s)

# Dry state must be known, room-specific, and not infer safety from absent telemetry.
edit('SystemsClient257.java','return (a.length<=i||a[i]<70)&&!(i==10&&m.oxygenView256().getInt("AirlockDoor257")>0);','return i>=0&&i<a.length&&a[i]>=0&&a[i]<70&&!(i==10&&m.oxygenView256().getInt("AirlockDoor257")>0);')
# Preserve deliberate access interlock even while a repair job is being cancelled.
edit('Access267.java','if(p==null||!Cabin254.valid(m,p)||!m.engineer(p)||!m.balance262.stationary()||m.combatTicks>0||!repairNear(p,repairPart))','if(p==null||!Cabin254.valid(m,p)||!m.engineer(p)||!m.balance262.stationary()||m.frozen()||m.combatTicks>0||!repairNear(p,repairPart)||m.s.energy<35||PilotMod.count(p,PilotMod.SPARE)<1)')
# Two-phase withdrawal/insertion visual for the existing starboard components.
edit('AccessVisual267.java','shift=.15*(1-Math.abs(ticks-20)/20d);box(m,b,l,0x9caa98,3.01+shift,1.73,z-.13,3.10+shift,1.99,z+.13);','shift=.48*Math.max(0,1-Math.abs(ticks-20)/20d);int color=ticks>20?0x80645a:0xaebca8;box(m,b,l,color,3.01+shift,1.73,z-.13,3.17+shift,1.99,z+.13);')

(root/'MotionRules268.java').write_text('''package dev.arachnid;
final class MotionRules268 {
 static int steps(double x,double y,double z){
  if(!Double.isFinite(x)||!Double.isFinite(y)||!Double.isFinite(z))return 0;
  double n=Math.ceil(Math.max(Math.max(Math.abs(x),Math.abs(y)),Math.abs(z))/.20);
  return n>32?0:Math.max(1,(int)n);
 }
 static double lift(double[] h,double[] w){
  if(h.length!=6||w.length!=6)return 0;
  int count=0;boolean left=false,right=false,front=false,back=false;double sum=0,total=0;
  for(int i=0;i<6;i++){
   if(!Double.isFinite(h[i])||!Double.isFinite(w[i])||w[i]<=0||w[i]>1||Math.abs(h[i])>1.5)continue;
   count++;left|=i%2==0;right|=i%2!=0;front|=i<2;back|=i>=4;sum+=h[i]*w[i];total+=w[i];
  }
  if(count<3||!left||!right||!front||!back||total<1.5)return 0;
  return Math.max(0,Math.min(.10,(sum/total-.08)*.25));
 }
}
''')
Path('Test268.java').write_text('''package dev.arachnid;
import java.util.Random;
public final class Test268 {
 static void check(boolean b){if(!b)throw new AssertionError("V2.6.8 motion rule");}
 public static void main(String[] args){
  check(MotionRules268.steps(0,0,0)==1);check(MotionRules268.steps(1,0,0)==5);check(MotionRules268.steps(100,0,0)==0);check(MotionRules268.steps(Double.NaN,0,0)==0);
  double[] h={.6,.6,.6,.6,.6,.6},w={1,1,1,1,1,1};
  check(MotionRules268.lift(h,w)==.10);check(MotionRules268.lift(h,new double[]{1,0,1,0,1,0})==0);
  check(MotionRules268.lift(new double[6],w)==0);
  Random r=new Random(268);for(int j=0;j<10000;j++){for(int i=0;i<6;i++){h[i]=r.nextDouble()*4-2;w[i]=r.nextBoolean()?0:r.nextDouble();}double a=MotionRules268.lift(h,w);check(Double.isFinite(a)&&a>=0&&a<=.1);}
  System.out.println("V2.6.8 motion rules passed 10000 randomized cases and edge checks");
 }
}
''')
# Existing real server smoke now also checks bounded sweeping and collision-safe rotation.
edit('AccessSmoke267.java','check(!Hull267.clear(m,new Vec3d(30000001,100,30000001),0),"world border guard");','''check(!Hull267.clear(m,new Vec3d(30000001,100,30000001),0),"world border guard");
  float yaw=m.getYaw();check(!Hull267.tryYaw(m,yaw+10)&&m.getYaw()==yaw,"ramp rotation interlock");
  check(!Hull267.sweep(m,new Vec3d(30000001,100,30000001),new Vec3d(1,0,0),0),"swept world border guard");
  check(!Hull267.sweep(m,m.getPos(),new Vec3d(100,0,0),0),"unbounded movement guard");''')
for p in (Path('build.gradle'),Path('src/main/resources/fabric.mod.json')):
 p.write_text(p.read_text().replace('2.6.7-preview','2.6.8-preview'))
print('V2.6.8 swept clearance, rotation guard, grounded contact lift, dry telemetry and repair staging applied.')
