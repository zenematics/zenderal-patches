#include "pch.h"

#include <TlHelp32.h>
#define SMOOTHCAM_API_COMMONLIB
#include "SmoothCamAPI.h"
#include <atomic>
#include <cmath>
#include <chrono>
#include <optional>
#include <mutex>
#include <span>
#include <thread>

extern "C" IMAGE_DOS_HEADER __ImageBase;  // this DLL's own base (1.13.1 watch filter)

// ---------------------------------------------------------------------------------------------
// Improved Camera SE 1.1.2.4228, ImprovedCameraSE::TranslateCamera():
//
//     auto upDisplacement = (sneaking ? 0.0f : eyeBoneNode->local.translate.z) + HighHeelsOffset;
//     if (playerState->IsWeaponDrawn())
//         upDisplacement = 0.0f;
//
// so the first-person camera sits higher whenever the weapon is away, and moves in a single
// frame when the weapon state flips - the snap at the end of every sheathe. The inlined
// IsWeaponDrawn() check ends in `jne +4` then `xorps xmm11, xmm11` (upDisplacement = 0):
//   Mode=always : NOP the xorps  -> the raise applies with the weapon drawn too
//   Mode=never  : NOP the jne    -> every path falls into the xorps, no raise at all
//   Mode=off    : leave Improved Camera alone (every build, every patch below)
// The bytes around it are verified first, so any other Improved Camera build is left alone.
//
// ---------------------------------------------------------------------------------------------
// Improved Camera SE 2.0.0.2226 (TimeDateStamp 6ADFE470), CAMERA::Manager::UpdateFOV() (RVA 36700),
// called every frame from CAMERA::Manager::Update():
//
//   it lerps PlayerCamera::worldFOV toward the active profile's FOV for Improved Camera's OWN camera
//   state (manager+1B8h) and writes it into the camera, in every state but two hard-coded ones that
//   take a hands-off path (the current FOV written back unchanged): Free (3) and Cinematic (1Dh).
//   ThirdPerson (9) is not one of them, so in third person SmoothCam's FOV offsets are overwritten
//   each frame (traced 2026-11-08: 94 vs the SmoothCam preset's 69). 2.0 has no setting for it; a
//   FOV table value <= 0 makes the code chase a stale value, not stop.
//
//     367DC  83 F8 03  0F 84 E6 02 00 00   cmp eax,3   ; je 36ACB  (hands-off)
//     367E5  83 F8 1D  0F 84 DD 02 00 00   cmp eax,1Dh ; je 36ACB
//     367EE  F3 0F 10 83 64 02 00 00       movss xmm0,[rbx+264h]  (normal path: lerp + write)
//
//   Those 18 bytes become a jump into a stub that compares eax with 3, 1Dh and every state listed
//   in [ImprovedCamera2] HandsOffFOVStates (default 9 = ThirdPerson) and jumps to 36ACB on a match,
//   else back to 367EE. Nothing else branches into the window (checked in the disassembly). The 24
//   bytes at 367DC are verified first. Re-derive the RVAs from IC's shipped .pdb with
//   `dumpbin /disasm` (symbol ?UpdateFOV@Manager@CAMERA@@) after any Improved Camera update.
//
// Improved Camera SE 2.0.0.2226, CAMERA::Manager::SetMode() (RVA 34A30):
//
//   UpdateCameraState turns Improved Camera's body action into its camera state through a jump table
//   (RVA 34404): Animation, Bathing, BoatRide, CartRide, Fish, Sit, Sleep and View all become the
//   Animation state (0Dh). For that state SetMode forces the camera into first person whenever it is
//   not already there and IC's internal camera lock (manager+18h, RaceMenu / intro cart only) is 0 -
//   nothing in the profile gates it (bEnableFakeFirstPerson = General byte +2 only ADDS forcing for the
//   other third-person states). So Immersive Interactions' "Force 3rd Person" (Game.ForceThirdPerson)
//   is undone within a frame, and sitting is first person with or without No Furniture Camera.
//
//     34B46  8B 43 38             mov eax,[rbx+38h]        (IC camera state)
//     34B49  83 F8 0D  0F 85 ..   cmp eax,0Dh ; jne        (not Animation -> generic branches)
//     34B52  83 7B 18 00  75 7E   cmp [rbx+18h],0 ; jne    (camera lock held -> generic branches)
//     34B58  48 8B CE  E8 ..      mov rcx,rsi ; call PlayerCamera::IsInFirstPerson
//     34B60  84 C0  75 08         test al,al ; jne 34B6C
//     34B64  48 8B CE  E8 ..      mov rcx,rsi ; call PlayerCamera::ForceFirstPerson   <- 5-byte NOP
//     34B6C  C6 83 35 02 00 00 00 mov byte [rbx+235h],0
//
//   ForceFirstPersonAnimations=0 (default) verifies the 45 bytes above and replaces `mov rcx,rsi ; call
//   ForceFirstPerson` with `jmp 34CFB` (= `mov eax,3`: Improved Camera not in control) + nop: in the
//   Animation state with the camera already third person IC steps aside; in first person the branch
//   runs as before (clears [235h], returns CartRide ? 1 : 0), so first-person animations are unchanged.
//   1.3.0 only NOPed the call, which left IC in mode 0 on a third-person camera. Pair it with Animation
//   (13) in HandsOffFOVStates, else IC lerps its fAnimation FOV over SmoothCam's during one.
//
// Improved Camera SE 2.0.0.2226, HOOK::MISC::ForceThirdPerson::func (RVA B3EB0) - the hook IC puts on
// the engine's PlayerCamera::ForceThirdPerson (Papyrus Game.ForceThirdPerson, furniture):
//
//     B3EC3  E8 ..                call REX::Singleton<CAMERA::Manager>::GetSingleton
//     B3EC8  48 8B D8             mov rbx,rax
//     B3ECB  E8 ..                call REX::Singleton<DLLMAIN::Plugin>::GetSingleton
//     B3ED0  48 8B 88 A8 01 00 00 mov rcx,[rax+1A8h]       (General section)
//     B3ED7  80 39 00  74 07      cmp byte [rcx],0 ; je B3EE3   (bEnableBody off -> skip)   <- je becomes jmp
//     B3EDC  C6 83 35 02 00 00 01 mov byte [rbx+235h],1    (pending third-person body)
//     B3EE3  48 83 C4 20 5B C3    add rsp,20h ; pop rbx ; ret
//
//   [235h] is set nowhere else. SetMode reads it: `if ([235h] && [B8h] == 0) { [235h] = 0; [30h] = 1;
//   thirdPerson = true; zoom offsets = -0.275 }` and UpdateCameraState locks the state to ThirdPerson (9)
//   while it is set - that is how every forced third person (a chair, Immersive Interactions' "Force 3rd
//   Person") became IC's head-camera view (mode 2; traced 2026-11-08: cam=9, ic=Animation, icMode=2).
//   TakeOverForcedThirdPerson=0 (default) turns the je into jmp after verifying the 38 bytes from B3EC3,
//   so a forced third person is a plain third person to IC, like the POV key's. The engine call itself
//   still runs.
//
// Improved Camera SE 2.0.0.2226 - the path that actually puts the head camera on a chair (found with the
// 1.4.2 hardware write watch, 2026-11-08; the hook / pending-flag paths above never ran for furniture):
//
//   The Manager embeds a Modifier struct at +20h; its byte +10h (= manager+30h) is "third-person body".
//   Every IC CameraState writes it from OnUpdate(PlayerCamera*, Modifier&) / OnExit(Modifier&) - the
//   folded OnUpdate shared by Furniture, Horse, Dragon... (`mov byte [r8+10h],1`, 3824E), FurnitureState
//   ::OnExit (39695), AnimationState::OnUpdate (3D0C1, from its own byte +8 set in OnEnter). Capture-
//   CameraState passes that byte to SetMode as r8b (`movzx ebp,r8b`, 34A48), and with it set SetMode
//   takes the third-person branch and returns mode 2 once the state's OnEnter has zoomed the third-
//   person camera to -0.275: FurnitureState::OnEnter (395FB) and AnimationState::OnEnter (3CFD3, 3D07C,
//   the latter after a ForceThirdPerson at 3D077 when the vanilla camera was first person; 3CF71 forces
//   third person for Bathing/CartRide/Dialogue/Fish/Swim/View).
//
//   ThirdPersonBody=0 (default): `movzx ebp,r8b` -> `xor ebp,ebp` so SetMode never honours the request
//   (FirstPerson state keeps mode 0/1, every other state returns 3 = IC not in control), and the five
//   zoom / force sites above become NOPs so the vanilla camera is left where the game and SmoothCam put
//   it. HandsOffFOVStates defaults to every IC state but FirstPerson for the same reason.
//
// Improved Camera SE 2.0.0.2226 - where the head camera (mode 2) sits, and its first frame (1.7.0, 2026-11-08):
//
//   CAMERA::ThirdPersonState::OnUpdate (39B60) feeds the profile's Camera/Firstperson {forward, up, right} (or its
//   Combat set with a weapon drawn; ProfileCamera at Plugin+220h) into the Manager's Modifier, and CAMERA::Manager::
//   BasePosition (35EC0) places the camera at SmoothHeadAnchor(head node) + scale * ((forward + 8) * bodyForward +
//   right * bodyRight + (up + 1) * bodyUp). The vanilla first-person camera sits on the root's axis ~120.5 up; the
//   head camera therefore starts ~10 units ahead of it (measured 8.7-10.9 with [campos]), which is the position cut a
//   bite showed. Zen.json's Camera/Firstperson/forward = -10 (main + Combat) puts the two on top of each other; the
//   same offsets reach IC's first-person state only in mode 1 (head bob), which the profile has off.
//
//   Frame order of a scripted forced third person (traced with [campos]): N - IC's Papyrus-side hook raises the
//   pending flag after the camera update, the engine is already ThirdPerson, the camera root still holds the
//   first-person transform; N+1 - IC's update consumes the flag (mode 2, ThirdPersonState entered) but writes no
//   position yet, so the vanilla ThirdPersonState's transform renders: ONE frame from behind the player; N+2 on -
//   the head camera. HoldCameraOnHeadCameraEntry=1 restores the previous frame's camera-root transform in
//   PlayerCharacter::Update (after the camera update) on exactly that frame.
//
// Improved Camera SE 2.0.0.2226 - the near plane in the head camera (1.8.0, 2026-11-09):
//
//   CAMERA::Manager::UpdateNearDistance (36BD0) sets the camera's near plane every frame. In a third-person state
//   not zoomed onto the head it writes fNearDistanceDefault (15). In IC's first-person state, and in a third-person
//   state zoomed to <= -0.27 (the head camera), it follows the profile's pitch rule instead: fNearDistanceMax (15)
//   while the camera looks less than fNearDistanceStartAngle (15 deg) down, lerping to fNearDistanceMin (4) at
//   fNearDistanceEndAngle (50 deg down); Combat set with a weapon drawn; 2.0 for the Sex camera. The smoothed
//   value (lerp 0.15/frame) goes into the NiCamera's fNear and the game's fNearDistance whenever it is more than
//   0.05 off. In the head camera the mouth is ~10 units ahead of the camera, so looking ahead the near plane at 15
//   cuts away the food and the hand for most of a bite (recording 2026-11-08 23:59). HeadCameraNearDistance caps
//   the plane at its value (default 4 = IC's own minimum) while IC's mode is 2, written after IC's update; IC's rule
//   takes the plane back the frame the head camera ends. Plain first person keeps IC's rule.
//
// Improved Camera SE 2.0.0.2326 (TimeDateStamp 6B0895BE, built 2026-11-26; ported 2026-12-05, 1.10.0):
//
//   The same routines recompiled. Every site was re-found with the build's shipped .pdb (`dumpbin /disasm`) and is
//   gated on its own bytes, as for 2226. The Manager's fields did not move (+18h lock, +30h, +38h, +40h -> +1C0h,
//   +1B8h, +235h, +23Ch, +264h); the camera-state enum gained "Stats Menu" at 25, so every later id is one higher
//   (Cinematic 30, SexTFC 34, Unknown 35) and the released lock value is 23h.
//     UpdateFOV (346E0): `mov eax,[rbx+1B8h]` at 347B0, then 23 bytes of IC's own hands-off checks from 347B6
//       (3 Free; `add eax,-30 ; test eax,0FFFFFFFBh` = 30 Cinematic, 34 SexTFC) - the window the stub jump takes.
//       Lerp path 347CD, hands-off path 34A96, its queued FOV `movaps xmm7,xmm1` at 34AA8. The lerp path now
//       stores through GetRuntimeData2 (`movss [rax],xmm7`, 348B9); the hands-off store kept its shape (34B2E).
//       In first person and the third-person family the lerp path also writes the engine's FOV modifier global
//       (HOOK::VARIABLE::fWorldFOVModifier, 34A8D) from the state's FOV-control node - where SmoothCam's per-state
//       offsets live, which is why third person sat at the profile's 100 instead of 85 while this build was
//       unrecognised (2026-11-28 to 12-05).
//     SetMode (328F0): pending block 32963 (je 3296A); Animation branch 32A0A (force call 32A26, `mov eax,3`
//       exit 32AD5). ForceThirdPerson hook func B5130 (je B515A). FurnitureState::OnEnter zoom 379AB;
//       AnimationState::OnEnter 3B9D1 / 3BA33 / 3BABC. Getters: Manager 1B210, Plugin 17C0.
//     BasePosition's head-anchor constants (+8 forward, +1 up) are unchanged, so Zen.json's
//     Camera/Firstperson/forward = -10 still puts the head camera where the first-person camera is.
//
// Debug=1 logs camera / eye-bone / head heights for 90 frames after every weapon-state change, and
// one line whenever the vanilla camera state / FOV changes - on 2.0 with Improved Camera's own
// state and mode (manager+1B8h / +1C0h, read through REX::Singleton<CAMERA::Manager>::GetSingleton),
// plus entry loggers, a byte read-back and a hardware write watch on manager+30h / +235h.

SKSEPluginInfo(
	.Version = REL::Version{ 1, 24, 0, 0 },
	.Name = "ZenICSheatheFix"sv,
	.Author = "Zenderal"sv,
	.StructCompatibility = SKSE::StructCompatibility::Independent,
	.RuntimeCompatibility = SKSE::VersionIndependence::AddressLibrary)

namespace
{
	constexpr auto kIniPath = L"Data/SKSE/Plugins/ZenICSheatheFix.ini";
	constexpr auto kModule = L"ImprovedCameraSE.dll";

	// ------------------------------------------------------------- Improved Camera SE 1.1.2.4228
	constexpr std::uintptr_t kCheckRVA = 0x78276;
	constexpr std::uintptr_t kJneRVA = 0x78280;
	constexpr std::uintptr_t kXorpsRVA = 0x78282;

	// je; sub eax,1; je; cmp eax,1; jne +4;  xorps xmm11,xmm11  ; lea rdx,[rsp+0E8h]
	constexpr std::array<std::uint8_t, 24> kExpected{
		0x74, 0x0A, 0x83, 0xE8, 0x01, 0x74, 0x05, 0x83, 0xF8, 0x01, 0x75, 0x04,
		0x45, 0x0F, 0x57, 0xDB,
		0x48, 0x8D, 0x94, 0x24, 0xE8, 0x00, 0x00, 0x00
	};
	constexpr std::array<std::uint8_t, 4> kNop4{ 0x0F, 0x1F, 0x40, 0x00 };  // nop dword ptr [rax+0]
	constexpr std::array<std::uint8_t, 2> kNop2{ 0x66, 0x90 };              // xchg ax,ax

	// ImprovedCameraSE::GetHeadRotation(), weapon-drawn branch:
	//     if (Headbob().bCombat) { *rotation = fRotationCombat; return false; }  // "Disabled to figure out why weapon node is acting wonky."
	// i.e. head bob never follows the head with a weapon out, so enabling head bob makes the camera
	// switch from fixed to head-following the frame a sheathe ends. CombatHeadbob=1 replaces the
	// branch (20 bytes, up to the shared `return false` tail at +792A0) with a jump to a stub that
	// returns true when bCombat is set.
	constexpr std::uintptr_t kDrawnBranchRVA = 0x7928C;
	constexpr std::uintptr_t kReturnTrueTailRVA = 0x79281;   // mov rbx,[rsp+40h]; add rsp,30h; pop rdi; ret  (al already 1)
	constexpr std::uintptr_t kReturnFalseTailRVA = 0x792A0;  // mov rbx,[rsp+40h]; xor al,al; ...; ret
	constexpr std::array<std::uint8_t, 27> kDrawnBranch{
		0x48, 0x8B, 0x07,                                // mov rax,[rdi]            (m_pluginConfig)
		0x80, 0xB8, 0xA8, 0x02, 0x00, 0x00, 0x00,        // cmp byte [rax+2A8h],0    (Headbob().bCombat)
		0x74, 0x08,                                      // je  +792A0
		0x8B, 0x80, 0xBC, 0x02, 0x00, 0x00,              // mov eax,[rax+2BCh]       (fRotationCombat)
		0x89, 0x03,                                      // mov [rbx],eax
		0x48, 0x8B, 0x5C, 0x24, 0x40, 0x32, 0xC0         // +792A0: mov rbx,[rsp+40h]; xor al,al
	};
	constexpr std::array<std::uint8_t, 13> kReturnTrueTail{
		0xB0, 0x01, 0x48, 0x8B, 0x5C, 0x24, 0x40, 0x48, 0x83, 0xC4, 0x30, 0x5F, 0xC3  // +7927F: mov al,1; ...; ret
	};

	// ------------------------------------------------------------- Improved Camera SE 2.0.0.2226
	constexpr std::uintptr_t kFovSiteRVA = 0x367DC;         // cmp eax,3 / je / cmp eax,1Dh / je   (18 bytes)
	constexpr std::uintptr_t kFovNormalRVA = 0x367EE;       // fall-through: lerp toward the profile FOV, write it
	constexpr std::uintptr_t kFovHandsOffRVA = 0x36ACB;     // write the current FOV back unchanged
	constexpr std::uintptr_t kManagerGetterRVA = 0x2E9C0;   // REX::Singleton<CAMERA::Manager>::GetSingleton()
	constexpr std::size_t    kFovSiteSize = 18;
	constexpr std::array<std::uint8_t, 24> kFovExpected{
		0x83, 0xF8, 0x03, 0x0F, 0x84, 0xE6, 0x02, 0x00, 0x00,  // cmp eax,3   ; je +2E6 -> 36ACB
		0x83, 0xF8, 0x1D, 0x0F, 0x84, 0xDD, 0x02, 0x00, 0x00,  // cmp eax,1Dh ; je +2DD -> 36ACB
		0xF3, 0x0F, 0x10, 0x83, 0x64, 0x02                     // movss xmm0,dword ptr [rbx+264h]
	};
	// CAMERA::Manager::SetMode, Animation-state branch (see the header comment)
	constexpr std::uintptr_t kAnimBranchRVA = 0x34B46;
	constexpr std::uintptr_t kForceFirstPersonCallRVA = 0x34B67;
	constexpr std::array<std::uint8_t, 45> kAnimBranch{
		0x8B, 0x43, 0x38,                          // mov eax,[rbx+38h]
		0x83, 0xF8, 0x0D, 0x0F, 0x85, 0x84, 0x00, 0x00, 0x00,  // cmp eax,0Dh ; jne 34BD6
		0x83, 0x7B, 0x18, 0x00, 0x75, 0x7E,        // cmp dword ptr [rbx+18h],0 ; jne 34BD6
		0x48, 0x8B, 0xCE, 0xE8, 0x40, 0xCB, 0x0E, 0x00,  // mov rcx,rsi ; call IsInFirstPerson (1216A0)
		0x84, 0xC0, 0x75, 0x08,                    // test al,al ; jne 34B6C
		0x48, 0x8B, 0xCE, 0xE8, 0xB4, 0xC9, 0x0E, 0x00,  // mov rcx,rsi ; call ForceFirstPerson (121520)
		0xC6, 0x83, 0x35, 0x02, 0x00, 0x00, 0x00   // mov byte ptr [rbx+235h],0
	};
	constexpr std::uintptr_t kAnimForceRVA = 0x34B64;  // mov rcx,rsi ; call ForceFirstPerson  (8 bytes)
	constexpr std::array<std::uint8_t, 8> kAnimReturn3{
		0xE9, 0x92, 0x01, 0x00, 0x00,  // jmp 34CFB  (mov eax,3 ; epilogue)   34CFB - 34B69 = 192h
		0x0F, 0x1F, 0x00               // nop dword ptr [rax]
	};

	// HOOK::MISC::ForceThirdPerson::func, from the Manager getter to the ret (see the header comment)
	constexpr std::uintptr_t kForceThirdPersonHookRVA = 0xB3EC3;
	constexpr std::uintptr_t kForceThirdPersonJeRVA = 0xB3EDA;
	constexpr std::array<std::uint8_t, 38> kForceThirdPersonHook{
		0xE8, 0xF8, 0xAA, 0xF7, 0xFF,              // call Singleton<CAMERA::Manager>::GetSingleton
		0x48, 0x8B, 0xD8,                          // mov rbx,rax
		0xE8, 0xA0, 0xE6, 0xF4, 0xFF,              // call Singleton<DLLMAIN::Plugin>::GetSingleton
		0x48, 0x8B, 0x88, 0xA8, 0x01, 0x00, 0x00,  // mov rcx,[rax+1A8h]
		0x80, 0x39, 0x00, 0x74, 0x07,              // cmp byte ptr [rcx],0 ; je B3EE3
		0xC6, 0x83, 0x35, 0x02, 0x00, 0x00, 0x01,  // mov byte ptr [rbx+235h],1
		0x48, 0x83, 0xC4, 0x20, 0x5B, 0xC3         // add rsp,20h ; pop rbx ; ret
	};
	constexpr std::uint8_t kJmpShort = 0xEB;

	// SetMode's consumer of the pending flag (1.4.1): `if ([235h]) { if ([B8h] == 0) { [235h]=0; [30h]=1; thirdPerson=true;
	// zoom=-0.275 } ... }`. IgnorePendingThirdPerson=1 turns the first je into jmp, so SetMode never enters third-person
	// body mode from a forced third person, whoever raised the flag.
	constexpr std::uintptr_t kPendingBlockRVA = 0x34A9F;
	constexpr std::uintptr_t kPendingJeRVA = 0x34AA6;
	constexpr std::array<std::uint8_t, 18> kPendingBlock{
		0x80, 0xBB, 0x35, 0x02, 0x00, 0x00, 0x00,  // cmp byte ptr [rbx+235h],0
		0x74, 0x3B,                                // je 34AE3
		0x83, 0xBB, 0xB8, 0x00, 0x00, 0x00, 0x00,  // cmp dword ptr [rbx+0B8h],0
		0x75, 0x1C                                 // jne 34ACD
	};

