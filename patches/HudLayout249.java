package dev.arachnid;
import java.util.*;

/** Pure, deterministic HUD placement; reserved screen centre and hotbar never used. */
final class HudLayout249 {
 record Rect(int x,int y,int w,int h){
  boolean overlaps(Rect r){return x<r.x+r.w+6&&x+w+6>r.x&&y<r.y+r.h+6&&y+h+6>r.y;}
 }
 static Rect[] layout(int w,int h,int[] anchors,int[][] sizes,boolean[] show){
  Rect[] result=new Rect[sizes.length];List<Rect> placed=new ArrayList<>();
  // Radar, hull, weapons, pilot equipment, crew, navigation. On small screens lower priority panels hide.
  int[] order={5,0,1,3,2,4};
  for(int i:order){
   if(!show[i])continue;int pw=sizes[i][0],ph=sizes[i][1],a=anchors[i];
   if(pw<=0||ph<=0)continue;
   for(int k=0;k<4&&result[i]==null;k++){
    int corner=k==0?a:k==1?a^2:k==2?a^1:a^3;
    int x=(corner&1)==0?8:w-pw-8;
    if(x<4||x+pw>w-4)continue;
    // Keep the central aiming region free, even when a corner is relocated.
    if(x<w/2+26&&x+pw>w/2-26)continue;
    int first=(corner&2)==0?14:h-ph-34,dir=(corner&2)==0?1:-1;
    for(int y=first;y>=14&&y+ph<=h-34;y+=dir*4){
     Rect q=new Rect(x,y,pw,ph);
     if(placed.stream().noneMatch(q::overlaps)){result[i]=q;placed.add(q);break;}
    }
   }
  }return result;
 }
}
