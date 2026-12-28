#include "pch.h"

#define SMOOTHCAM_API_COMMONLIB
#include "SmoothCamAPI.h"

// Cinematic Conversation Camera 1.5.0 (SceneDirector.dll, github.com/fatalCMD/ccc) pulls every
// conversation into a third-person crew camera. Enderal's memory scenes are built for first person:
// MQP01 ("A Summer's Day", the player as a child talking to Daddy 00046F93) shrinks the adult player
// with SetScale(0.85) and locks the view with ForceFirstPerson + DisablePlayerControls(abCamSwitch);
// MQP03's vision, the Myrad flight and others hide the player with SetAlpha(0). Filmed from outside,
// those scenes show a shrunken adult or frame an invisible speaker.
//
// CCC takes the camera through SmoothCam's API before it stages anything, and declines when another
// plugin already holds it (src/Compat/SmoothCam.cpp, Acquire: AlreadyTaken -> "not staging this
// conversation"; every restage and resume goes through the same Acquire). So while the player is
// shrunk, a child race or faded out, this plugin holds SmoothCam's camera, and releases it the frame
// the player is back to normal. Nothing in CCC is patched.
//
// 1.1.0 (2026-11-12): the whole prologue before character creation counts too. Sirius on the MQP02 ship
// was filmed (normal scale and alpha, so 1.0 missed it) and showed Enderal's placeholder male body; the
// same span also hides the player's body meshes in first person (1.2.0; 1.1.0's IC toggle misplaced it). Requests are made from PlayerCharacter::Update
// on the main thread, where SmoothCam accepts them (it answers BadThread elsewhere) and where CCC makes its own.

SKSEPluginInfo(
	.Version = REL::Version{ 1, 4, 1, 0 },
	.Name = "ZenCCCStandDown"sv,
	.Author = "Zenderal"sv,
	.StructCompatibility = SKSE::StructCompatibility::Independent,
	.RuntimeCompatibility = SKSE::VersionIndependence::AddressLibrary)

namespace
{
	constexpr auto kIniPath = "Data/SKSE/Plugins/ZenCCCStandDown.ini";

	// Retry interval while someone else (CCC mid-conversation) holds the camera.
	constexpr std::uint64_t kRetryMs = 250;

	float g_scaleBelow{ 0.90f };  // ref scale under this = shrunk to a child (MQP01 uses 0.85)
	float g_alphaBelow{ 0.99f };  // alpha under this = the player has been hidden or faded by a script
	bool  g_childRace{ true };
	bool  g_log{ true };

	SmoothCamAPI::IVSmoothCam1* g_api{ nullptr };
	bool                        g_holding{ false };
	bool                        g_wanted{ false };
	std::uint64_t               g_nextTryMs{ 0 };
	bool                        g_takenReported{ false };

	std::uint64_t NowMs() { return ::GetTickCount64(); }

	// The prologue before character creation: MQP01 (the childhood memory, Daddy) and MQP02 ("A New
	// Life", the ship and Sirius) up to stage 17, which _00E_MQP02_Functions' Chargen state sets once
	// ShowRaceMenu has closed. Until then the player is Enderal's placeholder male body.
	constexpr RE::FormID kMQP01 = 0x046F1A;  // MQP01:Skyrim.esm
	constexpr RE::FormID kMQP02 = 0x003158;  // MQP02:Skyrim.esm
	constexpr RE::FormID kMQP03 = 0x07B1E5;  // MQP03:Skyrim.esm, after character creation
	constexpr std::uint16_t kMQP02ChargenDone = 17;

	bool g_beforeChargen{ true };
	bool g_hideBody{ true };

