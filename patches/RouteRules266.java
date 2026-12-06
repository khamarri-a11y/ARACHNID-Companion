package dev.arachnid;
import java.util.*;
/** Bounded grid A* over a caller-provided terrain predicate. Never loads chunks. */
final class RouteRules266 {
 record Node(int x,int z){}
 interface Edge {boolean clear(Node a,Node b);}
 record Work(Node p,double g,double f){}
 static final int[][] DIR={{1,0},{-1,0},{0,1},{0,-1},{1,1},{-1,1},{1,-1},{-1,-1}};
 static double distance(Node a,Node b){return Math.hypot(a.x-b.x,a.z-b.z);}
 static List<Node> plan(Node start,Node goal,int radius,int limit,Edge edge){
  if(radius<1||radius>16||limit<1||limit>512||Math.abs(goal.x-start.x)>radius||Math.abs(goal.z-start.z)>radius)return List.of();
  Map<Node,Double> g=new HashMap<>();Map<Node,Node> parent=new HashMap<>();PriorityQueue<Work> q=new PriorityQueue<>(Comparator.comparingDouble(Work::f));
  g.put(start,0d);q.add(new Work(start,0,distance(start,goal)));int expanded=0;
  while(!q.isEmpty()&&expanded<limit){Work a=q.remove();if(a.g>g.getOrDefault(a.p,Double.POSITIVE_INFINITY))continue;expanded++;
   if(a.p.equals(goal)){ArrayList<Node> path=new ArrayList<>();Node n=goal;while(!n.equals(start)){path.add(n);n=parent.get(n);if(n==null)return List.of();}Collections.reverse(path);return path;}
   for(int[] d:DIR){Node b=new Node(a.p.x+d[0],a.p.z+d[1]);if(Math.abs(b.x-start.x)>radius||Math.abs(b.z-start.z)>radius)continue;
    double ng=a.g+Math.hypot(d[0],d[1]);if(ng>=g.getOrDefault(b,Double.POSITIVE_INFINITY)||!edge.clear(a.p,b))continue;
    parent.put(b,a.p);g.put(b,ng);q.add(new Work(b,ng,ng+distance(b,goal)));}
  }return List.of();
 }
 static int approach(int value,int target,int step){return value<target?Math.min(target,value+step):Math.max(target,value-step);}
 static int pressure(int depth,int flood){return 101+(int)Math.round(Math.max(0,depth)*9.81*Math.max(0,Math.min(100,flood))/100d);}
 static int targetTemperature(int setting){return 16+Math.max(0,Math.min(4,setting))*3;}
}
