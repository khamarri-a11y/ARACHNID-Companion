package dev.arachnid;
import java.util.*;
public final class Test250 {
 public static void main(String[] args){
  Random r=new Random(250);int seats=0,ledger=0,packets=0;
  for(int trial=0;trial<10000;trial++){
   UUID[] slots=new UUID[6],players=new UUID[10];for(int i=0;i<10;i++)players[i]=new UUID(trial+1,i+1);
   Set<UUID> live=new HashSet<>();live.add(players[0]);if(Rules250.seat(slots,players[0],players[0],live)!=0)throw new AssertionError();
   Map<UUID,Integer> active=new HashMap<>();for(int step=0;step<20;step++){
    int i=1+r.nextInt(9);UUID p=players[i];if(live.contains(p)){live.remove(p);active.remove(p);}else if(live.size()<6){live.add(p);int s=Rules250.seat(slots,p,players[0],live);if(s<1||s>5||active.containsValue(s))throw new AssertionError("duplicate seat");active.put(p,s);}
    for(var e:active.entrySet())if(Rules250.seat(slots,e.getKey(),players[0],live)!=e.getValue())throw new AssertionError("shifted seat");
    seats++;
   }
  }
  UUID a=new UUID(1,2),b=new UUID(3,4);
  for(String s:new String[]{"live","orbital","destroyed","new","packed","bad",""})for(UUID id:new UUID[]{null,a,b})for(UUID entity:new UUID[]{null,a,b})for(boolean packed:new boolean[]{false,true}){
   boolean live=Rules250.live(s,id,entity),restore=Rules250.restore(s,id,packed);
   if(live&&restore||live!=("live".equals(s)&&entity!=null&&entity.equals(id))||restore!=("orbital".equals(s)&&id==null&&packed))throw new AssertionError("ledger gate");ledger++;
  }
  for(int i=-256;i<256;i++)for(boolean trailing:new boolean[]{true,false}){if(Rules250.input(i,trailing)!=(!trailing&&(i==0||i==1)))throw new AssertionError("packet");packets++;}
  for(String s:new String[]{null,"","shell","round","spare","SHELL","drop","1","shell:extra"}){int got=Rules250.recipe(s);if(got!=("shell".equals(s)?0:"round".equals(s)?1:"spare".equals(s)?2:-1))throw new AssertionError("recipe");packets++;}
  System.out.println("V2.5.0: "+seats+" stable seat transitions, "+ledger+" ledger gate combinations, "+packets+" input/recipe cases passed");
 }
}
