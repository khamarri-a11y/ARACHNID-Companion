package dev.arachnid;
import java.util.*;
import net.minecraft.entity.*;
import net.minecraft.nbt.*;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.*;
import net.minecraft.util.hit.*;
import net.minecraft.world.RaycastContext;

/** Incremental route planning, bounded sensor work, and local accommodation controls. */
final class Systems266 {
 final MechEntity m;
 final int[] oxygen=new int[BaseRules259.ROOMS],temperature=new int[BaseRules259.ROOMS],setting=new int[BaseRules259.ROOMS];
 int ventilation=(1<<BaseRules259.ROOMS)-1,climate,emergencyCooldown; UUID miner;BlockPos mineTarget;net.minecraft.block.BlockState mineState;int mineTicks,mineRetract;
 boolean emergency;
 Vec3d routeTarget,routeOrigin;final ArrayDeque<Vec3d> waypoints=new ArrayDeque<>();int nextPlan;
 long nanos,samples;
 Systems266(MechEntity m){this.m=m;Arrays.fill(oxygen,100);Arrays.fill(temperature,22);Arrays.fill(setting,2);}
 boolean ventilated(int room){return (ventilation&(1<<room))!=0;}
 boolean oxygenSafe(Entity e){return oxygen[BaseServices259.room(m,e)]>=20;}
 void tick(ServerWorld w){
  if(emergencyCooldown>0)emergencyCooldown--;tickMine(w);
  if(m.age%20!=0)return;
  long start=System.nanoTime();int[] occupants=new int[oxygen.length];
  for(Entity e:m.getPassengerList())if(e instanceof ServerPlayerEntity p&&m.authorized(p)&&p.isAlive())occupants[BaseServices259.room(m,p)]++;
  for(int i=0;i<oxygen.length;i++){
   boolean sealed=m.base259.flood[i]<70;
   boolean supplied=sealed&&ventilated(i)&&(!m.life256.wet||m.life256.online);
   oxygen[i]=RouteRules266.approach(oxygen[i],supplied?100:sealed?0:0,supplied?8:Math.max(1,occupants[i]*3));
   int ambient=m.life256.wet?8:(w.isRaining()?16:22);
   if(i==2)ambient+=(int)(m.s.heat*.15);
   int target=RouteRules266.targetTemperature(setting[i]);
   if((climate&(1<<i))!=0&&sealed&&temperature[i]!=target&&m.systems257.power(SystemsRules257.WORKSHOP)&&m.s.pay(.5))temperature[i]=RouteRules266.approach(temperature[i],target,2);
   else temperature[i]=RouteRules266.approach(temperature[i],MathHelper.clamp(ambient,-20,60),1);
  }
  if(emergency&&emergencyCooldown==0&&m.auto250==null&&!m.life256.wet&&m.hasPassengers()&&m.destroyedLegs262()<4&&m.systems257.power(SystemsRules257.MOVE)&&m.garage!=null&&m.garageDimension.equals(w.getRegistryKey().getValue().toString())&&(m.getHealth()<m.getMaxHealth()*.25||m.s.parts[0]<25)){
   Vec3d target=Vec3d.ofBottomCenter(m.garage.south(10));if(target.squaredDistanceTo(m.getPos())<=128*128&&w.isChunkLoaded(BlockPos.ofFloored(target))){m.auto250=target;m.base259.returning=true;emergencyCooldown=1200;WalkerSystems.crew(m,"Emergency recovery: returning to linked garage.");}
  }
  if(m.auto250==null){waypoints.clear();routeTarget=null;}
  nanos+=System.nanoTime()-start;samples++;
 }
 // Conservative collision envelope plus support check at intermediate positions.
 boolean edge(Vec3d from,Vec3d to){
  Vec3d diff=to.subtract(from);double length=diff.horizontalLength();if(length<.001)return true;Vec3d d=diff.normalize();
  for(double f:new double[]{.33,.66,1}){Vec3d at=from.add(diff.multiply(f));Box b=m.getBoundingBox().offset(at.subtract(m.getPos())).offset(0,.08,0);
   if(!Repair263.safeBox(m,b))return false;
   if(!m.isTouchingWater())for(double side:new double[]{-2.5,0,2.5}){double x=at.x-d.z*side,z=at.z+d.x*side;Box foot=new Box(x-.35,at.y-.85,z-.35,x+.35,at.y-.03,z+.35);if(!m.getWorld().getBlockCollisions(m,foot).iterator().hasNext())return false;}
  }return true;
 }
 Vec3d heading(Vec3d target){
  if(target==null)return Vec3d.ZERO;Vec3d now=m.getPos(),delta=target.subtract(now);Vec3d flat=new Vec3d(delta.x,0,delta.z);
  if(flat.lengthSquared()<.1)return Vec3d.ZERO;
  if(routeTarget==null||routeTarget.squaredDistanceTo(target)>1){waypoints.clear();routeTarget=target;nextPlan=0;}
  while(!waypoints.isEmpty()&&waypoints.peek().squaredDistanceTo(now)<1.3)waypoints.remove();
  Vec3d dir=flat.normalize();
  if(waypoints.isEmpty()&&Repair263.routeClear(m,dir))return dir;
  if(!waypoints.isEmpty()){Vec3d q=waypoints.peek().subtract(now);Vec3d d=new Vec3d(q.x,0,q.z).normalize();if(Repair263.routeClear(m,d))return d;waypoints.clear();}
  if(m.age<nextPlan)return Vec3d.ZERO;nextPlan=m.age+40;routeOrigin=now;
  // Search only a 24-block local square toward the goal. Cache and cap work.
  final double grid=3;double scale=Math.min(1,24/flat.length());int gx=MathHelper.clamp((int)Math.round(flat.x*scale/grid),-8,8),gz=MathHelper.clamp((int)Math.round(flat.z*scale/grid),-8,8);
  RouteRules266.Node goal=new RouteRules266.Node(gx,gz);
  Map<RouteRules266.Node,Boolean> valid=new HashMap<>();
  var path=RouteRules266.plan(new RouteRules266.Node(0,0),goal,8,64,(a,b)->{
   Vec3d u=routeOrigin.add(a.x()*grid,0,a.z()*grid),v=routeOrigin.add(b.x()*grid,0,b.z()*grid);
   if(!valid.computeIfAbsent(b,n->Repair263.safeBox(m,m.getBoundingBox().offset(v.subtract(m.getPos())).offset(0,.08,0))))return false;
   return edge(u,v);
  });
  for(var q:path)waypoints.add(routeOrigin.add(q.x()*grid,0,q.z()*grid));
  if(waypoints.isEmpty())return Vec3d.ZERO;
  Vec3d q=waypoints.peek().subtract(now);Vec3d d=new Vec3d(q.x,0,q.z).normalize();return Repair263.routeClear(m,d)?d:Vec3d.ZERO;
 }
 boolean mineEligible(ServerPlayerEntity p,BlockPos pos){
  if(p==null||!Cabin254.valid(m,p)||!m.systems257.seatedPilot(p)||!m.systems257.still()||!m.systems257.power(SystemsRules257.WORKSHOP)||p.isCreative()||m.s.energy-25<SystemsRules257.reserve(m.systems257.mode))return false;
  var w=p.getServerWorld();if(!w.isChunkLoaded(pos)||!w.getWorldBorder().contains(pos)||!w.canPlayerModifyAt(p,pos)||w.getBlockEntity(pos)!=null)return false;
  var block=w.getBlockState(pos);var tool=p.getMainHandStack();
  if(block.isAir()||block.getHardness(w,pos)<0||!(tool.getItem() instanceof net.minecraft.item.PickaxeItem)||!tool.isSuitableFor(block)||p.getEyePos().squaredDistanceTo(Vec3d.ofCenter(pos))>9*9)return false;
  var hit=w.raycast(new RaycastContext(p.getEyePos(),Vec3d.ofCenter(pos),RaycastContext.ShapeType.COLLIDER,RaycastContext.FluidHandling.NONE,p));
  return hit instanceof BlockHitResult b&&hit.getType()==HitResult.Type.BLOCK&&pos.equals(b.getBlockPos());
 }
 void beginMine(ServerPlayerEntity p){
  if(mineTicks>0||mineRetract>0)return;var hit=p.raycast(8,1,false);
  if(!(hit instanceof BlockHitResult b)||hit.getType()!=HitResult.Type.BLOCK||!mineEligible(p,b.getBlockPos())){PilotMod.say(p,"Mining arm: stationary pilot, suitable pickaxe, clear target and 25 energy required.");return;}
  mineTarget=b.getBlockPos().toImmutable();mineState=p.getServerWorld().getBlockState(mineTarget);miner=p.getUuid();mineTicks=20;m.life256.sync();
 }
 void tickMine(ServerWorld w){
  if(mineRetract>0&&--mineRetract==0){mineTarget=null;miner=null;}
  if(mineTicks<=0)return;ServerPlayerEntity p=w.getServer().getPlayerManager().getPlayer(miner);
  if(!mineEligible(p,mineTarget)||!w.getBlockState(mineTarget).equals(mineState)){mineTicks=0;mineRetract=10;return;}
  if(--mineTicks==0){if(p.interactionManager.tryBreakBlock(mineTarget)){m.s.pay(25);m.sync();}mineRetract=10;}
 }
 void visualSnapshot(NbtCompound n){
  if(mineTarget==null||mineTicks<=0&&mineRetract<=0)return;
  Vec3d v=WalkerMotion250.local(m,Vec3d.ofCenter(mineTarget));n.putIntArray("Arm266",new int[]{(int)Math.round(v.x*1000),(int)Math.round(v.y*1000),(int)Math.round(v.z*1000),mineTicks,mineRetract});
 }
 static int recoveredStacks(NbtCompound n){
  int total=0;for(String key:CargoRecovery265.FIELDS)if(!key.equals("Crew")&&!key.equals("Lockers257"))total+=n.getList(key,10).size();
  for(NbtElement raw:n.getList("Lockers257",10))if(raw instanceof NbtCompound a)total+=a.getList("Items",10).size();
  return total;
 }
 static void snapshot(ServerPlayerEntity p,NbtCompound n){
  if(PilotMod.pilot(p)){MechLedger.Entry e=MechLedger.get(p.getServer()).entry(p.getUuid());boolean pending="destroyed".equals(e.status)&&e.pilotData.contains(CargoRecovery265.KEY,10);n.putBoolean("Recovery266",pending);n.putInt("RecoveryStacks266",pending?recoveredStacks(e.pilotData.getCompound(CargoRecovery265.KEY)):0);}
  MechEntity m=ControlPanelServer.resolve(p);if(m==null||!m.authorized(p))return;
  int i=BaseServices259.room(m,p);Systems266 s=m.systems266;n.putInt("Room266",i);n.putInt("Oxygen266",s.oxygen[i]);n.putInt("Temp266",s.temperature[i]);n.putInt("Pressure266",RouteRules266.pressure(m.systems257.depth,m.base259.flood[i]));n.putInt("TargetTemp266",RouteRules266.targetTemperature(s.setting[i]));n.putBoolean("Vent266",s.ventilated(i));n.putBoolean("Climate266",(s.climate&(1<<i))!=0);n.putBoolean("Emergency266",s.emergency);n.putInt("RouteNodes266",s.waypoints.size());n.putString("Route266",m.auto250==null?"Manual":BlockPos.ofFloored(m.auto250).toShortString());
 }
 static boolean execute(ServerPlayerEntity p,String action,String k){
  if(!action.startsWith("v266_"))return false;
  if(action.equals("v266_recovery")){if(PilotMod.pilot(p)){MechLedger.Entry e=MechLedger.get(p.getServer()).entry(p.getUuid());PilotMod.say(p,e.pilotData.contains(CargoRecovery265.KEY,10)?"Orbital cargo secured: "+recoveredStacks(e.pilotData.getCompound(CargoRecovery265.KEY))+" occupied slots. Replacement cooldown: "+((OrbitalDrop.remaining(p)+19)/20)+"s.":"No destruction cargo pending.");}return true;}
  MechEntity m=ControlPanelServer.resolve(p);if(m==null||!Cabin254.valid(m,p))return true;
  Systems266 s=m.systems266;int i=BaseServices259.room(m,p);
  if(action.equals("v266_nav")&&m.authorized(p)){PilotMod.say(p,"Waypoint "+(m.auto250==null?"none":BlockPos.ofFloored(m.auto250).toShortString())+" | queued steps "+s.waypoints.size()+" | sonar "+m.systems257.sonarContacts+" contacts");return true;}
  if(action.equals("v266_emergency")&&m.isOwner(p)){s.emergency=!s.emergency;return true;}
  if(!m.engineer(p)||!Cabin254.walking(m,p)||!m.balance262.room(CabinLayout254.room(Cabin254.pos(m,p)[0],Cabin254.pos(m,p)[1])))return true;
  if(action.equals("v266_vent"))s.ventilation^=1<<i;
  else if(action.equals("v266_climate"))s.climate^=1<<i;
  else if(action.equals("v266_temp"))s.setting[i]=(s.setting[i]+1)%5;
  m.life256.sync();return true;
 }
 void write(NbtCompound n){n.putIntArray("RoomOxygen266",oxygen);n.putIntArray("RoomTemp266",temperature);n.putIntArray("RoomSet266",setting);n.putInt("VentMask266",ventilation);n.putInt("ClimateMask266",climate);n.putBoolean("Emergency266",emergency);}
 void read(NbtCompound n){int[] a=n.getIntArray("RoomOxygen266"),b=n.getIntArray("RoomTemp266"),c=n.getIntArray("RoomSet266");for(int i=0;i<oxygen.length;i++){oxygen[i]=i<a.length?MathHelper.clamp(a[i],0,100):100;temperature[i]=i<b.length?MathHelper.clamp(b[i],-20,60):22;setting[i]=i<c.length?MathHelper.clamp(c[i],0,4):2;}int mask=(1<<oxygen.length)-1;ventilation=n.contains("VentMask266")?n.getInt("VentMask266")&mask:mask;climate=n.getInt("ClimateMask266")&mask;emergency=n.getBoolean("Emergency266");waypoints.clear();routeTarget=null;}
}