	// ThirdPersonBody=0 (1.5.0): the request and the five zoom / force sites (see the header comment)
	struct Site
	{
		std::uintptr_t                   contextRVA;
		std::span<const std::uint8_t>    context;
		std::uintptr_t                   patchRVA;
		std::span<const std::uint8_t>    patch;
		const char*                      what;
	};
	constexpr std::array<std::uint8_t, 10> kSetModeArg{ 0x41, 0x0F, 0xB6, 0xE8, 0x48, 0x8B, 0xF2, 0x48, 0x8B, 0xD9 };  // movzx ebp,r8b ; mov rsi,rdx ; mov rbx,rcx
	constexpr std::array<std::uint8_t, 4>  kXorEbp{ 0x31, 0xED, 0x66, 0x90 };                                         // xor ebp,ebp ; nop
	constexpr std::array<std::uint8_t, 24> kFurnitureEnter{
		0x48, 0x8B, 0x04, 0x03,                     // mov rax,[rbx+rax]           (the ThirdPersonState)
		0xC7, 0x40, 0x78, 0xCD, 0xCC, 0x8C, 0xBE,   // mov dword ptr [rax+78h],-0.275
		0xC7, 0x40, 0x74, 0xCD, 0xCC, 0x8C, 0xBE,   // mov dword ptr [rax+74h],-0.275
		0x48, 0x83, 0xC4, 0x20, 0x5B, 0xC3          // add rsp,20h ; pop rbx ; ret
	};
	constexpr std::array<std::uint8_t, 14> kAnimEnterBitmask{
		0x0F, 0x2F, 0x46, 0x74,                     // comiss xmm0,[rsi+74h]
		0x72, 0x08,                                 // jb +8
		0x48, 0x8B, 0xCF, 0xE8, 0x6A, 0x46, 0x0E, 0x00  // mov rcx,rdi ; call ForceThirdPerson
	};
	constexpr std::array<std::uint8_t, 19> kAnimEnterCartRide{
		0x83, 0xFB, 0x05, 0x75, 0x2D,               // cmp ebx,5 ; jne
		0xC7, 0x46, 0x78, 0xCD, 0xCC, 0x8C, 0xBE,   // mov dword ptr [rsi+78h],-0.275
		0xC7, 0x46, 0x74, 0xCD, 0xCC, 0x8C, 0xBE    // mov dword ptr [rsi+74h],-0.275
	};
	constexpr std::array<std::uint8_t, 30> kAnimEnterFromFirstPerson{
		0x84, 0xDB, 0x74, 0x16,                     // test bl,bl ; je +16h
		0x48, 0x8B, 0xCF, 0xE8, 0x64, 0x45, 0x0E, 0x00,  // mov rcx,rdi ; call ForceThirdPerson
		0xC7, 0x46, 0x78, 0xCD, 0xCC, 0x8C, 0xBE,   // mov dword ptr [rsi+78h],-0.275
		0xC7, 0x46, 0x74, 0xCD, 0xCC, 0x8C, 0xBE,   // mov dword ptr [rsi+74h],-0.275
		0xC6, 0x45, 0x08, 0x01                      // mov byte ptr [rbp+8],1
	};
	constexpr std::array<std::uint8_t, 5>  kNop5{ 0x0F, 0x1F, 0x44, 0x00, 0x00 };
	constexpr std::array<std::uint8_t, 14> kNop14{ 0x0F, 0x1F, 0x80, 0x00, 0x00, 0x00, 0x00, 0x0F, 0x1F, 0x80, 0x00, 0x00, 0x00, 0x00 };
	constexpr std::array<std::uint8_t, 19> kNop19{ 0x0F, 0x1F, 0x44, 0x00, 0x00, 0x0F, 0x1F, 0x80, 0x00, 0x00, 0x00, 0x00, 0x0F, 0x1F, 0x80, 0x00, 0x00, 0x00, 0x00 };
	// 1.5.2: the `movzx ebp,r8b` -> `xor ebp,ebp` site (kSetModeArg / kXorEbp) is no longer applied. With it, the
	// request persisted by SetMode's pending block was dropped on every later frame, so a scripted forced third
	// person got IC's head camera for one frame only (traced 2026-11-08 21:28). The head camera needs the -0.275
	// zoom these four sites used to write, so with them NOPed the states' request alone never yields mode 2:
	// chairs, beds and mounts stay vanilla while the scripted path (hook + pending block, which zooms itself) works.
	constexpr std::array<Site, 4> kThirdPersonBodySites{ {
		{ 0x395F7, kFurnitureEnter, 0x395FB, kNop14, "FurnitureState::OnEnter no longer zooms the third-person camera to the head" },
		{ 0x3CF68, kAnimEnterBitmask, 0x3CF71, kNop5, "AnimationState::OnEnter no longer forces third person when coming from Free/Furniture/TweenMenu/ThirdPerson/HorseDismounting/MapMenu" },
		{ 0x3CFCE, kAnimEnterCartRide, 0x3CFD3, kNop14, "AnimationState::OnEnter no longer zooms for the cart ride" },
		{ 0x3D070, kAnimEnterFromFirstPerson, 0x3D077, kNop19, "AnimationState::OnEnter no longer forces third person + zooms when entered from first person" },
	} };

	// UpdateFOV's hands-off path (1.5.2): `if ([264h] > 0) { fov = [264h]; [264h] = 0 }` applies the FOV that
	// TransitionCameraState queued for the new state once per state change, even where the state is hands-off -
	// the furniture camera / head camera then sat at IC's stale lerp (91..95 instead of 100, traced). The
	// `movaps xmm6,xmm1` becomes a nop, so the path writes the camera's current FOV back and nothing else.
	constexpr std::uintptr_t kFovPendingRVA = 0x36ACB;
	constexpr std::uintptr_t kFovPendingMovRVA = 0x36ADD;
	constexpr std::array<std::uint8_t, 34> kFovPending{
		0xF3, 0x0F, 0x10, 0x8B, 0x64, 0x02, 0x00, 0x00,  // movss xmm1,[rbx+264h]
		0x0F, 0x57, 0xC0,                                // xorps xmm0,xmm0
		0x33, 0xF6,                                      // xor esi,esi
		0x0F, 0x2F, 0xC8,                                // comiss xmm1,xmm0
		0x76, 0x09,                                      // jbe 36AE6
		0x0F, 0x28, 0xF1,                                // movaps xmm6,xmm1          <- nop
		0x89, 0xB3, 0x64, 0x02, 0x00, 0x00,              // mov [rbx+264h],esi
		0x40, 0x88, 0xB3, 0x36, 0x02, 0x00, 0x00         // mov byte ptr [rbx+236h],sil
	};
	constexpr std::array<std::uint8_t, 3> kNop3{ 0x0F, 0x1F, 0x00 };

	// CameraFOV=0 (1.5.4): UpdateFOV's two stores into PlayerCamera::worldFOV. The first-person-state store writes
	// IC's lagging lerp every first-person frame; the First Person FOV mod overwrites it a moment later, so it is
	// invisible until the frame the camera leaves first person (chair, scripted third person), when nothing follows
	// and the stale value sticks (traced 2026-11-08: 100 -> 90.96 on a bench, 100 -> 91.82 on a bite; the camera-
	// FOV write watch saw no other writer). With both stores NOPed Improved Camera never writes the camera FOV.
	constexpr std::uintptr_t kFovStoreNormalRVA = 0x368F6;    // mov edi,158h ; movss [rdi+rbp],xmm6 ; mov [rbx+240h],esi
	constexpr std::uintptr_t kFovStoreHandsOffRVA = 0x36B5E;  // same shape at the end of the hands-off path
	constexpr std::array<std::uint8_t, 16> kFovStoreCtx{
		0xBF, 0x58, 0x01, 0x00, 0x00,              // mov edi,158h   (VR offset; SE/AE keep 13Ch in edi)
		0xF3, 0x0F, 0x11, 0x34, 0x2F,              // movss dword ptr [rdi+rbp],xmm6   <- nop
		0x89, 0xB3, 0x40, 0x02, 0x00, 0x00         // mov dword ptr [rbx+240h],esi
	};

	// Debug=1 entry loggers (1.4.1): the first instructions of IC's ForceThirdPerson hook and of SetMode
	constexpr std::uintptr_t kPluginGetterRVA = 0x2570;    // REX::Singleton<DLLMAIN::Plugin>::GetSingleton()
	constexpr std::uintptr_t kFuncEntryRVA = 0xB3EB0;      // HOOK::MISC::ForceThirdPerson::func
	constexpr std::array<std::uint8_t, 6> kFuncEntry{ 0x40, 0x53, 0x48, 0x83, 0xEC, 0x20 };  // push rbx ; sub rsp,20h
	constexpr std::uintptr_t kSetModeEntryRVA = 0x34A30;   // CAMERA::Manager::SetMode
	constexpr std::array<std::uint8_t, 5> kSetModeEntry{ 0x48, 0x89, 0x5C, 0x24, 0x08 };     // mov [rsp+8],rbx

	// CAMERA::Manager fields (read by the trace only)
	constexpr std::ptrdiff_t kMgrLock = 0x18;        // uint32: internal camera lock (0 none, 9 ThirdPerson, released = 22h in 2226, 23h in 2326)
	constexpr std::ptrdiff_t kMgrThirdPerson = 0x30; // bool: third-person body mode requested (SetMode's argument)
	constexpr std::ptrdiff_t kMgrPending3P = 0x235;  // bool: set by the ForceThirdPerson hook, consumed by SetMode
	constexpr std::ptrdiff_t kMgrTargetFOV = 0x1A0;  // float: the state's profile FOV, set by TransitionCameraState
	constexpr std::ptrdiff_t kMgrState = 0x1B8;      // CAMERA::CameraState id (ToString table below)
	constexpr std::ptrdiff_t kMgrMode = 0x1C0;       // CAMERA::CameraMode from SetMode (3 = Improved Camera not in control)
	constexpr std::ptrdiff_t kMgrLerpFOV = 0x23C;    // float: UpdateFOV's current lerp value

	// CAMERA::CameraState::ToString's jump table, 2.0.0.2226 (RVA 31F20)
	constexpr std::array<const char*, 35> kStateNames{
		"FirstPerson", "Vanity", "VATS", "Free", "IronSight", "Furniture", "Transition", "TweenMenu",
		"Animated", "ThirdPerson", "Horse", "Bleedout", "Dragon", "Animation", "Crafting", "Dead",
		"Dialogue", "DragonDismounting", "DragonMounting", "Gathering", "HorseDismounting", "HorseMounting",
		"MapMenu", "RaceMenu", "Spectator", "VampirelordTransition", "Vampirelord", "WerewolfTransition",
		"Werewolf", "Cinematic", "LichTransition", "Lich", "Sex", "SexTFC", "Unknown"
	};

	// ------------------------------------------------------------- Improved Camera SE 2.0.0.2326
	// (addresses in the header comment; found 2026-12-05 with the build's own .pdb)
	constexpr std::array<std::uint8_t, 35> kFovExpected2326{
		0x8B, 0x83, 0xB8, 0x01, 0x00, 0x00,                    // 347B0 mov eax,[rbx+1B8h]
		0x83, 0xF8, 0x03, 0x0F, 0x84, 0xD7, 0x02, 0x00, 0x00,  // 347B6 cmp eax,3 ; je 34A96            <- 23-byte window
		0x83, 0xC0, 0xE2,                                      // 347BF add eax,-30
		0xA9, 0xFB, 0xFF, 0xFF, 0xFF,                          // 347C2 test eax,0FFFFFFFBh             (30 or 34)
		0x0F, 0x84, 0xC9, 0x02, 0x00, 0x00,                    // 347C7 je 34A96
		0xF3, 0x0F, 0x10, 0x83, 0x64, 0x02                     // 347CD movss xmm0,[rbx+264h]           (lerp path)
	};
	constexpr std::array<std::uint8_t, 34> kFovPending2326{
		0xF3, 0x0F, 0x10, 0x8B, 0x64, 0x02, 0x00, 0x00,  // 34A96 movss xmm1,[rbx+264h]
		0x0F, 0x57, 0xC0,                                // xorps xmm0,xmm0
		0x33, 0xF6,                                      // xor esi,esi
		0x0F, 0x2F, 0xC8,                                // comiss xmm1,xmm0
		0x76, 0x09,                                      // jbe 34AB1
		0x0F, 0x28, 0xF9,                                // 34AA8 movaps xmm7,xmm1          <- nop
		0x89, 0xB3, 0x64, 0x02, 0x00, 0x00,              // mov [rbx+264h],esi
		0x40, 0x88, 0xB3, 0x36, 0x02, 0x00, 0x00         // mov byte ptr [rbx+236h],sil
	};
	constexpr std::array<std::uint8_t, 18> kFovStoreLerp2326{
		0x48, 0x8B, 0xCD,                    // 348B1 mov rcx,rbp
		0xE8, 0x57, 0x11, 0x00, 0x00,        // 348B4 call PlayerCamera::GetRuntimeData2   (first member = worldFOV)
		0xF3, 0x0F, 0x11, 0x38,              // 348B9 movss dword ptr [rax],xmm7           <- nop
		0x89, 0xB3, 0x40, 0x02, 0x00, 0x00   // 348BD mov dword ptr [rbx+240h],esi
	};
	constexpr std::array<std::uint8_t, 43> kAnimBranch2326{
		0x83, 0x7B, 0x38, 0x0D,                          // 32A0A cmp dword ptr [rbx+38h],0Dh
		0x0F, 0x85, 0x84, 0x00, 0x00, 0x00,              // jne 32A98
		0x83, 0x7B, 0x18, 0x00, 0x75, 0x7E,              // cmp dword ptr [rbx+18h],0 ; jne 32A98
		0x48, 0x8B, 0xCE, 0xE8, 0xDE, 0x13, 0x0F, 0x00,  // mov rcx,rsi ; call IsInFirstPerson
		0x84, 0xC0, 0x75, 0x08,                          // test al,al ; jne 32A2E
		0x48, 0x8B, 0xCE, 0xE8, 0x52, 0x12, 0x0F, 0x00,  // 32A26 mov rcx,rsi ; call ForceFirstPerson
		0xC6, 0x83, 0x35, 0x02, 0x00, 0x00, 0x00         // 32A2E mov byte ptr [rbx+235h],0
	};
	constexpr std::array<std::uint8_t, 8> kAnimReturn3_2326{
		0xE9, 0xAA, 0x00, 0x00, 0x00,  // jmp 32AD5  (mov eax,3 ; epilogue)   32AD5 - 32A2B = AAh
		0x0F, 0x1F, 0x00               // nop dword ptr [rax]
	};
	constexpr std::array<std::uint8_t, 38> kForceThirdPersonHook2326{
		0xE8, 0xC8, 0x60, 0xF6, 0xFF,              // B5143 call Singleton<CAMERA::Manager>::GetSingleton
		0x48, 0x8B, 0xD8,                          // mov rbx,rax
		0xE8, 0x70, 0xC6, 0xF4, 0xFF,              // call Singleton<DLLMAIN::Plugin>::GetSingleton
		0x48, 0x8B, 0x88, 0xA8, 0x01, 0x00, 0x00,  // mov rcx,[rax+1A8h]
		0x80, 0x39, 0x00, 0x74, 0x07,              // cmp byte ptr [rcx],0 ; B515A je B5163
		0xC6, 0x83, 0x35, 0x02, 0x00, 0x00, 0x01,  // mov byte ptr [rbx+235h],1
		0x48, 0x83, 0xC4, 0x20, 0x5B, 0xC3         // add rsp,20h ; pop rbx ; ret
	};
	constexpr std::array<std::uint8_t, 14> kAnimEnterBitmask2326{
		0x0F, 0x2F, 0x46, 0x74,                          // 3B9C8 comiss xmm0,[rsi+74h]
		0x72, 0x08,                                      // jb +8
		0x48, 0x8B, 0xCF, 0xE8, 0x6A, 0x83, 0x0E, 0x00   // mov rcx,rdi ; 3B9D1 call ForceThirdPerson
	};
	constexpr std::array<std::uint8_t, 19> kAnimEnterCartRide2326{
		0x83, 0xFB, 0x05, 0x75, 0x2A,               // 3BA2E cmp ebx,5 ; jne
		0xC7, 0x46, 0x78, 0xCD, 0xCC, 0x8C, 0xBE,   // 3BA33 mov dword ptr [rsi+78h],-0.275
		0xC7, 0x46, 0x74, 0xCD, 0xCC, 0x8C, 0xBE    // mov dword ptr [rsi+74h],-0.275
	};
	constexpr std::array<std::uint8_t, 32> kAnimEnterFromFirstPerson2326{
		0x48, 0x39, 0x47, 0x28, 0x75, 0x16,              // 3BAB3 cmp [rdi+28h],rax ; jne 3BACF   (camera is first person)
		0x48, 0x8B, 0xCF, 0xE8, 0x7F, 0x82, 0x0E, 0x00,  // mov rcx,rdi ; 3BABC call ForceThirdPerson
		0xC7, 0x46, 0x78, 0xCD, 0xCC, 0x8C, 0xBE,        // mov dword ptr [rsi+78h],-0.275
		0xC7, 0x46, 0x74, 0xCD, 0xCC, 0x8C, 0xBE,        // mov dword ptr [rsi+74h],-0.275
		0xC6, 0x45, 0x08, 0x01                           // 3BACF mov byte ptr [rbp+8],1
	};
	// 1.11.0 (2026-12-07): FirstPersonState::OnUpdate forces third person and zooms to the head whenever IC's body
	// action state is 1 (AIActionState: Actor::IsAnimationDriven, BODY::Manager::UpdateActionState +0x29AC7) - every
	// AI/animation-driven player moment (Enderal's ship wake-up, Rocio's scene) left first person for the headless head
	// camera (curator + Skycap; write watch: ForceThirdPerson from +0x368B6). The vanilla game keeps them first person.
	// `jne +1F` (skip the block unless the state is 1) becomes `jmp +1F`.
	constexpr std::array<std::uint8_t, 36> kFirstPersonAIForce2326{
		0x83, 0xFF, 0x01, 0x75, 0x1F,               // cmp edi,1 ; jne 368C9
		0x48, 0x85, 0xDB, 0x74, 0x1A,               // test rbx,rbx ; je 368C9
		0x41, 0x88, 0x7E, 0x10,                     // mov [r14+10h],dil
		0x48, 0x8B, 0xCE, 0xE8, 0x85, 0xD4, 0x0E, 0x00,  // mov rcx,rsi ; call ForceThirdPerson
		0xC7, 0x43, 0x78, 0xCD, 0xCC, 0x8C, 0xBE,   // mov dword ptr [rbx+78h],-0.275
		0xC7, 0x43, 0x74, 0xCD, 0xCC, 0x8C, 0xBE    // mov dword ptr [rbx+74h],-0.275
	};
	constexpr std::array<std::uint8_t, 1> kJmpShortAI{ 0xEB };
	constexpr std::array<Site, 5> kThirdPersonBodySites2326{ {
		{ 0x368A5, kFirstPersonAIForce2326, 0x368A8, kJmpShortAI, "FirstPersonState::OnUpdate no longer forces third person + zooms to the head while the player is AI/animation-driven" },
		{ 0x379A7, kFurnitureEnter, 0x379AB, kNop14, "FurnitureState::OnEnter no longer zooms the third-person camera to the head" },
		{ 0x3B9C8, kAnimEnterBitmask2326, 0x3B9D1, kNop5, "AnimationState::OnEnter no longer forces third person when coming from Free/Furniture/TweenMenu/ThirdPerson/Dialogue/MapMenu" },
		{ 0x3BA2E, kAnimEnterCartRide2326, 0x3BA33, kNop14, "AnimationState::OnEnter no longer zooms for the cart ride" },
		{ 0x3BAB3, kAnimEnterFromFirstPerson2326, 0x3BABC, kNop19, "AnimationState::OnEnter no longer forces third person + zooms when entered from first person" },
	} };
	constexpr std::array<Site, 2> kFovStores2226{ {
		{ kFovStoreNormalRVA, kFovStoreCtx, kFovStoreNormalRVA + 5, kNop5, "UpdateFOV's lerp path no longer writes PlayerCamera::worldFOV" },
		{ kFovStoreHandsOffRVA, kFovStoreCtx, kFovStoreHandsOffRVA + 5, kNop5, "UpdateFOV's hands-off path no longer writes PlayerCamera::worldFOV" },
	} };
	constexpr std::array<Site, 2> kFovStores2326{ {
		{ 0x348B1, kFovStoreLerp2326, 0x348B9, kNop4, "UpdateFOV's lerp path no longer writes PlayerCamera::worldFOV" },
		{ 0x34B29, kFovStoreCtx, 0x34B2E, kNop5, "UpdateFOV's hands-off path no longer writes PlayerCamera::worldFOV" },
	} };
	// CAMERA::CameraState::ToString's jump table, 2.0.0.2326 (RVA 2FE3C): "Stats Menu" is new at 25
	constexpr std::array<const char*, 36> kStateNames2326{
		"FirstPerson", "Vanity", "VATS", "Free", "IronSight", "Furniture", "Transition", "TweenMenu",
		"Animated", "ThirdPerson", "Horse", "Bleedout", "Dragon", "Animation", "Crafting", "Dead",
		"Dialogue", "DragonDismounting", "DragonMounting", "Gathering", "HorseDismounting", "HorseMounting",
		"MapMenu", "RaceMenu", "Spectator", "StatsMenu", "VampirelordTransition", "Vampirelord", "WerewolfTransition",
		"Werewolf", "Cinematic", "LichTransition", "Lich", "Sex", "SexTFC", "Unknown"
	};
	constexpr std::array<std::uint32_t, 2> kOwnHandsOff2226{ 3, 29 };      // Free, Cinematic
	constexpr std::array<std::uint32_t, 3> kOwnHandsOff2326{ 3, 30, 34 };  // Free, Cinematic, SexTFC

	// Everything that differs between the 2.0 builds this plugin knows. A build is recognised by `check` at `checkRVA`
	// (UpdateFOV's state gate); each patch still verifies its own context bytes before writing.
	struct Ic2Build
	{
		const char*                    name;
		std::uintptr_t                 checkRVA;
		std::span<const std::uint8_t>  check;
		std::uintptr_t                 fovSiteRVA;        // first byte replaced by the jump to our stub
		std::size_t                    fovSiteSize;
		std::uintptr_t                 fovNormalRVA;      // IC's lerp-and-write path
		std::uintptr_t                 fovHandsOffRVA;    // IC's own hands-off path
		std::span<const std::uint32_t> fovOwnHandsOff;    // the states IC itself sends there (the stub replaces its checks)
		std::uintptr_t                 fovPendingRVA;
		std::span<const std::uint8_t>  fovPending;
		std::uintptr_t                 fovPendingMovRVA;
		std::span<const Site>          fovStores;
		std::uintptr_t                 animBranchRVA;
		std::span<const std::uint8_t>  animBranch;
		std::uintptr_t                 animForceRVA;
		std::span<const std::uint8_t>  animReturn3;
		std::uintptr_t                 hookRVA;
		std::span<const std::uint8_t>  hook;
		std::uintptr_t                 hookJeRVA;
		std::uintptr_t                 pendingBlockRVA;
		std::span<const std::uint8_t>  pendingBlock;
		std::uintptr_t                 pendingJeRVA;
		std::span<const Site>          thirdPersonBodySites;
		std::uintptr_t                 managerGetterRVA;
		std::uintptr_t                 pluginGetterRVA;
		std::uintptr_t                 funcEntryRVA;
		std::uintptr_t                 setModeEntryRVA;
		std::uintptr_t                 fovStoreSkipRVA;   // Debug watch: the RIP after IC's own lerp-path FOV store
		std::span<const char* const>   stateNames;
	};
	constexpr Ic2Build kBuild2226{
		"2.0.0.2226", kFovSiteRVA, kFovExpected,
		kFovSiteRVA, kFovSiteSize, kFovNormalRVA, kFovHandsOffRVA, kOwnHandsOff2226,
		kFovPendingRVA, kFovPending, kFovPendingMovRVA, kFovStores2226,
		kAnimBranchRVA, kAnimBranch, kAnimForceRVA, kAnimReturn3,
		kForceThirdPersonHookRVA, kForceThirdPersonHook, kForceThirdPersonJeRVA,
		kPendingBlockRVA, kPendingBlock, kPendingJeRVA,
		kThirdPersonBodySites,
		kManagerGetterRVA, kPluginGetterRVA, kFuncEntryRVA, kSetModeEntryRVA, 0x36900, kStateNames
	};
	constexpr Ic2Build kBuild2326{
		"2.0.0.2326", 0x347B0, kFovExpected2326,
		0x347B6, 23, 0x347CD, 0x34A96, kOwnHandsOff2326,
		0x34A96, kFovPending2326, 0x34AA8, kFovStores2326,
		0x32A0A, kAnimBranch2326, 0x32A26, kAnimReturn3_2326,
		0xB5143, kForceThirdPersonHook2326, 0xB515A,
		0x32963, kPendingBlock, 0x3296A,
		kThirdPersonBodySites2326,
		0x1B210, 0x17C0, 0xB5130, 0x328F0, 0x348BD, kStateNames2326
	};
	constexpr std::array<const Ic2Build*, 2> kIc2Builds{ &kBuild2226, &kBuild2326 };
	const Ic2Build* g_b{ nullptr };  // the recognised 2.0 build; set together with g_ic2Module

	bool           g_debug{ false };
	bool           g_fovGuard{ true };          // 1.12.0 ZeroFOVGuard
	bool           g_hideNotInControl{ true };  // 1.12.0 HideBodyWhenNotInControl
	bool           g_holdMenuFrustum{ true };   // 1.13.0 HoldFrustumInMenus
	bool           g_thirdPersonBody{ false };  // ThirdPersonBody=1: IC's head camera on furniture / mounts too
	std::uintptr_t g_ic2Module{ 0 };  // ImprovedCameraSE.dll base once a known 2.0 build matched (g_b names it)

	// The world camera (the scene's NiCamera under PlayerCamera::cameraRoot).
	RE::NiCamera* WorldNiCamera()
	{
		auto* camera = RE::PlayerCamera::GetSingleton();
		if (!camera || !camera->cameraRoot || camera->cameraRoot->children.size() == 0) {
			return nullptr;
		}
		return netimmerse_cast<RE::NiCamera*>(camera->cameraRoot->children[0].get());
	}

	const char* StateName(std::uint32_t a_state)
	{
		return g_b && a_state < g_b->stateNames.size() ? g_b->stateNames[a_state] : "?";
	}

	void AppendAbsJmp(std::vector<std::uint8_t>& a_code, std::uintptr_t a_target)
	{
		a_code.insert(a_code.end(), { 0xFF, 0x25, 0x00, 0x00, 0x00, 0x00 });  // jmp [rip+0]
		for (int i = 0; i < 8; ++i) {
			a_code.push_back(static_cast<std::uint8_t>(a_target >> (i * 8)));
		}
	}

	void PatchCombatHeadbob(std::uintptr_t a_module);
	void PatchThirdPersonFOV(std::uintptr_t a_module);
	void PatchAnimationForceFirstPerson(std::uintptr_t a_module);
	void PatchForcedThirdPerson(std::uintptr_t a_module);
	void PatchIgnorePendingThirdPerson(std::uintptr_t a_module);
	void PatchThirdPersonBody(std::uintptr_t a_module);
	void InstallEntryLoggers(std::uintptr_t a_module);

