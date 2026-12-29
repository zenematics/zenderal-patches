#include "pch.h"

// Mining ore, sitting or climbing from first person could leave the player stuck: the body plays the furniture
// animation while the engine camera stays first person, and Improved Camera steps aside (its Gathering state, mode 3).
// Traced 2026-12-29 (ZenICSheatheFix.log 22:34:23.677: cam=0, ic=Gathering(19), icMode=3, tp=1).
//
// The engine's PlayerCamera::EnterFurniture (ID 50813; not in CommonLib) normally pushes the furniture camera and
// remembers first person for the way out. When the player is in furniture and the camera is still first person a few
// frames later, this plugin calls it again. The engine ignores the call if the furniture camera is already in its
// return stack; then plain third person is forced and first person given back once the player has left the furniture.
// What keeps the camera in first person in the first place is not known.

SKSEPluginInfo(
	.Version = REL::Version{ 1, 0, 0, 0 },
	.Name = "ZenFurnitureCameraFix"sv,
	.Author = "Zenderal"sv,
	.StructCompatibility = SKSE::StructCompatibility::Independent,
	.RuntimeCompatibility = SKSE::VersionIndependence::AddressLibrary)

namespace
{
	constexpr int kGraceFrames = 3;    // the engine's own switch comes first
	constexpr int kRetryFrames = 30;   // the player pressed the POV key inside the furniture

	using EnterFurniture_t = void (*)(RE::PlayerCamera*, RE::TESFurniture*);
	EnterFurniture_t g_enterFurniture{ nullptr };

	int  g_stuckFrames{ 0 };
	bool g_restoreFirstPerson{ false };

	// push rbp ; push rdi ; sub rsp,28h ; mov rbp,rdx ; mov rdi,rcx
	constexpr std::array<std::uint8_t, 13> kEnterFurniturePrologue{
		0x40, 0x55, 0x57, 0x48, 0x83, 0xEC, 0x28, 0x48, 0x8B, 0xEA, 0x48, 0x8B, 0xF9
	};

	bool InFurniture(RE::SIT_SLEEP_STATE a_state)
	{
		return a_state == RE::SIT_SLEEP_STATE::kWantToSit || a_state == RE::SIT_SLEEP_STATE::kWaitingForSitAnim ||
		       a_state == RE::SIT_SLEEP_STATE::kIsSitting;
	}

	// Scenes that sit the player down in first person on purpose lock the controls or run a dialogue.
	bool PlayerInControl()
	{
		const auto* controls = RE::ControlMap::GetSingleton();
		auto*       ui = RE::UI::GetSingleton();
		return controls && controls->IsMovementControlsEnabled() && controls->IsLookingControlsEnabled() &&
		       ui && !ui->GameIsPaused() && !ui->IsMenuOpen(RE::DialogueMenu::MENU_NAME);
	}

	void Check(RE::PlayerCharacter* a_player)
	{
		auto* camera = RE::PlayerCamera::GetSingleton();
		auto* state = a_player->AsActorState();
		if (!camera || !camera->currentState || !state) {
			return;
		}
		const auto sitState = state->GetSitSleepState();

		if (g_restoreFirstPerson && sitState == RE::SIT_SLEEP_STATE::kNormal) {
			g_restoreFirstPerson = false;
			if (camera->IsInThirdPerson()) {
				camera->ForceFirstPerson();
				SKSE::log::info("Left the furniture: first person restored");
			}
		}

		if (!InFurniture(sitState) || !camera->IsInFirstPerson() || !PlayerInControl()) {
			g_stuckFrames = 0;
			return;
		}
		if (++g_stuckFrames < kGraceFrames) {
			return;
		}

		const auto ref = a_player->GetOccupiedFurniture().get();
		auto*      base = ref ? ref->GetBaseObject() : nullptr;
		auto*      furniture = base ? base->As<RE::TESFurniture>() : nullptr;
		if (!furniture || furniture->HasKeywordID(0x0A56D7)) {  // FurnitureForce1stPerson
			return;
		}
		g_stuckFrames = kGraceFrames - kRetryFrames;

		if (g_enterFurniture) {
			g_enterFurniture(camera, furniture);
		}
		const bool engine = !camera->IsInFirstPerson();
		if (!engine) {
			camera->ForceThirdPerson();
			g_restoreFirstPerson = true;
		}
		SKSE::log::info("Camera was still first person in furniture {:08X} (base {:08X}, sit state {}): {}, camera state now {}",
			ref->GetFormID(), furniture->GetFormID(), static_cast<std::uint32_t>(sitState),
			engine ? "engine furniture camera" : "engine refused, third person forced",
			static_cast<std::uint32_t>(camera->currentState->id));
	}

	// Actor::Update (vfunc 0xAD) on the player's vtable: once per frame while the game runs.
	struct PlayerUpdate
	{
		static void thunk(RE::PlayerCharacter* a_this, float a_delta)
		{
			func(a_this, a_delta);
			Check(a_this);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	void MessageHandler(SKSE::MessagingInterface::Message* a_msg)
	{
		if (a_msg->type == SKSE::MessagingInterface::kPreLoadGame || a_msg->type == SKSE::MessagingInterface::kNewGame) {
			g_stuckFrames = 0;
			g_restoreFirstPerson = false;
		}
	}
}

SKSE_PLUGIN_LOAD(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse);
	SKSE::log::info("ZenFurnitureCameraFix 1.0.0 loading, runtime {}", REL::Module::get().version().string());
	if (!REL::Module::IsAE()) {
		SKSE::log::warn("Only the AE address IDs are known - fix DISABLED");
		return true;
	}

	const auto address = REL::ID(50813).address();
	if (std::memcmp(reinterpret_cast<const void*>(address), kEnterFurniturePrologue.data(), kEnterFurniturePrologue.size()) == 0) {
		g_enterFurniture = reinterpret_cast<EnterFurniture_t>(address);
	} else {
		SKSE::log::warn("PlayerCamera::EnterFurniture has unexpected bytes - only the forced third person is used");
	}

	REL::Relocation<std::uintptr_t> vtbl{ RE::VTABLE_PlayerCharacter[0] };
	PlayerUpdate::func = vtbl.write_vfunc(0xAD, PlayerUpdate::thunk);
	SKSE::GetMessagingInterface()->RegisterListener(MessageHandler);
	SKSE::log::info("PlayerCharacter::Update hooked");
	return true;
}
