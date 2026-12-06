package dev.arachnid;

/** Shared physical console layout. The client and server use identical hit regions. */
final class CockpitLayout251 {
 static final int COLS=6,ROWS=6,COUNT=COLS*ROWS;
 static final double LEFT=-.57,FRONT=-2.04,WIDTH=1.14,DEPTH=.72,Y=1.74;
 static final double DX=WIDTH/COLS,DZ=DEPTH/ROWS;
 static final String[] LABEL={"HEAVY","HE","INCEND","CHARGE","ARTY","PREC",
 "ARM","MG","MSL","RELOAD","VENT","REPAIR",
 "POWER","ECO","COUNTER","SIEGE","CROUCH","LOCK",
 "RADAR","HUD","SUPPLY","CARGO","CRAFT","ORDERS",
 "CREW","MODULE","AUTO","SYSTEM","LOCKER","EJECT", "LOAD","ARMOR","SPARE","COOL","RESTART","MAINT"};
 static final int[] COLOR={0xd3bd7c,0xd3bd7c,0xd3bd7c,0xd3bd7c,0xd3bd7c,0xd3bd7c,
 0xca7059,0xbba479,0xbba479,0x7db6c9,0x7db6c9,0x7db6c9,
 0x87bd7b,0x87bd7b,0x87bd7b,0x87bd7b,0x87bd7b,0x87bd7b,
 0x7db6c9,0x7db6c9,0x7db6c9,0x7db6c9,0x7db6c9,0x7db6c9,
 0xa3a5bd,0xa3a5bd,0x87bd7b,0xa3a5bd,0xa3a5bd,0xca7059,0x7db6c9,0x7db6c9,0x7db6c9,0x7db6c9,0x87bd7b,0x7db6c9};
 static boolean validInput(int a,boolean trailing){return a>=0&&a<=3&&!trailing;}
 static double x(int i){return LEFT+(i%COLS+.5)*DX;}
 static double z(int i){return FRONT+(i/COLS+.5)*DZ;}
 static int at(double x,double z){
  if(!Double.isFinite(x)||!Double.isFinite(z)||x<LEFT||z<FRONT||x>=LEFT+WIDTH||z>=FRONT+DEPTH)return -1;
  int c=(int)((x-LEFT)/DX),r=(int)((z-FRONT)/DZ),i=r*COLS+c;
  return i>=0&&i<COUNT&&Math.abs(x-x(i))<=DX*.43&&Math.abs(z-z(i))<=DZ*.39?i:-1;
 }
 static int ray(double x,double y,double z,double dx,double dy,double dz){
  if(!Double.isFinite(y)||!Double.isFinite(dx)||!Double.isFinite(dy)||!Double.isFinite(dz)||dy>=-.001)return -1;
  double t=(Y-y)/dy;if(t<0||t>1.65)return -1;return at(x+dx*t,z+dz*t);
 }
}