	std::string BeforeChargenReason()
	{
		if (!g_beforeChargen) {
			return {};
		}
		// Done for good once the race menu has closed (MQP02 at 17+ or finished) or MQP03 has started.
		// "Running" is Papyrus's sense: started (kEnabled) and not stopping. CommonLib's IsRunning() skips
		// the started check, so every never-started quest reads as running (1.2.0: MQP01 "ran" all game;
		// 1.2.1: MQP03 "ran" from the intro).
		const auto running = [](const RE::TESQuest* q) { return q && q->IsEnabled() && !q->IsStopping(); };
		const auto* mqp01 = RE::TESForm::LookupByID<RE::TESQuest>(kMQP01);
		const auto* mqp02 = RE::TESForm::LookupByID<RE::TESQuest>(kMQP02);
		const auto* mqp03 = RE::TESForm::LookupByID<RE::TESQuest>(kMQP03);
		if ((mqp02 && (mqp02->IsCompleted() || mqp02->GetCurrentStageID() >= kMQP02ChargenDone)) ||
			(mqp03 && (running(mqp03) || mqp03->IsCompleted()))) {
			return {};
		}
		if (running(mqp02)) {
			return std::format("MQP02 stage {} (before character creation)", mqp02->GetCurrentStageID());
		}
		// MQP01 only while MQP02 has never run: its stage stays set after it stops.
		if (running(mqp01) && !(mqp02 && mqp02->GetCurrentStageID() > 0)) {
			return "MQP01 running (before character creation)";
		}
		return {};
	}

	// Improved Camera draws the player's third-person body in first person. Before character creation that
	// body is Enderal's placeholder male, so every geometry under the player's third-person root is culled
	// while the camera is first person, re-applied each frame (IC may un-cull its parts), and only the ones
	// this plugin culled are shown again after. The skeleton keeps animating, so IC's head camera is
	// unaffected. 1.1.0 switched IC's own bEnableBody off instead: IC then stopped following the head but
	// kept drawing the body, which ran ahead of the camera (curator, 2026-11-12).
	std::vector<RE::NiPointer<RE::BSGeometry>> g_culled;

	void ShowBody()
	{
		if (g_culled.empty()) {
			return;
		}
		for (auto& geom : g_culled) {
			geom->SetAppCulled(false);
		}
		if (g_log) {
			SKSE::log::info("Player body shown again ({} meshes)", g_culled.size());
		}
		g_culled.clear();
	}

	void HideBody(RE::PlayerCharacter* a_player)
	{
		auto* root = a_player->Get3D(false);
		if (!root) {
			return;
		}
		const auto before = g_culled.size();
		RE::BSVisit::TraverseScenegraphGeometries(root, [](RE::BSGeometry* a_geom) {
			if (!a_geom->GetAppCulled()) {
				a_geom->SetAppCulled(true);
				if (std::ranges::find(g_culled, a_geom, [](const auto& p) { return p.get(); }) == g_culled.end()) {
					g_culled.emplace_back(a_geom);
				}
			}
			return RE::BSVisit::BSVisitControl::kContinue;
		});
		if (g_log && before == 0 && !g_culled.empty()) {
			SKSE::log::info("Player body hidden before character creation ({} meshes)", g_culled.size());
		}
	}

	// Why the cinematic camera should stay out, or empty when it may film.
	std::string StandDownReason(RE::PlayerCharacter* a_player)
	{
		if (auto reason = BeforeChargenReason(); !reason.empty()) {
			return reason;
		}
		const float scale = a_player->GetScale();
		if (scale < g_scaleBelow) {
			return std::format("player scale {:.2f}", scale);
		}
		if (g_childRace) {
			if (const auto* race = a_player->GetRace(); race && race->IsChildRace()) {
				return std::format("child race {}", race->GetFormEditorID());
			}
		}
		const float alpha = a_player->GetAlpha();
		if (alpha < g_alphaBelow) {
			return std::format("player alpha {:.2f}", alpha);
		}
		return {};
	}

	void Hold(const std::string& a_reason)
	{
		const auto now = NowMs();
		if (now < g_nextTryMs) {
			return;
		}
		const auto result = g_api->RequestCameraControl(SKSE::GetPluginHandle());
		switch (result) {
		case SmoothCamAPI::APIResult::OK:
		case SmoothCamAPI::APIResult::AlreadyGiven:
			g_holding = true;
			g_takenReported = false;
			if (g_log) {
				SKSE::log::info("Holding SmoothCam's camera ({}); the cinematic conversation camera stands down", a_reason);
			}
			return;
		case SmoothCamAPI::APIResult::AlreadyTaken:
			// Usually CCC itself, staging a conversation that was already running when the scene began.
			if (g_log && !std::exchange(g_takenReported, true)) {
				SKSE::log::info("Wanted the camera ({}), but plugin {} holds it; retrying until it lets go", a_reason,
					static_cast<std::uint32_t>(g_api->GetCameraOwner()));
			}
			break;
		default:
			if (g_log && !std::exchange(g_takenReported, true)) {
				SKSE::log::warn("SmoothCam refused camera control (result {}); retrying", static_cast<std::uint32_t>(result));
			}
			break;
		}
		g_nextTryMs = now + kRetryMs;
	}

