// Only a bit more colour for Prince of Persia (made for this mod). Needs no depth, so nothing can blink.
#include "ReShade.fxh"
uniform float Colour < ui_type="slider"; ui_min=0; ui_max=1; ui_label="More colour"; > = 0.30;
// Now and then the game shows a finished picture a second time. 4 dark marked pixels in the bottom left corner tell, so the colour is never added twice; the last picture stays instead.
texture jcLast { Width=BUFFER_WIDTH; Height=BUFFER_HEIGHT; Format=RGBA8; }; sampler sjcLast { Texture=jcLast; };
float3 markOf(int i){ return i==0?float3(9,2,13):i==1?float3(1,11,4):i==2?float3(12,7,1):float3(3,1,10); }
void vs(in uint id:SV_VertexID,out float4 p:SV_Position,out float2 uv:TEXCOORD0,out nointerpolation float again:TEXCOORD1){ uv=float2(id==2?2:0,id==1?2:0); p=float4(uv*float2(2,-2)+float2(-1,1),0,1); float e=0; [unroll] for(int i=0;i<4;i++) e+=dot(abs(tex2Dfetch(ReShade::BackBuffer,int2(i,BUFFER_HEIGHT-1)).rgb*255-markOf(i)),1); again=e<6; }
float4 colour(float4 v:SV_Position,float2 uv:TEXCOORD0,nointerpolation float again:TEXCOORD1):SV_Target {
  int2 q=int2(v.xy); if(q.y==BUFFER_HEIGHT-1&&q.x<4) return float4(markOf(q.x)/255,1);
  if(again>.5) return tex2D(sjcLast,uv);
  float3 c=tex2D(ReShade::BackBuffer,uv).rgb; float m=dot(c,float3(.2126,.7152,.0722)),s=max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b));
  return float4(saturate(lerp(m.xxx,c,1+Colour*(1-s))),1); }   // pale colours gain most, strong ones do not go neon
float4 keep(float4 v:SV_Position,float2 uv:TEXCOORD):SV_Target { return tex2D(ReShade::BackBuffer,uv); }
technique JustColour { pass { VertexShader=vs; PixelShader=colour; } pass { VertexShader=PostProcessVS; PixelShader=keep; RenderTarget=jcLast; } }
