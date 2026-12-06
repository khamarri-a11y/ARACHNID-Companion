package dev.arachnid;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.text.Text;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
final class NavigationScreen267 extends Screen{
 final Screen parent;final NbtCompound data;int chosen=-1,left,top,cell;
 NavigationScreen267(Screen p,NbtCompound n){super(Text.literal("A.R.A.C.H.N.I.D. / Navigation"));parent=p;data=n;}
 @Override public boolean shouldPause(){return false;}
 @Override protected void init(){cell=Math.max(12,Math.min(23,(height-90)/9));left=(width-9*cell)/2;top=25;
  addDrawableChild(ButtonWidget.builder(Text.literal("Set waypoint"),b->{if(chosen>=0&&ClientPlayNetworking.canSend(ControlPanelServer.ACTION)){int x=data.getInt("MapX267")+(chosen%9-4)*4,z=data.getInt("MapZ267")+(chosen/9-4)*4;var buf=PacketByteBufs.create();buf.writeString("v267_waypoint");buf.writeString(x+","+z);ClientPlayNetworking.send(ControlPanelServer.ACTION,buf);close();}}).dimensions(width/2-100,height-40,98,20).build());
  addDrawableChild(ButtonWidget.builder(Text.literal("Back"),b->close()).dimensions(width/2+2,height-40,98,20).build());
 }
 @Override public void close(){if(client!=null)client.setScreen(parent);}
 @Override public boolean mouseClicked(double x,double y,int button){if(button==0&&x>=left&&x<left+9*cell&&y>=top&&y<top+9*cell){int i=(int)((y-top)/cell)*9+(int)((x-left)/cell);int[] a=data.getIntArray("Map267");if(a.length==81&&(a[i]&3)==1)chosen=i;return true;}return super.mouseClicked(x,y,button);}
 @Override public void render(DrawContext c,int mx,int my,float delta){
  c.fill(0,0,width,height,0xf017211a);c.drawCenteredTextWithShadow(textRenderer,"Local navigation • 4 blocks per cell",width/2,9,0xffd8e6c9);
  int[] a=data.getIntArray("Map267");if(a.length==81)for(int i=0;i<81;i++){int x=left+i%9*cell,y=top+i/9*cell,v=a[i];int color=switch(v&3){case 1->0xff526c51;case 2->0xff315d85;case 3->0xff766758;default->0xff242e28;};c.fill(x,y,x+cell-1,y+cell-1,color);if((v&8)!=0)c.fill(x+cell/3,y+cell/3,x+2*cell/3,y+2*cell/3,0xffc5e4aa);if((v&4)!=0)c.drawCenteredTextWithShadow(textRenderer,"X",x+cell/2,y+cell/2-4,0xfff4cf80);if((v&16)!=0)c.drawCenteredTextWithShadow(textRenderer,"W",x+cell/2,y+cell/2-4,0xffffffff);if(i==chosen)c.drawBorder(x,y,cell,cell,0xffffff80);}
  c.drawCenteredTextWithShadow(textRenderer,"Green: level  •  blue: water  •  brown: elevation",width/2,top+9*cell+5,0xffbacbbb);
  c.drawCenteredTextWithShadow(textRenderer,"Sonar contacts: "+data.getInt("MapContacts267")+"  |  W: walker  X: target",width/2,top+9*cell+17,0xffbacbbb);
  super.render(c,mx,my,delta);
 }
}
