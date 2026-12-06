package dev.arachnid;
import java.util.*;
public final class Test266 {
 static void check(boolean b,String s){if(!b)throw new AssertionError(s);}
 public static void main(String[] args){
  var start=new RouteRules266.Node(0,0);var goal=new RouteRules266.Node(5,0);
  Set<RouteRules266.Node> wall=new HashSet<>();for(int z=-2;z<=2;z++)wall.add(new RouteRules266.Node(2,z));
  RouteRules266.Edge edge=(a,b)->!wall.contains(b)&&!wall.contains(new RouteRules266.Node(a.x(),b.z()))&&!wall.contains(new RouteRules266.Node(b.x(),a.z()));
  var route=RouteRules266.plan(start,goal,8,256,edge);check(!route.isEmpty()&&route.get(route.size()-1).equals(goal),"wall detour");var previous=start;
  for(var n:route){check(edge.clear(previous,n)&&RouteRules266.distance(previous,n)<=Math.sqrt(2),"valid edge");previous=n;}
  check(RouteRules266.plan(start,goal,8,64,(a,b)->false).isEmpty(),"no route");
  check(RouteRules266.plan(start,new RouteRules266.Node(17,0),8,64,(a,b)->true).isEmpty(),"bounded radius");
  check(RouteRules266.plan(start,goal,8,1,(a,b)->true).isEmpty(),"bounded search");
  int count=0;for(int i=-40;i<=100;i++)for(int j=-40;j<=100;j++)for(int n=1;n<=4;n++){int r=RouteRules266.approach(i,j,n);check(Math.abs(r-j)<=Math.abs(i-j)&&Math.abs(r-i)<=n,"environment convergence");count++;}
  for(int d=0;d<=96;d++)for(int f=0;f<=100;f++){int p=RouteRules266.pressure(d,f);check(p>=101&&p<=1043,"pressure bounds");if(f==0)check(p==101,"sealed pressure");count++;}
  for(int i=-20;i<20;i++){check(RouteRules266.targetTemperature(i)>=16&&RouteRules266.targetTemperature(i)<=28,"temperature setting");count++;}
  System.out.println("V2.6.6: "+(count+route.size()+4)+" routing and room environment checks passed.");
 }
}