	bool Write(std::uintptr_t a_addr, const std::uint8_t* a_bytes, std::size_t a_size)
	{
		auto* target = reinterpret_cast<void*>(a_addr);
		DWORD oldProtect{};
		if (!::VirtualProtect(target, a_size, PAGE_EXECUTE_READWRITE, &oldProtect)) {
			SKSE::log::error("VirtualProtect failed ({}) - NOT patched", ::GetLastError());
			return false;
		}
		std::memcpy(target, a_bytes, a_size);
		::VirtualProtect(target, a_size, oldProtect, &oldProtect);
		::FlushInstructionCache(::GetCurrentProcess(), target, a_size);
		return true;
	}

	void Patch()
	{
		wchar_t modeBuf[16]{};
		::GetPrivateProfileStringW(L"General", L"Mode", L"always", modeBuf, 16, kIniPath);
		std::wstring mode{ modeBuf };
		std::ranges::transform(mode, mode.begin(), ::towlower);
		g_debug = ::GetPrivateProfileIntW(L"General", L"Debug", 0, kIniPath) != 0;
		g_fovGuard = ::GetPrivateProfileIntW(L"General", L"ZeroFOVGuard", 1, kIniPath) != 0;
		g_hideNotInControl = ::GetPrivateProfileIntW(L"ImprovedCamera2", L"HideBodyWhenNotInControl", 1, kIniPath) != 0;
		g_holdMenuFrustum = ::GetPrivateProfileIntW(L"General", L"HoldFrustumInMenus", 1, kIniPath) != 0;
		SKSE::log::info("ZeroFOVGuard={} HideBodyWhenNotInControl={} HoldFrustumInMenus={}", g_fovGuard, g_hideNotInControl, g_holdMenuFrustum);
		SKSE::log::info("Mode={} Debug={}", mode == L"never" ? "never" : mode == L"off" ? "off" : "always", g_debug);

		if (mode == L"off") {
			return;
		}

		const auto module = reinterpret_cast<std::uintptr_t>(::GetModuleHandleW(kModule));
		if (!module) {
			SKSE::log::info("ImprovedCameraSE.dll not loaded - nothing to do");
			return;
		}

		for (const auto* build : kIc2Builds) {
			if (std::memcmp(reinterpret_cast<const void*>(module + build->checkRVA), build->check.data(), build->check.size()) != 0) {
				continue;
			}
			SKSE::log::info("ImprovedCameraSE.dll is build {} - the 1.1.2 sheathe / head-bob patches do not apply", build->name);
			g_b = build;
			g_ic2Module = module;
			PatchThirdPersonFOV(module);
			PatchAnimationForceFirstPerson(module);
			PatchForcedThirdPerson(module);
			PatchIgnorePendingThirdPerson(module);
			PatchThirdPersonBody(module);
			return;
		}

		if (std::memcmp(reinterpret_cast<const void*>(module + kCheckRVA), kExpected.data(), kExpected.size()) != 0) {
			SKSE::log::warn("ImprovedCameraSE.dll matches none of the known builds (1.1.2.4228 at RVA {:X}, 2.0.0.2226 at {:X}, 2.0.0.2326 at {:X}) - NOT patched; every Improved Camera fix is off until this plugin is ported to the new build",
				kCheckRVA, kBuild2226.checkRVA, kBuild2326.checkRVA);
			return;
		}

		if (mode == L"never") {
			if (Write(module + kJneRVA, kNop2.data(), kNop2.size())) {
				SKSE::log::info("Patched ImprovedCameraSE.dll+{:X}: camera eye-height raise never applies", kJneRVA);
			}
		} else if (Write(module + kXorpsRVA, kNop4.data(), kNop4.size())) {
			SKSE::log::info("Patched ImprovedCameraSE.dll+{:X}: camera eye-height raise now also applies with the weapon drawn", kXorpsRVA);
		}

		if (::GetPrivateProfileIntW(L"General", L"CombatHeadbob", 0, kIniPath) != 0) {
			PatchCombatHeadbob(module);
		}
	}

	void PatchCombatHeadbob(std::uintptr_t a_module)
	{
		if (std::memcmp(reinterpret_cast<const void*>(a_module + kDrawnBranchRVA), kDrawnBranch.data(), kDrawnBranch.size()) != 0 ||
			std::memcmp(reinterpret_cast<const void*>(a_module + kReturnTrueTailRVA - 2), kReturnTrueTail.data(), kReturnTrueTail.size()) != 0) {
			SKSE::log::warn("GetHeadRotation bytes do not match build 1.1.2.4228 - combat head bob NOT patched");
			return;
		}

		// stub: if (!bCombat) return false; *rotation = fRotationCombat; return true;
		std::vector<std::uint8_t> stub{
			0x48, 0x8B, 0x07,                          // mov rax,[rdi]
			0x80, 0xB8, 0xA8, 0x02, 0x00, 0x00, 0x00,  // cmp byte [rax+2A8h],0
			0x74, 0x00,                                // je  false  (patched below)
			0x8B, 0x80, 0xBC, 0x02, 0x00, 0x00,        // mov eax,[rax+2BCh]
			0x89, 0x03,                                // mov [rbx],eax
			0xB0, 0x01                                 // mov al,1
		};
		AppendAbsJmp(stub, a_module + kReturnTrueTailRVA);
		stub[11] = static_cast<std::uint8_t>(stub.size() - 12);
		AppendAbsJmp(stub, a_module + kReturnFalseTailRVA);

		auto* mem = static_cast<std::uint8_t*>(::VirtualAlloc(nullptr, 64, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE));
		if (!mem) {
			SKSE::log::error("VirtualAlloc failed ({}) - combat head bob NOT patched", ::GetLastError());
			return;
		}
		std::memcpy(mem, stub.data(), stub.size());
		::FlushInstructionCache(::GetCurrentProcess(), mem, stub.size());

		// 20 bytes up to +792A0: 14-byte absolute jmp + 6 int3 padding (never reached)
		std::vector<std::uint8_t> site;
		AppendAbsJmp(site, reinterpret_cast<std::uintptr_t>(mem));
		site.resize(kReturnFalseTailRVA - kDrawnBranchRVA, 0xCC);
		if (Write(a_module + kDrawnBranchRVA, site.data(), site.size())) {
			SKSE::log::info("Patched ImprovedCameraSE.dll+{:X}: head bob now follows the head with the weapon drawn when Combat is enabled", kDrawnBranchRVA);
		}
	}

	// [ImprovedCamera2] HandsOffFOVStates: Improved Camera state ids (decimal or 0x hex, separated by
	// commas / semicolons / spaces) whose FOV UpdateFOV must leave alone. IC's own hands-off states are always in.
	std::vector<std::uint32_t> ReadHandsOffStates()
	{
		std::vector<std::uint32_t> states(g_b->fovOwnHandsOff.begin(), g_b->fovOwnHandsOff.end());
		wchar_t buf[512]{};
		::GetPrivateProfileStringW(L"ImprovedCamera2", L"HandsOffFOVStates",
			L"1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35", buf, 512, kIniPath);
		std::wstring_view text{ buf };
		std::size_t pos = 0;
		while (pos < text.size()) {
			const auto end = text.find_first_of(L",; \t", pos);
			const auto tok = text.substr(pos, end == std::wstring_view::npos ? std::wstring_view::npos : end - pos);
			pos = end == std::wstring_view::npos ? text.size() : end + 1;
			if (tok.empty()) {
				continue;
			}
			std::wstring tokStr{ tok };
			wchar_t* parseEnd = nullptr;
			const auto value = std::wcstoul(tokStr.c_str(), &parseEnd, 0);
			if (parseEnd == tokStr.c_str() || *parseEnd != L'\0' || value >= g_b->stateNames.size()) {
				SKSE::log::info("HandsOffFOVStates: '{}' is not a state id of Improved Camera {} (0-{}) - ignored", SKSE::stl::utf16_to_utf8(tokStr).value_or("?"), g_b->name, g_b->stateNames.size() - 1);
				continue;
			}
			if (std::ranges::find(states, static_cast<std::uint32_t>(value)) == states.end()) {
				states.push_back(static_cast<std::uint32_t>(value));
			}
		}
		return states;
	}

	void PatchThirdPersonFOV(std::uintptr_t a_module)
	{
		const auto states = ReadHandsOffStates();
		if (states.size() == g_b->fovOwnHandsOff.size()) {
			SKSE::log::info("HandsOffFOVStates is empty - Improved Camera's FOV left as it is");
			return;
		}

		// stub:  cmp eax,<state> ; je hands_off   (x N)  ; jmp <lerp path> ; hands_off: jmp <IC's hands-off path>
		// eax = manager->cameraState (2326 clobbers it in the replaced window; neither path reads eax or the flags).
		std::vector<std::uint8_t> stub;
		for (const auto state : states) {
			stub.push_back(0x3D);  // cmp eax,imm32
			for (int i = 0; i < 4; ++i) {
				stub.push_back(static_cast<std::uint8_t>(state >> (i * 8)));
			}
			stub.insert(stub.end(), { 0x0F, 0x84, 0x00, 0x00, 0x00, 0x00 });  // je rel32 (filled below)
		}
		AppendAbsJmp(stub, a_module + g_b->fovNormalRVA);
		const auto handsOff = stub.size();
		AppendAbsJmp(stub, a_module + g_b->fovHandsOffRVA);
		for (std::size_t i = 0; i < states.size(); ++i) {
			const auto next = 11 * i + 11;  // first byte after this entry's je
			const auto rel = static_cast<std::int32_t>(handsOff - next);
			for (int b = 0; b < 4; ++b) {
				stub[11 * i + 7 + b] = static_cast<std::uint8_t>(static_cast<std::uint32_t>(rel) >> (b * 8));
			}
		}

		auto* mem = static_cast<std::uint8_t*>(::VirtualAlloc(nullptr, stub.size(), MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE));
		if (!mem) {
			SKSE::log::error("VirtualAlloc failed ({}) - third-person FOV NOT patched", ::GetLastError());
			return;
		}
		std::memcpy(mem, stub.data(), stub.size());
		::FlushInstructionCache(::GetCurrentProcess(), mem, stub.size());

		// the build's check window (18 bytes in 2226, 23 in 2326): 14-byte absolute jmp + int3 padding (never reached)
		std::vector<std::uint8_t> site;
		AppendAbsJmp(site, reinterpret_cast<std::uintptr_t>(mem));
		site.resize(g_b->fovSiteSize, 0xCC);
		if (!Write(a_module + g_b->fovSiteRVA, site.data(), site.size())) {
			return;
		}

		std::string names;
		for (const auto state : states) {
			if (!names.empty()) {
				names += ", ";
			}
			names += std::format("{} ({})", StateName(state), state);
		}
		SKSE::log::info("Patched ImprovedCameraSE.dll+{:X}: UpdateFOV leaves the camera FOV alone in {}", g_b->fovSiteRVA, names);

		if (std::memcmp(reinterpret_cast<const void*>(a_module + g_b->fovPendingRVA), g_b->fovPending.data(), g_b->fovPending.size()) != 0) {
			SKSE::log::warn("UpdateFOV hands-off bytes at RVA {:X} do not match build {} - pending FOV NOT patched", g_b->fovPendingRVA, g_b->name);
		} else if (Write(a_module + g_b->fovPendingMovRVA, kNop3.data(), kNop3.size())) {
			SKSE::log::info("Patched ImprovedCameraSE.dll+{:X}: the hands-off path no longer applies IC's queued FOV on a state change", g_b->fovPendingMovRVA);
		}

		if (::GetPrivateProfileIntW(L"ImprovedCamera2", L"CameraFOV", 0, kIniPath) != 0) {
			SKSE::log::info("CameraFOV=1 - Improved Camera keeps writing the camera FOV in its first-person state");
			return;
		}
		for (const auto& site : g_b->fovStores) {
			if (std::memcmp(reinterpret_cast<const void*>(a_module + site.contextRVA), site.context.data(), site.context.size()) != 0) {
				SKSE::log::warn("UpdateFOV store bytes at RVA {:X} do not match build {} - NOT patched", site.contextRVA, g_b->name);
			} else if (Write(a_module + site.patchRVA, site.patch.data(), site.patch.size())) {
				SKSE::log::info("Patched ImprovedCameraSE.dll+{:X}: {}", site.patchRVA, site.what);
			}
		}
	}

	// [ImprovedCamera2] ForceFirstPersonAnimations=0: in IC's Animation state (scripted idles, sitting,
	// sleeping, bathing, fishing, boat/cart rides, view) with the camera already third person, SetMode
	// returns 3 (not in control) instead of forcing first person.
	void PatchAnimationForceFirstPerson(std::uintptr_t a_module)
	{
		if (::GetPrivateProfileIntW(L"ImprovedCamera2", L"ForceFirstPersonAnimations", 0, kIniPath) != 0) {
			SKSE::log::info("ForceFirstPersonAnimations=1 - Improved Camera keeps forcing first person in its Animation state");
			return;
		}
		if (std::memcmp(reinterpret_cast<const void*>(a_module + g_b->animBranchRVA), g_b->animBranch.data(), g_b->animBranch.size()) != 0) {
			SKSE::log::warn("SetMode bytes at RVA {:X} do not match build {} - Animation-state first person NOT patched", g_b->animBranchRVA, g_b->name);
			return;
		}
		if (Write(a_module + g_b->animForceRVA, g_b->animReturn3.data(), g_b->animReturn3.size())) {
			SKSE::log::info("Patched ImprovedCameraSE.dll+{:X}: SetMode steps aside instead of forcing first person in the Animation state (sit, sleep, scripted idles...)", g_b->animForceRVA);
		}
	}

	// [ImprovedCamera2] TakeOverForcedThirdPerson=0: IC's ForceThirdPerson hook no longer flags a scripted
	// or furniture ForceThirdPerson as a request for its head-camera view.
	void PatchForcedThirdPerson(std::uintptr_t a_module)
	{
		if (::GetPrivateProfileIntW(L"ImprovedCamera2", L"TakeOverForcedThirdPerson", 1, kIniPath) != 0) {
			SKSE::log::info("TakeOverForcedThirdPerson=1 - a scripted forced third person (eating, Immersive Interactions) becomes Improved Camera's first-person-look head camera");
			return;
		}
		if (std::memcmp(reinterpret_cast<const void*>(a_module + g_b->hookRVA), g_b->hook.data(), g_b->hook.size()) != 0) {
			SKSE::log::warn("ForceThirdPerson hook bytes at RVA {:X} do not match build {} - NOT patched", g_b->hookRVA, g_b->name);
			return;
		}
		if (Write(a_module + g_b->hookJeRVA, &kJmpShort, 1)) {
			SKSE::log::info("Patched ImprovedCameraSE.dll+{:X}: a forced third person (furniture, Game.ForceThirdPerson) stays a plain third person", g_b->hookJeRVA);
		}
	}

	// [ImprovedCamera2] IgnorePendingThirdPerson=1: SetMode never consumes the pending-third-person flag.
	void PatchIgnorePendingThirdPerson(std::uintptr_t a_module)
	{
		if (::GetPrivateProfileIntW(L"ImprovedCamera2", L"IgnorePendingThirdPerson", 0, kIniPath) == 0) {
			SKSE::log::info("IgnorePendingThirdPerson=0 - SetMode enters its head-camera mode from a scripted forced third person");
			return;
		}
		if (std::memcmp(reinterpret_cast<const void*>(a_module + g_b->pendingBlockRVA), g_b->pendingBlock.data(), g_b->pendingBlock.size()) != 0) {
			SKSE::log::warn("SetMode pending-flag bytes at RVA {:X} do not match build {} - NOT patched", g_b->pendingBlockRVA, g_b->name);
			return;
		}
		if (Write(a_module + g_b->pendingJeRVA, &kJmpShort, 1)) {
			SKSE::log::info("Patched ImprovedCameraSE.dll+{:X}: SetMode ignores the pending-third-person flag", g_b->pendingJeRVA);
		}
	}

	// [ImprovedCamera2] ThirdPersonBody=0: IC never operates on a third-person camera - SetMode ignores the
	// states' request, and the Furniture / Animation entry handlers neither zoom it to the head nor force it.
	void PatchThirdPersonBody(std::uintptr_t a_module)
	{
		g_thirdPersonBody = ::GetPrivateProfileIntW(L"ImprovedCamera2", L"ThirdPersonBody", 0, kIniPath) != 0;
		if (g_thirdPersonBody) {
			SKSE::log::info("ThirdPersonBody=1 - Improved Camera keeps its head camera on furniture and mounts");
			return;
		}
		for (const auto& site : g_b->thirdPersonBodySites) {
			if (std::memcmp(reinterpret_cast<const void*>(a_module + site.contextRVA), site.context.data(), site.context.size()) != 0) {
				SKSE::log::warn("bytes at RVA {:X} do not match build {} - NOT patched: {}", site.contextRVA, g_b->name, site.what);
				continue;
			}
			if (Write(a_module + site.patchRVA, site.patch.data(), site.patch.size())) {
				SKSE::log::info("Patched ImprovedCameraSE.dll+{:X}: {}", site.patchRVA, site.what);
			}
		}
	}

	// ---------------------------------------------------------------- SmoothCam hold during IC's head camera (1.5.5)
	// IC 2.0's head camera (mode 2) runs on the vanilla ThirdPersonState, which SmoothCam drives: SmoothCam keeps
	// applying its per-state FOV offset (standing -15 in the list's preset) to a camera that now sits on the eyes,
	// so a scripted first-person-look animation (eating) reads as a zoom. IC registers with SmoothCam's API but
	// never takes the camera there (traced 2026-11-08). While IC's mode is 2 this plugin holds SmoothCam's camera
	// control, which stops SmoothCam's update, and releases it the frame the mode changes. Main thread only.

	SmoothCamAPI::IVSmoothCam1* g_scApi{ nullptr };
	bool                        g_scHolding{ false };
	bool                        g_creatureEnabled{ true };         // [CreatureRace] ThirdPerson=1 (1.9.0)
	bool                        g_creatureRide{ false };           // the player's race has no ActorTypeNPC
	bool                        g_creatureWasFirstPerson{ false };
	bool                        g_creatureJePatched{ false };
	bool                        g_scTakenReported{ false };
	bool                        g_scHoldEnabled{ true };
	std::uint8_t*               g_scManager{ nullptr };
	bool                        g_holdEntryFrame{ true };  // HoldCameraOnHeadCameraEntry=1 (1.7.0)
	bool                        g_steady{ true };          // HeadCameraSteady=1 (1.25.0)
	float                       g_steadyRange{ 30.0f };    // HeadCameraSteadyRange
	bool                        g_keepFov{ true };         // HeadCameraKeepFOV=1 (1.27.0)
	float                       g_headCamNear{ 4.0f };     // HeadCameraNearDistance (1.8.0); 0 = leave IC's rule

	// [HeadCameraWeapons] (1.15.0, 2026-12-30): the head camera while one of these weapons is drawn in first person.
	struct WeaponRule
	{
		std::string   keyword;      // "<hex>:<plugin>" - a keyword on the equipped weapon
		std::string   global;       // optional "<hex>:<plugin>" - a global that must be > 0 (the bladestaff's attunement)
		RE::BGSKeyword* kw{ nullptr };
		RE::TESGlobal*  glob{ nullptr };
		bool            resolved{ false };
	};
	bool                    g_wcEnabled{ false };
	std::vector<WeaponRule> g_wcRules;
	bool                    g_wcActive{ false };   // a listed weapon is out (and, with AttacksOnly, an attack is on)
	bool                    g_wcAttacksOnly{ true };   // 1.16.0: the head camera only from the attack input until the combo ends
	float                   g_wcAttackGrace{ 1.0f };   // seconds the head camera outlives the last attack (the combo window)
	std::optional<std::chrono::steady_clock::time_point> g_wcLastAttack;
	float                   g_wcRaiseSeconds{ 0.35f };  // 1.17.0 ArmsRaise: the first-person arms rise into place on the return
	float                   g_wcRaiseUnits{ 30.0f };    // ArmsDrop: how far below their place they start
	bool                    g_wcRaiseArmed{ false };    // a return to first person was requested; start the raise when it lands
	std::optional<std::chrono::steady_clock::time_point> g_wcRaiseStart;
	std::optional<std::chrono::steady_clock::time_point> g_wcRaisePending;   // 1.22.0: the return was requested; the arms already sit low
	float                   g_wcCamBack{ 0.0f };        // 1.23.0 CameraBack / CameraUp: the head camera moved toward the first-person camera's place
	float                   g_wcCamUp{ 0.0f };
	bool                    g_wcHeadCamOurs{ false };   // the head camera up now was asked for by [HeadCameraWeapons]
	std::string             g_wcChargeSpec;             // 1.24.0 ChargeSpell: the self-spell the held (charge) branch of the moveset waits for
	RE::SpellItem*          g_wcChargeSpell{ nullptr };
	bool                    g_wcChargeResolved{ false };
	float                   g_wcChargeAfterLight{ 1.6f };   // ChargeAfterLight: a power attack this long after a light attack is a charge
	std::optional<std::chrono::steady_clock::time_point> g_wcLastLight;
	bool                    g_entryFrameHeld{ false };  // this frame's camera root is the entry-frame hold's (no offset on top)
	std::atomic<float>           g_wcRaiseOffset{ 0.0f };   // 1.18.0: the current drop (negative z), read by the node hook
	std::atomic<RE::NiAVObject*> g_wcFpRoot{ nullptr };     // the first-person root the hook acts on
	std::atomic<int>             g_wcHookHits{ 0 };
	int                          g_wcReturnDraw{ 1 };
	float                        g_wcBlinkOut{ 0.0f };   // 1.20.0 ReturnBlink: fade to black over this many seconds when the head camera ends...
	float                        g_wcBlinkIn{ 0.0f };    // ...and back over this many once first person is drawn again (0 = no blink)   // 1.19.0 ReturnDraw: 0 off, 1 = "WeaponDraw" graph event, 2 = re-draw through the weapon state
	bool                    g_wcForced{ false };   // and this plugin asked for the third person (the head camera)

	void SmoothCamHold()
	{
		const auto result = g_scApi->RequestCameraControl(SKSE::GetPluginHandle());
		switch (result) {
		case SmoothCamAPI::APIResult::OK:
		case SmoothCamAPI::APIResult::AlreadyGiven:
			g_scHolding = true;
			g_scTakenReported = false;
			SKSE::log::info("Holding SmoothCam's camera while Improved Camera's head camera is up");
			return;
		case SmoothCamAPI::APIResult::AlreadyTaken:
			if (!std::exchange(g_scTakenReported, true)) {
				SKSE::log::info("SmoothCam's camera is held by plugin {} during the head camera; leaving it", static_cast<std::uint32_t>(g_scApi->GetCameraOwner()));
			}
			return;
		default:
			if (!std::exchange(g_scTakenReported, true)) {
				SKSE::log::warn("SmoothCam refused camera control (result {})", static_cast<std::uint32_t>(result));
			}
			return;
		}
	}

	void SmoothCamRelease()
	{
		const auto result = g_scApi->ReleaseCameraControl(SKSE::GetPluginHandle());
		g_scHolding = false;
		SKSE::log::info("Released SmoothCam's camera (result {}); the head camera ended", static_cast<std::uint32_t>(result));
	}

	// Decided BEFORE the camera updates (1.5.8): hooked on PlayerCamera::Update (TESCamera vfunc 02) at kDataLoaded,
	// after SmoothCam and IC installed theirs, so this runs first in the chain. 1.5.5-1.5.7 decided it in
	// PlayerCharacter::Update, which the trace showed runs after the camera update: on a bite SmoothCam's offset
	// still landed for one frame (`frustumW=2.4054`) before the hold took effect. IC's hook raises the pending flag
	// on the Papyrus thread earlier in the frame, where SmoothCam refuses requests, so it is read here instead.
	void DecideSmoothCamHold()
	{
		if (!g_scApi || !g_scManager) {
			return;
		}
		bool headCamera = *reinterpret_cast<std::uint32_t*>(g_scManager + kMgrMode) == 2 || g_scManager[kMgrPending3P] != 0 || g_creatureRide;
		// With IC's head camera on furniture there is no pending flag to be early on; the actor's sit/sleep
		// state changes before the camera does, so it is the early signal there (and for mounting).
		if (!headCamera && g_thirdPersonBody) {
			if (auto* player = RE::PlayerCharacter::GetSingleton()) {
				if (auto* state = player->AsActorState(); state && state->GetSitSleepState() != RE::SIT_SLEEP_STATE::kNormal) {
					headCamera = true;
				}
			}
		}
		if (headCamera && !g_scHolding) {
			SmoothCamHold();
		} else if (!headCamera && g_scHolding) {
			SmoothCamRelease();
		}
	}

