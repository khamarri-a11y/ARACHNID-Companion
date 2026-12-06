package dev.arachnid;
import java.util.*;
/** Small pure rules shared with runtime; tested without Minecraft libraries. */
final class Rules250 {
 static int seat(UUID[] seats,UUID player,UUID driver,Set<UUID> live){
  if(player==null||!live.contains(player))return -1;
  if(player.equals(driver)){seats[0]=player;return 0;}
  for(int i=1;i<seats.length;i++)if(player.equals(seats[i]))return i;
  for(int i=1;i<seats.length;i++)if(seats[i]==null||!live.contains(seats[i])){seats[i]=player;return i;}
  return -1;
 }
 static boolean live(String status,UUID registered,UUID entity){return "live".equals(status)&&entity!=null&&entity.equals(registered);}
 static boolean restore(String status,UUID registered,boolean packed){return "orbital".equals(status)&&registered==null&&packed;}
 static int recipe(String s){return "shell".equals(s)?0:"round".equals(s)?1:"spare".equals(s)?2:-1;}
 static boolean input(int v,boolean trailing){return v>=0&&v<=1&&!trailing;}
}