	void Release()
	{
		const auto result = g_api->ReleaseCameraControl(SKSE::GetPluginHandle());
		g_holding = false;
		if (g_log) {
			SKSE::log::info("Released SmoothCam's camera (result {}); the cinematic conversation camera may film again",
				static_cast<std::uint32_t>(result));
		}
	}

	// 1.3.0: the prologue stays in first person (2026-12-07). Players were put in third person on the ship
	// before the race menu, showing Enderal's placeholder male (curator; Skycap: the first-person key then
	// "zooms in slightly and deletes the head"), and the race menu also hands the camera back in third person
	// (trace: engine camera 9 on the first frame after it closed). The cause before the menu is not traced yet:
	// every engine camera-state change before character creation is logged, and while the game runs (no menu
	// open) a third-person camera is put back in first person - logged each time, so the next log names it.
	// Once more on the frame character creation ends, if this session saw the prologue.
	bool          g_sawChargen{ false };
	bool          g_firstPersonPrologue{ true };
	std::uint32_t g_lastCamState{ 0xFFFFFFFF };
	std::uint32_t g_forced{ 0 };

	// The cause, found 2026-12-07: Immersive Equipping Animations' player alias (IDA_Dress_Ref_AliasScript,
	// OnObjectEquipped) calls Game.ForceThirdPerson() to show a dressing animation whenever something is
	// equipped in first person. The ship scene dresses the placeholder, so it forced third person there, and
	// Improved Camera turned that into its headless head camera (curator's screenshot, Rocio's lines). Its
	// two switches, EnableAnimation and F_EnableAnimation, are held at 0 before character creation and set
	// back to 1 (the plugin's default) when it ends in a session that saw the prologue. Nothing in that mod
	// is edited.
	constexpr std::string_view kIEAPlugin = "Immersive Equipping Animations.esp"sv;
	constexpr RE::FormID        kIEAGlobals[] = { 0x806, 0xD71 };  // EnableAnimation, F_EnableAnimation

	void SetEquipAnimations(bool a_on)
	{
		auto* dh = RE::TESDataHandler::GetSingleton();
		if (!dh) {
			return;
		}
		for (const auto id : kIEAGlobals) {
			auto* glob = dh->LookupForm<RE::TESGlobal>(id, kIEAPlugin);
			if (!glob) {
				continue;
			}
			const float want = a_on ? 1.0f : 0.0f;
			if (glob->value != want) {
				glob->value = want;
				if (g_log) {
					SKSE::log::info("Immersive Equipping Animations {} {} ({})", glob->GetFormEditorID(),
						a_on ? "back on after character creation" : "off before character creation", want);
				}
			}
		}
	}

