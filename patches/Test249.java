package dev.arachnid;
import java.util.*;
/** Deterministic regression checks for V2.4.9 pure rules. */
public final class Test249 {
 public static void main(String[] args){
  int cases=0;
  for(int mode=0;mode<4;mode++)for(int cost=0;cost<=1000;cost++){
   MechState s=new MechState();s.reactor249=mode;s.energy=s.capEnergy();double before=s.energy;
   if(!s.pay(cost)||Math.abs(s.energy-(before-cost*(mode==3?.9:1)))>1e-6)throw new AssertionError("energy payment");cases++;
   if(s.pay(-1))throw new AssertionError("negative payment");
  }
  int[][] sizes={{118,83},{120,72},{117,71},{122,62},{122,49},{110,140}};
  boolean[] show={true,true,true,true,true,true};
  Random r=new Random(249);
  for(int i=0;i<10000;i++){
   int w=330+r.nextInt(1000),h=245+r.nextInt(700);int[] a=new int[6];for(int j=0;j<6;j++)a[j]=r.nextInt(4);
   var rects=HudLayout249.layout(w,h,a,sizes,show);
   for(int j=0;j<6;j++)if(rects[j]!=null){var q=rects[j];if(q.x()<4||q.x()+q.w()>w-4||q.y()<14||q.y()+q.h()>h-34)throw new AssertionError("panel bounds");for(int k=0;k<j;k++)if(rects[k]!=null&&q.overlaps(rects[k]))throw new AssertionError("panel overlap");}
   cases++;
  }
  System.out.println("V2.4.9 reactor and HUD layout: "+cases+" deterministic checks passed");
 }
}