	// ---------------------------------------------------------------- a creature race on the player (1.9.0, 2026-11-13)
	// Prophecy's Centurion Armor pilots the player as a Dwarven-Centurion-shaped race (SetRace). The list plays in
	// Improved Camera's first person, so the ride showed the inside of the mech: IC's first-person body put the camera
	// on the Centurion's head node (recording 2026-11-13 17:33), and the Papyrus Game.ForceThirdPerson before the swap
	// had become IC's head camera (TakeOverForcedThirdPerson=1). A third person is no better under SmoothCam, which
	// anchors on "NPC Spine1 [Spn1]" - the Centurion skeleton names its spine "NPC Spine [Spn1]" - while the vanilla
	// third-person camera reads the skeleton's own "Camera3rd [Cam3]" node, which the mod's skeleton places for
	// exactly this. So while the player's race carries no ActorTypeNPC keyword: the engine camera is forced to third
	// person whenever it is first person, IC's ForceThirdPerson hook is made a plain third person (its je -> jmp, the
	// TakeOverForcedThirdPerson=0 byte, for the ride only) and its pending flag cleared, and SmoothCam's camera is held
	// (DecideSmoothCamHold) so the vanilla camera runs. When a playable race is back: the byte restored, SmoothCam
	// released, and first person restored if that is where the ride started. Main thread (PlayerCharacter::Update).
	void UpdateCreatureRide()
	{
		auto* player = RE::PlayerCharacter::GetSingleton();
		auto* camera = RE::PlayerCamera::GetSingleton();
		if (!player || !camera) {
			return;
		}
		static RE::BGSKeyword* s_actorTypeNPC = RE::TESForm::LookupByID<RE::BGSKeyword>(0x00013794);
		auto*      race = player->GetRace();
		const bool creature = race && s_actorTypeNPC && !race->HasKeyword(s_actorTypeNPC);
		if (creature != g_creatureRide) {
			g_creatureRide = creature;
			if (creature) {
				g_creatureWasFirstPerson = camera->IsInFirstPerson();
				if (g_ic2Module && *reinterpret_cast<std::uint8_t*>(g_ic2Module + g_b->hookJeRVA) == 0x74) {
					g_creatureJePatched = Write(g_ic2Module + g_b->hookJeRVA, &kJmpShort, 1);
				}
				if (g_scManager) {
					g_scManager[kMgrPending3P] = 0;
				}
				SKSE::log::info("Creature race on the player ({} {:08X}, no ActorTypeNPC): third person on the vanilla camera; Improved Camera's forced-third-person hook {}; was {} person",
					race->GetFormEditorID() ? race->GetFormEditorID() : "", race->GetFormID(), g_creatureJePatched ? "made a plain third person" : "left as it is", g_creatureWasFirstPerson ? "first" : "third");
			} else {
				if (g_creatureJePatched) {
					const std::uint8_t je = 0x74;
					Write(g_ic2Module + g_b->hookJeRVA, &je, 1);
					g_creatureJePatched = false;
				}
				if (g_creatureWasFirstPerson && !camera->IsInFirstPerson()) {
					camera->ForceFirstPerson();
				}
				SKSE::log::info("Playable race back on the player ({:08X}); {}", race ? race->GetFormID() : 0u, g_creatureWasFirstPerson ? "first person restored" : "camera left where it is");
			}
		}
		if (creature) {
			if (g_scManager) {
				g_scManager[kMgrPending3P] = 0;
			}
			if (camera->IsInFirstPerson()) {
				camera->ForceThirdPerson();
			}
		}
	}

	// ---------------------------------------------------------------- the head camera on a drawn weapon (1.15.0)
	// The wand (Hogwarts in Skyrim) and the Arcane Bladestaff are MCO movesets: their combos, charges and payload
	// tags live in third-person clips only, and in first person the game plays SIGMA's plain swing with no casts.
	// Improved Camera's head camera (mode 2) shows the third-person body from the eyes with every third-person
	// animation playing, and the list already uses it for scripted eating. So while a weapon carrying one of the
	// listed keywords (with its global > 0 where one is given) is drawn in first person, the engine is asked for a
	// forced third person - the same call Eating Animations makes - which Improved Camera's hook turns into its head
	// camera (TakeOverForcedThirdPerson=1); first person is restored when the weapon is sheathed, if the head camera
	// is still up (a player who zoomed out to a plain third person meanwhile keeps it). Main thread.
	bool WeaponMatches(RE::TESForm* a_form, const WeaponRule& a_rule)
	{
		auto* weap = a_form ? a_form->As<RE::TESObjectWEAP>() : nullptr;
		if (!weap || !a_rule.kw || !weap->HasKeyword(a_rule.kw)) {
			return false;
		}
		return !a_rule.glob || a_rule.glob->value > 0.0f;
	}

	void ResolveWeaponRules()
	{
		auto* dh = RE::TESDataHandler::GetSingleton();
		for (auto& r : g_wcRules) {
			if (r.resolved) {
				continue;
			}
			r.resolved = true;
			auto split = [](const std::string& a_s) -> std::pair<std::uint32_t, std::string> {
				const auto colon = a_s.find(':');
				if (colon == std::string::npos) {
					return { 0u, "" };
				}
				return { static_cast<std::uint32_t>(std::strtoul(a_s.substr(0, colon).c_str(), nullptr, 16)), a_s.substr(colon + 1) };
			};
			const auto [kid, kpl] = split(r.keyword);
			r.kw = dh && kid ? dh->LookupForm<RE::BGSKeyword>(kid, kpl) : nullptr;
			if (!r.global.empty()) {
				const auto [gid, gpl] = split(r.global);
				r.glob = dh && gid ? dh->LookupForm<RE::TESGlobal>(gid, gpl) : nullptr;
			}
			SKSE::log::info("[HeadCameraWeapons] keyword {} -> {}{}", r.keyword, r.kw ? std::format("{:08X} {}", r.kw->GetFormID(), r.kw->GetFormEditorID() ? r.kw->GetFormEditorID() : "") : std::string{ "NOT FOUND (rule inert)" },
				r.global.empty() ? std::string{} : std::format(", global {} -> {}", r.global, r.glob ? std::format("{:08X}", r.glob->GetFormID()) : std::string{ "NOT FOUND (rule inert)" }));
			if (!r.kw || (!r.global.empty() && !r.glob)) {
				r.kw = nullptr;
			}
		}
	}

	// Game.ForceThirdPerson / Game.ForceFirstPerson through the Papyrus VM (1.15.2): Improved Camera's forced-third-person
	// hook is on the Papyrus native, not on PlayerCamera::ForceThirdPerson (ID 50796) - 1.15.1's engine call made a plain
	// third person that something put back to first person 8 ms later, and IC's pending flag never rose (log 11:00:54).
	// The scripted call is the path Eating Animations takes, which IC answers with its head camera.
	bool ScriptedCameraCall(const char* a_function)
	{
		auto* vm = RE::BSScript::Internal::VirtualMachine::GetSingleton();
		if (!vm) {
			return false;
		}
		RE::BSTSmartPointer<RE::BSScript::IStackCallbackFunctor> callback;
		auto* args = RE::MakeFunctionArguments();
		return vm->DispatchStaticCall("Game", a_function, args, callback);
	}

	// ---------------------------------------------------------------- first-person combo (1.21.0)
	// The wand's and the bladestaff's MCO movesets exist only in third person. 02-build-first-person.py ships their attack
	// clips as first-person clips (the first-person skeleton has the same 99 bones in the same order), but the first-person
	// graph has no MCO: every light attack plays the one clip name, and the player's first-person power-attack generators
	// never turn annotations into events (FLAG_DONT_CONVERT_ANNOTATIONS_TO_TRIGGERS, FHRFirstPerson.md). So this plugin
	// supplies the two missing pieces: a combo step in a global the OAR submods compare (1 -> 2 -> ... -> Steps -> WrapTo,
	// back to 1 when no attack follows within Window seconds, or after a power attack), and the power attack's payload tag,
	// sent to the graph at the clip's own time (Payload Interpreter and the Rage DLL take sent events as they take clip
	// events) with the direction read from Keytrace's held-key effects, as the mod's own OAR folders read it.
	struct FpPowerTag
	{
		std::string        effect;   // "<hex>:<plugin>" of the Keytrace effect, empty = standing
		RE::EffectSetting* mgef{ nullptr };
		std::string        tag;
		float              time{ 0.0f };
	};
	bool                     g_fpEnabled{ false };
	std::string              g_fpGlobalSpec;
	RE::TESGlobal*           g_fpGlobal{ nullptr };
	bool                     g_fpResolved{ false };
	int                      g_fpSteps{ 5 }, g_fpWrapTo{ 2 };
	float                    g_fpWindow{ 1.5f };
	std::vector<FpPowerTag>  g_fpPower;
	int                      g_fpStep{ 1 };
	bool                     g_fpLastPower{ false }, g_fpActive{ false };
	std::optional<std::chrono::steady_clock::time_point> g_fpLastAttack;   // the last attackStart / power start sent
	struct FpPending { std::string tag; std::chrono::steady_clock::time_point at; };
	std::vector<FpPending>   g_fpPending;
	std::mutex               g_fpMutex;

	std::pair<std::uint32_t, std::string> SplitFormSpec(const std::string& a_s)
	{
		const auto colon = a_s.find(':');
		if (colon == std::string::npos) {
			return { 0u, "" };
		}
		return { static_cast<std::uint32_t>(std::strtoul(a_s.substr(0, colon).c_str(), nullptr, 16)), a_s.substr(colon + 1) };
	}

	void ResolveFirstPersonCombo()
	{
		if (g_fpResolved) {
			return;
		}
		g_fpResolved = true;
		auto* dh = RE::TESDataHandler::GetSingleton();
		const auto [gid, gpl] = SplitFormSpec(g_fpGlobalSpec);
		g_fpGlobal = dh && gid ? dh->LookupForm<RE::TESGlobal>(gid, gpl) : nullptr;
		SKSE::log::info("[FirstPersonCombo] global {} -> {}", g_fpGlobalSpec, g_fpGlobal ? std::format("{:08X} {}", g_fpGlobal->GetFormID(), g_fpGlobal->GetFormEditorID() ? g_fpGlobal->GetFormEditorID() : "") : std::string{ "NOT FOUND: the combo stays on step 1" });
		for (auto& p : g_fpPower) {
			if (p.effect.empty()) {
				continue;
			}
			const auto [eid, epl] = SplitFormSpec(p.effect);
			p.mgef = dh && eid ? dh->LookupForm<RE::EffectSetting>(eid, epl) : nullptr;
			SKSE::log::info("[FirstPersonCombo] power effect {} -> {} : {} at {:.2f} s", p.effect, p.mgef ? std::format("{:08X}", p.mgef->GetFormID()) : std::string{ "NOT FOUND (entry inert)" }, p.tag, p.time);
		}
	}

	// a listed weapon drawn, the camera in plain first person (Improved Camera's head camera is not first person)
	bool FirstPersonListedWeapon(RE::PlayerCharacter* a_player, RE::PlayerCamera* a_camera)
	{
		if (!a_camera->IsInFirstPerson()) {
			return false;
		}
		if (g_scManager && *reinterpret_cast<std::uint32_t*>(g_scManager + kMgrMode) != 0) {
			return false;
		}
		auto* state = a_player->AsActorState();
		const auto ws = state ? state->GetWeaponState() : RE::WEAPON_STATE::kSheathed;
		if (ws != RE::WEAPON_STATE::kDrawn && ws != RE::WEAPON_STATE::kDrawing && ws != RE::WEAPON_STATE::kWantToDraw) {
			return false;
		}
		ResolveWeaponRules();
		for (const auto& r : g_wcRules) {
			if (r.kw && (WeaponMatches(a_player->GetEquippedObject(false), r) || WeaponMatches(a_player->GetEquippedObject(true), r))) {
				return true;
			}
		}
		return false;
	}

	void SetComboStep(int a_step, const char* a_why)
	{
		if (g_fpStep == a_step) {
			return;
		}
		g_fpStep = a_step;
		if (g_fpGlobal) {
			g_fpGlobal->value = static_cast<float>(a_step);
		}
		if (g_debug) {
			SKSE::log::info("[FirstPersonCombo] step -> {} ({})", a_step, a_why);
		}
	}

	// every event the engine sends into the player's graph (attackStart, attackPowerStartInPlace, ...)
	void OnPlayerGraphEvent(const char* a_event)
	{
		if (!g_fpActive || !a_event || std::strncmp(a_event, "PIE.", 4) == 0) {
			return;
		}
		const std::string_view ev{ a_event };
		if (ev == "attackStart") {
			// 13:15 test: the first-person graph takes a new attackStart every ~0.25 s while the attack state never
			// returns to None, so a step counted on the state's edge left every click of a flurry on the same clip
			const auto now = std::chrono::steady_clock::now();
			const bool chain = g_fpLastAttack && !g_fpLastPower && std::chrono::duration<float>(now - *g_fpLastAttack).count() <= g_fpWindow;
			SetComboStep(chain ? (g_fpStep >= g_fpSteps ? g_fpWrapTo : g_fpStep + 1) : 1, chain ? "attackStart chains" : "attackStart opens");
			g_fpLastAttack = now;
			g_fpLastPower = false;
			SKSE::log::info("[FirstPersonCombo] attackStart: combo step {}", g_fpStep);
		} else if (ev.starts_with("attackPowerStart")) {
			g_fpLastAttack = std::chrono::steady_clock::now();
			g_fpLastPower = true;
			auto* player = RE::PlayerCharacter::GetSingleton();
			auto* target = player ? player->AsMagicTarget() : nullptr;
			const FpPowerTag* standing = nullptr;
			const FpPowerTag* chosen = nullptr;
			for (const auto& p : g_fpPower) {
				if (p.effect.empty()) {
					standing = &p;
				} else if (p.mgef && target && target->HasMagicEffect(p.mgef)) {
					chosen = &p;
					break;
				}
			}
			if (!chosen) {
				chosen = standing;
			}
			if (chosen) {
				std::lock_guard lock{ g_fpMutex };
				g_fpPending.push_back({ chosen->tag, std::chrono::steady_clock::now() + std::chrono::milliseconds(static_cast<int>(chosen->time * 1000.0f)) });
			}
			SKSE::log::info("[FirstPersonCombo] {}: {}", ev, chosen ? std::format("{} scheduled at {:.2f} s{}", chosen->tag, chosen->time, chosen->effect.empty() ? " (standing)" : " (" + chosen->effect + ")") : std::string{ "no power entry" });
		} else if (g_debug && !ev.starts_with("SoundPlay") && ev != "weaponSwing" && ev != "HitFrame" && ev != "preHitFrame") {
			SKSE::log::info("[FirstPersonCombo] graph event {}", ev);
		}
	}

	// 1.24.0 (curator, 1.23.0 round: "the directional charge attacks aren't working"): Hogwarts' held (charge) branch of a
	// power attack is the OAR folder that needs its Charge self-effect (Dovapotter 0x871, from the $Charge_E payload on
	// frame 0 of a light attack; duration 0, taper 0.33 s) still on the player when mco_powerattack activates. In third
	// person MCO turns the held key into the power attack inside the light attack's window at once, so it is; in first
	// person the engine takes the next input only inside the first-person clip's own window (0.83 s in), so the effect is
	// always gone and the tapped branch plays (Rage log 14:56-14:59: 17 $Charge_E, 54 tapped spells, 0 charge tags). Here
	// the spell is cast on the player just before a power attack event is handed to the graphs, when a light attack
	// started within ChargeAfterLight seconds, with a listed weapon in first person or under the head camera asked for.
	bool ListedWeaponDrawn(RE::PlayerCharacter* a_player)
	{
		auto* state = a_player->AsActorState();
		const auto ws = state ? state->GetWeaponState() : RE::WEAPON_STATE::kSheathed;
		if (ws != RE::WEAPON_STATE::kDrawn && ws != RE::WEAPON_STATE::kDrawing && ws != RE::WEAPON_STATE::kWantToDraw) {
			return false;
		}
		ResolveWeaponRules();
		for (const auto& r : g_wcRules) {
			if (r.kw && (WeaponMatches(a_player->GetEquippedObject(false), r) || WeaponMatches(a_player->GetEquippedObject(true), r))) {
				return true;
			}
		}
		return false;
	}