	void KeepFirstPersonInPrologue(bool a_beforeChargen)
	{
		auto* camera = RE::PlayerCamera::GetSingleton();
		if (!camera || !camera->currentState) {
			return;
		}
		const auto state = static_cast<std::uint32_t>(camera->currentState->id);
		// 1.4.0: logged for the whole ship quest (MQP02 running), not only before character creation, with what
		// the player was doing: the curator saw third person from Sirius's line before the fight until the charge,
		// in a window where every HUD-driven trace was blind.
		const auto* mqp02 = RE::TESForm::LookupByID<RE::TESQuest>(kMQP02);
		const bool  onShip = mqp02 && mqp02->IsEnabled() && !mqp02->IsStopping() && !mqp02->IsCompleted();
		if ((a_beforeChargen || onShip) && state != g_lastCamState && g_log) {
			auto*       player = RE::PlayerCharacter::GetSingleton();
			auto*       ui = RE::UI::GetSingleton();
			std::string menus;
			if (ui) {
				for (const auto name : { RE::DialogueMenu::MENU_NAME, RE::RaceSexMenu::MENU_NAME, RE::LoadingMenu::MENU_NAME, RE::FaderMenu::MENU_NAME }) {
					if (ui->IsMenuOpen(name)) {
						menus += std::format(" {}", name);
					}
				}
			}
			SKSE::log::info("Prologue: engine camera state {} -> {} (MQP02 stage {}, sneaking {}, weapon state {}, controls move {} look {} pov {}, menus:{})",
				g_lastCamState, state, mqp02 ? mqp02->GetCurrentStageID() : 0,
				player ? player->IsSneaking() : false,
				player ? static_cast<int>(player->AsActorState()->GetWeaponState()) : -1,
				RE::ControlMap::GetSingleton() ? RE::ControlMap::GetSingleton()->IsMovementControlsEnabled() : false,
				RE::ControlMap::GetSingleton() ? RE::ControlMap::GetSingleton()->IsLookingControlsEnabled() : false,
				RE::ControlMap::GetSingleton() ? RE::ControlMap::GetSingleton()->IsPOVSwitchControlsEnabled() : false,
				menus.empty() ? " none" : menus);
		}
		g_lastCamState = state;
		if (!g_firstPersonPrologue) {
			return;
		}
		const bool justDone = !a_beforeChargen && std::exchange(g_sawChargen, false);
		if (justDone && g_log) {
			if (auto* pc = RE::PlayerCharacter::GetSingleton()) {
				const auto pos = pc->GetPosition();
				SKSE::log::info("Character creation done; player at ({:.1f}, {:.1f}, {:.1f})", pos.x, pos.y, pos.z);
			}
		}
		if (a_beforeChargen) {
			g_sawChargen = true;
		}
		if (a_beforeChargen) {
			SetEquipAnimations(false);
		} else if (justDone) {
			SetEquipAnimations(true);
		}
		// The per-frame switch back to first person was removed the same day: during the ship's wake-up idles
		// (TG05_Knockout / TG05_GetUp) the engine held third person with no script call, the switch never stuck
		// (#600 in 10 s) and broke the get-up, so the race menu opened on a player still lying in the wall.
		// Only the one switch when the race menu closes is kept.
		if (!justDone) {
			return;
		}
		if (!camera->IsInThirdPerson()) {
			return;
		}
		if (auto* ui = RE::UI::GetSingleton(); ui && (ui->GameIsPaused() || ui->IsMenuOpen(RE::RaceSexMenu::MENU_NAME))) {
			return;
		}
		camera->ForceFirstPerson();
		++g_forced;
		if (g_log && (g_forced <= 20 || g_forced % 600 == 0)) {
			SKSE::log::info("{}: the camera was in third person, back to first person (#{})",
				"Character creation done", g_forced);
		}
	}

	// 1.4.0: where the race menu opens (2026-12-07, curator: "the placement of where the character is, is the
	// issue"). WakeUp() moves the player to MQP02_D0_PlayerStartMarker 0775F8, in the cabin's corner, and the
	// knock-out / get-up clips carry no root motion (animationdatasinglefile.txt, clips 841/842: translation
	// 0 0 0), so the race menu opened with the character half inside the walls. While MQP02 is at stage 7
	// (WakeUp running, the screen held black by FadeToBlackHOLDIMod), a player within 60 units of that marker is
	// set down on SureAI's unused PlayerMoveToMarker 0775F2, 73 units out into the room toward Sirius (own height
	// and heading kept). Once per session. The first build did it when the race menu opened, which never ran:
	// PlayerCharacter::Update is not called while the race menu pauses the game.
	// 1.4.1 (2026-12-07, curator: still half in the wall): 1.4.0's SetPosition moved only the reference, not the
	// player's character controller; the race menu closed with the player at (300, -271), back near the corner
	// (319, -283). Now a real MoveTo onto the marker (what WakeUp itself uses, controller included), and from
	// stage 7 until the race menu opens (stage 15) the player is put back on it if they drift over 30 units
	// (at most 3 times, each logged).
	bool g_chargenSpot{ true };
	bool g_chargenMoved{ false };
	int  g_chargenReplaced{ 0 };

