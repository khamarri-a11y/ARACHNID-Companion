package dev.arachnid;
final class SystemsRules257 {
 static final int BACKUP=240,DEPTH_RATING=40,MAX_FLOOD=100,DOOR_MAX=10;
 static final int LIFE=1,MOVE=2,WEAPON=4,WORKSHOP=8;
 static int clamp(int x,int max){return Math.max(0,Math.min(max,x));}
 static int depthDamage(int depth){return depth<=DEPTH_RATING?0:Math.min(4,1+(depth-DEPTH_RATING-1)/16);}
 static int flood(int old,boolean wet,int integrity){return clamp(old+(wet?(integrity<25?3:integrity<50?1:0):-2),MAX_FLOOD);}
 static int demand(int crew,int integrity,boolean scrubber){int n=OxygenRules256.demand(crew,integrity);return scrubber?(n+1)/2:n;}
 static int reserve(int mode){return mode==1?100:mode==2?40:mode==3?20:0;}
 static boolean permitted(int mask,int system){return (mask&system)==0;}
 static int door(int previous,boolean near,boolean locked,boolean obstructed){return clamp(previous+(obstructed||near&&!locked?1:-1),DOOR_MAX);}
 static boolean airlockExit(int ticks,boolean stationary,boolean authorized){return ticks>=40&&stationary&&authorized;}
 static double crawl(int intact){return intact>=5?1:intact>=3?.7:intact>=1?.35:0;}
}