	void ChargeBeforePowerAttack(const char* a_event)
	{
		if (g_wcChargeSpec.empty() || !a_event) {
			return;
		}
		const std::string_view ev{ a_event };
		const bool light = ev == "attackStart";
		const bool power = ev.starts_with("attackPowerStart");
		if (!light && !power) {
			return;
		}
		auto* player = RE::PlayerCharacter::GetSingleton();
		auto* camera = RE::PlayerCamera::GetSingleton();
		if (!player || !camera || !(camera->IsInFirstPerson() || g_wcForced) || !ListedWeaponDrawn(player)) {
			return;
		}
		const auto now = std::chrono::steady_clock::now();
		if (light) {
			g_wcLastLight = now;
			return;
		}
		if (!g_wcChargeResolved) {
			g_wcChargeResolved = true;
			auto* dh = RE::TESDataHandler::GetSingleton();
			const auto [sid, spl] = SplitFormSpec(g_wcChargeSpec);
			g_wcChargeSpell = dh && sid ? dh->LookupForm<RE::SpellItem>(sid, spl) : nullptr;
			SKSE::log::info("[HeadCameraWeapons] ChargeSpell {} -> {}", g_wcChargeSpec, g_wcChargeSpell ? std::format("{:08X} {}", g_wcChargeSpell->GetFormID(), g_wcChargeSpell->GetName()) : std::string{ "NOT FOUND: first-person power attacks stay tapped" });
		}
		const float since = g_wcLastLight ? std::chrono::duration<float>(now - *g_wcLastLight).count() : -1.0f;
		if (!g_wcChargeSpell || since < 0.0f || since > g_wcChargeAfterLight) {
			SKSE::log::info("[HeadCameraWeapons] {} {:.2f} s after the last light attack: tapped (ChargeAfterLight {:.2f})", ev, since, g_wcChargeAfterLight);
			return;
		}
		auto* caster = player->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant);
		if (caster) {
			caster->CastSpellImmediate(g_wcChargeSpell, false, player, 1.0f, false, 0.0f, player);
		}
		auto* target = player->AsMagicTarget();
		const bool on = target && !g_wcChargeSpell->effects.empty() && g_wcChargeSpell->effects[0] && target->HasMagicEffect(g_wcChargeSpell->effects[0]->baseEffect);
		SKSE::log::info("[HeadCameraWeapons] {} {:.2f} s after a light attack: the charge spell cast first ({}; its effect {} on the player before the graph sees the event)", ev, since, caster ? "instant caster" : "NO CASTER", on ? "IS" : "is NOT yet");
		g_wcLastLight.reset();
	}

	struct PlayerNotifyGraph
	{
		static bool thunk(RE::IAnimationGraphManagerHolder* a_this, const RE::BSFixedString& a_event)
		{
			ChargeBeforePowerAttack(a_event.c_str());
			OnPlayerGraphEvent(a_event.c_str());   // before the graph sees it: the step must be in the global when the clip activates
			return func(a_this, a_event);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	void UpdateFirstPersonCombo()
	{
		auto* player = RE::PlayerCharacter::GetSingleton();
		auto* camera = RE::PlayerCamera::GetSingleton();
		if (!player || !camera) {
			return;
		}
		ResolveFirstPersonCombo();
		const auto now = std::chrono::steady_clock::now();
		g_fpActive = FirstPersonListedWeapon(player, camera);
		if (!g_fpActive) {
			SetComboStep(1, "no listed weapon in first person");
			g_fpLastAttack.reset();
			std::lock_guard lock{ g_fpMutex };
			g_fpPending.clear();
			return;
		}
		if (g_fpLastAttack && std::chrono::duration<float>(now - *g_fpLastAttack).count() > g_fpWindow) {
			SetComboStep(1, "window passed");
			g_fpLastAttack.reset();
		}
		std::vector<std::string> due;
		{
			std::lock_guard lock{ g_fpMutex };
			for (auto it = g_fpPending.begin(); it != g_fpPending.end();) {
				if (it->at <= now) {
					due.push_back(it->tag);
					it = g_fpPending.erase(it);
				} else {
					++it;
				}
			}
		}
		for (const auto& full : due) {
			// a clip annotation "PIE.$Stupefy" reaches the sinks as tag "PIE", payload "$Stupefy": the same split here.
			// NotifyAnimationGraph was refused for it six times out of six (13:16): the graph has no such transition,
			// and a refused event is never raised to the sinks. So the event is delivered to the player's own
			// BSTEventSink<BSAnimationGraphEvent> (VTABLE_PlayerCharacter[2]), the vtable Payload Interpreter and the
			// Rage DLL hook, with the active graph as its source.
			const auto dot = full.find('.');
			const RE::BSFixedString tag{ dot == std::string::npos ? full : full.substr(0, dot) };
			const RE::BSFixedString payload{ dot == std::string::npos ? std::string{} : full.substr(dot + 1) };
			RE::BSAnimationGraphEvent ev{ tag, player, payload };
			RE::BSTSmartPointer<RE::BSAnimationGraphManager> mgr;
			RE::BSTEventSource<RE::BSAnimationGraphEvent>* source = nullptr;
			if (player->GetAnimationGraphManager(mgr) && mgr) {
				const auto active = mgr->GetRuntimeData().activeGraph;
				if (active < mgr->graphs.size() && mgr->graphs[active]) {
					source = static_cast<RE::BSTEventSource<RE::BSAnimationGraphEvent>*>(mgr->graphs[active].get());
				}
			}
			auto* sink = static_cast<RE::BSTEventSink<RE::BSAnimationGraphEvent>*>(player);
			sink->ProcessEvent(&ev, source);
			SKSE::log::info("[FirstPersonCombo] {} delivered to the player's graph-event sink (tag {}, payload {})", full, tag.c_str(), payload.c_str());
		}
	}

	// 1.20.0: Game.FadeOutGame through the VM, the engine's own black fade (no image-space record of our own needed).
	bool ScriptedFade(bool a_out, float a_seconds)
	{
		auto* vm = RE::BSScript::Internal::VirtualMachine::GetSingleton();
		if (!vm) {
			return false;
		}
		RE::BSTSmartPointer<RE::BSScript::IStackCallbackFunctor> callback;
		auto* args = RE::MakeFunctionArguments(static_cast<bool>(a_out), true, 0.0f, static_cast<float>(a_seconds));
		return vm->DispatchStaticCall("Game", "FadeOutGame", args, callback);
	}

	void UpdateWeaponHeadCamera()
	{
		if (g_creatureRide) {
			return;
		}
		auto* player = RE::PlayerCharacter::GetSingleton();
		auto* camera = RE::PlayerCamera::GetSingleton();
		if (!player || !camera) {
			return;
		}
		ResolveWeaponRules();
		auto* state = player->AsActorState();
		const auto ws = state ? state->GetWeaponState() : RE::WEAPON_STATE::kSheathed;
		const bool out = ws == RE::WEAPON_STATE::kWantToDraw || ws == RE::WEAPON_STATE::kDrawing || ws == RE::WEAPON_STATE::kDrawn;
		bool want = false;
		if (out) {
			for (const auto& r : g_wcRules) {
				if (WeaponMatches(player->GetEquippedObject(false), r) || WeaponMatches(player->GetEquippedObject(true), r)) {
					want = true;
					break;
				}
			}
		}
		// 1.16.0 (curator: "like the 3rd person combos only happen when inputing attacks"): sprinting and idling stay the
		// plain first person; the head camera runs from the attack input (the actor's melee attack state leaving None -
		// the first-person graph sets it the frame the key goes down, and the third-person graph starts the same attack
		// in parallel) until AttackGrace seconds after the last attack ended, so a combo chain stays in one view.
		if (want && g_wcAttacksOnly) {
			const auto now = std::chrono::steady_clock::now();
			if (state && state->GetAttackState() != RE::ATTACK_STATE_ENUM::kNone) {
				g_wcLastAttack = now;
			}
			want = g_wcLastAttack && std::chrono::duration<float>(now - *g_wcLastAttack).count() <= g_wcAttackGrace;
		} else if (!want) {
			g_wcLastAttack.reset();
		}
		// 1.15.1: the camera entering first person while the weapon is already out (a save loaded with it drawn, the
		// view key, the wheel) counts too - 1.15.0 only looked at the draw, so a wand drawn in third person stayed a
		// plain first person after the switch (log 2026-12-30 10:57). One request per entry, half a second apart.
		static std::uint32_t s_sinceRequest{ 1000 };
		++s_sinceRequest;
		if (want && g_wcActive && camera->IsInFirstPerson() && g_scManager && *reinterpret_cast<std::uint32_t*>(g_scManager + kMgrMode) == 0 &&
			g_scManager[kMgrPending3P] == 0 && s_sinceRequest > 10) {
			s_sinceRequest = 0;
			g_wcForced = true;
			const bool sent = ScriptedCameraCall("ForceThirdPerson");
			SKSE::log::info("[HeadCameraWeapons] first person with a listed weapon out: Game.ForceThirdPerson {} (Improved Camera's head camera)", sent ? "dispatched" : "NOT dispatched (no VM)");
			return;
		}
		if (want == g_wcActive) {
			return;
		}
		g_wcActive = want;
		if (want) {
			g_wcForced = camera->IsInFirstPerson();
			if (g_wcForced) {
				s_sinceRequest = 0;
				ScriptedCameraCall("ForceThirdPerson");
				g_wcHeadCamOurs = true;
			}
			SKSE::log::info("[HeadCameraWeapons] {}: {}", g_wcAttacksOnly ? "attack with a listed weapon" : "listed weapon drawn", g_wcForced ? "Game.ForceThirdPerson dispatched (Improved Camera's head camera)" : "camera already third person, left as it is");
		} else {
			const bool headCamera = g_scManager && *reinterpret_cast<std::uint32_t*>(g_scManager + kMgrMode) == 2;
			const bool restore = g_wcForced && !camera->IsInFirstPerson() && headCamera;
			if (restore) {
				if (g_wcBlinkOut > 0.0f) {
					ScriptedFade(true, g_wcBlinkOut);   // the blink closes over the head camera's last frames
				}
				ScriptedCameraCall("ForceFirstPerson");
				g_wcRaiseArmed = g_wcRaiseSeconds > 0.0f || g_wcReturnDraw != 0 || g_wcBlinkOut > 0.0f;
				// 1.22.0 (curator: "once a combo is finished the hands go out of camera view (they do this already), then
				// first person idle hands raise from the bottom of the camera view into place"): 1.18.0 started the drop
				// on the frame it SAW first person, one drawn frame after the arms had already appeared in place. The
				// drop is applied from the request on: the node hook moves the first-person arms ArmsDrop units down
				// while the head camera is still up (they are not drawn then), so the first first-person frame already
				// has them below the view, and the rise starts from there.
				if (g_wcRaiseSeconds > 0.0f) {
					if (auto* pc = RE::PlayerCharacter::GetSingleton()) {
						g_wcFpRoot = pc->Get3D(true);
					}
					g_wcRaiseOffset = -g_wcRaiseUnits;
					g_wcRaisePending = std::chrono::steady_clock::now();
					g_wcHookHits = 0;
					SKSE::log::info("[HeadCameraWeapons] first person requested: the arms sit {:.0f} units low until it is drawn", g_wcRaiseUnits);
				}
			}
			SKSE::log::info("[HeadCameraWeapons] {}: {}", g_wcAttacksOnly ? "attacks over or weapon put away" : "listed weapon sheathed or put away", restore ? "first person restored" : g_wcForced ? "camera left where the player put it" : "nothing to restore");
			g_wcForced = false;
		}
	}

	// 1.17.0 (curator, recording 11:24: "the First person idle just snaps into existance ... have it appear to just raise
	// back into position"): on the frame first person is back after the head camera, the first-person model starts
	// ArmsDrop units below its place and eases up over ArmsRaise seconds (quadratic ease-out). Applied after the
	// engine's update each frame on the first-person root's local transform, then propagated; the base is re-read
	// each frame when the engine has rewritten it, or recovered from what was set when it has not.
	void WatchArmsRoot(float* a_z);   // 1.17.2 (Debug=1): DR1 on the first-person root's local z for the raise

	void RaiseFirstPersonArms(const char* a_where)
	{
		auto* player = RE::PlayerCharacter::GetSingleton();
		auto* camera = RE::PlayerCamera::GetSingleton();
		if (!player || !camera) {
			return;
		}
		const auto now = std::chrono::steady_clock::now();
		if (g_wcRaiseArmed) {
			const bool firstPerson = camera->IsInFirstPerson() && (!g_scManager || *reinterpret_cast<std::uint32_t*>(g_scManager + kMgrMode) == 0);
			if (!firstPerson) {
				if (g_wcRaisePending && std::chrono::duration<float>(now - *g_wcRaisePending).count() > 2.0f) {
					g_wcRaisePending.reset();   // first person never came (the player zoomed out): the arms go back up
					g_wcRaiseOffset = 0.0f;
					g_wcFpRoot = nullptr;
					g_wcRaiseArmed = false;
					SKSE::log::info("[HeadCameraWeapons] first person did not come within 2 s: the arms' drop released");
				}
				return;
			}
			g_wcRaiseArmed = false;
			g_wcRaisePending.reset();
			if (g_wcBlinkOut > 0.0f) {
				const bool ok = ScriptedFade(false, g_wcBlinkIn);   // first person is drawn again: the blink opens on the idle
				SKSE::log::info("[HeadCameraWeapons] first person back ({}): blink opens over {:.2f} s ({})", a_where, g_wcBlinkIn, ok ? "dispatched" : "VM refused");
			}
			// 1.19.0 (curator: "have it appear to just raise back into position", option 1): the first-person draw clip
			// brings the weapon up from below into the idle, so the return replays it. 1 = the graph event alone (the
			// equip state machine may ignore it while drawn: the log says); 2 = the actor's weapon state is put back to
			// sheathed and DrawWeaponMagicHands(true) runs the engine's own draw (WantToDraw -> WeaponDraw -> Drawn), on
			// both graphs - the third-person body redraws too, and the draw sound plays again.
			if (g_wcReturnDraw == 1) {
				const bool ok = player->NotifyAnimationGraph("WeaponDraw");
				SKSE::log::info("[HeadCameraWeapons] first person back ({}): WeaponDraw sent to the graph, {}", a_where, ok ? "accepted" : "REFUSED (ReturnDraw=2 re-draws through the weapon state)");
			} else if (g_wcReturnDraw == 2) {
				if (auto* state = player->AsActorState()) {
					state->actorState2.weaponState = RE::WEAPON_STATE::kSheathed;
				}
				player->DrawWeaponMagicHands(true);
				SKSE::log::info("[HeadCameraWeapons] first person back ({}): weapon state reset and DrawWeaponMagicHands(true): the draw replays", a_where);
			}
			if (g_wcRaiseSeconds <= 0.0f) {
				return;
			}
			g_wcRaiseStart = now;
			auto* fp = player->Get3D(true);
			g_wcFpRoot = fp;
			g_wcRaiseOffset = -g_wcRaiseUnits;
			SKSE::log::info("[HeadCameraWeapons] first person back ({}): the arms rise {:.0f} units over {:.2f} s (first-person root {} {}; the node hook held them low {} times meanwhile)", a_where, g_wcRaiseUnits, g_wcRaiseSeconds,
				fp && fp->GetRTTI() ? fp->GetRTTI()->name : "?", fp && fp->name.c_str() ? fp->name.c_str() : "", g_wcHookHits.load());
			g_wcHookHits = 0;
		}
		if (!g_wcRaiseStart) {
			return;
		}
		auto* fp = player->Get3D(true);
		const float t = std::chrono::duration<float>(now - *g_wcRaiseStart).count();
		if (!fp || !camera->IsInFirstPerson() || t >= g_wcRaiseSeconds) {
			g_wcRaiseStart.reset();
			g_wcRaiseOffset = 0.0f;
			g_wcFpRoot = nullptr;
			SKSE::log::info("[HeadCameraWeapons] arms raise over: the node hook applied it {} times", g_wcHookHits.load());
			return;
		}
		const float k = 1.0f - t / g_wcRaiseSeconds;
		g_wcFpRoot = fp;
		g_wcRaiseOffset = -g_wcRaiseUnits * k * k;
	}

	// 1.18.0: the engine places the first-person model's root at the player's position every frame on the animation
	// job threads (ID 40751 from 40522, write watch 2026-12-30 11:45), after PlayerCharacter::Update and the HUD tick,
	// so a root offset written from either never reached a drawn frame (1.17.0-1.17.3). The arms are moved where the
	// world transforms are made instead: after BSFadeNode::UpdateDownwardPass on the first-person root, the two
	// clavicles and everything under them (arms, hands, the weapon) get the raise's offset on their world z. The
	// camera bone is on the neck chain and keeps its place, so only the arms sit low and rise.
	void ShiftWorldZ(RE::NiAVObject* a_node, float a_off)
	{
		a_node->world.translate.z += a_off;
		if (auto* node = a_node->AsNode()) {
			for (auto& child : node->GetChildren()) {
				if (child) {
					ShiftWorldZ(child.get(), a_off);
				}
			}
		}
	}

	// 1.26.0: the third-person body moves by what SteadyHeadCamera moved the camera, on world transforms only (see there).
	std::atomic<RE::NiAVObject*> g_bodyRoot{ nullptr };   // non-null = shifted now
	RE::NiPoint3                 g_bodyShift{};           // written on the main thread before g_bodyRoot is set
	std::atomic<std::uint32_t>   g_bodyPassHits{ 0 };

	void ShiftWorld(RE::NiAVObject* a_obj, const RE::NiPoint3& a_by)
	{
		a_obj->world.translate += a_by;
		if (auto* node = a_obj->AsNode()) {
			for (auto& child : node->GetChildren()) {
				if (child) {
					ShiftWorld(child.get(), a_by);
				}
			}
		}
	}

	// Before the player's update: Improved Camera reads the head's world position there and must not see our shift.
	void UndoBodyShift(RE::PlayerCharacter* a_player)
	{
		auto* root = g_bodyRoot.exchange(nullptr);
		if (root && a_player && a_player->Get3D(false) == root) {
			ShiftWorld(root, RE::NiPoint3{ -g_bodyShift.x, -g_bodyShift.y, -g_bodyShift.z });
		}
	}

	void ApplyBodyShift(RE::PlayerCharacter* a_player, const RE::NiPoint3& a_by)
	{
		if (auto* root = a_player->Get3D(false)) {
			g_bodyShift = a_by;
			ShiftWorld(root, a_by);
			g_bodyRoot = root;
		}
	}

	struct FadeNodeDownwardPass
	{
		static void thunk(RE::BSFadeNode* a_this, RE::NiUpdateData& a_data, std::uint32_t a_arg2)
		{
			if (a_this == g_bodyRoot.load()) {
				const auto before = a_this->world.translate;
				func(a_this, a_data, a_arg2);
				if (a_this->world.translate != before) {   // unchanged = not recomputed: our shift is still in it
					ShiftWorld(a_this, g_bodyShift);
					++g_bodyPassHits;
				}
				return;
			}
			func(a_this, a_data, a_arg2);
			const float off = g_wcRaiseOffset.load();
			if (off == 0.0f || a_this != g_wcFpRoot.load()) {
				return;
			}
			for (const auto name : { "NPC L Clavicle [LClv]"sv, "NPC R Clavicle [RClv]"sv }) {
				if (auto* clav = a_this->GetObjectByName(name)) {
					ShiftWorldZ(clav, off);
				}
			}
			++g_wcHookHits;
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	// ---------------------------------------------------------------- the head camera's entry frame (1.7.0)
	// A scripted forced third person (a bite) takes three frames (traced 2026-11-08, `[campos]`): frame N - IC's hook
	// raises the pending flag on the Papyrus thread after the camera update; the engine's state is already ThirdPerson
	// but the camera root still sits where the first-person camera was. Frame N+1 - IC's update consumes the flag
	// (SetMode -> mode 2, its ThirdPersonState entered) but IC's own position write only starts the frame after, so
	// the vanilla ThirdPersonState's position is what this frame renders: one frame from behind the player (fwd -170 /
	// up +205 in one bite, -81 / +129 in the other). Frame N+2 on - the head camera. This runs after the camera update
	// (PlayerCharacter::Update) and puts the camera root back on the previous frame's transform for exactly that one
	// frame, so the view goes first-person camera -> head camera with no third-person flash in between.
	void HoldHeadCameraEntryFrame()
	{
		static RE::NiTransform s_prev{};
		static bool            s_havePrev{ false };
		static std::uint32_t   s_prevIcState{ 0xFF };

		auto* camera = RE::PlayerCamera::GetSingleton();
		if (!g_scManager || !camera || !camera->cameraRoot || !camera->currentState) {
			s_havePrev = false;
			return;
		}
		const auto icState = *reinterpret_cast<std::uint32_t*>(g_scManager + kMgrState);
		const auto icMode = *reinterpret_cast<std::uint32_t*>(g_scManager + kMgrMode);
		const bool entry = s_havePrev && s_prevIcState == 0 /* FirstPerson */ && icState == 9 /* ThirdPerson */ &&
		                   icMode == 2 && static_cast<std::uint32_t>(camera->currentState->id) == 9 /* kThirdPerson */;
		if (entry) {
			camera->cameraRoot->local = s_prev;
			RE::NiUpdateData updateData{};
			camera->cameraRoot->Update(updateData);
			SKSE::log::info("Head camera entered: the camera root kept the previous frame's transform for this one frame");
		}
		g_entryFrameHeld = entry;
		s_prev = camera->cameraRoot->local;
		s_havePrev = true;
		s_prevIcState = icState;
	}

	// ---------------------------------------------------------------- the head camera's place (1.23.0)
	// Curator (2026-12-30, 1.22.0 verified "works great"): "the fov seems to change slightly between the first person
	// idle and the 3rd person animations". The frustum is the same in both (frustumW 3.1284, FOV 100 / 100); what
	// changes is where the camera stands: [campos] put the head camera 16-33 units AHEAD of and 7-19 units BELOW the
	// first-person camera (fwd 0 / up 130 on this character) - IC places it at the eyes of a body leaning into a combat
	// stance, the first-person camera sits at the skeleton's Camera1st bone - and a camera stepping forward reads as a
	// zoom. While the head camera we asked for is up, the camera root is moved CameraBack units back along the
	// player's facing and CameraUp units up, after the camera update each frame (the entry-frame hold's frame
	// excepted), so its rest position lands near the first-person camera's; the swings still move it as the head moves.
	void OffsetWeaponHeadCamera()
	{
		auto* camera = RE::PlayerCamera::GetSingleton();
		auto* player = RE::PlayerCharacter::GetSingleton();
		if (!g_wcHeadCamOurs || !g_scManager || !camera || !player || !camera->cameraRoot || !camera->currentState) {
			return;
		}
		if (camera->IsInFirstPerson()) {
			g_wcHeadCamOurs = false;
			return;
		}
		if (g_entryFrameHeld || *reinterpret_cast<std::uint32_t*>(g_scManager + kMgrMode) != 2 ||
		    static_cast<std::uint32_t>(camera->currentState->id) != 9) {
			return;
		}
		const float yaw = player->GetAngleZ();
		auto&       t = camera->cameraRoot->local.translate;
		t.x -= g_wcCamBack * std::sin(yaw);
		t.y -= g_wcCamBack * std::cos(yaw);
		t.z += g_wcCamUp;
		RE::NiUpdateData updateData{};
		camera->cameraRoot->Update(updateData);
		static bool s_logged = false;
		if (!std::exchange(s_logged, true)) {
			SKSE::log::info("[HeadCameraWeapons] head camera moved {:.0f} back and {:.0f} up each frame (CameraBack / CameraUp)", g_wcCamBack, g_wcCamUp);
		}
	}

	// ---------------------------------------------------------------- no zoom in a scripted head camera (1.25.0)
	// Curator (2027-01-01): "the camera changes zoom / fov when eating / other interactions ... that's what i want to
	// stop". The trace of that evening: the frustum is the same (3.1284, FOV 100) in first person and in the head
	// camera, but the head camera stood 4-17 units ahead of and 4-8 below the first-person camera, different per pose
	// (so the profile's fixed -10 cannot cancel it), and the frame the head camera ended was drawn 32-56 units behind
	// and 25 beside the player. So: a scripted head camera (not [HeadCameraWeapons]' own) stays on the spot the
	// first-person camera had over the player. Past HeadCameraSteadyRange units between that spot and Improved Camera's
	// the hold lets go linearly and is gone at twice the range: a full kneel keeps Improved Camera's place. The end
	// frame (engine camera first person, Improved Camera still out of control) is put on the same spot, for every
	// head camera.
	// 1.26.0 (curator's recording 19:00: "now when i eat something I see my own body ahead of me"): 1.25.0 moved the
	// camera alone, and a walking body's head leans ahead of that spot, so the view sat behind the (hidden) head and saw
	// the neck stump and chest. The body now moves by the same vector, so camera and body stand to each other exactly as
	// Improved Camera placed them. The first-person camera trails or leads a moving player (-13 traced), so the spot
	// starts from the last first-person frame's offset and glides to the player's own position, where the engine's
	// first-person camera starts again at the end.
	// 1.27.0 (curator, eating cheese 20:18: "eating zoomed me in again"): worldFOV went 100 -> 63.18 in the frame the
	// SmoothCam API hold was taken and stayed there for the whole bite (again on the second hold of that bite; 85 once
	// that afternoon, 100 in the other entries), i.e. the hand-off leaves whatever third-person value is around and
	// nobody corrects it. A head camera entered from first person keeps the last first-person frame's worldFOV. The
	// camera builds its frustum from the value as of the end of the previous frame (traced), so this write, after the
	// update, is in time for the head camera's first frame.
	void KeepHeadCameraFOV()
	{
		static float s_fov{ 0.0f };
		static bool  s_fromFirst{ false };
		static bool  s_logged{ false };

		auto* camera = RE::PlayerCamera::GetSingleton();
		if (!g_scManager || !camera || !camera->currentState) {
			return;
		}
		const auto icMode = *reinterpret_cast<std::uint32_t*>(g_scManager + kMgrMode);
		const auto camId = static_cast<std::uint32_t>(camera->currentState->id);
		auto&      fov = camera->GetRuntimeData2().worldFOV;
		if (camId == 0 && icMode == 0) {
			if (fov >= 1.0f) {
				s_fov = fov;
				s_fromFirst = true;
			}
			s_logged = false;
			return;
		}
		if (camId == 9 && icMode == 3) {
			s_logged = false;
			return;   // zoomed out to a plain third person: its own FOV; a head camera coming back is still covered
		}
		if (!s_fromFirst || g_creatureRide || icMode != 2 || camId != 9 || std::abs(fov - s_fov) < 0.05f) {
			return;
		}
		if (!std::exchange(s_logged, true)) {
			SKSE::log::info("[HeadCameraKeepFOV] worldFOV was {:.2f} in the head camera, put back to first person's {:.2f}", fov, s_fov);
		}
		fov = s_fov;
	}

	void SteadyHeadCamera(float a_delta)
	{
		static float         s_up{ 0.0f };  // the first-person camera's height over the player; 0 = not seen yet
		static float         s_x{ 0.0f }, s_y{ 0.0f };
		static std::uint32_t s_prevMode{ 0 };
		static float         s_logTimer{ 0.0f };

		auto* camera = RE::PlayerCamera::GetSingleton();
		auto* player = RE::PlayerCharacter::GetSingleton();
		if (!g_scManager || !camera || !player || !camera->cameraRoot || !camera->currentState) {
			return;
		}
		const auto icState = *reinterpret_cast<std::uint32_t*>(g_scManager + kMgrState);
		const auto icMode = *reinterpret_cast<std::uint32_t*>(g_scManager + kMgrMode);
		const auto camId = static_cast<std::uint32_t>(camera->currentState->id);
		const auto prevMode = std::exchange(s_prevMode, icMode);
		const auto playerPos = player->GetPosition();
		auto&      t = camera->cameraRoot->local.translate;
		if (camId == 0 && icState == 0 && icMode == 0) {
			s_up = t.z - playerPos.z;
			s_x = t.x - playerPos.x;
			s_y = t.y - playerPos.y;
			if (s_x * s_x + s_y * s_y > 30.0f * 30.0f) {
				s_x = s_y = 0.0f;
			}
			return;
		}
		if (s_up <= 0.0f || g_creatureRide) {
			return;
		}
		const bool ending = camId == 0 && prevMode == 2 && icMode == 3;
		if (ending) {
			s_x = s_y = 0.0f;
		} else if (g_entryFrameHeld || g_wcHeadCamOurs || icMode != 2 || camId != 9) {
			return;
		}
		const float        keep = std::exp(-a_delta / 0.5f);
		s_x *= keep;
		s_y *= keep;
		const RE::NiPoint3 spot{ playerPos.x + s_x, playerPos.y + s_y, playerPos.z + s_up };
		const float        away = (t - spot).Length();
		const float        weight = ending || away <= g_steadyRange ? 1.0f : (std::max)(0.0f, 2.0f - away / g_steadyRange);
		s_logTimer -= a_delta;
		if (g_debug && (ending || prevMode != 2 || s_logTimer <= 0.0f)) {
			s_logTimer = 0.5f;
			SKSE::log::info("[steady] {}: Improved Camera {:.1f} units from the first-person spot, weight {:.2f}, body pass hits {}", ending ? "end frame" : "head camera", away, weight, g_bodyPassHits.exchange(0));
		}
		if (weight <= 0.0f) {
			return;
		}
		const auto by = (spot - t) * weight;
		t += by;
		RE::NiUpdateData updateData{};
		camera->cameraRoot->Update(updateData);
		if (!ending) {
			ApplyBodyShift(player, by);
		}
	}

	// ---------------------------------------------------------------- the near plane in the head camera (1.8.0)
	// IC's UpdateNearDistance (see the header) runs the first-person pitch rule in the head camera: 15 units while
	// looking less than 15 deg down. The mouth is ~10 units ahead of the camera there, so a bite's food and hand were
	// cut away by the near plane (recording 2026-11-08 23:59). Runs after the camera update, caps the plane while IC's
	// mode is 2; IC rewrites its own value the frame the mode changes (it writes whenever the plane is > 0.05 off).
	void ApplyHeadCameraNearDistance()
	{
		auto* camera = RE::PlayerCamera::GetSingleton();
		if (!g_scManager || !camera || !camera->cameraRoot) {
			return;
		}
		if (*reinterpret_cast<std::uint32_t*>(g_scManager + kMgrMode) != 2) {
			return;
		}
		RE::NiCamera* niCamera = nullptr;
		for (auto& child : camera->cameraRoot->children) {
			if (child && (niCamera = netimmerse_cast<RE::NiCamera*>(child.get()))) {
				break;
			}
		}
		if (!niCamera) {
			return;
		}
		auto& frustum = niCamera->GetRuntimeData2().viewFrustum;
		if (frustum.fNear <= g_headCamNear) {
			return;
		}
		static RE::Setting* s_nearSetting = [] {
			auto* prefs = RE::INIPrefSettingCollection::GetSingleton();
			auto* setting = prefs ? prefs->GetSetting("fNearDistance:Display") : nullptr;
			if (!setting) {
				auto* ini = RE::INISettingCollection::GetSingleton();
				setting = ini ? ini->GetSetting("fNearDistance:Display") : nullptr;
			}
			return setting;
		}();
		static bool s_logged = false;
		if (!std::exchange(s_logged, true)) {
			SKSE::log::info("Head camera: near plane {:.2f} -> {:.1f} (fNearDistance setting {})", frustum.fNear, g_headCamNear, s_nearSetting ? "found" : "not found");
		}
		frustum.fNear = g_headCamNear;
		if (s_nearSetting) {
			s_nearSetting->data.f = g_headCamNear;
		}
	}

	// 1.5.9: back on PlayerCharacter::Update (vfunc 0xAD), the hook verified in 1.5.5 and 1.5.7. 1.5.8 put the
	// decision on the PlayerCamera vtable's Update slot, which the game never calls for the player camera (the hold
	// never fired; SmoothCam's offset was back for whole bites and sits). The one-frame offset at a bite's first
	// frame comes with this hook; the sit-state signal keeps chairs clean from the first frame.
	void TraceCameraState();
	void RearmWatchPeriodically();
	std::uint8_t* Manager();

	// 1.12.0: the white flash after a cinematic conversation (curator, 2026-12-07: "massive bright flashes on
	// certain interactions with Sirius", seen elsewhere too). On the frame Cinematic Conversation Camera handed
	// first person back, PlayerCamera::worldFOV read 0.00 and the next frame was built with a zero-width frustum
	// (trace 12:06:07.876 / .885; video: white haze for 1-4 s from that frame, twice, both at a handback). A frame
	// with a degenerate projection is the likely source of the white haze that fades over seconds. Any worldFOV below 1 is put back to
	// the first-person FOV (or 90) the moment it is seen, early (PlayerCharacter::Update) and late in the frame
	// (HUDMenu::AdvanceMovie), and logged. The writer is still to be named (the watch now logs it).
	std::atomic<std::uint32_t> g_fovFixes{ 0 };

	void GuardZeroFOV(const char* a_where)
	{
		auto* camera = RE::PlayerCamera::GetSingleton();
		if (!g_fovGuard || !camera) {
			return;
		}
		auto& rd = camera->GetRuntimeData2();
		if (rd.worldFOV >= 1.0f) {
			return;
		}
		const float was = rd.worldFOV;
		const float want = rd.firstPersonFOV >= 1.0f ? rd.firstPersonFOV : 90.0f;
		rd.worldFOV = want;
		const auto n = ++g_fovFixes;
		if (n <= 50 || n % 100 == 0) {
			SKSE::log::info("[FOVGuard] worldFOV was {:.2f}, set to {:.2f} ({}, #{})", was, want, a_where, n);
		}
	}

	// 1.12.0: the "third person" before the ship fight (curator, 2026-12-07). From Sirius's line to the charge the
	// engine camera stayed first person (cam=0) while Improved Camera sat in its Animation state with mode 3 (not
	// in control; trace 12:07:18.9-12:07:29.9). The engine's own first-person camera then stands at eye height over
	// the player's origin, and IC keeps drawing the animated third-person body around it: the view clipped through
	// the player's back and head. While that holds, the body's geometry is culled (vanilla first person shows no
	// body either); only what this culled is shown again. HideBodyWhenNotInControl=1.
	std::vector<RE::NiPointer<RE::BSGeometry>> g_ncCulled;

	void HideBodyWhenNotInControl(RE::PlayerCharacter* a_player)
	{
		auto* camera = RE::PlayerCamera::GetSingleton();
		auto* mgr = Manager();
		const bool want = g_hideNotInControl && camera && mgr && camera->IsInFirstPerson() &&
		                  *reinterpret_cast<std::uint32_t*>(mgr + kMgrMode) == 3;
		if (!want) {
			if (!g_ncCulled.empty()) {
				for (auto& g : g_ncCulled) {
					g->SetAppCulled(false);
				}
				SKSE::log::info("[NotInControl] body shown again ({} meshes)", g_ncCulled.size());
				g_ncCulled.clear();
			}
			return;
		}
		auto* root = a_player->Get3D(false);
		if (!root) {
			return;
		}
		const bool first = g_ncCulled.empty();
		RE::BSVisit::TraverseScenegraphGeometries(root, [](RE::BSGeometry* a_geo) {
			if (!a_geo->GetAppCulled()) {
				a_geo->SetAppCulled(true);
				if (std::find_if(g_ncCulled.begin(), g_ncCulled.end(), [a_geo](const auto& p) { return p.get() == a_geo; }) == g_ncCulled.end()) {
					g_ncCulled.emplace_back(a_geo);
				}
			}
			return RE::BSVisit::BSVisitControl::kContinue;
		});
		if (first && !g_ncCulled.empty()) {
			SKSE::log::info("[NotInControl] engine camera first person, Improved Camera not in control (mode 3, state {}): body hidden ({} meshes)",
				*reinterpret_cast<std::uint32_t*>(mgr + kMgrState), g_ncCulled.size());
		}
	}

	// 1.13.0: the third-person view widens while a menu pauses the game (curator 2026-12-08, video 23:18: the
	// Prophecy list menu and a message box). SmoothCam narrows the third-person projection by its preset's FOV
	// offset (combat melee -25 in the list's preset: frustum width 1.5155 at worldFOV 85); when a pausing menu
	// opens, the camera's projection goes back to plain worldFOV 85 (width 2.4054) while camera state, worldFOV and
	// zoom stay put (trace 23:18:24.889 / 23:18:30.861), and SmoothCam does not run until the menu closes. While the
	// game is paused in the third-person state, the projection of the last unpaused frame is kept.
	RE::NiFrustum g_menuFrustum{};
	bool          g_menuFrustumValid{ false };
	bool          g_menuHeld{ false };
	std::uint32_t g_menuHolds{ 0 };

	// Remembers the world camera's projection on every running third-person frame and notes when the game runs
	// again. The paused frames themselves are handled inside the perspective setter (SetPerspective below).
	void HoldFrustumInMenus(const char* a_where)
	{
		if (!g_holdMenuFrustum) {
			return;
		}
		auto* camera = RE::PlayerCamera::GetSingleton();
		auto* ui = RE::UI::GetSingleton();
		auto* ni = WorldNiCamera();
		if (!camera || !camera->currentState || !ui || !ni || ui->GameIsPaused()) {
			return;
		}
		if (g_menuHeld) {
			g_menuHeld = false;
			if (g_menuHolds <= 50) {
				SKSE::log::info("[MenuFrustum] game running again ({}): SmoothCam's projection back in charge", a_where);
			}
		}
		const bool third = camera->currentState->id == RE::CameraState::kThirdPerson;
		const auto& f = ni->GetRuntimeData2().viewFrustum;
		g_menuFrustumValid = third && f.fRight > f.fLeft && f.fTop > f.fBottom;
		if (g_menuFrustumValid) {
			g_menuFrustum = f;
		}
	}

	// 1.13.1 hooked one caller of the perspective setter (ID 107125 +0xE9) and wrote the held frustum after it: the
	// curator saw blinking in some menus and the full zoom-out in the Esc menu (video 23:34:46). The watch named more
	// callers on every paused frame - SkyrimSE.exe+0x15379EB from four render passes
	// (+0x1520817, +0x151F121, +0x151F520, +0x151FB54) and 107127 - each re-setting the plain FOV 85. 1.13.2 detours
	// the setter itself, ID 70643 (NiCamera, fov degrees in xmm1, ...): on the world camera of a paused
	// third-person frame it runs once, measures right = C * tan(fov / 2) (C = 1.3126 on 3360x1440: fov 85 -> 1.2027,
	// SmoothCam's 60 -> 0.7578), and runs again with the FOV that gives the remembered width, so every pass builds
	// the same projection, its matrices included.
	// 1.29.0 (curator: "after talking to someone the camera in first person is zoomed in"): a conversation ended into
	// first person while Cinemacam was still easing its third-person FOV. worldFOV is 100, the engine's setter builds
	// the frustum for 100, and then Cinemacam's camera hook writes the eased third-person width over it, every frame,
	// for as long as first person lasts (frustum write watch 2027-01-01 21:12: Cinemacam.dll+B0165 and +8C9EE;
	// drawn at 60.8, later 84.4). 1.28.0 corrected the setter's argument, which was right already, and did nothing.
	// So after the camera update the width is put back to worldFOV's, from the moment a first-person view starts until
	// a frame arrives with the right width by itself; later changes (sprint, aiming) pass.
	bool  g_clearFpOffset{ true };   // [ImprovedCamera2] ClearLeftoverFOVOffset=1
	float g_widthPerTan{ 0.0f };     // viewFrustum.fRight / tan(fov / 2), read after each setter call on the world camera

	void ClearLeftoverFOV(const char* a_where, bool a_late)
	{
		static bool s_wasFirst{ false };
		static bool s_watch{ false };
		static bool s_logged{ false };
		static bool s_loggedLate{ false };
		static int  s_logs{ 0 };

		auto* camera = RE::PlayerCamera::GetSingleton();
		auto* ni = WorldNiCamera();
		if (!g_clearFpOffset || !camera || !camera->currentState || !ni || g_widthPerTan <= 0.0f) {
			return;
		}
		const auto camId = static_cast<std::uint32_t>(camera->currentState->id);
		const bool first = camId == 0 || (camId == 9 && !g_creatureRide && g_scManager && *reinterpret_cast<std::uint32_t*>(g_scManager + kMgrMode) == 2);
		// 1.31.0: once (23:14:21) the conversation's end left worldFOV itself at 75 and Cinemacam eased it to 100 over
		// 0.7 s in first person. So for the first 2 s of a first-person view a worldFOV below the one first person last
		// rested at is put back to that; the limit keeps a FOV changed in a menu from being held off for good.
		static float         s_rest{ 0.0f };
		static float         s_prevWorld{ 0.0f };
		static int           s_still{ 0 };
		static bool          s_loggedRest{ false };
		static std::uint64_t s_since{ 0 };
		const auto           now = ::GetTickCount64();
		if (first != s_wasFirst) {
			s_wasFirst = first;
			s_watch = first;
			s_logged = s_loggedLate = s_loggedRest = false;
			s_since = now;
			s_still = 0;
		}
		const bool entering = first && now - s_since < 2000;
		float      world = camera->GetRuntimeData2().worldFOV;
		if (camId == 0 && !camera->GetRuntimeData2().bowZoomedIn) {
			if (entering) {
				if (s_rest > 1.0f && world > 1.0f && world < s_rest - 0.05f) {
					if (!std::exchange(s_loggedRest, true)) {
						SKSE::log::info("[LeftoverFOV] first person came back with worldFOV {:.2f}, put to its own {:.2f} ({})", world, s_rest, a_where);
					}
					camera->GetRuntimeData2().worldFOV = world = s_rest;
					s_watch = true;
				}
			} else if (!a_late) {
				s_still = std::fabs(world - s_prevWorld) < 0.001f ? s_still + 1 : 0;
				s_prevWorld = world;
				if (s_still >= 30) {
					s_rest = world;
				}
			}
		}
		if (!first || !s_watch || world <= 1.0f || world >= 179.0f || camera->GetRuntimeData2().bowZoomedIn) {
			return;
		}
		constexpr float kHalfDeg = 3.14159265f / 360.0f;
		auto&           f = ni->GetRuntimeData2().viewFrustum;
		const float     want = g_widthPerTan * std::tan(world * kHalfDeg);
		if (f.fRight <= 0.0f || want <= 0.0f) {
			return;
		}
		const float ratio = want / f.fRight;
		if (std::fabs(ratio - 1.0f) < 0.002f) {
			if (!a_late) {
				s_watch = false;   // this frame came right by itself
				if (s_logged) {
					SKSE::log::info("[LeftoverFOV] over: the frame came with worldFOV's own width");
				}
			}
			return;
		}
		auto& logged = a_late ? s_loggedLate : s_logged;
		if (!std::exchange(logged, true) && ++s_logs <= 60) {
			SKSE::log::info("[LeftoverFOV] first person was about to be drawn at {:.2f}, put to worldFOV {:.2f} ({})", std::atan(f.fRight / g_widthPerTan) / kHalfDeg, world, a_where);
		}
		f.fLeft *= ratio;
		f.fRight *= ratio;
		f.fTop *= ratio;
		f.fBottom *= ratio;
		RE::NiUpdateData updateData{};
		camera->cameraRoot->Update(updateData);
	}

	struct SetPerspective
	{
		using Fn = void(RE::NiCamera*, float, float, float, std::uint32_t, std::uint32_t, bool, bool, float);
		static inline Fn* orig{ nullptr };

		static void thunk(RE::NiCamera* a_camera, float a_fov, float a_near, float a_far, std::uint32_t a_w, std::uint32_t a_h,
			bool a_b1, bool a_b2, float a_f)
		{
			orig(a_camera, a_fov, a_near, a_far, a_w, a_h, a_b1, a_b2, a_f);
			if (a_camera && a_fov > 1.0f && a_fov < 179.0f && a_camera == WorldNiCamera()) {
				const float right = a_camera->GetRuntimeData2().viewFrustum.fRight;
				if (right > 0.0f) {
					g_widthPerTan = right / std::tan(a_fov * 3.14159265f / 360.0f);
				}
			}
			if (!a_camera || !g_menuFrustumValid || a_fov <= 1.0f || a_fov >= 179.0f) {
				return;
			}
			auto* camera = RE::PlayerCamera::GetSingleton();
			auto* ui = RE::UI::GetSingleton();
			if (!camera || !camera->currentState || camera->currentState->id != RE::CameraState::kThirdPerson || !ui ||
				!ui->GameIsPaused() || a_camera != WorldNiCamera()) {
				return;
			}
			constexpr float kDeg = 3.14159265f / 180.0f;
			const float     right = a_camera->GetRuntimeData2().viewFrustum.fRight;
			const float     want = g_menuFrustum.fRight;
			if (right <= 0.0f || want <= 0.0f || std::fabs(right - want) < 1e-4f) {
				return;
			}
			const float c = right / std::tan(a_fov * 0.5f * kDeg);
			const float fov = 2.0f * std::atan(want / c) / kDeg;
			orig(a_camera, fov, a_near, a_far, a_w, a_h, a_b1, a_b2, a_f);
			if (!g_menuHeld) {
				g_menuHeld = true;
				if (++g_menuHolds <= 50) {
					SKSE::log::info("[MenuFrustum] paused menu in third person: perspective fov {:.2f} (width {:.4f}) -> {:.2f} (width {:.4f}, kept {:.4f}) (#{})",
						a_fov, right * 2.0f, fov, a_camera->GetRuntimeData2().viewFrustum.fRight * 2.0f, want * 2.0f, g_menuHolds);
				}
			}
		}
	};

	void InstallSetPerspectiveHook()
	{
		if (!REL::Module::IsAE()) {
			SKSE::log::info("[MenuFrustum] not an AE runtime: perspective hook skipped");
			return;
		}
		const auto entry = REL::Relocation<std::uintptr_t>{ REL::ID(70643) }.address();
		// push rbx ; sub rsp, 80h  - 9 bytes, nothing position-dependent
		constexpr std::array<std::uint8_t, 9> kPrologue{ 0x40, 0x53, 0x48, 0x81, 0xEC, 0x80, 0x00, 0x00, 0x00 };
		if (std::memcmp(reinterpret_cast<const void*>(entry), kPrologue.data(), kPrologue.size()) != 0) {
			SKSE::log::warn("[MenuFrustum] ID 70643's prologue is not the expected one (hooked by another plugin?): perspective hook skipped");
			return;
		}
		SKSE::AllocTrampoline(64);
		auto& tramp = SKSE::GetTrampoline();
		auto* stub = static_cast<std::uint8_t*>(tramp.allocate(kPrologue.size() + 14));
		std::memcpy(stub, kPrologue.data(), kPrologue.size());
		auto* jmp = stub + kPrologue.size();
		jmp[0] = 0xFF;
		jmp[1] = 0x25;
		std::memset(jmp + 2, 0, 4);
		const std::uintptr_t back = entry + kPrologue.size();
		std::memcpy(jmp + 6, &back, 8);
		SetPerspective::orig = reinterpret_cast<SetPerspective::Fn*>(stub);
		tramp.write_branch<5>(entry, SetPerspective::thunk);
		REL::safe_fill(entry + 5, 0x90, kPrologue.size() - 5);
		SKSE::log::info("[MenuFrustum] perspective setter detoured (ID 70643): a paused third-person frame keeps the last running frame's projection in every pass");
	}

	struct PlayerUpdate
	{
		static void thunk(RE::PlayerCharacter* a_player, float a_delta)
		{
			UndoBodyShift(a_player);
			func(a_player, a_delta);
			GuardZeroFOV("PlayerCharacter::Update");
			ClearLeftoverFOV("PlayerCharacter::Update", false);
			HoldFrustumInMenus("PlayerCharacter::Update");
			if (g_ic2Module) {
				HideBodyWhenNotInControl(a_player);
			}
			// 1.11.1: the debug trace also runs here. HUDMenu::AdvanceMovie stopped being called for 40 s in the
			// ship scene before the fight (11:36:14-11:36:54 on 2026-12-07), so the camera trace and the watch
			// flush were blind exactly while the camera went to third person.
			if (g_debug) {
				TraceCameraState();
				RearmWatchPeriodically();
			}
			if (g_creatureEnabled) {
				UpdateCreatureRide();
			}
			if (g_wcEnabled) {
				UpdateWeaponHeadCamera();
				RaiseFirstPersonArms("PlayerCharacter::Update");
			}
			if (g_fpEnabled) {
				UpdateFirstPersonCombo();
			}
			if (g_scHoldEnabled) {
				DecideSmoothCamHold();
			}
			if (g_holdEntryFrame) {
				HoldHeadCameraEntryFrame();
			}
			if (g_wcEnabled && (g_wcCamBack != 0.0f || g_wcCamUp != 0.0f)) {
				OffsetWeaponHeadCamera();
			}
			if (g_keepFov) {
				KeepHeadCameraFOV();
			}
			if (g_steady) {
				SteadyHeadCamera(a_delta);
			}
			if (g_headCamNear > 0.0f) {
				ApplyHeadCameraNearDistance();
			}
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	// ---------------------------------------------------------------- Debug=1 entry loggers

	std::uint8_t* Manager()
	{
		using Getter = std::uint8_t* (*)();
		return g_ic2Module ? reinterpret_cast<Getter>(g_ic2Module + g_b->managerGetterRVA)() : nullptr;
	}

	std::string Hex(std::uintptr_t a_addr, std::size_t a_len)
	{
		std::string s;
		for (std::size_t i = 0; i < a_len; ++i) {
			s += std::format("{:02X} ", *reinterpret_cast<const std::uint8_t*>(a_addr + i));
		}
		return s;
	}

	std::string ManagerFlags(const std::uint8_t* a_mgr)
	{
		return std::format("pend={} tp={} state38={} state1B8={} lock={} b8={} mode40={}",
			a_mgr[kMgrPending3P], a_mgr[kMgrThirdPerson],
			*reinterpret_cast<const std::uint32_t*>(a_mgr + 0x38), *reinterpret_cast<const std::uint32_t*>(a_mgr + kMgrState),
			*reinterpret_cast<const std::uint32_t*>(a_mgr + kMgrLock), *reinterpret_cast<const std::uint32_t*>(a_mgr + 0xB8),
			*reinterpret_cast<const std::uint32_t*>(a_mgr + 0x40));
	}

	void LogForceThirdPersonHook(void*)
	{
		static int s_count = 0;
		if (auto* mgr = Manager()) {
			SKSE::log::info("[IC hook] ForceThirdPerson #{}: {} | byte at +{:X} = {:02X}", ++s_count, ManagerFlags(mgr), g_b->hookJeRVA, *reinterpret_cast<std::uint8_t*>(g_ic2Module + g_b->hookJeRVA));
		}
	}

	void LogSetMode(void* a_this)
	{
		static std::uint8_t s_lastPend = 0xFF;
		static std::uint8_t s_lastTp = 0xFF;
		auto* mgr = static_cast<std::uint8_t*>(a_this);
		if (!mgr) {
			return;
		}
		const auto pend = mgr[kMgrPending3P];
		const auto tp = mgr[kMgrThirdPerson];
		if (pend != 0 || pend != s_lastPend || tp != s_lastTp) {
			SKSE::log::info("[SetMode in] {}", ManagerFlags(mgr));
			s_lastPend = pend;
			s_lastTp = tp;
		}
	}

	std::uint8_t* AllocNear(std::uintptr_t a_near, std::size_t a_size)
	{
		SYSTEM_INFO si{};
		::GetSystemInfo(&si);
		const std::uintptr_t gran = si.dwAllocationGranularity;
		for (std::uintptr_t delta = gran; delta < 0x40000000; delta += gran) {
			for (const int sign : { -1, 1 }) {
				const auto addr = sign < 0 ? a_near - delta : a_near + delta;
				if (auto* p = ::VirtualAlloc(reinterpret_cast<void*>(addr), a_size, MEM_RESERVE | MEM_COMMIT, PAGE_EXECUTE_READWRITE)) {
					return static_cast<std::uint8_t*>(p);
				}
			}
		}
		return nullptr;
	}

	// Overwrites the first a_len bytes of the function at a_entryRVA (whole instructions, no rip-relative
	// operands) with `jmp stub`; the stub saves the argument registers, calls a_logger(rcx), restores them,
	// runs the displaced instructions and jumps back.
	void InstallEntryLogger(std::uintptr_t a_module, std::uintptr_t a_entryRVA, const std::uint8_t* a_expected, std::size_t a_len, void (*a_logger)(void*), const char* a_name)
	{
		const auto entry = a_module + a_entryRVA;
		if (std::memcmp(reinterpret_cast<const void*>(entry), a_expected, a_len) != 0) {
			SKSE::log::warn("{} entry bytes at RVA {:X} do not match - logger NOT installed", a_name, a_entryRVA);
			return;
		}
		auto* stub = AllocNear(a_module, 256);
		if (!stub) {
			SKSE::log::error("no memory within 1 GB of ImprovedCameraSE.dll - {} logger NOT installed", a_name);
			return;
		}
		std::vector<std::uint8_t> code{
			0x51,                    // push rcx
			0x52,                    // push rdx
			0x41, 0x50,              // push r8
			0x41, 0x51,              // push r9
			0x48, 0x83, 0xEC, 0x28,  // sub rsp,28h   (entry rsp = 8 mod 16; 4 pushes keep it; -28h -> 0 mod 16 before the call)
			0x48, 0xB8               // mov rax,imm64
		};
		const auto logger = reinterpret_cast<std::uintptr_t>(a_logger);
		for (int i = 0; i < 8; ++i) {
			code.push_back(static_cast<std::uint8_t>(logger >> (i * 8)));
		}
		code.insert(code.end(), { 0xFF, 0xD0 });                                                  // call rax
		code.insert(code.end(), { 0x48, 0x83, 0xC4, 0x28, 0x41, 0x59, 0x41, 0x58, 0x5A, 0x59 });  // add rsp,28h ; pop r9 ; pop r8 ; pop rdx ; pop rcx
		code.insert(code.end(), a_expected, a_expected + a_len);                                  // the displaced instructions
		AppendAbsJmp(code, entry + a_len);
		std::memcpy(stub, code.data(), code.size());
		::FlushInstructionCache(::GetCurrentProcess(), stub, code.size());

		const auto rel = static_cast<std::int64_t>(reinterpret_cast<std::uintptr_t>(stub)) - static_cast<std::int64_t>(entry + 5);
		if (rel < INT32_MIN || rel > INT32_MAX) {
			SKSE::log::error("{} stub out of rel32 range - logger NOT installed", a_name);
			return;
		}
		std::vector<std::uint8_t> site{ 0xE9 };
		const auto rel32 = static_cast<std::int32_t>(rel);
		for (int i = 0; i < 4; ++i) {
			site.push_back(static_cast<std::uint8_t>(static_cast<std::uint32_t>(rel32) >> (i * 8)));
		}
		site.resize(a_len, 0xCC);
		if (Write(entry, site.data(), site.size())) {
			SKSE::log::info("Debug: {} entry logger installed (stub {:X})", a_name, reinterpret_cast<std::uintptr_t>(stub));
		}
	}

	void InstallEntryLoggers(std::uintptr_t a_module)
	{
		InstallEntryLogger(a_module, g_b->funcEntryRVA, kFuncEntry.data(), kFuncEntry.size(), LogForceThirdPersonHook, "IC ForceThirdPerson hook");
		InstallEntryLogger(a_module, g_b->setModeEntryRVA, kSetModeEntry.data(), kSetModeEntry.size(), LogSetMode, "IC SetMode");
	}

	// Once, from the first traced frame (after every plugin installed its hooks): what the patched sites
	// hold now, where the engine's ForceThirdPerson really jumps, and IC's General bytes.
	void LogReadBack()
	{
		SKSE::log::info("[verify] {}: hook je +{:X} {}| anim +{:X} {}| fov +{:X} {}| pending je +{:X} {}", g_b->name,
			g_b->hookJeRVA, Hex(g_ic2Module + g_b->hookJeRVA, 2), g_b->animForceRVA, Hex(g_ic2Module + g_b->animForceRVA, 8),
			g_b->fovSiteRVA, Hex(g_ic2Module + g_b->fovSiteRVA, 14), g_b->pendingJeRVA, Hex(g_ic2Module + g_b->pendingJeRVA, 2));
		for (const auto& site : g_b->thirdPersonBodySites) {
			SKSE::log::info("[verify] +{:X} {}", site.patchRVA, Hex(g_ic2Module + site.patchRVA, site.patch.size()));
		}
		REL::Relocation<std::uintptr_t> ftp{ REL::RelocationID(49863, 50796) };
		SKSE::log::info("[verify] engine ForceThirdPerson {:X}: {}", ftp.address(), Hex(ftp.address(), 12));
		const auto* b = reinterpret_cast<const std::uint8_t*>(ftp.address());
		if (b[0] == 0x48 && b[1] == 0xB8) {
			std::uint64_t target{};
			std::memcpy(&target, b + 2, 8);
			SKSE::log::info("[verify]   -> jumps to {:X} = ImprovedCameraSE.dll+{:X} (hook func is +{:X})", target, target - g_ic2Module, g_b->funcEntryRVA);
		}
		using Getter = std::uint8_t* (*)();
		if (auto* plugin = reinterpret_cast<Getter>(g_ic2Module + g_b->pluginGetterRVA)()) {
			if (auto* general = *reinterpret_cast<std::uint8_t**>(plugin + 0x1A8)) {
				SKSE::log::info("[verify] General bytes (bEnableBody, bEnableBodyConsole, bEnableFakeFirstPerson, bEnableHead, ...): {}", Hex(reinterpret_cast<std::uintptr_t>(general), 8));
			}
		}
	}

	// ---------------------------------------------------------------- Debug=1 hardware write watch (1.4.2)
	// DR0 on manager+30h (third-person body flag), DR1 on manager+235h (pending flag): every write is caught
	// as a single-step trap and logged with the writer (RIP = the instruction after the store) and its stack.
	// Same mechanism as ZenBoneTrace's node-flag watch.

	constexpr int kWatchFrames = 16;
	constexpr int kMaxWatchHits = 1024;

	// 1.5.3: the two slots are 4-byte floats now - DR0 = PlayerCamera::worldFOV, DR1 = manager+264h (IC's queued
	// FOV). Writes that leave the value unchanged, IC's own first-person lerp store (+368FB) and the First Person
	// FOV mod's per-frame write are not recorded, so what remains is whatever else moves the camera FOV.
	struct WatchHit
	{
		std::atomic<bool> ready{ false };
		int               slot{ 0 };
		float             before{ 0 };
		float             after{ 0 };
		DWORD             tid{ 0 };
		void*             rip{ nullptr };
		USHORT            n{ 0 };
		void*             frames[kWatchFrames]{};
		std::uint64_t     rawStack[96]{};  // slot 2: raw qwords from RSP (the walk stops at a hook stub)
	};

	std::array<std::uint8_t*, 2>              g_watched{};
	// 1.10.1 (2026-12-07): DR2 on PlayerCamera::currentState (8 bytes). Only a switch INTO the third-person state is
	// recorded: the prologue's camera went to third person on the ship with no ForceThirdPerson call (Skycap).
	std::uint8_t*                             g_watchedState{ nullptr };
	// 1.13.0: DR3 on the world NiCamera's viewFrustum.fRight - names what widens the third-person view in a menu.
	std::uint8_t*                             g_watchedFrustum{ nullptr };
	std::atomic<std::uint32_t>                g_lastFrustum{ 0 };
	void*                                     g_thirdPersonState{ nullptr };
	void*                                     g_firstPersonState{ nullptr };   // 1.19.1: the write back to first person is logged too
	std::array<std::atomic<std::uint32_t>, 2> g_lastValue{};
	std::array<WatchHit, kMaxWatchHits>       g_hits{};
	std::atomic<int>                          g_hitCount{ 0 };
	int                                       g_flushed{ 0 };
	bool                                      g_watchArmed{ false };
	std::uintptr_t                            g_skipRip{ 0 };        // IC's normal-path store, instruction after it
	std::uintptr_t                            g_skipModBegin{ 0 };   // FirstPersonFOV.dll range
	std::uintptr_t                            g_skipModEnd{ 0 };

	LONG CALLBACK WatchHandler(EXCEPTION_POINTERS* a_info)
	{
		if (a_info->ExceptionRecord->ExceptionCode != EXCEPTION_SINGLE_STEP) {
			return EXCEPTION_CONTINUE_SEARCH;
		}
		auto*      ctx = a_info->ContextRecord;
		const auto dr6 = ctx->Dr6;
		if (!(dr6 & 0xF)) {
			return EXCEPTION_CONTINUE_SEARCH;
		}
		if ((dr6 & 0x8) && g_watchedFrustum) {
			std::uint32_t afterBits{};
			std::memcpy(&afterBits, g_watchedFrustum, 4);
			const std::uint32_t beforeBits = g_lastFrustum.exchange(afterBits);
			float before{}, after{};
			std::memcpy(&before, &beforeBits, 4);
			std::memcpy(&after, &afterBits, 4);
			static std::atomic<int> s_frustumHits{ 0 };
			// 1.13.1: only the first 40, and never this plugin's own restore (they filled all 256 slots in one menu).
			const auto selfBase = reinterpret_cast<std::uintptr_t>(&__ImageBase);
			const bool own = ctx->Rip >= selfBase && ctx->Rip < selfBase + 0x200000;
			if (std::fabs(after - before) >= 0.01f && !own && s_frustumHits.fetch_add(1) < 40) {
				const int slot = g_hitCount.fetch_add(1);
				if (slot < kMaxWatchHits) {
					auto& h = g_hits[slot];
					h.slot = 3;
					h.before = before;
					h.after = after;
					h.tid = GetCurrentThreadId();
					h.rip = reinterpret_cast<void*>(ctx->Rip);
					h.n = RtlCaptureStackBackTrace(0, kWatchFrames, h.frames, nullptr);
					h.ready.store(true, std::memory_order_release);
				}
			}
		}
		if ((dr6 & 0x4) && g_watchedState) {
			void* now{};
			std::memcpy(&now, g_watchedState, 8);
			if (now && (now == g_thirdPersonState || now == g_firstPersonState)) {
				const int slot = g_hitCount.fetch_add(1);
				if (slot < kMaxWatchHits) {
					auto& h = g_hits[slot];
					h.slot = 2;
					h.before = 0;
					h.after = now == g_thirdPersonState ? 9.0f : 0.0f;
					h.tid = GetCurrentThreadId();
					h.rip = reinterpret_cast<void*>(ctx->Rip);
					h.n = RtlCaptureStackBackTrace(0, kWatchFrames, h.frames, nullptr);
					std::memcpy(h.rawStack, reinterpret_cast<const void*>(ctx->Rsp), sizeof(h.rawStack));
					h.ready.store(true, std::memory_order_release);
				}
			}
		}
		for (int i = 0; i < 2; ++i) {
			if (!(dr6 & (1ull << i)) || !g_watched[i]) {
				continue;
			}
			std::uint32_t afterBits{};
			std::memcpy(&afterBits, g_watched[i], 4);
			const std::uint32_t beforeBits = g_lastValue[i].exchange(afterBits);
			float before{}, after{};
			std::memcpy(&before, &beforeBits, 4);
			std::memcpy(&after, &afterBits, 4);
			if (i == 0) {
				const auto rip = ctx->Rip;
				const bool skipped = rip == g_skipRip || (rip >= g_skipModBegin && rip < g_skipModEnd);
				if (std::fabs(after - before) < 0.05f || (skipped && after >= 1.0f)) {
					continue;  // 1.12.0: a skipped writer is still logged when it writes a FOV below 1 (the white flash)
				}
			}
			const int slot = g_hitCount.fetch_add(1);
			if (slot >= kMaxWatchHits) {
				continue;
			}
			auto& h = g_hits[slot];
			h.slot = i;
			h.before = before;
			h.after = after;
			h.tid = GetCurrentThreadId();
			h.rip = reinterpret_cast<void*>(ctx->Rip);
			h.n = RtlCaptureStackBackTrace(0, kWatchFrames, h.frames, nullptr);
			h.ready.store(true, std::memory_order_release);
		}
		ctx->Dr6 = 0;
		return EXCEPTION_CONTINUE_EXECUTION;
	}

	// "SkyrimSE.exe+0x1234" / "ImprovedCameraSE.dll+0x1234"
	std::string Where(const void* a_addr)
	{
		HMODULE mod{ nullptr };
		if (!::GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
				static_cast<LPCWSTR>(a_addr), &mod) || !mod) {
			return std::format("{}", a_addr);
		}
		char path[MAX_PATH]{};
		::GetModuleFileNameA(mod, path, MAX_PATH);
		const char* name = std::strrchr(path, '\\');
		name = name ? name + 1 : path;
		return std::format("{}+0x{:X}", name, reinterpret_cast<std::uintptr_t>(a_addr) - reinterpret_cast<std::uintptr_t>(mod));
	}

	// Sets (or clears) DR0 / DR1 on every thread of the process from a helper thread, one thread suspended at
	// a time. The caller blocks in join() and is set like the others.
	void SetWatch(bool a_on)
	{
		std::thread([a_on] {
			const DWORD helper = ::GetCurrentThreadId();
			const DWORD pid = ::GetCurrentProcessId();
			HANDLE      snap = ::CreateToolhelp32Snapshot(TH32CS_SNAPTHREAD, 0);
			if (snap == INVALID_HANDLE_VALUE) {
				return;
			}
			THREADENTRY32 te{};
			te.dwSize = sizeof(te);
			for (BOOL ok = ::Thread32First(snap, &te); ok; ok = ::Thread32Next(snap, &te)) {
				if (te.th32OwnerProcessID != pid || te.th32ThreadID == helper) {
					continue;
				}
				HANDLE th = ::OpenThread(THREAD_SUSPEND_RESUME | THREAD_GET_CONTEXT | THREAD_SET_CONTEXT, FALSE, te.th32ThreadID);
				if (!th) {
					continue;
				}
				if (::SuspendThread(th) != static_cast<DWORD>(-1)) {
					CONTEXT ctx{};
					ctx.ContextFlags = CONTEXT_DEBUG_REGISTERS;
					if (::GetThreadContext(th, &ctx)) {
						ctx.Dr7 &= ~0xFFFF00FFull;  // L0-G3, RW0/LEN0 .. RW3/LEN3
						ctx.Dr0 = 0;
						ctx.Dr1 = 0;
						ctx.Dr2 = 0;
						ctx.Dr3 = 0;
						if (a_on && g_watchedFrustum) {
							ctx.Dr3 = reinterpret_cast<DWORD64>(g_watchedFrustum);
							ctx.Dr7 |= 0x40ull | (0x1ull << 28) | (0x3ull << 30);  // L3, write, 4 bytes
						}
						if (a_on && g_watchedState) {
							ctx.Dr2 = reinterpret_cast<DWORD64>(g_watchedState);
							ctx.Dr7 |= 0x10ull | (0x1ull << 24) | (0x2ull << 26);  // L2, write, 8 bytes
						}
						if (a_on && g_watched[0]) {
							ctx.Dr0 = reinterpret_cast<DWORD64>(g_watched[0]);
							ctx.Dr7 |= 0x1ull | (0x1ull << 16) | (0x3ull << 18);  // L0, write, 4 bytes
						}
						if (a_on && g_watched[1]) {
							ctx.Dr1 = reinterpret_cast<DWORD64>(g_watched[1]);
							ctx.Dr7 |= 0x4ull | (0x1ull << 20) | (0x3ull << 22);  // L1, write, 4 bytes
						}
						::SetThreadContext(th, &ctx);
					}
					::ResumeThread(th);
				}
				::CloseHandle(th);
			}
			::CloseHandle(snap);
		}).join();
	}

	// 1.11.1: debug registers are per thread and SetWatch only reaches the threads alive when it runs, so a
	// camera write from a thread made later went unseen. Re-arm every 5 s while the watch is on (debug only).
	void RearmWatchPeriodically()
	{
		static auto s_last = std::chrono::steady_clock::now();
		if (!g_watchArmed) {
			return;
		}
		const auto now = std::chrono::steady_clock::now();
		if (now - s_last < std::chrono::seconds(5)) {
			return;
		}
		s_last = now;
		SetWatch(true);
	}

	void ArmWatch(std::uint8_t* a_mgr)
	{
		auto* camera = RE::PlayerCamera::GetSingleton();
		if (!camera) {
			return;
		}
		g_watched = { reinterpret_cast<std::uint8_t*>(std::addressof(camera->GetRuntimeData2().worldFOV)), a_mgr + 0x264 };
		for (int i = 0; i < 2; ++i) {
			std::uint32_t bits{};
			std::memcpy(&bits, g_watched[i], 4);
			g_lastValue[i] = bits;
		}
		g_skipRip = g_ic2Module + g_b->fovStoreSkipRVA;  // after IC's own FOV store in UpdateFOV's lerp path
		if (auto fovMod = ::GetModuleHandleW(L"FirstPersonFOV.dll")) {
			const auto base = reinterpret_cast<std::uintptr_t>(fovMod);
			const auto* dos = reinterpret_cast<const IMAGE_DOS_HEADER*>(base);
			const auto* nt = reinterpret_cast<const IMAGE_NT_HEADERS*>(base + dos->e_lfanew);
			g_skipModBegin = base;
			g_skipModEnd = base + nt->OptionalHeader.SizeOfImage;
		}
		g_watchedState = reinterpret_cast<std::uint8_t*>(std::addressof(camera->currentState));
		g_thirdPersonState = camera->GetRuntimeData().cameraStates[RE::CameraState::kThirdPerson].get();
		g_firstPersonState = camera->GetRuntimeData().cameraStates[RE::CameraState::kFirstPerson].get();
		if (auto* ni = WorldNiCamera()) {
			g_watchedFrustum = reinterpret_cast<std::uint8_t*>(std::addressof(ni->GetRuntimeData2().viewFrustum.fRight));
			std::uint32_t bits{};
			std::memcpy(&bits, g_watchedFrustum, 4);
			g_lastFrustum = bits;
		}
		::AddVectoredExceptionHandler(1, WatchHandler);
		SetWatch(true);
		g_watchArmed = true;
		SKSE::log::info("Debug: hardware write watch armed on PlayerCamera::worldFOV ({:X}) and manager+264 (queued FOV); skipping IC's 1P lerp store and FirstPersonFOV.dll {:X}-{:X}",
			reinterpret_cast<std::uintptr_t>(g_watched[0]), g_skipModBegin, g_skipModEnd);
	}

	const char* g_slot1Name{ "manager+264" };

	// 1.17.2: the second 4-byte slot moves from IC's queued FOV to the first-person root's local z while a raise runs,
	// so the log names whatever re-places the first-person model after the late tick (the raise never showed).
	void WatchArmsRoot(float* a_z)
	{
		if (!g_watchArmed || !a_z) {
			return;
		}
		g_watched[1] = reinterpret_cast<std::uint8_t*>(a_z);
		std::uint32_t bits{};
		std::memcpy(&bits, g_watched[1], 4);
		g_lastValue[1] = bits;
		g_slot1Name = "fpRoot.local.z";
		SetWatch(true);
		SKSE::log::info("[arms] write watch moved to the first-person root's local z ({:X})", reinterpret_cast<std::uintptr_t>(a_z));
	}

	// "SkyrimSE.exe+0x1234 (ID 12345)" for the game module, Where() otherwise (debug only; the table loads once)
	std::string WhereWithID(const void* a_addr)
	{
		auto where = Where(a_addr);
		const std::uintptr_t base = REL::Module::get().base();
		const std::uintptr_t addr = reinterpret_cast<std::uintptr_t>(a_addr);
		if (where.rfind("SkyrimSE.exe+", 0) == 0 && addr >= base) {
			// 1.17.3: a writer is mid-function, and Offset2ID::operator() aborts the game on an offset it does not hold
			// (crash 11:43:03 "Failed to find the offset within the database"): take the nearest ID at or below it instead.
			static const REL::Offset2ID s_o2i;
			const std::uint64_t off = addr - base;
			auto it = std::upper_bound(s_o2i.begin(), s_o2i.end(), off, [](std::uint64_t a_off, const REL::IDDB::mapping_t& a_m) { return a_off < a_m.offset; });
			if (it != s_o2i.begin()) {
				--it;
				where += std::format(" (ID {}+0x{:X})", it->id, off - it->offset);
			}
		}
		return where;
	}

	void FlushWatchHits()
	{
		const int count = std::min(g_hitCount.load(), kMaxWatchHits);
		for (; g_flushed < count; ++g_flushed) {
			auto& h = g_hits[g_flushed];
			if (!h.ready.load(std::memory_order_acquire)) {
				break;
			}
			std::string stack;
			for (USHORT i = 1; i < h.n && i < 8; ++i) {
				stack += Where(h.frames[i]) + " < ";
			}
			if (h.slot == 2) {
				std::string full;
				for (USHORT i = 1; i < h.n; ++i) {
					full += Where(h.frames[i]) + " < ";
				}
				SKSE::log::info("[watch] camera -> {}, written just before {} (tid {}) | callers: {}", h.after == 9.0f ? "THIRD PERSON" : "FIRST PERSON", WhereWithID(h.rip), h.tid, full);
				// Every stack qword that points into a module or into executable non-module memory, and the code
				// bytes around each non-module one (a hook stub: its jmp targets name the plugin).
				MEMORY_BASIC_INFORMATION mbi{};
				for (int q = 0; q < 96; ++q) {
					const auto v = h.rawStack[q];
					if (v < 0x10000 || !::VirtualQuery(reinterpret_cast<const void*>(v), &mbi, sizeof(mbi)) || mbi.State != MEM_COMMIT ||
						!(mbi.Protect & (PAGE_EXECUTE | PAGE_EXECUTE_READ | PAGE_EXECUTE_READWRITE | PAGE_EXECUTE_WRITECOPY))) {
						continue;
					}
					const auto where = Where(reinterpret_cast<const void*>(v));
					std::string bytes;
					if (where.find('+') == std::string::npos) {
						// 1.12.1: only bytes inside the queried region. The dump read 48 bytes either side unchecked and crashed
						// the game on a stub at the end of its page (2026-12-07 13:50:45, read at ...FFE6 past the region).
						const auto lo = reinterpret_cast<std::uintptr_t>(mbi.BaseAddress);
						const auto hi = lo + mbi.RegionSize;
						const auto from = (std::max)(static_cast<std::uintptr_t>(v) - 48, lo);
						const auto to = (std::min)(static_cast<std::uintptr_t>(v) + 48, hi);
						for (auto a = from; a < to; ++a) {
							bytes += std::format("{:02X}{}", *reinterpret_cast<const std::uint8_t*>(a), a + 1 == v ? "|" : "");
						}
						bytes += std::format(" alloc base {:X} size {:X}", reinterpret_cast<std::uintptr_t>(mbi.AllocationBase), mbi.RegionSize);
					}
					SKSE::log::info("[watch]   rsp+{:03X}: {} {}", q * 8, where, bytes);
				}
				continue;
			}
			if (h.slot == 1 && g_slot1Name[0] == 'f') {
				std::string full;
				for (USHORT i = 1; i < h.n && i < 12; ++i) {
					full += WhereWithID(h.frames[i]) + " < ";
				}
				SKSE::log::info("[watch] {} {:.2f} -> {:.2f} written just before {} (tid {}) | callers: {}", g_slot1Name, h.before, h.after, WhereWithID(h.rip), h.tid, full);
				continue;
			}
			SKSE::log::info("[watch] {} {:.4f} -> {:.4f} written just before {} (tid {}) | callers: {}",
				h.slot == 0 ? "worldFOV" : h.slot == 3 ? "frustum.right" : g_slot1Name, h.before, h.after, Where(h.rip), h.tid, stack);
		}
	}

	// ---------------------------------------------------------------- debug trace

	RE::NiAVObject* Find(RE::NiAVObject* a_root, std::string_view a_name)
	{
		return a_root ? a_root->GetObjectByName(a_name) : nullptr;
	}

	void Trace()
	{
		static int           s_framesLeft{ 0 };
		static int           s_frame{ 0 };
		static std::uint32_t s_lastState{ 0xFF };

		auto* player = RE::PlayerCharacter::GetSingleton();
		auto* camera = RE::PlayerCamera::GetSingleton();
		if (!player || !camera || !camera->IsInFirstPerson() || !camera->cameraRoot) {
			return;
		}

		const auto state = static_cast<std::uint32_t>(player->AsActorState()->GetWeaponState());
		if (state != s_lastState) {
			SKSE::log::info("---- weapon state {} -> {}", s_lastState, state);
			s_lastState = state;
			s_framesLeft = 90;
			s_frame = 0;
		}
		if (s_framesLeft <= 0) {
			return;
		}
		--s_framesLeft;

		auto* fp = player->Get3D(true);
		auto* tp = player->Get3D(false);
		auto* eye1 = Find(fp, "NPCEyeBone"sv);
		auto* cam1 = Find(fp, "Camera1st [Cam1]"sv);
		auto* head3 = Find(tp, "NPC Head [Head]"sv);
		const float playerZ = player->GetPositionZ();

		SKSE::log::info(
			"f{:02} st{} camRoot.z={:.2f} eye1.local.z={:.2f} cam1.z={:.2f} head3.z={:.2f} fpRoot.z={:.2f} tpRoot.z={:.2f} fpScale={:.3f}",
			s_frame++, state,
			camera->cameraRoot->world.translate.z - playerZ,
			eye1 ? eye1->local.translate.z : -999.0f,
			cam1 ? cam1->world.translate.z - playerZ : -999.0f,
			head3 ? head3->world.translate.z - playerZ : -999.0f,
			fp ? fp->world.translate.z - playerZ : -999.0f,
			tp ? tp->world.translate.z - playerZ : -999.0f,
			fp ? fp->local.scale : 0.0f);
	}

	// Improved Camera 2.0's own camera state / mode / FOV lerp; "" on other builds.
	std::string TraceImprovedCamera()
	{
		if (!g_ic2Module) {
			return {};
		}
		static bool s_readBack = false;
		if (!s_readBack) {
			s_readBack = true;
			LogReadBack();
		}
		auto* mgr = Manager();
		if (!mgr) {
			return " ic=null";
		}
		if (!g_watchArmed) {
			ArmWatch(mgr);
		}
		FlushWatchHits();
		const auto state = *reinterpret_cast<std::uint32_t*>(mgr + kMgrState);
		return std::format(" ic={}({}) icMode={} lock={} tp={} pend={} icTarget={:.2f} icLerp={:.2f}",
			StateName(state), state,
			*reinterpret_cast<std::uint32_t*>(mgr + kMgrMode),
			*reinterpret_cast<std::uint32_t*>(mgr + kMgrLock),
			*reinterpret_cast<std::uint8_t*>(mgr + kMgrThirdPerson),
			*reinterpret_cast<std::uint8_t*>(mgr + kMgrPending3P),
			*reinterpret_cast<float*>(mgr + kMgrTargetFOV),
			*reinterpret_cast<float*>(mgr + kMgrLerpFOV));
	}

	// Logs one line whenever any camera FOV / state / control value changes - for the "zoomed-in
	// first person after leaving meditation" bug. Change-only, so a meditation round trip is short.
	void TraceCameraState()
	{
		static std::string s_last;

		auto* player = RE::PlayerCharacter::GetSingleton();
		auto* camera = RE::PlayerCamera::GetSingleton();
		auto* controls = RE::PlayerControls::GetSingleton();
		auto* controlMap = RE::ControlMap::GetSingleton();
		if (!player || !camera || !camera->currentState || !controls || !controlMap) {
			return;
		}

		auto& cam2 = camera->GetRuntimeData2();
		float nearDist = -1.0f;
		float frustumW = -1.0f;
		if (camera->cameraRoot && camera->cameraRoot->children.size() > 0) {
			if (auto* ni = netimmerse_cast<RE::NiCamera*>(camera->cameraRoot->children[0].get())) {
				auto& f = ni->GetRuntimeData2().viewFrustum;
				nearDist = f.fNear;
				frustumW = f.fRight - f.fLeft;
			}
		}
		static REL::Relocation<float*> fDefaultWorldFOV{ REL::RelocationID(512129, 388785) };

		auto line = std::format(
			"cam={} worldFOV={:.2f} fpFOV={:.2f} defFOV={:.2f} near={:.2f} frustumW={:.4f} bowZoom={} povScript={} move={} look={} fight={} drawn={} alpha={:.2f}{}",
			static_cast<std::uint32_t>(camera->currentState->id), cam2.worldFOV, cam2.firstPersonFOV, *fDefaultWorldFOV,
			nearDist, frustumW, cam2.bowZoomedIn, controls->data.povScriptMode,
			controlMap->IsMovementControlsEnabled(), controlMap->IsLookingControlsEnabled(), controlMap->IsFightingControlsEnabled(),
			player->AsActorState()->IsWeaponDrawn(), player->GetAlpha(), TraceImprovedCamera());
		if (line != s_last) {
			SKSE::log::info("[cam] {}", line);
			s_last = std::move(line);
		}

		// 1.12.1: the third-person zoom (curator 2026-12-07: "third person camera seems further back than the
		// SmoothCam preset normally is"). SmoothCam's distance follows ThirdPersonState's zoom offset plus its
		// preset's zoomOffset; logged on change, with the IC state, to see what moves it.
		if (auto* tps = static_cast<RE::ThirdPersonState*>(camera->cameraStates[RE::CameraState::kThirdPerson].get())) {
			static std::string s_lastZoom;
			auto zoom = std::format("target={:.2f} current={:.2f} saved={:.2f} pitch={:.1f}",
				tps->targetZoomOffset, tps->currentZoomOffset, tps->savedZoomOffset, tps->pitchZoomOffset);
			if (zoom != s_lastZoom) {
				SKSE::log::info("[zoom] {} (cam={}{})", zoom, static_cast<std::uint32_t>(camera->currentState->id), TraceImprovedCamera().substr(0, 40));
				s_lastZoom = std::move(zoom);
			}
		}

		// Camera position around every camera-state change (4 frames), to measure the cut into IC's head camera:
		// camera root relative to the player, in the player's frame (forward / right / up), plus the near plane.
		static std::string s_lastKey;
		static int         s_posFrames{ 0 };
		std::string        key = std::format("{}/{}", static_cast<std::uint32_t>(camera->currentState->id), TraceImprovedCamera().substr(0, 24));
		if (key != s_lastKey) {
			s_lastKey = key;
			s_posFrames = 4;
		}
		if (s_posFrames > 0 && camera->cameraRoot) {
			--s_posFrames;
			const auto  cam = camera->cameraRoot->world.translate;
			const auto  pos = player->GetPosition();
			const float yaw = player->GetAngleZ();
			const float dx = cam.x - pos.x, dy = cam.y - pos.y;
			const float fwd = dx * std::sin(yaw) + dy * std::cos(yaw);
			const float right = dx * std::cos(yaw) - dy * std::sin(yaw);
			SKSE::log::info("[campos] cam={} {} fwd={:.2f} right={:.2f} up={:.2f} near={:.2f}",
				static_cast<std::uint32_t>(camera->currentState->id), TraceImprovedCamera().substr(0, 24), fwd, right, cam.z - pos.z, nearDist);
		}
	}

	// HUDMenu::AdvanceMovie runs once per frame, late in it (after the camera update and after the Papyrus
	// update): the traces showed it already sees IC's pending flag and the engine's camera-state change in the
	// frame BEFORE IC's camera update consumes them, so deciding the SmoothCam hold here (1.6.0) puts the hold
	// ahead of SmoothCam's next update - the PlayerCharacter::Update hook alone was one frame late on a bite.
	struct HUDAdvanceMovie
	{
		static void thunk(RE::HUDMenu* a_this, float a_interval, std::uint32_t a_currentTime)
		{
			func(a_this, a_interval, a_currentTime);
			GuardZeroFOV("HUDMenu::AdvanceMovie");
			ClearLeftoverFOV("HUDMenu::AdvanceMovie", true);
			HoldFrustumInMenus("HUDMenu::AdvanceMovie");
			if (g_scHoldEnabled) {
				DecideSmoothCamHold();
			}
			if (g_debug) {
				Trace();  // TraceCameraState moved to PlayerCharacter::Update in 1.11.1 (one thread, never blind)
			}
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	// ---------------------------------------------------------------- Cinemacam and furniture from first person (1.14.0)
	// Cinemacam 3.0 (KeepOwnCamera, ViewBlendRuntime.h, runs on every camera update) throws the player out of the
	// engine's furniture camera (state 5; also 6/8 while furniture is in use) into the camera they came from. From
	// third person that is only a nicer view. From first person it puts first person back while the engine runs a
	// furniture animation only the third-person body has: mining, dirt mounds, ladders and chairs hung (player
	// reports 2026-12-13). The patch makes the "came from first person" case leave the engine's camera alone, as
	// Cinemacam 2.0.1 did. Found by signature, so a Cinemacam update either still matches or is left untouched:
	//   80 3D <rel32> 00   cmp  [cameFromFirstPerson],0
	//   BA B8 00 00 00     mov  edx,0B8h   (cameraStates[kFirstPerson])    -> 0F 85 <rel32>  jne <the je's target>
	//   B8 00 01 00 00     mov  eax,100h   (cameraStates[kThirdPerson])    -> B8 00 01 00 00 mov eax,100h
	//   0F 45 C2           cmovne eax,edx                                  -> 66 90          nop
	//   48 8B 14 08 48 85 D2 0F 84 <rel32>   mov rdx,[rax+rcx] ; test rdx,rdx ; je done
	void PatchCinemacamFurniture()
	{
		if (::GetPrivateProfileIntW(L"Cinemacam", L"FurnitureFromFirstPerson", 1, kIniPath) == 0) {
			SKSE::log::info("[Cinemacam] FurnitureFromFirstPerson=0 - left alone");
			return;
		}
		auto* base = reinterpret_cast<std::uint8_t*>(::GetModuleHandleW(L"Cinemacam.dll"));
		if (!base) {
			SKSE::log::info("[Cinemacam] not loaded; nothing to patch");
			return;
		}
		const auto* nt = reinterpret_cast<const IMAGE_NT_HEADERS*>(base + reinterpret_cast<const IMAGE_DOS_HEADER*>(base)->e_lfanew);
		const auto* sec = IMAGE_FIRST_SECTION(nt);
		constexpr std::array<std::uint8_t, 23> kTail{ 0x00, 0xBA, 0xB8, 0x00, 0x00, 0x00, 0xB8, 0x00, 0x01, 0x00, 0x00, 0x0F, 0x45, 0xC2,
			0x48, 0x8B, 0x14, 0x08, 0x48, 0x85, 0xD2, 0x0F, 0x84 };
		constexpr std::size_t kLen = 6 + kTail.size() + 4;
		std::uint8_t* hit = nullptr;
		int           count = 0;
		for (WORD i = 0; i < nt->FileHeader.NumberOfSections; ++i, ++sec) {
			if (!(sec->Characteristics & IMAGE_SCN_MEM_EXECUTE) || sec->Misc.VirtualSize < kLen) {
				continue;
			}
			auto* p = base + sec->VirtualAddress;
			for (auto* const end = p + sec->Misc.VirtualSize - kLen; p <= end; ++p) {
				if (p[0] == 0x80 && p[1] == 0x3D && std::memcmp(p + 6, kTail.data(), kTail.size()) == 0) {
					hit = p;
					++count;
				}
			}
		}
		if (count != 1) {
			SKSE::log::warn("[Cinemacam] furniture code found {} times (expected 1) - not patched; furniture used from first person may hang", count);
			return;
		}
		std::int32_t rel;
		std::memcpy(&rel, hit + 29, 4);
		const auto* done = hit + kLen + rel;
		auto*       site = hit + 7;
		std::array<std::uint8_t, 13> code{ 0x0F, 0x85, 0, 0, 0, 0, 0xB8, 0x00, 0x01, 0x00, 0x00, 0x66, 0x90 };
		const auto jne = static_cast<std::int32_t>(done - (site + 6));
		std::memcpy(code.data() + 2, &jne, 4);
		if (!Write(reinterpret_cast<std::uintptr_t>(site), code.data(), code.size())) {
			return;
		}
		SKSE::log::info("[Cinemacam] patched Cinemacam.dll+{:X}: furniture used from first person keeps the game's furniture camera", static_cast<std::size_t>(site - base));
	}

	// ---------------------------------------------------------------- Cinemacam's glides on a wide screen (1.30.0)
	// Cinemacam 3.0.2 blends the picture width on every glide (view switch, conversation, menu, furniture). Cinemacam.dll
	// +8C790 takes the target as tan(worldFOV / 2) and writes the blended width back to worldFOV as 2 * atan(width), but
	// the engine's width is C * tan(worldFOV / 2), C = the screen's aspect over 16:9 (1.3125 on 3360x1440). At 16:9 both
	// agree. Wider, a glide starts at "114.8" for 100, ends 15 degrees too narrow and snaps back in one frame (traced
	// 2027-01-01: 100 -> 84 -> 100 on every switch to third person, 75 -> 31 -> 40 into a conversation). Its other blend
	// path (+6E7F1) does multiply by the factor. Both calls get it here, by signature:
	//   F3 0F 59 05 <rel32> E8 <tanf>  0F 28 F0 40 84 F6 75 15
	//   40 84 F6 75 15 0F 28 C6 E8 <atanf> 44 0F 28 C0 F3 44 0F 5E 05
	float WidthFactor()
	{
		return g_widthPerTan > 0.2f && g_widthPerTan < 5.0f ? g_widthPerTan : 1.0f;
	}

	float GlideTan(float a_half)
	{
		static bool s_logged{ false };
		if (g_widthPerTan > 0.0f && !std::exchange(s_logged, true)) {
			SKSE::log::info("[Cinemacam] first glide: width factor {:.4f}", WidthFactor());
		}
		return std::tan(a_half) * WidthFactor();
	}

	float GlideAtan(float a_width)
	{
		return std::atan(a_width / WidthFactor());
	}

	void PatchCinemacamGlideFOV()
	{
		if (::GetPrivateProfileIntW(L"Cinemacam", L"GlideWidthFactor", 1, kIniPath) == 0) {
			SKSE::log::info("[Cinemacam] GlideWidthFactor=0 - left alone");
			return;
		}
		auto* base = reinterpret_cast<std::uint8_t*>(::GetModuleHandleW(L"Cinemacam.dll"));
		if (!base) {
			return;
		}
		constexpr std::array<std::uint8_t, 4>  kTanHead{ 0xF3, 0x0F, 0x59, 0x05 };
		constexpr std::array<std::uint8_t, 8>  kTanTail{ 0x0F, 0x28, 0xF0, 0x40, 0x84, 0xF6, 0x75, 0x15 };
		constexpr std::array<std::uint8_t, 9>  kAtanHead{ 0x40, 0x84, 0xF6, 0x75, 0x15, 0x0F, 0x28, 0xC6, 0xE8 };
		constexpr std::array<std::uint8_t, 9>  kAtanTail{ 0x44, 0x0F, 0x28, 0xC0, 0xF3, 0x44, 0x0F, 0x5E, 0x05 };
		constexpr std::size_t                  kLen = 32;
		const auto*   nt = reinterpret_cast<const IMAGE_NT_HEADERS*>(base + reinterpret_cast<const IMAGE_DOS_HEADER*>(base)->e_lfanew);
		const auto*   sec = IMAGE_FIRST_SECTION(nt);
		std::uint8_t* tanCall = nullptr;
		std::uint8_t* atanCall = nullptr;
		int           tans = 0;
		int           atans = 0;
		for (WORD i = 0; i < nt->FileHeader.NumberOfSections; ++i, ++sec) {
			if (!(sec->Characteristics & IMAGE_SCN_MEM_EXECUTE) || sec->Misc.VirtualSize < kLen) {
				continue;
			}
			auto* p = base + sec->VirtualAddress;
			for (auto* const end = p + sec->Misc.VirtualSize - kLen; p <= end; ++p) {
				if (p[0] == kTanHead[0] && p[8] == 0xE8 && std::memcmp(p, kTanHead.data(), kTanHead.size()) == 0 &&
					std::memcmp(p + 13, kTanTail.data(), kTanTail.size()) == 0) {
					tanCall = p + 8;
					++tans;
				} else if (p[0] == kAtanHead[0] && std::memcmp(p, kAtanHead.data(), kAtanHead.size()) == 0 &&
						   std::memcmp(p + 13, kAtanTail.data(), kAtanTail.size()) == 0) {
					atanCall = p + 8;
					++atans;
				}
			}
		}
		// both or neither: one alone would make the width drift from frame to frame
		if (tans != 1 || atans != 1 || atanCall < tanCall || atanCall - tanCall > 0x400) {
			SKSE::log::warn("[Cinemacam] glide code found {} / {} times (expected 1 / 1) - not patched; glides end too narrow on a wide screen", tans, atans);
			return;
		}
		// two absolute jumps, within rel32 reach of Cinemacam.dll (the SKSE trampoline sits near the exe, too far away)
		std::uint8_t* stub = nullptr;
		const auto    from = (reinterpret_cast<std::uintptr_t>(base) + nt->OptionalHeader.SizeOfImage + 0xFFFF) & ~std::uintptr_t{ 0xFFFF };
		const auto    below = reinterpret_cast<std::uintptr_t>(base) & ~std::uintptr_t{ 0xFFFF };
		for (std::uintptr_t off = 0; !stub && off < 0x40000000; off += 0x10000) {
			stub = static_cast<std::uint8_t*>(::VirtualAlloc(reinterpret_cast<void*>(from + off), 0x1000, MEM_RESERVE | MEM_COMMIT, PAGE_READWRITE));
			if (!stub && below > off + 0x10000) {
				stub = static_cast<std::uint8_t*>(::VirtualAlloc(reinterpret_cast<void*>(below - off - 0x10000), 0x1000, MEM_RESERVE | MEM_COMMIT, PAGE_READWRITE));
			}
		}
		if (!stub) {
			SKSE::log::warn("[Cinemacam] no free memory near Cinemacam.dll - glides not patched");
			return;
		}
		const std::array<std::uintptr_t, 2> targets{ reinterpret_cast<std::uintptr_t>(&GlideTan), reinterpret_cast<std::uintptr_t>(&GlideAtan) };
		for (std::size_t i = 0; i < targets.size(); ++i) {
			auto* j = stub + i * 16;
			j[0] = 0xFF;
			j[1] = 0x25;
			std::memset(j + 2, 0, 4);
			std::memcpy(j + 6, &targets[i], 8);
		}
		DWORD old{};
		::VirtualProtect(stub, 0x1000, PAGE_EXECUTE_READ, &old);
		const auto relTan = static_cast<std::int32_t>(stub - (tanCall + 5));
		const auto relAtan = static_cast<std::int32_t>(stub + 16 - (atanCall + 5));
		std::int32_t origTan;
		std::memcpy(&origTan, tanCall + 1, 4);
		if (!Write(reinterpret_cast<std::uintptr_t>(tanCall + 1), reinterpret_cast<const std::uint8_t*>(&relTan), 4)) {
			return;
		}
		if (!Write(reinterpret_cast<std::uintptr_t>(atanCall + 1), reinterpret_cast<const std::uint8_t*>(&relAtan), 4)) {
			Write(reinterpret_cast<std::uintptr_t>(tanCall + 1), reinterpret_cast<const std::uint8_t*>(&origTan), 4);
			return;
		}
		SKSE::log::info("[Cinemacam] patched Cinemacam.dll+{:X} and +{:X}: glides use the screen's width factor", static_cast<std::size_t>(tanCall - base), static_cast<std::size_t>(atanCall - base));
	}

	void MessageHandler(SKSE::MessagingInterface::Message* a_msg)
	{
		if (a_msg->type == SKSE::MessagingInterface::kPostPostLoad) {
			if (g_ic2Module && g_scHoldEnabled && !SmoothCamAPI::RequestInterface(SKSE::GetMessagingInterface(), SmoothCamAPI::InterfaceVersion::V2)) {
				SKSE::log::warn("SmoothCam is not loaded; nothing to hold during the head camera");
			}
			return;
		}
		if (a_msg->type == SKSE::MessagingInterface::kPostLoad) {
			Patch();
			PatchCinemacamFurniture();
			PatchCinemacamGlideFOV();
			g_scHoldEnabled = ::GetPrivateProfileIntW(L"ImprovedCamera2", L"HoldSmoothCamInHeadCamera", 1, kIniPath) != 0;
			g_holdEntryFrame = ::GetPrivateProfileIntW(L"ImprovedCamera2", L"HoldCameraOnHeadCameraEntry", 1, kIniPath) != 0;
			g_steady = ::GetPrivateProfileIntW(L"ImprovedCamera2", L"HeadCameraSteady", 1, kIniPath) != 0;
			g_keepFov = ::GetPrivateProfileIntW(L"ImprovedCamera2", L"HeadCameraKeepFOV", 1, kIniPath) != 0;
			g_clearFpOffset = ::GetPrivateProfileIntW(L"ImprovedCamera2", L"ClearLeftoverFOVOffset", 1, kIniPath) != 0;
			wchar_t steadyBuf[32]{};
			::GetPrivateProfileStringW(L"ImprovedCamera2", L"HeadCameraSteadyRange", L"30", steadyBuf, 32, kIniPath);
			g_steadyRange = (std::max)(1.0f, static_cast<float>(::_wtof(steadyBuf)));
			SKSE::log::info("HeadCameraSteady={} HeadCameraSteadyRange={:.0f} HeadCameraKeepFOV={}", g_steady, g_steadyRange, g_keepFov);
			wchar_t nearBuf[32]{};
			::GetPrivateProfileStringW(L"ImprovedCamera2", L"HeadCameraNearDistance", L"4", nearBuf, 32, kIniPath);
			g_headCamNear = static_cast<float>(::_wtof(nearBuf));
			g_creatureEnabled = ::GetPrivateProfileIntW(L"CreatureRace", L"ThirdPerson", 1, kIniPath) != 0;
			if (g_ic2Module) {
				g_scManager = Manager();
			}
			g_wcEnabled = g_ic2Module && ::GetPrivateProfileIntW(L"HeadCameraWeapons", L"Enabled", 1, kIniPath) != 0;
			for (int i = 1; i <= 16; ++i) {
				wchar_t buf[256]{};
				::GetPrivateProfileStringW(L"HeadCameraWeapons", std::format(L"Weapon{}", i).c_str(), L"", buf, 256, kIniPath);
				if (!buf[0]) {
					continue;
				}
				std::wstring w{ buf };
				std::string  entry(w.size(), '\0');
				std::transform(w.begin(), w.end(), entry.begin(), [](wchar_t c) { return static_cast<char>(c); });
				WeaponRule rule;
				const auto semi = entry.find(';');
				rule.keyword = entry.substr(0, semi);
				if (semi != std::string::npos) {
					rule.global = entry.substr(semi + 1);
				}
				g_wcRules.push_back(rule);
			}
			if (g_wcEnabled && g_wcRules.empty()) {
				g_wcEnabled = false;
			}
			if (g_wcEnabled || g_steady) {
				REL::Relocation<std::uintptr_t> fadeVtbl{ RE::VTABLE_BSFadeNode[0] };
				FadeNodeDownwardPass::func = fadeVtbl.write_vfunc(0x2C, FadeNodeDownwardPass::thunk);
				SKSE::log::info("[HeadCameraWeapons] BSFadeNode::UpdateDownwardPass hooked: the first-person arms rise after the head camera");
			}
			g_wcAttacksOnly = ::GetPrivateProfileIntW(L"HeadCameraWeapons", L"AttacksOnly", 1, kIniPath) != 0;
			wchar_t graceBuf[32]{};
			::GetPrivateProfileStringW(L"HeadCameraWeapons", L"AttackGrace", L"1.0", graceBuf, 32, kIniPath);
			g_wcAttackGrace = static_cast<float>(::_wtof(graceBuf));
			wchar_t raiseBuf[32]{}, dropBuf[32]{};
			::GetPrivateProfileStringW(L"HeadCameraWeapons", L"ArmsRaise", L"0.35", raiseBuf, 32, kIniPath);
			::GetPrivateProfileStringW(L"HeadCameraWeapons", L"ArmsDrop", L"30", dropBuf, 32, kIniPath);
			g_wcRaiseSeconds = static_cast<float>(::_wtof(raiseBuf));
			g_wcRaiseUnits = static_cast<float>(::_wtof(dropBuf));
			g_wcReturnDraw = ::GetPrivateProfileIntW(L"HeadCameraWeapons", L"ReturnDraw", 1, kIniPath);
			wchar_t backBuf[32]{}, upBuf[32]{};
			::GetPrivateProfileStringW(L"HeadCameraWeapons", L"CameraBack", L"0", backBuf, 32, kIniPath);
			::GetPrivateProfileStringW(L"HeadCameraWeapons", L"CameraUp", L"0", upBuf, 32, kIniPath);
			g_wcCamBack = static_cast<float>(::_wtof(backBuf));
			g_wcCamUp = static_cast<float>(::_wtof(upBuf));
			{
				wchar_t chBuf[256]{}, afterBuf[32]{};
				::GetPrivateProfileStringW(L"HeadCameraWeapons", L"ChargeSpell", L"", chBuf, 256, kIniPath);
				::GetPrivateProfileStringW(L"HeadCameraWeapons", L"ChargeAfterLight", L"1.6", afterBuf, 32, kIniPath);
				std::wstring w{ chBuf };
				g_wcChargeSpec.assign(w.size(), '\0');
				std::transform(w.begin(), w.end(), g_wcChargeSpec.begin(), [](wchar_t c) { return static_cast<char>(c); });
				g_wcChargeAfterLight = static_cast<float>(::_wtof(afterBuf));
			}
			SKSE::log::info("[HeadCameraWeapons] CameraBack={:.1f} CameraUp={:.1f}", g_wcCamBack, g_wcCamUp);
			wchar_t blinkOutBuf[32]{}, blinkInBuf[32]{};
			::GetPrivateProfileStringW(L"HeadCameraWeapons", L"ReturnBlinkOut", L"0", blinkOutBuf, 32, kIniPath);
			::GetPrivateProfileStringW(L"HeadCameraWeapons", L"ReturnBlinkIn", L"0.25", blinkInBuf, 32, kIniPath);
			g_wcBlinkOut = static_cast<float>(::_wtof(blinkOutBuf));
			g_wcBlinkIn = static_cast<float>(::_wtof(blinkInBuf));
			SKSE::log::info("[HeadCameraWeapons] ArmsRaise={:.2f} ArmsDrop={:.0f} ReturnDraw={} ReturnBlinkOut={:.2f} ReturnBlinkIn={:.2f}", g_wcRaiseSeconds, g_wcRaiseUnits, g_wcReturnDraw, g_wcBlinkOut, g_wcBlinkIn);
			{
				auto readStr = [](const wchar_t* a_key, const wchar_t* a_def) {
					wchar_t buf[256]{};
					::GetPrivateProfileStringW(L"FirstPersonCombo", a_key, a_def, buf, 256, kIniPath);
					std::wstring w{ buf };
					std::string  out(w.size(), '\0');
					std::transform(w.begin(), w.end(), out.begin(), [](wchar_t c) { return static_cast<char>(c); });
					return out;
				};
				g_fpEnabled = ::GetPrivateProfileIntW(L"FirstPersonCombo", L"Enabled", 0, kIniPath) != 0 && !g_wcRules.empty();
				g_fpGlobalSpec = readStr(L"Global", L"");
				g_fpSteps = ::GetPrivateProfileIntW(L"FirstPersonCombo", L"Steps", 5, kIniPath);
				g_fpWrapTo = ::GetPrivateProfileIntW(L"FirstPersonCombo", L"WrapTo", 2, kIniPath);
				g_fpWindow = static_cast<float>(std::atof(readStr(L"Window", L"1.5").c_str()));
				for (int i = 1; i <= 8; ++i) {
					// Power<i>=<effect hex:plugin | ->=<tag>@<seconds>   ("-" = standing: no held direction)
					const auto entry = readStr(std::format(L"Power{}", i).c_str(), L"");
					const auto eq = entry.find('='), at = entry.rfind('@');
					if (entry.empty() || eq == std::string::npos || at == std::string::npos || at < eq) {
						continue;
					}
					FpPowerTag p;
					p.effect = entry.substr(0, eq);
					if (p.effect == "-") {
						p.effect.clear();
					}
					p.tag = entry.substr(eq + 1, at - eq - 1);
					p.time = static_cast<float>(std::atof(entry.substr(at + 1).c_str()));
					g_fpPower.push_back(p);
				}
				if (g_fpEnabled || (g_wcEnabled && !g_wcChargeSpec.empty())) {
					REL::Relocation<std::uintptr_t> holderVtbl{ RE::VTABLE_PlayerCharacter[3] };   // IAnimationGraphManagerHolder
					PlayerNotifyGraph::func = holderVtbl.write_vfunc(0x1, PlayerNotifyGraph::thunk);
					SKSE::log::info("[HeadCameraWeapons] the player's NotifyAnimationGraph is hooked (ChargeSpell={} ChargeAfterLight={:.2f})", g_wcChargeSpec, g_wcChargeAfterLight);
				}
				SKSE::log::info("[FirstPersonCombo] Enabled={} Global={} Steps={} WrapTo={} Window={:.2f} ({} power entries){}", g_fpEnabled, g_fpGlobalSpec, g_fpSteps, g_fpWrapTo, g_fpWindow, g_fpPower.size(),
					g_fpEnabled ? ": the player's NotifyAnimationGraph is hooked" : "");
			}
			SKSE::log::info("[HeadCameraWeapons] Enabled={} ({} weapon rules) AttacksOnly={} AttackGrace={:.2f}: {}", g_wcEnabled, g_wcRules.size(), g_wcAttacksOnly, g_wcAttackGrace,
				!g_wcEnabled ? "off" : g_wcAttacksOnly ? "an attack with a listed weapon in first person brings up Improved Camera's head camera until the combo ends" : "a listed weapon drawn in first person brings up Improved Camera's head camera");
			if (!g_creatureEnabled) {
				SKSE::log::info("[CreatureRace] ThirdPerson=0 - a creature race on the player (Centurion Armor) keeps whatever camera Improved Camera and SmoothCam give it");
			}
			if ((g_ic2Module && (g_scHoldEnabled || g_holdEntryFrame || g_headCamNear > 0.0f || g_creatureEnabled || g_fovGuard || g_hideNotInControl || g_holdMenuFrustum || g_wcEnabled || g_steady || g_keepFov)) || g_fpEnabled) {
				REL::Relocation<std::uintptr_t> pcVtbl{ RE::VTABLE_PlayerCharacter[0] };
				PlayerUpdate::func = pcVtbl.write_vfunc(0xAD, PlayerUpdate::thunk);
				SKSE::log::info("PlayerCharacter::Update hooked:{}{}{}{}",
					g_creatureEnabled ? " a creature race on the player rides in a vanilla third person;" : "",
					g_scHoldEnabled ? " SmoothCam's camera is held while Improved Camera's head camera is up;" : "",
					g_holdEntryFrame ? " the head camera's entry frame keeps the previous frame's camera (no third-person flash);" : "",
					g_headCamNear > 0.0f ? std::format(" the head camera's near plane is capped at {:.1f}", g_headCamNear) : std::string{});
			}
			if (g_ic2Module && g_headCamNear <= 0.0f) {
				SKSE::log::info("HeadCameraNearDistance=0 - Improved Camera's pitch rule sets the near plane in the head camera (15 looking ahead)");
			}
			if (g_ic2Module && !g_scHoldEnabled) {
				SKSE::log::info("HoldSmoothCamInHeadCamera=0 - SmoothCam keeps driving (and offsetting the FOV of) Improved Camera's head camera");
			}
			if (g_ic2Module && !g_holdEntryFrame) {
				SKSE::log::info("HoldCameraOnHeadCameraEntry=0 - the head camera's first frame shows the vanilla third-person camera");
			}
			if (g_debug || g_fovGuard || g_holdMenuFrustum || g_wcEnabled || (g_ic2Module && g_scHoldEnabled)) {
				REL::Relocation<std::uintptr_t> vtbl{ RE::VTABLE_HUDMenu[0] };
				HUDAdvanceMovie::func = vtbl.write_vfunc(0x05, HUDAdvanceMovie::thunk);
				SKSE::log::info("HUDMenu::AdvanceMovie hooked: SmoothCam hold decided late in the frame{}", g_debug ? ", debug trace on" : "");
			}
			if (g_debug && g_ic2Module) {
				InstallEntryLoggers(g_ic2Module);
			}
			if (g_holdMenuFrustum || g_clearFpOffset) {
				InstallSetPerspectiveHook();
			}
		}
	}
}

SKSE_PLUGIN_LOAD(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse);
	SKSE::log::info("ZenICSheatheFix 1.31.0 loading, runtime {}", REL::Module::get().version().string());
	const auto* messaging = SKSE::GetMessagingInterface();
	if (!SmoothCamAPI::RegisterInterfaceLoaderCallback(messaging, [](void* a_instance, SmoothCamAPI::InterfaceVersion a_version) {
			g_scApi = reinterpret_cast<SmoothCamAPI::IVSmoothCam1*>(a_instance);  // every version derives from IVSmoothCam1
			SKSE::log::info("SmoothCam interface obtained (V{})", static_cast<int>(a_version) + 1);
		})) {
		SKSE::log::warn("SmoothCam callback registration failed; the head camera will keep SmoothCam's FOV offset");
	}
	messaging->RegisterListener(MessageHandler);
	return true;
}
