// A walker turning and walking inside a coloured room, its real screen layout, two eyes and the extra cameras.
// Every pixel on a screen must show the wall colour that lies exactly behind it as seen from the pilot's head.
#include "WalkerScreens.h"
#include "TrackingMath.h"
#include "WalkerMesh.inl"
#include <MinHook.h>
#include <wrl/client.h>
#include <cmath>
#include <cstdio>
#include <cstdarg>
#include <fstream>
#include <vector>
using namespace bfvr;using namespace bfvr::bf2142;using Microsoft::WRL::ComPtr;using stereo::Vec3;using stereo::Matrix4;
namespace bfvr::bf2142 {void TestWalkerLayer(float);bool ReadWalkerPilot(Matrix4*){return false;}}
namespace {
constexpr unsigned size=1024;constexpr float room=60;
IDirect3DDevice9* device=nullptr;unsigned logged=0;
void Log(const char* f,...){++logged;va_list a;va_start(a,f);vprintf(f,a);va_end(a);puts("");}
struct V{float x,y,z;DWORD c;float u,v;};
ComPtr<IDirect3DVertexBuffer9> vb[3];ComPtr<IDirect3DIndexBuffer9> ib[3];unsigned tris[3],verts[3];
void Strip(std::vector<V>& out,std::vector<WORD>& index,const WalkerScreen& s,unsigned n,float u0,float u1){
 const unsigned first=unsigned(out.size()),count=n+2;
 for(unsigned i=0;i<count;++i){const float a=float(i/2)/float((count-1)/2),b=float(i&1);
  out.push_back({s.origin.x+s.across.x*a+s.up.x*b,s.origin.y+s.across.y*a+s.up.y*b,s.origin.z+s.across.z*a+s.up.z*b,0xffffffff,u0+(u1-u0)*a,1-b});}
 for(unsigned i=0;i<n;++i)for(unsigned k=0;k<3;++k)index.push_back(WORD(first+i+k));
}
bool Upload(int slot,const std::vector<V>& v,const std::vector<WORD>& i){
 void* p=nullptr;tris[slot]=unsigned(i.size()/3);verts[slot]=unsigned(v.size());
 if(FAILED(device->CreateVertexBuffer(UINT(v.size()*sizeof(V)),0,D3DFVF_XYZ|D3DFVF_DIFFUSE|D3DFVF_TEX1,D3DPOOL_MANAGED,&vb[slot],nullptr))||FAILED(device->CreateIndexBuffer(UINT(i.size()*2),0,D3DFMT_INDEX16,D3DPOOL_MANAGED,&ib[slot],nullptr)))return false;
 vb[slot]->Lock(0,0,&p,0);memcpy(p,v.data(),v.size()*sizeof(V));vb[slot]->Unlock();ib[slot]->Lock(0,0,&p,0);memcpy(p,i.data(),i.size()*2);ib[slot]->Unlock();return true;
}
// Walls at +-room; colour is linear across each wall, so it can be worked out for any direction.
Vec3 WallColor(int wall,float along,float height){const float a=along/room*.5f+.5f,h=height/room*.5f+.5f;return {20+200*a,20+200*h,40.f+45*wall};}
DWORD Pack(const Vec3& c){return D3DCOLOR_XRGB(int(c.x+.5f),int(c.y+.5f),int(c.z+.5f));}
Vec3 Expect(const Vec3& at,const Vec3& d){
 float best=1e9f;Vec3 r{};const float dir[]={d.x,d.z},pos[]={at.x,at.z};
 for(int w=0;w<4;++w){const int axis=w&1;const float side=w&2?-room:room;if(std::abs(dir[axis])<1e-6f)continue;const float t=(side-pos[axis])/dir[axis];
  if(t<=0||t>=best)continue;const float along=pos[1-axis]+dir[1-axis]*t;if(std::abs(along)>room)continue;best=t;r=WallColor(w,along,at.y+d.y*t);}
 return r;
}
void Scene(const EyeCamera& camera,const Matrix4& walker){
 device->BeginScene();device->Clear(0,nullptr,D3DCLEAR_TARGET,0xff000000,1,0);
 D3DMATRIX one{};for(int i=0;i<4;++i)one.m[i][i]=1;const auto view=InverseRigid(camera.world);
 device->SetTransform(D3DTS_WORLD,&one);device->SetTransform(D3DTS_VIEW,reinterpret_cast<const D3DMATRIX*>(&*view));device->SetTransform(D3DTS_PROJECTION,reinterpret_cast<const D3DMATRIX*>(&camera.projection));
 device->SetVertexShader(nullptr);device->SetPixelShader(nullptr);device->SetTexture(0,nullptr);device->SetFVF(D3DFVF_XYZ|D3DFVF_DIFFUSE|D3DFVF_TEX1);
 device->SetRenderState(D3DRS_ZENABLE,FALSE);device->SetRenderState(D3DRS_LIGHTING,FALSE);device->SetRenderState(D3DRS_CULLMODE,D3DCULL_NONE);device->SetRenderState(D3DRS_ALPHABLENDENABLE,FALSE);
 device->SetTextureStageState(0,D3DTSS_COLOROP,D3DTOP_SELECTARG1);device->SetTextureStageState(0,D3DTSS_COLORARG1,D3DTA_DIFFUSE);
 for(int w=0;w<4;++w){V q[4];for(int i=0;i<4;++i){const float a=(i&1?room:-room),h=(i&2?room:-room),s=w&2?-room:room;q[i]=w&1?V{a,h,s,Pack(WallColor(w,a,h)),0,0}:V{s,h,a,Pack(WallColor(w,a,h)),0,0};}
  device->DrawPrimitiveUP(D3DPT_TRIANGLESTRIP,2,q,sizeof(V));}
 device->SetTransform(D3DTS_WORLD,reinterpret_cast<const D3DMATRIX*>(&walker));
 for(int i=0;i<3;++i){device->SetStreamSource(0,vb[i].Get(),0,sizeof(V));device->SetIndices(ib[i].Get());device->DrawIndexedPrimitive(D3DPT_TRIANGLELIST,0,0,verts[i],0,tris[i]);}
 device->EndScene();
}
bool ReadBack(std::vector<DWORD>& out){
 ComPtr<IDirect3DSurface9> back,copy;D3DLOCKED_RECT r{};
 if(FAILED(device->GetBackBuffer(0,0,D3DBACKBUFFER_TYPE_MONO,&back))||FAILED(device->CreateOffscreenPlainSurface(size,size,D3DFMT_X8R8G8B8,D3DPOOL_SYSTEMMEM,&copy,nullptr))||FAILED(device->GetRenderTargetData(back.Get(),copy.Get()))||FAILED(copy->LockRect(&r,nullptr,D3DLOCK_READONLY)))return false;
 out.resize(size*size);for(unsigned y=0;y<size;++y)memcpy(&out[y*size],static_cast<BYTE*>(r.pBits)+y*r.Pitch,size*4);copy->UnlockRect();return true;
}
void Save(const char* name,const std::vector<DWORD>& p){
 BITMAPFILEHEADER h{};BITMAPINFOHEADER i{};h.bfType=0x4d42;h.bfOffBits=sizeof(h)+sizeof(i);h.bfSize=h.bfOffBits+size*size*4;i.biSize=sizeof(i);i.biWidth=size;i.biHeight=-int(size);i.biPlanes=1;i.biBitCount=32;
 std::ofstream f(name,std::ios::binary);f.write(reinterpret_cast<char*>(&h),sizeof(h));f.write(reinterpret_cast<char*>(&i),sizeof(i));f.write(reinterpret_cast<const char*>(p.data()),size*size*4);
}
Matrix4 Walker(int frame){ // turning 1.2 degrees a frame, leaning and bobbing while it walks
 const float yaw=.4f+frame*.021f,roll=.05f*std::sin(frame*.4f),cy=std::cos(yaw),sy=std::sin(yaw),cr=std::cos(roll),sr=std::sin(roll);Matrix4 y{},r{};
 y.values[0][0]=cy;y.values[0][2]=-sy;y.values[1][1]=1;y.values[2][0]=sy;y.values[2][2]=cy;y.values[3][3]=1;
 r.values[0][0]=cr;r.values[0][1]=sr;r.values[1][0]=-sr;r.values[1][1]=cr;r.values[2][2]=1;r.values[3][3]=1;
 auto m=Multiply(r,y);m.values[3][0]=2+frame*.03f;m.values[3][1]=4+.05f*std::sin(frame*.8f);m.values[3][2]=-3;return m;
}
EyeCamera Eye(const Matrix4& walker,const Vec3& local,float yaw){
 Matrix4 m{};const float c=std::cos(yaw),s=std::sin(yaw);m.values[0][0]=c;m.values[0][2]=-s;m.values[1][1]=1;m.values[2][0]=s;m.values[2][2]=c;m.values[3][0]=local.x;m.values[3][1]=local.y;m.values[3][2]=local.z;m.values[3][3]=1;
 return *MakeEyeCamera({Multiply(m,walker),.02f,500},{}, {},{-1.1f,1.1f,.9f,-1.1f});
}
}
int main(int argc,char** argv){
 const bool ex=argc>1&&!strcmp(argv[1],"--ex");
 HWND window=CreateWindowExW(0,L"STATIC",L"Hidden walker screen check",WS_OVERLAPPED,0,0,64,64,nullptr,nullptr,GetModuleHandleW(nullptr),nullptr);
 ComPtr<IDirect3D9> api;api.Attach(Direct3DCreate9(D3D_SDK_VERSION));if(!api)return 77;
 D3DPRESENT_PARAMETERS p{};p.Windowed=TRUE;p.SwapEffect=D3DSWAPEFFECT_DISCARD;p.hDeviceWindow=window;p.BackBufferWidth=p.BackBufferHeight=size;p.BackBufferFormat=D3DFMT_X8R8G8B8;p.PresentationInterval=D3DPRESENT_INTERVAL_IMMEDIATE;
 // The game may ask for a pure device, which refuses state queries: the screens must work there too.
 if(FAILED(api->CreateDevice(0,D3DDEVTYPE_HAL,window,D3DCREATE_HARDWARE_VERTEXPROCESSING|(ex?0:D3DCREATE_PUREDEVICE),&p,&device)))return 77;
 if(MH_Initialize()!=MH_OK||!InstallWalkerScreens(device,Log))return 1;
 const auto& s=WalkerScreenLayout();std::vector<V> v;std::vector<WORD> i;bool ok=true;
 {std::vector<V> cv;std::vector<WORD> ci;WalkerScreen wall{{-3,-1,.25f},{6,0,0},{0,5,0},6,5};Strip(cv,ci,wall,walkerMesh::capsule,0,1);for(auto& x:cv)x.c=0xffff00ff;ok&=Upload(0,cv,ci);} // the capsule: magenta, right in front of the camera
 Strip(v,i,s[0],walkerMesh::front,0,1);ok&=Upload(1,v,i);v.clear();i.clear();
 Strip(v,i,s[1],1000,0,.5f);Strip(v,i,s[2],walkerMesh::sides-1000,.5f,1);ok&=Upload(2,v,i);
 if(!ok)return 1;
 TestWalkerLayer(0);
 double worst=0,sum=0;size_t checked=0,perScreen[3]{};int turnError=0;
 std::vector<DWORD> image;std::array<EyeCamera,2> eyes{};
 const auto frame=[&](int n,const Vec3& head,float yaw,bool pilot){
  const auto walker=Walker(n);const float c=std::cos(yaw)*.032f,sn=std::sin(yaw)*.032f;
  for(int e=0;e<2;++e){const float k=e?1.f:-1.f;eyes[e]=Eye(walker,{head.x+c*k,head.y,head.z-sn*k},yaw);SetWalkerPass(e);if(!e&&pilot)PrepareWalkerScreens(device,walker,eyes[0]);Scene(eyes[e],walker);}
  if(!ReadBack(image))ok=false;
  WalkerView view;int camera=0;
  if(NextWalkerView(walker,eyes,&view,&camera)){SetWalkerPass(2);const auto cam=MakeEyeCamera({view.world,.04f,400},{}, {},view.fov);if(!cam){ok=false;}else{Scene(*cam,walker);ok&=CaptureWalkerView(device,camera,view,size,size);}}
  SetWalkerPass(-1);
 };
 const Vec3 heads[]={{0,1.25f,0},{.12f,1.18f,.08f},{-.10f,1.36f,-.15f}};const float looks[]={0,-1.f,1.f};
 for(int n=0;n<60;++n){
  const Vec3 head{heads[n/20].x,heads[n/20].y+.0008f*(n%20),heads[n/20].z};const float yaw=looks[n%3];frame(n,head,yaw,true);
  if(n%20<8)continue; // every camera has had its turn since the head moved
  const auto walker=Walker(n);const auto toWalker=InverseRigid(walker);const auto eye=Multiply(eyes[1].world,*toWalker);const auto& pr=eyes[1].projection.values;
  for(unsigned y=4;y<size;y+=9)for(unsigned x=4;x<size;x+=9){
   const float rx=((x+.5f)/size*2-1-pr[2][0])/pr[0][0],ry=(1-(y+.5f)/size*2-pr[2][1])/pr[1][1];Vec3 r{};float* rr=&r.x;for(int a=0;a<3;++a)rr[a]=rx*eye.values[0][a]+ry*eye.values[1][a]+eye.values[2][a];
   const Vec3 e{eye.values[3][0],eye.values[3][1],eye.values[3][2]};
   for(int k=0;k<3;++k){const auto& q=s[k];const Vec3 nrm{q.across.y*q.up.z-q.across.z*q.up.y,q.across.z*q.up.x-q.across.x*q.up.z,q.across.x*q.up.y-q.across.y*q.up.x};
    const float den=nrm.x*r.x+nrm.y*r.y+nrm.z*r.z;if(std::abs(den)<1e-5f)continue;const Vec3 w{q.origin.x-e.x,q.origin.y-e.y,q.origin.z-e.z};const float t=(nrm.x*w.x+nrm.y*w.y+nrm.z*w.z)/den;if(t<=0)continue;
    const Vec3 h{e.x+r.x*t,e.y+r.y*t,e.z+r.z*t},l{h.x-q.origin.x,h.y-q.origin.y,h.z-q.origin.z};
    const float a=(l.x*q.across.x+l.y*q.across.y+l.z*q.across.z)/(q.width*q.width),b=(l.x*q.up.x+l.y*q.up.y+l.z*q.up.z)/(q.height*q.height);if(a<.02f||a>.98f||b<.02f||b>.98f)continue;
    const Vec3 d{h.x-head.x,h.y-head.y,h.z-head.z};Vec3 dw{},at{};float *pd=&dw.x,*pa=&at.x;for(int c=0;c<3;++c){pd[c]=d.x*walker.values[0][c]+d.y*walker.values[1][c]+d.z*walker.values[2][c];pa[c]=head.x*walker.values[0][c]+head.y*walker.values[1][c]+head.z*walker.values[2][c]+walker.values[3][c];}
    const Vec3 want=Expect(at,dw);const DWORD g=image[y*size+x];const float er=std::max({std::abs(want.x-float(g>>16&255)),std::abs(want.y-float(g>>8&255))}),eb=std::abs(want.z-float(g&255));
    if(want.x<24||want.x>216)continue; // wall corners: two colours in one pixel
    ++checked;++perScreen[k];sum+=er;worst=std::max(worst,double(er));if(eb>3||er>6)++turnError;
   }
  }
 }
 // One level of colour is 0.6 m on a wall 60 m away: about half a degree.
 printf("Screen pixels checked: %zu (front %zu, left %zu, right %zu); mean error %.2f levels, worst %.1f, wrong %d\n",checked,perScreen[0],perScreen[1],perScreen[2],sum/double(checked?checked:1),worst,turnError);
 ok&=checked>20000&&perScreen[1]>2000&&perScreen[2]>2000&&turnError==0;
 TestWalkerLayer(1);for(int n=60;n<70;++n)frame(n,heads[0],n<69?0.f:0.f,true);
 if(argc>2)Save(argv[2],image);
 // Not piloting: the native draw must be untouched, white fixture screens.
 frame(70,heads[0],0,false);const DWORD center=image[(size*66/100)*size+size/2];ok&=(center&0xffffff)==0xffffff;printf("Outside the seat the screen mesh keeps the game's own look: %06lx\n",center&0xffffffUL);
 ResetWalkerScreens();const HRESULT reset=device->Reset(&p);if(FAILED(reset)){printf("Reset failed %08lx\n",reset);ok=false;}
 for(int n=71;n<90;++n)frame(n,heads[0],0,true);
 const DWORD again=image[(size*66/100)*size+size/2]&0xffffff;ok&=again!=0xffffff&&again!=0xff00ff;printf("After a device reset the picture is back: %06lx\n",again);
 ResetWalkerScreens();puts(ok?"Walker screens passed.":"Walker screens FAILED.");return ok?0:1;
}
