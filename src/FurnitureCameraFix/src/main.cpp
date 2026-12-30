#include "pch.h"

// Mining ore, sitting or climbing from first person left the player stuck: the body plays the furniture animation
// while the camera stays first person, and Improved Camera steps aside (its Gathering state, mode 3).
//
// Cause: CINEMACAM 3.0.2 never lets Skyrim's furniture camera (state 5) run and has no setting for it. It puts back the
// camera the player came from one frame later, which from first person is first person. 1.0.0 called the engine's
// furniture camera switch again and was undone the same way, 8 times out of 8 (logs 2026-12-29 22:49:43-48).
//
// CINEMACAM leaves plain third person alone (crafting stations use it and work), so this plugin forces that, and gives
// first person back once the player has left the furniture.

SKSEPluginInfo(
	.Version = REL::Version{ 1, 2, 0, 0 },
	.Name = "ZenFurnitureCameraFix"sv,
	.Author = "Zenderal"sv,
	.StructCompatibility = SKSE::StructCompatibility::Independent,
	.RuntimeCompatibility = SKSE::VersionIndependence::AddressLibrary)

namespace
{
	constexpr int kGraceFrames = 3;    // let the furniture start first
	constexpr int kRetryFrames = 30;   // the player pressed the POV key inside the furniture

	constexpr int kTraceLines = 300;   // per game launch

	int  g_stuckFrames{ 0 };
	bool g_restoreFirstPerson{ false };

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

	// Dirt mounds are no furniture: _00E_TreasureMarkerScript locks the controls, calls Game.ForceThirdPerson and plays
	// IdleSmelterEnter. Players report the same hang there and the cause is not traced, so this only records what the
	// camera does, one line per change, while the player is in furniture or animation-driven with the controls locked.
	void Trace(RE::PlayerCharacter* a_player, std::uint32_t a_camera, std::uint32_t a_sitState)
	{
		static std::uint32_t last{ 0 };
		static int           lines{ 0 };

		const auto* controls = RE::ControlMap::GetSingleton();
		if (!controls || lines >= kTraceLines) {
			return;
		}
		const bool move = controls->IsMovementControlsEnabled();
		const bool look = controls->IsLookingControlsEnabled();
		const bool driven = a_player->IsAnimationDriven();
		const bool watched = a_sitState != 0 || (driven && !move);

		const std::uint32_t now = !watched ? 0u :
			(1u | (move ? 2u : 0u) | (look ? 4u : 0u) | (driven ? 8u : 0u) | (a_sitState << 4) | (a_camera << 8));
		if (now == last) {
			return;
		}
		last = now;
		++lines;
		if (watched) {
			SKSE::log::info("[trace] camera {} sit {} move {} look {} animation-driven {}", a_camera, a_sitState, move, look, driven);
		} else {
			SKSE::log::info("[trace] over: camera {} sit {} move {} look {}", a_camera, a_sitState, move, look);
		}
		if (lines == kTraceLines) {
			SKSE::log::info("[trace] {} lines written, no more this session", kTraceLines);
		}
	}

	void Check(RE::PlayerCharacter* a_player)
	{
		auto* camera = RE::PlayerCamera::GetSingleton();
		auto* state = a_player->AsActorState();
		if (!camera || !camera->currentState || !state) {
			return;
		}
		const auto sitState = state->GetSitSleepState();
		Trace(a_player, static_cast<std::uint32_t>(camera->currentState->id), static_cast<std::uint32_t>(sitState));

		// Not in the middle of a dialogue or a scene that began as the player got up: it waits until that is over.
		if (g_restoreFirstPerson && sitState == RE::SIT_SLEEP_STATE::kNormal && PlayerInControl()) {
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

		camera->ForceThirdPerson();
		g_restoreFirstPerson = true;
		SKSE::log::info("First person in furniture {:08X} (base {:08X}, sit state {}): third person forced, camera state now {}",
			ref->GetFormID(), furniture->GetFormID(), static_cast<std::uint32_t>(sitState),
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
	SKSE::log::info("ZenFurnitureCameraFix 1.2.0 loading, runtime {}", REL::Module::get().version().string());
	REL::Relocation<std::uintptr_t> vtbl{ RE::VTABLE_PlayerCharacter[0] };
	PlayerUpdate::func = vtbl.write_vfunc(0xAD, PlayerUpdate::thunk);
	SKSE::GetMessagingInterface()->RegisterListener(MessageHandler);
	SKSE::log::info("PlayerCharacter::Update hooked");
	return true;
}
