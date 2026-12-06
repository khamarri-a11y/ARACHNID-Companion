#version 150
#moj_import <fog.glsl>
uniform sampler2D Sampler0;
uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;
uniform int DryBits;
uniform int LampBits;
uniform int SearchOn;
uniform vec2 SearchDir;
uniform vec4 WaterStill;
uniform vec4 WaterFlow;
uniform vec4 WaterOverlay;
in float distToEye;
in vec4 baseColor;
in vec3 baseLight;
in vec2 atlasUV;
in vec3 hullLocal;
out vec4 fragColor;
int room(vec3 p){
 float x=p.x,y=p.y,z=p.z;
 if(y>3.30&&y<4.98&&abs(x)<2.85&&z>-1.32&&z<4.62){
  if(x< -1.65&&z>=2.20&&z<4.34)return 1;
  if(x< -.55)return z>=4.10?14:z<1.18?7:11;
  if(x>.65)return z< -.06?9:z<1.36?8:z<2.92?13:12;
  return 14;
 }
 if(y<=1.45||y>=3.08)return -1;
 if(abs(x)<1.65&&z> -2.28&&z<4.62){
  if(z< -.90)return 0;
  if(z>2.46&&x< -.65)return 4;
  if(z>2.46&&x>.65)return z<3.48?5:6;
  if(z>1.22&&x< -.65)return 2;
  if(z>1.22&&x>.65)return 3;
  return 1;
 }
 if(abs(x)<2.85&&z> -.85&&z<2.42)return x>1.65&&z>=1.06?10:1;
 if(x> -2.85&&x< -1.65&&z>=2.42&&z<4.62)return 1;
 return -1;
}
bool sprite(vec4 bounds){
 return bounds.z>bounds.x&&bounds.w>bounds.y&&all(greaterThanEqual(atlasUV,bounds.xy))&&all(lessThanEqual(atlasUV,bounds.zw));
}
void main(){
 int r=room(hullLocal);
 if(r>=0&&(DryBits&(1<<r))!=0&&(sprite(WaterStill)||sprite(WaterFlow)||sprite(WaterOverlay)))discard;
 float light=0.0;
 if(r>=0&&(LampBits&(1<<r))!=0){
  float dy=abs(hullLocal.y-(hullLocal.y>=3.30?4.90:3.00));
  light=max(light,clamp(0.90-dy*0.25,0.0,1.0));
 }
 if(SearchOn!=0){
  vec3 q=hullLocal-vec3(0.0,3.0,0.0);
  float range=length(q)*1.5;
  vec3 dir=normalize(vec3(SearchDir.x,-0.15,SearchDir.y));
  float cone=smoothstep(0.86,0.97,dot(normalize(q+vec3(0.0001)),dir));
  light=max(light,cone*max(0.0,1.0-range/16.0)*0.95);
 }
 vec4 tex=texture(Sampler0,atlasUV);
 vec4 color=tex*baseColor*ColorModulator;
 color.rgb*=max(baseLight,vec3(light,light*0.96,light*0.89));
 if(color.a<0.1)discard;
 fragColor=linear_fog(color,distToEye,FogStart,FogEnd,FogColor);
}
