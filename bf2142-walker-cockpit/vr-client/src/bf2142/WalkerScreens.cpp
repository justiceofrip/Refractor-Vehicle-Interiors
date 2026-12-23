#include "WalkerScreens.h"
#include "TrackingMath.h"
#include "WalkerMesh.inl"
#include <MinHook.h>
#include <d3dcompiler.h>
#include <wrl/client.h>
#include <algorithm>
#include <cmath>
#include <cstdlib>
namespace bfvr::bf2142 {
namespace {
using Microsoft::WRL::ComPtr;using stereo::Vec3;using stereo::Matrix4;
constexpr char composeProgram[]=R"(
sampler2D feed : register(s0);
float4 origin : register(c0);
float4 across : register(c1);
float4 rise : register(c2);
float4 camX : register(c3);
float4 camY : register(c4);
float4 camZ : register(c5);
float4 projection : register(c6);
float4 glass : register(c7);
float segment(float2 p,float2 a,float2 b){float2 e=b-a;return length(p-a-e*saturate(dot(p-a,e)/dot(e,e)));}
float4 main(float2 uv:TEXCOORD0):COLOR0 {
 float3 d=origin.xyz+across.xyz*uv.x+rise.xyz*(1-uv.y);
 float3 c=float3(dot(d,camX.xyz),dot(d,camY.xyz),dot(d,camZ.xyz));
 float2 n=c.xy/max(c.z,.001)*projection.xy+projection.zw;
 float3 color=tex2D(feed,.5+float2(n.x,-n.y)*.5).rgb;
 // The picture layer of make_screens.py: fine lines, dark rounded rim, corner marks.
 float2 p=uv*glass.xy,q=abs(p-glass.xy*.5),h=glass.xy*.5;
 float2 k=q-(h-glass.z);float rim=max(0,glass.z-(length(max(k,0))+min(max(k.x,k.y),0)));
 float lines=.5+.5*cos(6.2831853*p.y/glass.w);float band=(uv.y-.36)/.10;
 float a=origin.w*(.045+.115*lines+.030*exp(-band*band)+.50*exp(-rim/.022)+.12*exp(-rim/.10));
 color=lerp(color,float3(9,20,18)/255,saturate(a));
 float2 m=h-.060-q;
 float s=min(min(segment(m,float2(0,.085),float2(0,.030)),segment(m,float2(0,.030),float2(.030,0))),segment(m,float2(.030,0),float2(.085,0)));
 s=min(s,min(segment(q,float2(0,h.y-.060),float2(.012,h.y-.060)),segment(q,float2(h.x-.060,0),float2(h.x-.060,.012))));
 color=lerp(color,float3(150,196,180)/255,origin.w*.55*saturate((.0016-s)/.0008));
 return float4(color,1);
})";
constexpr char showProgram[]="sampler2D s:register(s0);float4 main(float2 uv:TEXCOORD0):COLOR0{return float4(tex2D(s,uv).rgb,1);}";
using DrawIndexed=HRESULT(STDMETHODCALLTYPE*)(IDirect3DDevice9*,D3DPRIMITIVETYPE,INT,UINT,UINT,UINT,UINT);
DrawIndexed originalDraw=nullptr;LogFunction logger=nullptr;
int pass=-1;bool pilot=false,seen=false,everSeen=false,failed=false;unsigned turn=0,perFrame=1;ULONGLONG lastSeen=0;
struct Feed{ComPtr<IDirect3DTexture9> texture;ComPtr<IDirect3DSurface9> surface;WalkerView view;Matrix4 projection{};bool ready=false;};
std::array<Feed,3> feeds;
// Front on its own sheet; left and right share one, left half first.
struct Sheet{ComPtr<IDirect3DTexture9> texture;ComPtr<IDirect3DSurface9> surface;};
std::array<Sheet,2> sheets;constexpr unsigned sheetWidth[]={1600,1600},sheetHeight[]={1192,832};
ComPtr<IDirect3DPixelShader9> compose,show;ComPtr<IDirect3DStateBlock9> drawState;IDirect3DDevice9* owner=nullptr;bool sheetsReady=false;
unsigned feedWidth=0,feedHeight=0;float layer=1; // picture layer strength

Vec3 Sub(const Vec3& a,const Vec3& b){return {a.x-b.x,a.y-b.y,a.z-b.z};}
float Dot(const Vec3& a,const Vec3& b){return a.x*b.x+a.y*b.y+a.z*b.z;}
Vec3 Row(const Matrix4& m,int i){return {m.values[i][0],m.values[i][1],m.values[i][2]};}
Vec3 Turn(const Vec3& v,const Matrix4& m){return {v.x*m.values[0][0]+v.y*m.values[1][0]+v.z*m.values[2][0],
 v.x*m.values[0][1]+v.y*m.values[1][1]+v.z*m.values[2][1],v.x*m.values[0][2]+v.y*m.values[1][2]+v.z*m.values[2][2]};}
// The head in walker space, kept inside the capsule: a stray tracking sample must not blow the picture up.
Vec3 LocalHead(const Matrix4& walker,const Vec3& world){
 const Vec3 d=Sub(world,Row(walker,3));Vec3 h{Dot(d,Row(walker,0)),Dot(d,Row(walker,1)),Dot(d,Row(walker,2))};
 if(!std::isfinite(h.x+h.y+h.z))return {0,1.25f,0};
 return {std::clamp(h.x,-.45f,.45f),std::clamp(h.y,.85f,1.70f),std::clamp(h.z,-.60f,.45f)};
}
bool CompileShader(IDirect3DDevice9* d,const char* text,size_t bytes,const char* profile,ComPtr<IDirect3DPixelShader9>& out){
 ComPtr<ID3DBlob> code,error;
 if(FAILED(D3DCompile(text,bytes,"Riesig screens",nullptr,nullptr,"main",profile,D3DCOMPILE_OPTIMIZATION_LEVEL3,0,&code,&error))){
  if(logger)logger("Walker screens: shader %s failed: %s",profile,error?static_cast<const char*>(error->GetBufferPointer()):"unknown");return false;}
 return SUCCEEDED(d->CreatePixelShader(static_cast<const DWORD*>(code->GetBufferPointer()),&out));
}
void ShowState(IDirect3DDevice9* d,IDirect3DTexture9* picture){
 d->SetPixelShader(show.Get());d->SetTexture(0,picture);
 d->SetSamplerState(0,D3DSAMP_MINFILTER,D3DTEXF_LINEAR);d->SetSamplerState(0,D3DSAMP_MAGFILTER,D3DTEXF_LINEAR);d->SetSamplerState(0,D3DSAMP_MIPFILTER,D3DTEXF_NONE);
 d->SetSamplerState(0,D3DSAMP_ADDRESSU,D3DTADDRESS_CLAMP);d->SetSamplerState(0,D3DSAMP_ADDRESSV,D3DTADDRESS_CLAMP);d->SetSamplerState(0,D3DSAMP_SRGBTEXTURE,FALSE);
 d->SetRenderState(D3DRS_SRGBWRITEENABLE,FALSE);d->SetRenderState(D3DRS_FOGENABLE,FALSE);d->SetRenderState(D3DRS_ALPHABLENDENABLE,FALSE);
 d->SetRenderState(D3DRS_ALPHATESTENABLE,FALSE);
}
bool Prepare(IDirect3DDevice9* d){
 if(owner&&owner!=d)ResetWalkerScreens();
 owner=d;if(failed)return false;
 if(!compose&&(!CompileShader(d,composeProgram,sizeof(composeProgram)-1,"ps_3_0",compose)||!CompileShader(d,showProgram,sizeof(showProgram)-1,"ps_2_0",show))){failed=true;return false;}
 for(unsigned i=0;i<2;++i)if(!sheets[i].texture){
  if(FAILED(d->CreateTexture(sheetWidth[i],sheetHeight[i],1,D3DUSAGE_RENDERTARGET,D3DFMT_A8R8G8B8,D3DPOOL_DEFAULT,&sheets[i].texture,nullptr))||
     FAILED(sheets[i].texture->GetSurfaceLevel(0,&sheets[i].surface))){sheets[i]={};failed=true;return false;}
 }
 if(!drawState){ // exactly the states touched around one native draw, put back afterwards
  if(FAILED(d->BeginStateBlock()))return false;
  ShowState(d,sheets[0].texture.Get());
  if(FAILED(d->EndStateBlock(&drawState))){failed=true;return false;}
 }
 return true;
}
bool WholeFrameTarget(IDirect3DDevice9* d){ // not a shadow or reflection pass
 ComPtr<IDirect3DSurface9> target;D3DSURFACE_DESC desc{};
 return SUCCEEDED(d->GetRenderTarget(0,&target))&&target&&SUCCEEDED(target->GetDesc(&desc))&&desc.Width==feedWidth&&desc.Height==feedHeight;
}
HRESULT STDMETHODCALLTYPE DrawHook(IDirect3DDevice9* d,D3DPRIMITIVETYPE type,INT base,UINT low,UINT vertices,UINT start,UINT count){
 if(pass<0||!pilot||type!=D3DPT_TRIANGLELIST||(count!=walkerMesh::front&&count!=walkerMesh::sides&&count!=walkerMesh::capsule))return originalDraw(d,type,base,low,vertices,start,count);
 // The extra camera sits where the pilot's head is: his own cabin must not be in the way.
 if(pass==2)return S_OK;
 if(count==walkerMesh::capsule)return originalDraw(d,type,base,low,vertices,start,count);
 if(!everSeen){everSeen=true;if(logger)logger("Walker screens found: %u triangles, %u vertices.",count,vertices);}
 seen=true;lastSeen=GetTickCount64();
 if(!sheetsReady||!drawState||!WholeFrameTarget(d)||FAILED(drawState->Capture()))return originalDraw(d,type,base,low,vertices,start,count);
 ShowState(d,sheets[count==walkerMesh::front?0:1].texture.Get());
 const HRESULT hr=originalDraw(d,type,base,low,vertices,start,count);
 drawState->Apply();return hr;
}
struct TargetScope { // full state, target and depth, as the optic compositor keeps them
 IDirect3DDevice9* d;ComPtr<IDirect3DStateBlock9> block;ComPtr<IDirect3DSurface9> targets[4],depth;unsigned count=1;bool ok=false,scene=false;
 explicit TargetScope(IDirect3DDevice9* device):d(device){
  D3DCAPS9 caps{};if(FAILED(d->GetDeviceCaps(&caps)))return;count=std::min(4u,unsigned(caps.NumSimultaneousRTs));
  if(FAILED(d->CreateStateBlock(D3DSBT_ALL,&block)))return;
  for(unsigned i=0;i<count;++i)d->GetRenderTarget(i,&targets[i]);
  d->GetDepthStencilSurface(&depth);ok=bool(targets[0]);
 }
 ~TargetScope(){
  if(!block)return;if(scene)d->EndScene();
  d->SetDepthStencilSurface(nullptr);for(unsigned i=0;i<count;++i)d->SetRenderTarget(i,targets[i].Get());
  d->SetDepthStencilSurface(depth.Get());block->Apply();
 }
};
}
const std::array<WalkerScreen,3>& WalkerScreenLayout() noexcept {return walkerMesh::screens;}
std::optional<WalkerView> MakeWalkerView(const WalkerScreen& s,const Matrix4& walker,const Vec3& head) noexcept {
 const Vec3 o=Sub(s.origin,head),middle{o.x+(s.across.x+s.up.x)*.5f,0,o.z+(s.across.z+s.up.z)*.5f};
 const float length=std::sqrt(middle.x*middle.x+middle.z*middle.z);if(!(length>.05f))return {};
 const Vec3 forward{middle.x/length,0,middle.z/length},right{forward.z,0,-forward.x},rise{0,1,0};
 stereo::FovTangents f{};bool first=true;
 for(int i=0;i<4;++i){
  Vec3 p=o;if(i&1){p.x+=s.across.x;p.y+=s.across.y;p.z+=s.across.z;}if(i&2){p.x+=s.up.x;p.y+=s.up.y;p.z+=s.up.z;}
  const float z=Dot(p,forward);if(!(z>.08f))return {};
  const float x=Dot(p,right)/z,y=p.y/z;
  if(first){f.left=f.right=x;f.up=f.down=y;first=false;}
  else{f.left=std::min(f.left,x);f.right=std::max(f.right,x);f.down=std::min(f.down,y);f.up=std::max(f.up,y);}
 }
 const float mx=.05f+.06f*(f.right-f.left),my=.05f+.06f*(f.up-f.down);
 f.left=std::max(f.left-mx,-2.5f);f.right=std::min(f.right+mx,2.5f);f.down=std::max(f.down-my,-2.5f);f.up=std::min(f.up+my,2.5f);
 WalkerView v;v.fov=f;const Vec3 rows[]={Turn(right,walker),Turn(rise,walker),Turn(forward,walker)},at=Turn(head,walker);
 for(int i=0;i<3;++i){v.world.values[i][0]=rows[i].x;v.world.values[i][1]=rows[i].y;v.world.values[i][2]=rows[i].z;v.world.values[i][3]=0;}
 v.world.values[3][0]=at.x+walker.values[3][0];v.world.values[3][1]=at.y+walker.values[3][1];v.world.values[3][2]=at.z+walker.values[3][2];v.world.values[3][3]=1;
 return InverseRigid(v.world)?std::optional<WalkerView>(v):std::nullopt;
}
bool InstallWalkerScreens(IDirect3DDevice9* d,LogFunction log){
 logger=log;if(originalDraw)return true;
 wchar_t mode[16]{};GetEnvironmentVariableW(L"BF2142VR_WALKER_SCREENS",mode,16);
 if(!_wcsicmp(mode,L"0")||!_wcsicmp(mode,L"off")){if(log)log("Walker screens: off by request.");return false;}
 if(!_wcsicmp(mode,L"full"))perFrame=4;
 void* target=(*reinterpret_cast<void***>(d))[82];
 if(MH_CreateHook(target,reinterpret_cast<void*>(&DrawHook),reinterpret_cast<void**>(&originalDraw))!=MH_OK||MH_EnableHook(target)!=MH_OK){originalDraw=nullptr;if(log)log("Walker screens: draw connection unavailable.");return false;}
 if(log)log("Walker screens ready: %s.",perFrame==1?"one camera per frame":"every camera every frame");return true;
}
#ifdef BF2142_WALKER_TEST
void TestWalkerLayer(float strength){layer=strength;}
#endif
unsigned WalkerViewsPerFrame() noexcept {return perFrame==1?1u:3u;}
void SetWalkerPass(int value) noexcept {pass=value;if(value<0)pilot=false;}
void PrepareWalkerScreens(IDirect3DDevice9* d,const Matrix4& walker,const EyeCamera& left){
 if(!originalDraw||failed||!d)return;
 pilot=true;seen=false;
 if(GetTickCount64()-lastSeen>400){sheetsReady=false;for(auto& f:feeds)f.ready=false;return;}
 for(const auto& f:feeds)if(!f.ready){sheetsReady=false;return;}
 if(!Prepare(d))return;
 // Middle of the head: 32 mm to the right of the left eye.
 const Vec3 axis=Row(left.world,0),eye=Row(left.world,3);
 const Vec3 head=LocalHead(walker,{eye.x+axis.x*.032f,eye.y+axis.y*.032f,eye.z+axis.z*.032f});
 TargetScope saved(d);if(!saved.ok)return;
 d->SetDepthStencilSurface(nullptr);for(unsigned i=1;i<saved.count;++i)d->SetRenderTarget(i,nullptr);
 d->SetVertexShader(nullptr);d->SetPixelShader(compose.Get());d->SetFVF(D3DFVF_XYZRHW|D3DFVF_TEX1);
 for(auto state:{D3DRS_ZENABLE,D3DRS_ZWRITEENABLE,D3DRS_ALPHATESTENABLE,D3DRS_STENCILENABLE,D3DRS_SCISSORTESTENABLE,D3DRS_FOGENABLE,D3DRS_LIGHTING,
   D3DRS_SRGBWRITEENABLE,D3DRS_ALPHABLENDENABLE,D3DRS_CLIPPLANEENABLE})d->SetRenderState(state,FALSE);
 d->SetRenderState(D3DRS_CULLMODE,D3DCULL_NONE);d->SetRenderState(D3DRS_FILLMODE,D3DFILL_SOLID);d->SetRenderState(D3DRS_COLORWRITEENABLE,15);d->SetRenderState(D3DRS_MULTISAMPLEMASK,0xffffffff);
 d->SetStreamSourceFreq(0,1);d->SetStreamSourceFreq(1,1);
 d->SetSamplerState(0,D3DSAMP_MINFILTER,D3DTEXF_LINEAR);d->SetSamplerState(0,D3DSAMP_MAGFILTER,D3DTEXF_LINEAR);d->SetSamplerState(0,D3DSAMP_MIPFILTER,D3DTEXF_NONE);
 d->SetSamplerState(0,D3DSAMP_ADDRESSU,D3DTADDRESS_CLAMP);d->SetSamplerState(0,D3DSAMP_ADDRESSV,D3DTADDRESS_CLAMP);d->SetSamplerState(0,D3DSAMP_SRGBTEXTURE,FALSE);
 bool good=true;
 for(int i=0;i<3&&good;++i){
  const auto& screen=WalkerScreenLayout()[i];const auto& f=feeds[i];const auto inverse=InverseRigid(f.view.world);if(!inverse){good=false;break;}
  const auto toCamera=Multiply(walker,*inverse);const auto& m=toCamera.values;const Vec3 o=Sub(screen.origin,head);const auto& p=f.projection.values;
  const float constants[8][4]={{o.x,o.y,o.z,layer},{screen.across.x,screen.across.y,screen.across.z,0},{screen.up.x,screen.up.y,screen.up.z,0},
   {m[0][0],m[1][0],m[2][0],0},{m[0][1],m[1][1],m[2][1],0},{m[0][2],m[1][2],m[2][2],0},{p[0][0],p[1][1],p[2][0],p[2][1]},
   {screen.width,screen.height,i?.10f:.11f,i?.0051f:.0055f}};
  for(const auto& row:constants)for(float x:row)if(!std::isfinite(x))good=false;
  const auto& sheet=sheets[i?1:0];const unsigned w=sheetWidth[i?1:0],h=sheetHeight[i?1:0];
  if(good&&i!=2){good=SUCCEEDED(d->SetRenderTarget(0,sheet.surface.Get()));if(good){good=SUCCEEDED(d->BeginScene());saved.scene=good;}}
  if(!good)break;
  const D3DVIEWPORT9 port{i==2?w/2:0,0,i?w/2:w,h,0,1};d->SetViewport(&port);d->SetPixelShaderConstantF(0,&constants[0][0],8);d->SetTexture(0,f.texture.Get());
  struct Vertex{float x,y,z,rhw,u,v;};const float x0=float(port.X)-.5f,x1=x0+float(port.Width),y1=float(h)-.5f;
  const Vertex quad[]={{x0,-.5f,0,1,0,0},{x1,-.5f,0,1,1,0},{x0,y1,0,1,0,1},{x1,y1,0,1,1,1}};
  good=SUCCEEDED(d->DrawPrimitiveUP(D3DPT_TRIANGLESTRIP,2,quad,sizeof(Vertex)));
  if(i!=1){d->EndScene();saved.scene=false;}
 }
 sheetsReady=good;
}
bool NextWalkerView(const Matrix4& walker,const std::array<EyeCamera,2>& eyes,WalkerView* out,int* camera) noexcept {
 if(!originalDraw||failed||!pilot||!seen||!out||!camera)return false;
 const Vec3 a=Row(eyes[0].world,3),b=Row(eyes[1].world,3),head=LocalHead(walker,{(a.x+b.x)*.5f,(a.y+b.y)*.5f,(a.z+b.z)*.5f});
 constexpr int order[]={0,1,0,2}; // the front camera gets every other turn
 const int index=perFrame==1?order[turn%4]:int(turn%3);++turn;
 const auto view=MakeWalkerView(WalkerScreenLayout()[index],walker,head);if(!view)return false;
 *out=*view;*camera=index;return true;
}
bool CaptureWalkerView(IDirect3DDevice9* d,int camera,const WalkerView& view,unsigned width,unsigned height){
 if(camera<0||camera>2||!width||!height)return false;
 if(owner&&owner!=d)ResetWalkerScreens();
 if(width!=feedWidth||height!=feedHeight){for(auto& f:feeds)f={};feedWidth=width;feedHeight=height;sheetsReady=false;}
 owner=d;auto& f=feeds[camera];f.ready=false;
 if(!f.texture&&(FAILED(d->CreateTexture(width,height,1,D3DUSAGE_RENDERTARGET,D3DFMT_A8R8G8B8,D3DPOOL_DEFAULT,&f.texture,nullptr))||FAILED(f.texture->GetSurfaceLevel(0,&f.surface)))){f={};failed=true;return false;}
 const auto projection=stereo::MakeD3D8ProjectionFromFovTangents(view.fov,.1f,1000.f);if(!projection)return false;
 ComPtr<IDirect3DSurface9> back;
 if(FAILED(d->GetBackBuffer(0,0,D3DBACKBUFFER_TYPE_MONO,&back))||FAILED(d->StretchRect(back.Get(),nullptr,f.surface.Get(),nullptr,D3DTEXF_NONE)))return false;
 f.view=view;f.projection=*projection;f.ready=true;return true;
}
void ResetWalkerScreens() noexcept {
 for(auto& f:feeds)f={};for(auto& s:sheets)s={};drawState.Reset();compose.Reset();show.Reset();owner=nullptr;
 sheetsReady=false;seen=false;pilot=false;pass=-1;feedWidth=feedHeight=0;failed=false;lastSeen=0;
}
}