	void MoveForChargen(RE::PlayerCharacter* a_player, bool a_beforeChargen)
	{
		if (!g_chargenSpot || !a_beforeChargen) {
			return;
		}
		const auto* mqp02 = RE::TESForm::LookupByID<RE::TESQuest>(kMQP02);
		const auto  stage = mqp02 ? mqp02->GetCurrentStageID() : 0;
		if (stage < 7 || stage > 15) {
			return;
		}
		auto* dh = RE::TESDataHandler::GetSingleton();
		auto* start = dh ? dh->LookupForm<RE::TESObjectREFR>(0x0775F8, "Skyrim.esm"sv) : nullptr;
		auto* spot = dh ? dh->LookupForm<RE::TESObjectREFR>(0x0775F2, "Skyrim.esm"sv) : nullptr;
		if (!start || !spot) {
			if (!g_chargenMoved) {
				g_chargenMoved = true;
				SKSE::log::info("Wake-up: a cabin marker is missing, the player is not moved");
			}
			return;
		}
		if (a_player->GetParentCell() != spot->GetParentCell()) {
			return;
		}
		const auto  pos = a_player->GetPosition();
		const auto  t = spot->GetPosition();
		if (!g_chargenMoved) {
			const auto s = start->GetPosition();
			if (stage != 7 || std::hypot(pos.x - s.x, pos.y - s.y) > 60.0f) {
				return;  // WakeUp has not moved the player to the corner marker yet
			}
			g_chargenMoved = true;
			a_player->MoveTo(spot);
			const auto now = a_player->GetPosition();
			SKSE::log::info("Wake-up (screen black): player on the corner marker at ({:.1f}, {:.1f}, {:.1f}), moved to PlayerMoveToMarker ({:.1f}, {:.1f}, {:.1f}), now at ({:.1f}, {:.1f}, {:.1f})",
				pos.x, pos.y, pos.z, t.x, t.y, t.z, now.x, now.y, now.z);
			return;
		}
		const float d = std::hypot(pos.x - t.x, pos.y - t.y);
		if (d <= 30.0f || g_chargenReplaced >= 3) {
			return;
		}
		++g_chargenReplaced;
		a_player->MoveTo(spot);
		SKSE::log::info("Wake-up: player drifted {:.1f} units off the marker to ({:.1f}, {:.1f}, {:.1f}) at MQP02 stage {}, moved back (#{})",
			d, pos.x, pos.y, pos.z, stage, g_chargenReplaced);
	}

	void Check(RE::PlayerCharacter* a_player)
	{
		const auto* camera = RE::PlayerCamera::GetSingleton();
		const bool  beforeChargen = !BeforeChargenReason().empty();
		KeepFirstPersonInPrologue(beforeChargen);
		MoveForChargen(a_player, beforeChargen);
		if (g_hideBody && camera && camera->IsInFirstPerson() && beforeChargen) {
			HideBody(a_player);
		} else {
			ShowBody();
		}

		if (!g_api) {
			return;
		}
		const auto reason = StandDownReason(a_player);
		const bool wanted = !reason.empty();
		if (wanted != g_wanted) {
			g_wanted = wanted;
			g_nextTryMs = 0;
			g_takenReported = false;
		}
		if (wanted && !g_holding) {
			Hold(reason);
		} else if (!wanted && g_holding) {
			Release();
		}
	}

