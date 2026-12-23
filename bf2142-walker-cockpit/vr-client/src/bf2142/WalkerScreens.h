#pragma once
// Live camera screens for the Riesig's sealed cockpit (mods/RiesigCockpit).
// One extra world view per frame, taken from the pilot's own head position, is
// shown on the cockpit's screen meshes while the game itself draws them, so
// frames, sticks and desks cover the picture correctly.
#include "StereoCamera.h"
#include "StereoSession.h"
#include <array>
namespace bfvr::bf2142 {
// Everything in the walker's own space: x right, y up, z forward, metres.
struct WalkerScreen {stereo::Vec3 origin,across,up;float width,height;}; // lower left corner, full edges
const std::array<WalkerScreen,3>& WalkerScreenLayout() noexcept;          // front, left, right
struct WalkerView {stereo::Matrix4 world{};stereo::FovTangents fov{};};
// Camera at the head that just encloses one screen, with a margin for movement until it is shown.
std::optional<WalkerView> MakeWalkerView(const WalkerScreen&,const stereo::Matrix4& walker,const stereo::Vec3& head) noexcept;

bool InstallWalkerScreens(IDirect3DDevice9*,LogFunction);
// -1 outside stereo, 0/1 while an eye is drawn, 2 while an extra view is drawn.
void SetWalkerPass(int pass) noexcept;
// Before the first eye is drawn: turn the newest pictures to the walker's present heading.
void PrepareWalkerScreens(IDirect3DDevice9*,const stereo::Matrix4& walker,const EyeCamera& leftEye);
// After both eyes: which camera is due. False when the screens were not drawn.
bool NextWalkerView(const stereo::Matrix4& walker,const std::array<EyeCamera,2>&,WalkerView*,int* camera) noexcept;
bool CaptureWalkerView(IDirect3DDevice9*,int camera,const WalkerView&,unsigned width,unsigned height);
unsigned WalkerViewsPerFrame() noexcept;
void ResetWalkerScreens() noexcept;
// Pilot of a Riesig only: the walker's own transform.
bool ReadWalkerPilot(stereo::Matrix4* walker);
}
