#version 150
in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV2;
in vec3 Normal;
uniform sampler2D Sampler2;
uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform vec3 ChunkOffset;
uniform int FogShape;
uniform vec3 HullOrigin;
uniform vec2 HullRotation;
out float distToEye;
out vec4 baseColor;
out vec3 baseLight;
out vec2 atlasUV;
out vec3 hullLocal;
void main(){
 vec3 pos=Position+ChunkOffset;
 vec4 view=ModelViewMat*vec4(pos,1.0);
 gl_Position=ProjMat*view;
 distToEye=FogShape==0?length(view.xyz):max(length(view.xz),abs(view.y));
 baseColor=Color;
 baseLight=texelFetch(Sampler2,UV2/16,0).rgb;
 atlasUV=UV0;
 vec3 d=pos-HullOrigin;
 hullLocal=vec3(d.x*HullRotation.x+d.z*HullRotation.y,d.y,-d.x*HullRotation.y+d.z*HullRotation.x)/1.5;
}