	// Actor::Update (vfunc 0xAD) on the player's vtable: once per frame while the game runs.
	struct PlayerUpdate
	{
		static void thunk(RE::PlayerCharacter* a_this, float a_delta)
		{
			Check(a_this);
			func(a_this, a_delta);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	// GetPrivateProfileInt can't be used: a relative path is looked up in the Windows directory, and a
	// UTF-8 BOM glues itself to the first section header (ZenBlockReleaseFix 1.0.0). Parse it ourselves.
	std::uint32_t ReadIniInt(const char* a_path, std::string_view a_section, std::string_view a_key, std::uint32_t a_default)
	{
		std::ifstream file{ a_path };
		if (!file) {
			return a_default;
		}
		const auto trim = [](std::string_view s) {
			const auto b = s.find_first_not_of(" \t\r");
			const auto e = s.find_last_not_of(" \t\r");
			return b == std::string_view::npos ? std::string_view{} : s.substr(b, e - b + 1);
		};
		const auto iequals = [](std::string_view a, std::string_view b) {
			return std::ranges::equal(a, b, [](char x, char y) { return std::tolower(static_cast<unsigned char>(x)) == std::tolower(static_cast<unsigned char>(y)); });
		};
		std::string line;
		bool        inSection = false;
		bool        first = true;
		while (std::getline(file, line)) {
			std::string_view view{ line };
			if (first && view.starts_with("\xEF\xBB\xBF"sv)) {
				view.remove_prefix(3);
			}
			first = false;
			view = trim(view);
			if (view.empty() || view.front() == ';' || view.front() == '#') {
				continue;
			}
			if (view.front() == '[') {
				const auto end = view.find(']');
				inSection = end != std::string_view::npos && iequals(trim(view.substr(1, end - 1)), a_section);
				continue;
			}
			const auto eq = view.find('=');
			if (!inSection || eq == std::string_view::npos || !iequals(trim(view.substr(0, eq)), a_key)) {
				continue;
			}
			const auto value = trim(view.substr(eq + 1));
			std::uint32_t result{};
			if (std::from_chars(value.data(), value.data() + value.size(), result).ec == std::errc{}) {
				return result;
			}
			return a_default;
		}
		return a_default;
	}

	void LoadSettings()
	{
		const auto scalePct = ReadIniInt(kIniPath, "General"sv, "ScaleBelowPct"sv, 90);
		const auto alphaPct = ReadIniInt(kIniPath, "General"sv, "AlphaBelowPct"sv, 99);
		g_scaleBelow = static_cast<float>(scalePct) / 100.0f;
		g_alphaBelow = static_cast<float>(alphaPct) / 100.0f;
		g_childRace = ReadIniInt(kIniPath, "General"sv, "ChildRace"sv, 1) != 0;
		g_beforeChargen = ReadIniInt(kIniPath, "General"sv, "BeforeChargen"sv, 1) != 0;
		g_hideBody = ReadIniInt(kIniPath, "General"sv, "HideBodyBeforeChargen"sv, 1) != 0;
		g_log = ReadIniInt(kIniPath, "General"sv, "Log"sv, 1) != 0;
		g_firstPersonPrologue = ReadIniInt(kIniPath, "General"sv, "FirstPersonInPrologue"sv, 1) != 0;
		g_chargenSpot = ReadIniInt(kIniPath, "General"sv, "ChargenSpot"sv, 1) != 0;
		SKSE::log::info("ScaleBelowPct={} AlphaBelowPct={} ChildRace={} BeforeChargen={} HideBodyBeforeChargen={} FirstPersonInPrologue={} Log={}",
			scalePct, alphaPct, g_childRace, g_beforeChargen, g_hideBody, g_firstPersonPrologue, g_log);
	}
}

SKSE_PLUGIN_LOAD(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse);
	SKSE::log::info("ZenCCCStandDown 1.4.1 loading, runtime {}", REL::Module::get().version().string());
	LoadSettings();

	const auto* messaging = SKSE::GetMessagingInterface();
	const bool  registered = SmoothCamAPI::RegisterInterfaceLoaderCallback(messaging,
		[](void* a_instance, SmoothCamAPI::InterfaceVersion a_version) {
			// Every version derives from IVSmoothCam1, which holds the camera calls.
			g_api = reinterpret_cast<SmoothCamAPI::IVSmoothCam1*>(a_instance);
			SKSE::log::info("SmoothCam interface obtained (V{})", static_cast<int>(a_version) + 1);
		});
	if (!registered) {
		SKSE::log::warn("SmoothCam callback registration failed; nothing will be done");
	}

	messaging->RegisterListener([](SKSE::MessagingInterface::Message* a_msg) {
		if (a_msg->type == SKSE::MessagingInterface::kPostPostLoad) {
			// V2, as CCC asks for: proven against the SmoothCam this list ships.
			if (!SmoothCamAPI::RequestInterface(SKSE::GetMessagingInterface(), SmoothCamAPI::InterfaceVersion::V2)) {
				SKSE::log::warn("SmoothCam is not loaded; CCC then takes the camera directly and this plugin cannot stop it");
			}
		}
	});

	REL::Relocation<std::uintptr_t> vtbl{ RE::VTABLE_PlayerCharacter[0] };
	PlayerUpdate::func = vtbl.write_vfunc(0xAD, PlayerUpdate::thunk);
	SKSE::log::info("PlayerCharacter::Update hooked");
	return true;
}
