#include "pch.h"

#include <chrono>
#include <cmath>
#include <cstdio>
#include <mutex>
#include <unordered_map>

// Muskets should be powerful but slow to use, bows agile. Two changes, both for muskets only: the
// right-hand weapon is a crossbow (Ordo's muskets are AnimationType Crossbow) whose record comes from
// one of [Muskets] Plugins. Bows and Enderal SE - Crossbows' crossbows are untouched.
//
// 1. No dodge straight after a shot. TK Dodge NG (itahol/TK-Dodge-NG, TKRE.cpp canDodge) only refuses
//    a dodge while the attack state is not kNone, but the engine returns a musket to kNone ~1.6 s after
//    the shot while DAR Rifles' musket release clip runs 2.4 s (arrowRelease@0.133, reload sound@1.6).
//    A dodge in that gap cut the visible reload short. TK starts a dodge with
//    player->NotifyAnimationGraph("TKDodge<Dir>"), and charges stamina only on the resulting
//    TKDR_DodgeStart animation event, so this plugin drops those events for LockAfterShotMs after the
//    shot (kBowReleasing/kBowReleased) while a drawn musket is still in hand.
//    1.1.0: since the 1.7.104 update the list's TK ini sets enableDodgeAttackCancel = true, so TK
//    accepts a dodge in ANY attack state and a dodge right after the shot interrupts the reload
//    outright. The lock now also holds while the musket is still in its post-shot cycle (kBowReleasing
//    .. kBowFollowThrough, kBowAttached = the reload), whatever the timer says, up to MaxLockMs.
//
// 2. Slower movement while aiming. Bows and crossbows share NPC_BowDrawn_MT 03580C, so a record edit
//    cannot single out muskets. While a musket is raised or held aimed (kBowDraw, kBowDrawn) the
//    player's SpeedMult is lowered by SpeedMultPenalty, and restored the moment aiming ends. A SpeedMult
//    change only takes effect once the engine recomputes movement speed, which a carry-weight change
//    forces. The penalty is lifted before every save (kSaveGame) and the amount still applied is kept in
//    the co-save and undone on load, so a save made mid-aim cannot keep it.
//
// 3. Reload on demand (1.2.0, 2026-11-03, curator: like the pistols, a musket reloads only when fire is pressed
//    again). Zenderal - Musket Ramrod Reload's shot clips carry no reload any more, and the engine fires a musket
//    whose shot did not reload it (traced, SpellAimTrace 1.4.1: five shots in 6.8 s, no reloadStart). So a shot
//    marks that musket empty; while it is drawn and empty, the engine's attack press (crossbowAttackStart, sent
//    through NotifyAnimationGraph) is dropped and reloadStart sent instead, which both 1hm graphs take from
//    1HM_Ready_State and CrossBow_AttackState into CrossBow_ReloadState (Zodd's reload clip). That state has no
//    reloadStart transition of its own, so presses while it plays are refused; a reload cut short leaves the graph
//    ready, and the next press starts it again. The reload clip's reloadStop (its clip trigger 0.195 s before the
//    end), heard through the player's BSAnimationGraphEvent sink, loads it. The empty musket is kept in the co-save.
//    1.3.0 (2026-11-03, curator: players unequipped a fired musket to skip the reload): 1.2.0 remembered only the last
//    musket a shot emptied, so firing a second musket made the first loaded again. Every musket put away empty is
//    now kept (by base form, with a count: two of the same musket are told apart only by number), and taken up again
//    it stays empty until its own reload. The engine does not say which of several alike it equips, so a loaded one
//    is assumed while the player has any (SyncHand).
//
// 4. Enemies' pistol reloads (1.4.0, 2026-11-11). Zenderal - Pistol Ramrod Reload's ZP_PistolReloadArmNPCEffect
//    reloads an NPC's empty flintlock pistol the way the player's script does: the hand's request variable
//    (fZenPistolReloadL/R) at 1, then bWantCast<side> false -> true, then M?h_SpellAimedStart and
//    M?h_SpellRelease_Event. The graph turns the edge into BeginCast<side> on its own update, enters its casting state,
//    and leaves it again on the next update unless an aimed cast has begun (CastStop). An NPC's graph takes the edge
//    ~0.1-0.2 s later than Papyrus sends the events, so they were refused (ZenPistolNPCTrace, 2026-11-11: of a dozen
//    reloads asked for, the one that played had its M?h_SpellAimedStart land in the same millisecond as
//    BeginCastLeft). So the graph's BeginCast<side> of a non-player actor whose request variable is set is answered at
//    once from that actor's BSAnimationGraphEvent sink with M?h_SpellAimedStart (+ MRh_SpellReady_Event, the right
//    hand's aimed cast releases only from its ready state) and M?h_SpellRelease_Event, as the engine answers its own
//    casts on the same thread. The AI's own casts leave the request variable at 0 and are untouched; the player is a
//    PlayerCharacter (its own vtable, sections 1-3) and never comes through here. 1.4.1: the request is cleared as it
//    is answered (one answer per reload: a second BeginCast with the request still set fired a real shot mid-reload).
//    1.5.0 (2026-11-12): while a reload it answered is still on that hand's cast (at most 5 s), the enemy's attack, bash
//    and block events are refused ([Pistols] NpcReloadBlockedEvents): a pistol-and-dagger bandit's AI swung ~1.6 s into
//    every reload, so none finished and only the script's 4 s fallback ever loaded its gun.
//
// 5. The gun points at the crosshair (1.8.0, 2026-12-06, curator: "I want the gun to point up towards the crosshair not
//    the crosshair to move to the barrel"; first person: "I want it static and the gun to behave the same when primed to
//    fire"). The HUD dot stays at the screen's centre. Each gun mesh's barrel line (a point and a direction in the frame
//    of the node the mesh hangs from) comes from ZenMusketHandling_Barrels.txt, generated by tools/01-build-barrel-lines.py:
//    a musket's line is its ADS eye line, a pistol's its bore. Every frame, after the game's own player update (where the
//    camera and both skeletons are placed), the line is put in the world and the gun moved onto the crosshair:
//    - first person, a musket at the eye (Sights): the first-person camera hangs off NPC Root while the arms hang off the
//      spine, so spine motion in the walk clips carried the sights ~6 deg off the dot; NPC Spine2 is moved rigidly so the
//      eye line lies on the camera's ray again;
//    - pistols in both views and third-person muskets (Point): the upper arm (pistol) or NPC Spine2 (musket) is turned
//      so the barrel points at what the crosshair's ray meets.
//    The bone's local transform is written and its subtree updated; the next frame's animation writes it again (a pose
//    the game left alone is put back first, so nothing piles up). 1.8.1: the correction is held by state alone (aimed, not
//    sprinting), eased in and out over BlendTime; 1.8.0 faded it with the error, which flickered. 1.8.2: the moved
//    nodes' previousWorld (motion vectors for DLSS / frame generation) is last frame's drawn pose, not the uncorrected
//    one (UpdateKeepPrevious); the gun had smeared in every generated frame. 1.8.3: first person is corrected right
//    before the frame is drawn (the Renderer::Begin call in Main::Draw, ID 36555 +0x47), after every update of the
//    frame; third person stays in the player update. 1.8.4: the first-person arms and gun are drawn from their own
//    camera: ID 107123 places the 1P NiCamera at the first-person camera node (FirstPersonState::firstPersonCameraObj,
//    read by ID 36561 +0x368 through ID 50786) with the world camera's rotation. Improved Camera moves only the world
//    camera, and while strafing its head camera is ~16 units beside that node, so the eye line laid on the world
//    camera's ray was drawn 16 units beside the dot, parallel to it (recording 2026-12-06 16.05; 1.8.3's theory, IC's
//    ResolveWeaponPositions, was wrong: the log still read 16 units right before drawing). First person now aims along
//    the 1P camera's ray; what the dot is on is still traced from the world camera.
//    1.7.0/1.7.1 moved the dot onto the barrel instead and aimed the shot there: a misreading of the request, removed.

SKSEPluginInfo(
	.Version = REL::Version{ 1, 8, 4, 0 },
	.Name = "ZenMusketHandling"sv,
	.Author = "Zenderal"sv,
	.StructCompatibility = SKSE::StructCompatibility::Independent,
	.RuntimeCompatibility = SKSE::VersionIndependence::AddressLibrary)

namespace
{
	constexpr auto          kIniPath = "Data/SKSE/Plugins/ZenMusketHandling.ini";
	constexpr std::uint32_t kCosaveId = 'ZMSH';
	constexpr std::uint32_t kCosaveSlow = 'SLOW';
	constexpr std::uint32_t kCosaveEmpty = 'EMPT';
	constexpr std::uint32_t kCosaveVersion = 1;
	constexpr std::uint32_t kCosaveEmptyVersion = 2;  // 1.2.0 wrote version 1: one FormID

	std::uint32_t            g_lockAfterShotMs{ 2300 };
	std::uint32_t            g_maxLockMs{ 5000 };  // a stuck attack state never locks the dodge for longer
	std::vector<std::string> g_blockedEventPrefixes{ "TKDodge" };
	float                    g_speedMultPenalty{ 35.0f };
	// 1.6.0 (AmiableGlobe 2026-11-20: Prophecy's Run and Gun says full speed while aiming, and this penalty still
	// applied): [Aim] NoPenaltyPerk = "<plugin>|<hex id>"; with that perk the player keeps full speed while aiming
	std::string              g_noPenaltyPerkSpec;
	RE::BGSPerk*             g_noPenaltyPerk{ nullptr };
	bool                     g_noPenaltyPerkLooked{ false };
	std::vector<std::string> g_musketPlugins{ "OrdoLegionisMuskets.esp" };
	bool                     g_log{ true };
	bool                     g_onDemand{ true };
	std::vector<std::string> g_attackEvents{ "crossbowAttackStart" };
	std::string              g_reloadEvent{ "reloadStart" };
	std::string              g_loadedEvent{ "reloadStop" };
	bool                     g_npcPistolReload{ true };  // section 4
	// Section 4, 1.5.0: an enemy whose pistol reload this plugin started cannot attack, bash or block until that reload
	// ends (the hand's cast is over) or kNpcReloadGuardMs pass: by FormID, the hand and when it was answered.
	std::vector<std::string> g_npcReloadBlockedEvents{ "attackStart", "attackPowerStart", "bashStart", "bashPowerStart",
		"blockStart" };
	constexpr std::uint64_t  kNpcReloadGuardMs = 5000;
	struct NpcReload
	{
		bool          left;
		std::uint64_t answeredMs;
	};
	std::mutex                               g_npcReloadLock;
	std::unordered_map<RE::FormID, NpcReload> g_npcReloads;

	// Section 5 settings ([GunAim])
	bool  g_gunAim{ true };
	bool  g_aimSights{ true };            // first person: a musket's sight line laid on the camera's ray
	bool  g_aimPoint{ true };             // pistols, and third-person muskets: the barrel at the crosshair's point
	float g_sightsMaxAngle{ 45.0f }, g_sightsMaxOffset{ 60.0f };  // past these the gun is taken as lowered
	float g_pointMaxAngle{ 45.0f };
	float g_minAimDistance{ 400.0f };     // the crosshair point is at least this far past the turned bone
	float g_aimBlendTime{ 0.15f };
	float g_aimDistance{ 8000.0f };       // the crosshair ray's length
	float g_aimTraceSeconds{ 2.0f };      // a log line this often while a gun is turned (0 = only on/off)
	std::atomic<std::uint64_t> g_reloadSentMs{ 0 };  // our reloadStart was taken; cleared by g_loadedEvent (section 5)

	std::uint64_t         g_shotAtMs{ 0 };  // 0 = no musket shot being locked out
	// The musket in the right hand (drawn or not, 0 = none) and whether it is empty, loaded by its reload's
	// g_loadedEvent (graph events arrive on worker threads); the empty muskets out of the hand by base form, counted
	// (main thread only: Update and the co-save callbacks).
	std::atomic<RE::FormID>             g_handForm{ 0 };
	std::atomic<bool>                   g_handEmpty{ false };
	std::map<RE::FormID, std::uint32_t> g_stowedEmpty;
	RE::ATTACK_STATE_ENUM g_prevState{ RE::ATTACK_STATE_ENUM::kNone };
	float                 g_appliedPenalty{ 0.0f };  // SpeedMult currently taken away by this plugin (temporary modifier, as magic effects use)

	std::uint64_t NowMs() { return ::GetTickCount64(); }

	bool IEquals(std::string_view a, std::string_view b)
	{
		return std::ranges::equal(a, b, [](char x, char y) { return std::tolower(static_cast<unsigned char>(x)) == std::tolower(static_cast<unsigned char>(y)); });
	}

	bool StartsWithAny(std::string_view a_name, const std::vector<std::string>& a_prefixes)
	{
		return std::ranges::any_of(a_prefixes, [&](const std::string& p) {
			return a_name.size() >= p.size() && IEquals(a_name.substr(0, p.size()), p);
		});
	}

	// The right-hand musket, drawn or not
	RE::TESObjectWEAP* EquippedMusket(RE::PlayerCharacter* a_player)
	{
		auto* object = a_player->GetEquippedObject(false);
		auto* weap = object ? object->As<RE::TESObjectWEAP>() : nullptr;
		if (!weap || !weap->IsCrossbow()) {
			return nullptr;
		}
		const auto* file = weap->GetFile(0);
		if (!file) {
			return nullptr;
		}
		const auto name = file->GetFilename();
		return std::ranges::any_of(g_musketPlugins, [&](const std::string& p) { return IEquals(name, p); }) ? weap : nullptr;
	}

	// The right-hand musket, if one is drawn
	const RE::TESObjectWEAP* DrawnMusket(RE::PlayerCharacter* a_player)
	{
		const auto* state = a_player->AsActorState();
		if (!state || state->GetWeaponState() != RE::WEAPON_STATE::kDrawn) {
			return nullptr;
		}
		return EquippedMusket(a_player);
	}

	bool HoldingDrawnMusket(RE::PlayerCharacter* a_player) { return DrawnMusket(a_player) != nullptr; }

	bool HoldingEmptyMusket(RE::PlayerCharacter* a_player)
	{
		const auto* weap = g_handEmpty ? DrawnMusket(a_player) : nullptr;
		return weap && weap->GetFormID() == g_handForm.load();
	}

	// The musket in hand changed (seen once a frame, so a swap and back inside a menu changes nothing): an empty one
	// put away is kept in g_stowedEmpty, and the one taken up is empty if every one of its form the player has out of
	// the hand is (the count includes it; one sold or dropped counts as a loaded one gone)
	void SyncHand(RE::PlayerCharacter* a_player)
	{
		auto*            weap = EquippedMusket(a_player);
		const RE::FormID now = weap ? weap->GetFormID() : 0;
		const RE::FormID was = g_handForm;
		if (now == was) {
			return;
		}
		if (was && g_handEmpty) {
			const auto kept = ++g_stowedEmpty[was];
			if (g_log) {
				SKSE::log::info("Musket {:08X} put away empty ({} of its form)", was, kept);
			}
		}
		bool empty = false;
		if (const auto it = g_stowedEmpty.find(now); now && it != g_stowedEmpty.end()) {
			const auto counts = a_player->GetInventoryCounts([&](RE::TESBoundObject& a_obj) { return &a_obj == weap; });
			const auto found = counts.find(weap);
			const auto owned = static_cast<std::uint32_t>(std::max(1, found != counts.end() ? found->second : 1));
			it->second = std::min(it->second, owned);
			empty = it->second >= owned;
			if (empty) {
				--it->second;
			}
			if (g_log) {
				SKSE::log::info("Musket {:08X} taken up {} ({} of {} out of the hand were empty)", now,
					empty ? "EMPTY" : "loaded", it->second + (empty ? 1 : 0), owned);
			}
			if (it->second == 0) {
				g_stowedEmpty.erase(it);
			}
		}
		g_handForm = now;
		g_handEmpty = empty;
	}

	bool DodgeLocked()
	{
		if (g_shotAtMs == 0) {
			return false;
		}
		auto* player = RE::PlayerCharacter::GetSingleton();
		const auto elapsed = player ? NowMs() - g_shotAtMs : 0;
		if (!player || elapsed >= g_maxLockMs || !HoldingDrawnMusket(player)) {
			g_shotAtMs = 0;
			return false;
		}
		if (elapsed < g_lockAfterShotMs) {
			return true;
		}
		using enum RE::ATTACK_STATE_ENUM;
		const auto attack = player->AsActorState()->GetAttackState();
		const bool reloading = attack == kBowReleasing || attack == kBowReleased || attack == kBowAttached ||
		                       attack == kBowNextAttack || attack == kBowFollowThrough;
		if (!reloading) {
			g_shotAtMs = 0;
		}
		return reloading;
	}

	void NudgeMovementSpeed(RE::PlayerCharacter* a_player)
	{
		// The engine recomputes movement speed when carry weight changes; SpeedMult alone waits for that.
		auto* avs = a_player->AsActorValueOwner();
		avs->ModActorValue(RE::ACTOR_VALUE_MODIFIER::kTemporary, RE::ActorValue::kCarryWeight, 0.1f);
		avs->ModActorValue(RE::ACTOR_VALUE_MODIFIER::kTemporary, RE::ActorValue::kCarryWeight, -0.1f);
	}

	void SetPenalty(RE::PlayerCharacter* a_player, float a_penalty)
	{
		if (a_penalty == g_appliedPenalty) {
			return;
		}
		a_player->AsActorValueOwner()->ModActorValue(RE::ACTOR_VALUE_MODIFIER::kTemporary, RE::ActorValue::kSpeedMult, g_appliedPenalty - a_penalty);
		g_appliedPenalty = a_penalty;
		NudgeMovementSpeed(a_player);
	}

	void Update(RE::PlayerCharacter* a_player)
	{
		const auto* state = a_player->AsActorState();
		if (!state) {
			return;
		}
		SyncHand(a_player);
		const auto attack = state->GetAttackState();
		const auto prev = std::exchange(g_prevState, attack);
		const bool musket = HoldingDrawnMusket(a_player);

		const auto isRelease = [](RE::ATTACK_STATE_ENUM s) {
			return s == RE::ATTACK_STATE_ENUM::kBowReleasing || s == RE::ATTACK_STATE_ENUM::kBowReleased;
		};
		if (musket && isRelease(attack) && !isRelease(prev)) {
			g_shotAtMs = NowMs();
			if (g_onDemand) {
				g_handEmpty = true;
			}
			if (g_log) {
				SKSE::log::info("Musket shot: dodge locked for {} ms{}", g_lockAfterShotMs,
					g_onDemand ? std::format(", {:08X} empty until reloaded", g_handForm.load()) : std::string{});
			}
		}

		const bool aiming = musket && (attack == RE::ATTACK_STATE_ENUM::kBowDraw || attack == RE::ATTACK_STATE_ENUM::kBowDrawn);
		if (!g_noPenaltyPerkLooked && !g_noPenaltyPerkSpec.empty()) {
			g_noPenaltyPerkLooked = true;
			const auto bar = g_noPenaltyPerkSpec.find('|');
			if (bar != std::string::npos) {
				const auto plugin = g_noPenaltyPerkSpec.substr(0, bar);
				const auto id = std::strtoul(g_noPenaltyPerkSpec.substr(bar + 1).c_str(), nullptr, 16);
				g_noPenaltyPerk = RE::TESDataHandler::GetSingleton()->LookupForm<RE::BGSPerk>(id, plugin);
			}
			SKSE::log::info("NoPenaltyPerk {} -> {}", g_noPenaltyPerkSpec, g_noPenaltyPerk ? "found" : "NOT found");
		}
		const bool exempt = g_noPenaltyPerk && a_player->HasPerk(g_noPenaltyPerk);
		SetPenalty(a_player, (aiming && !exempt) ? g_speedMultPenalty : 0.0f);
	}

	void AimGuns(RE::PlayerCharacter* a_player);  // section 5

	// Actor::Update (vfunc 0xAD) on the player's vtable: once per frame while the game runs.
	struct PlayerUpdate
	{
		static void thunk(RE::PlayerCharacter* a_this, float a_delta)
		{
			func(a_this, a_delta);
			Update(a_this);
			AimGuns(a_this);  // section 5: third person here; first person waits for RendererBegin
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	// IAnimationGraphManagerHolder::NotifyAnimationGraph (vfunc 0x01) on the player's vtable [3]. TK Dodge
	// sends its dodge through this; a dropped event plays nothing and costs no stamina. The engine sends the
	// attack press through it too: on an empty musket that becomes the reload (3.).
	struct PlayerNotifyAnimationGraph
	{
		static bool thunk(RE::IAnimationGraphManagerHolder* a_this, const RE::BSFixedString& a_eventName)
		{
			const std::string_view name{ a_eventName.c_str() ? a_eventName.c_str() : "" };
			if (g_onDemand && g_handEmpty && StartsWithAny(name, g_attackEvents)) {
				auto* player = RE::PlayerCharacter::GetSingleton();
				if (player && HoldingEmptyMusket(player)) {
					// refused while the reload plays (its state takes no reloadStart), so a held or repeated
					// press restarts nothing; the empty musket never fires
					const bool started = func(a_this, RE::BSFixedString{ g_reloadEvent.c_str() });
					if (started) {
						g_reloadSentMs = NowMs();
					}
					if (started && g_log) {
						SKSE::log::info("{} on empty musket {:08X}: {} sent instead", name, g_handForm.load(), g_reloadEvent);
					}
					return false;
				}
			}
			const bool dodge = StartsWithAny(name, g_blockedEventPrefixes);
			if (dodge && DodgeLocked()) {
				if (g_log) {
					SKSE::log::info("Dropped {} {} ms after a musket shot", name, NowMs() - g_shotAtMs);
				}
				return false;
			}
			return func(a_this, a_eventName);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	// BSTEventSink<BSAnimationGraphEvent>::ProcessEvent (vfunc 0x01) on the player's vtable [2]: every event the
	// player's graphs (1P and 3P) send. The reload clip's g_loadedEvent loads the empty musket.
	struct PlayerGraphEvent
	{
		static RE::BSEventNotifyControl thunk(RE::BSTEventSink<RE::BSAnimationGraphEvent>* a_this, const RE::BSAnimationGraphEvent* a_event,
			RE::BSTEventSource<RE::BSAnimationGraphEvent>* a_source)
		{
			if (a_event && a_event->tag.c_str() && IEquals(a_event->tag.c_str(), g_loadedEvent)) {
				g_reloadSentMs = 0;
			}
			if (g_handEmpty && a_event && a_event->tag.c_str() && IEquals(a_event->tag.c_str(), g_loadedEvent)) {
				auto* player = RE::PlayerCharacter::GetSingleton();
				if (player && HoldingEmptyMusket(player)) {
					if (g_log) {
						SKSE::log::info("{}: musket {:08X} loaded", g_loadedEvent, g_handForm.load());
					}
					g_handEmpty = false;
				}
			}
			return func(a_this, a_event, a_source);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	// Section 4: BSTEventSink<BSAnimationGraphEvent>::ProcessEvent (vfunc 0x01) on the Character vtable [2], every
	// non-player actor's graph events. BeginCast<side> with that hand's reload request set: the aimed cast and its
	// release, sent at once.
	struct NpcGraphEvent
	{
		static RE::BSEventNotifyControl thunk(RE::BSTEventSink<RE::BSAnimationGraphEvent>* a_this, const RE::BSAnimationGraphEvent* a_event,
			RE::BSTEventSource<RE::BSAnimationGraphEvent>* a_source)
		{
			const auto result = func(a_this, a_event, a_source);
			if (!g_npcPistolReload || !a_event || !a_event->tag.c_str()) {
				return result;
			}
			const std::string_view tag{ a_event->tag.c_str() };
			const bool             left = IEquals(tag, "BeginCastLeft"sv);
			if (!left && !IEquals(tag, "BeginCastRight"sv)) {
				return result;
			}
			auto* actor = static_cast<RE::TESObjectREFR*>(a_this)->As<RE::Actor>();
			float request = 0.0f;
			if (!actor || actor->IsPlayerRef() ||
				!actor->GetGraphVariableFloat(left ? "fZenPistolReloadL"sv : "fZenPistolReloadR"sv, request) || request < 0.5f) {
				return result;
			}
			// 1.4.1: one answer per request. The script held its request (and bWantCast) for a second, the graph raised a
			// second BeginCast after the first cast was thrown away, and its answer fired a real shot mid-reload
			// (ZenPistolNPCTrace, 2026-11-11 22:06:26.8)
			actor->SetGraphVariableFloat(left ? "fZenPistolReloadL"sv : "fZenPistolReloadR"sv, 0.0f);
			const auto prefix = left ? "MLh_"s : "MRh_"s;
			const bool aimed = actor->NotifyAnimationGraph((prefix + "SpellAimedStart").c_str());
			const bool ready = left || actor->NotifyAnimationGraph("MRh_SpellReady_Event");
			const bool release = actor->NotifyAnimationGraph((prefix + "SpellRelease_Event").c_str());
			if (aimed && release) {
				std::scoped_lock l{ g_npcReloadLock };
				g_npcReloads[actor->GetFormID()] = NpcReload{ left, NowMs() };
			}
			if (g_log) {
				SKSE::log::info("NPC {:08X} '{}': {} with its pistol reload asked for: {}SpellAimedStart {}, {}SpellRelease_Event {}{}",
					actor->GetFormID(), actor->GetName(), tag, prefix, aimed ? "taken" : "REFUSED", prefix, release ? "taken" : "REFUSED",
					left ? "" : (ready ? " (ready taken)" : " (ready REFUSED)"));
			}
			return result;
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	// Section 4, 1.5.0: IAnimationGraphManagerHolder::NotifyAnimationGraph (vfunc 0x01) on the Character vtable [3]. An
	// enemy with a pistol and a melee weapon swung it ~1.6 s into nearly every reload (attackStart from its AI,
	// ZenPistolNPCTrace 2026-11-12: dagger bandit, ball and rod out, then the swing), so no reload ever finished. While a
	// reload this plugin answered is still on that hand's cast, its attack/bash/block events are refused.
	struct NpcNotifyAnimationGraph
	{
		static bool thunk(RE::IAnimationGraphManagerHolder* a_this, const RE::BSFixedString& a_eventName)
		{
			if (g_npcPistolReload && a_eventName.c_str() && StartsWithAny(a_eventName.c_str(), g_npcReloadBlockedEvents)) {
				auto* actor = static_cast<RE::TESObjectREFR*>(a_this)->As<RE::Actor>();
				if (actor && !actor->IsPlayerRef()) {
					std::optional<NpcReload> reload;
					{
						std::scoped_lock l{ g_npcReloadLock };
						if (auto it = g_npcReloads.find(actor->GetFormID()); it != g_npcReloads.end()) {
							reload = it->second;
						}
					}
					if (reload) {
						bool casting = false;
						actor->GetGraphVariableBool(reload->left ? "IsCastingLeft"sv : "IsCastingRight"sv, casting);
						if (casting && NowMs() - reload->answeredMs < kNpcReloadGuardMs) {
							if (g_log) {
								SKSE::log::info("NPC {:08X} '{}': {} refused, its pistol reload is playing ({} ms in)", actor->GetFormID(),
									actor->GetName(), a_eventName.c_str(), NowMs() - reload->answeredMs);
							}
							return false;
						}
						std::scoped_lock l{ g_npcReloadLock };
						g_npcReloads.erase(actor->GetFormID());   // the reload is over (or past the guard)
					}
				}
			}
			return func(a_this, a_eventName);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	// ---- Section 5: the gun points at the crosshair ----------------------------------------------------------------

	constexpr auto kBarrelPath = "Data/SKSE/Plugins/ZenMusketHandling_Barrels.txt";

	struct BarrelLine
	{
		bool         pistol{ false };
		RE::NiPoint3 origin;  // in the frame of the node the mesh hangs from (the mesh root's own transform applied)
		RE::NiPoint3 dir;
	};
	std::unordered_map<std::string, BarrelLine> g_barrels;

	// A model path as the generator keys it: lowercase, backslashes, no leading "meshes\"
	std::string ModelKey(std::string_view a_path)
	{
		std::string key;
		key.reserve(a_path.size());
		for (const char c : a_path) {
			key.push_back(c == '/' ? '\\' : static_cast<char>(std::tolower(static_cast<unsigned char>(c))));
		}
		if (key.starts_with("data\\")) {
			key.erase(0, 5);
		}
		if (key.starts_with("meshes\\")) {
			key.erase(0, 7);
		}
		return key;
	}

	void LoadBarrels()
	{
		std::ifstream file{ kBarrelPath };
		if (!file) {
			SKSE::log::warn("{} not found: guns are not turned onto the crosshair", kBarrelPath);
			return;
		}
		std::string line;
		while (std::getline(file, line)) {
			if (!line.empty() && line.back() == '\r') {
				line.pop_back();
			}
			if (line.empty() || line.front() == ';' || line.front() == '#') {
				continue;
			}
			std::vector<std::string> parts;
			for (const auto part : std::views::split(line, '|')) {
				parts.emplace_back(part.begin(), part.end());
			}
			BarrelLine b;
			if (parts.size() != 4 ||
				std::sscanf(parts[2].c_str(), "%f %f %f", &b.origin.x, &b.origin.y, &b.origin.z) != 3 ||
				std::sscanf(parts[3].c_str(), "%f %f %f", &b.dir.x, &b.dir.y, &b.dir.z) != 3 || b.dir.Unitize() < 0.5f) {
				SKSE::log::warn("{}: bad line '{}'", kBarrelPath, line);
				continue;
			}
			b.pistol = parts[1] == "pistol";
			g_barrels[ModelKey(parts[0])] = b;
		}
		SKSE::log::info("{} barrel lines read", g_barrels.size());
	}

	const BarrelLine* FindBarrel(const RE::TESModel* a_model)
	{
		const char* path = a_model ? a_model->GetModel() : nullptr;
		if (!path || !*path) {
			return nullptr;
		}
		const auto it = g_barrels.find(ModelKey(path));
		return it != g_barrels.end() ? &it->second : nullptr;
	}

	// The rendering camera: position and the camera root's axes (x right, y forward, z up)
	struct CameraFrame
	{
		RE::NiPoint3 pos, right, fwd, up;
	};

	std::optional<CameraFrame> GetCameraFrame()
	{
		auto* camera = RE::PlayerCamera::GetSingleton();
		auto* world = RE::Main::WorldRootCamera();
		if (!camera || !camera->cameraRoot || !world) {
			return std::nullopt;
		}
		const auto& r = camera->cameraRoot->world.rotate;
		return CameraFrame{ world->world.translate, { r.entry[0][0], r.entry[1][0], r.entry[2][0] },
			{ r.entry[0][1], r.entry[1][1], r.entry[2][1] }, { r.entry[0][2], r.entry[1][2], r.entry[2][2] } };
	}

	// 1.8.4: the camera the first-person pass draws the arms and gun from. ID 36561 (+0x368) reads it through ID 50786 =
	// the first-person camera state's node (FirstPersonState::firstPersonCameraObj, Camera1st), and ID 107123 puts the 1P
	// NiCamera there with the world camera's rotation. Improved Camera moves only the world camera (and only the 1P FOV
	// in 107123), so while strafing its head camera is ~16 units from this one: the eye line laid on the world camera's
	// ray was drawn 16 units beside the dot (1.8.0-1.8.3).
	RE::NiAVObject* FirstPersonCameraNode()
	{
		auto* pcam = RE::PlayerCamera::GetSingleton();
		if (!pcam) {
			return nullptr;
		}
		const auto& state = pcam->GetRuntimeData().cameraStates[RE::CameraState::kFirstPerson];
		auto*       fp = state ? static_cast<RE::FirstPersonState*>(state.get()) : nullptr;
		return fp ? fp->firstPersonCameraObj : nullptr;
	}

	float Degrees(float a_rad) { return a_rad * 57.29578f; }

	float AngleDeg(const RE::NiPoint3& a_u, const RE::NiPoint3& a_v)
	{
		return Degrees(std::atan2(a_u.Cross(a_v).Length(), a_u.Dot(a_v)));
	}

	// A pistol hand is aimed while its caster is busy and no reload of ours plays on it
	bool PistolHandAimed(RE::PlayerCharacter* a_player, bool a_left)
	{
		auto* caster = a_player->GetMagicCaster(a_left ? RE::MagicSystem::CastingSource::kLeftHand : RE::MagicSystem::CastingSource::kRightHand);
		if (!caster || caster->state.get() == RE::MagicCaster::State::kNone) {
			return false;
		}
		float reload = 0.0f;
		a_player->GetGraphVariableFloat(a_left ? "fZenPistolReloadL"sv : "fZenPistolReloadR"sv, reload);
		return reload < 0.5f;
	}

	bool MusketAimed(RE::PlayerCharacter* a_player, bool a_firstPerson)
	{
		using enum RE::ATTACK_STATE_ENUM;
		const auto attack = a_player->AsActorState()->GetAttackState();
		const auto sent = g_reloadSentMs.load();
		if (sent && NowMs() - sent < 6000) {
			return false;  // our on-demand reload is playing
		}
		if (attack == kBowDraw || attack == kBowDrawn || attack == kBowReleasing || attack == kBowReleased) {
			return true;
		}
		// first person: Zenderal - Musket Aim Fix holds every musket at the eye whenever it is drawn (its idle is the
		// aim), so it is kept on the sights outside an attack too; the reload's own states are left out
		return a_firstPerson && (attack == kNone);
	}

	// A gun in a hand: its barrel line in the world and whether it is aimed
	struct GunFound
	{
		const RE::TESObjectWEAP* weap{ nullptr };
		const BarrelLine*        line{ nullptr };
		RE::NiAVObject*          mount{ nullptr };  // the node the mesh hangs from (WEAPON / SHIELD)
		bool                     left{ false };
		bool                     aimed{ false };
		RE::NiPoint3             origin, dir;
	};

	bool LineInWorld(const RE::NiAVObject* a_mount, const BarrelLine& a_line, RE::NiPoint3& a_origin, RE::NiPoint3& a_dir)
	{
		const auto& node = a_mount->world;
		a_origin = node * a_line.origin;
		a_dir = node.rotate * a_line.dir;
		return a_dir.Unitize() > 1e-4f;
	}

	// A node transform that belongs near the camera (1.7.x, read on a HUD worker thread, sometimes found the first-person
	// skeleton at the world's origin; kept as a guard)
	bool SaneNode(const RE::NiTransform& a_node, const RE::NiPoint3& a_near)
	{
		const auto& r = a_node.rotate;
		bool        sane = std::isfinite(a_node.translate.x) && std::isfinite(a_node.translate.y) && std::isfinite(a_node.translate.z) &&
		            a_node.scale > 0.5f && a_node.scale < 2.0f && a_node.translate.GetDistance(a_near) < 1000.0f;
		for (int c = 0; sane && c < 3; ++c) {
			const float len = r.entry[0][c] * r.entry[0][c] + r.entry[1][c] * r.entry[1][c] + r.entry[2][c] * r.entry[2][c];
			sane = std::isfinite(len) && std::abs(len - 1.0f) < 0.05f;
		}
		return sane;
	}

	std::vector<GunFound> FindGuns(RE::PlayerCharacter* a_player, bool a_firstPerson, const CameraFrame& a_cam, std::string& a_why)
	{
		std::vector<GunFound> guns;
		const auto*           state = a_player->AsActorState();
		if (!state || state->GetWeaponState() != RE::WEAPON_STATE::kDrawn) {
			a_why = "weapon not drawn";
			return guns;
		}
		const auto& biped = a_player->GetBiped(a_firstPerson);
		if (!biped) {
			a_why = a_firstPerson ? "no 1P biped" : "no 3P biped";
			return guns;
		}
		a_why = "no gun with a barrel line in hand";
		for (std::uint32_t i = 0; i < RE::BIPED_OBJECTS::kTotal; ++i) {
			const auto& obj = biped->objects[i];
			auto*       weap = obj.item ? obj.item->As<RE::TESObjectWEAP>() : nullptr;
			auto*       clone = obj.partClone.get();
			if (!weap || !clone || !clone->parent) {
				continue;
			}
			const BarrelLine* line = FindBarrel(obj.part);
			if (!line && weap->firstPersonModelObject) {
				line = FindBarrel(weap->firstPersonModelObject);
			}
			if (!line) {
				line = FindBarrel(weap);
			}
			if (!line || std::ranges::any_of(guns, [&](const GunFound& g) { return g.mount == clone->parent; })) {
				continue;
			}
			if (!SaneNode(clone->parent->world, a_cam.pos)) {
				const auto& t = clone->parent->world.translate;
				a_why = std::format("hand node transform not sane (at {:.0f},{:.0f},{:.0f}, {:.0f} from the camera)", t.x, t.y, t.z, t.GetDistance(a_cam.pos));
				continue;
			}
			std::string_view parentName{ clone->parent->name.c_str() ? clone->parent->name.c_str() : "" };
			GunFound         gun;
			gun.weap = weap;
			gun.line = line;
			gun.mount = clone->parent;
			gun.left = i == RE::BIPED_OBJECTS::kShield || (parentName.size() >= 6 && IEquals(parentName.substr(0, 6), "shield"sv));
			gun.aimed = line->pistol ? PistolHandAimed(a_player, gun.left) :
			                           (!gun.left && EquippedMusket(a_player) == weap && MusketAimed(a_player, a_firstPerson));
			if (!LineInWorld(gun.mount, *line, gun.origin, gun.dir)) {
				continue;
			}
			guns.push_back(gun);
		}
		return guns;
	}

	// The point a ray meets (projectile layer; the player is passed through), or its far end
	RE::NiPoint3 TraceRay(RE::PlayerCharacter* a_player, const RE::NiPoint3& a_origin, const RE::NiPoint3& a_dir, float a_maxDist, bool& a_hit, float& a_dist)
	{
		a_hit = false;
		a_dist = a_maxDist;
		auto* cell = a_player->GetParentCell();
		auto* world = cell ? cell->GetbhkWorld() : nullptr;
		if (!world) {
			return a_origin + a_dir * a_maxDist;
		}
		const float s = RE::bhkWorld::GetWorldScale();
		float       start = 0.0f;
		for (int i = 0; i < 6 && start < a_maxDist; ++i) {
			const auto      from = a_origin + a_dir * start;
			const auto      to = a_origin + a_dir * a_maxDist;
			RE::bhkPickData pick;
			pick.rayInput.from = RE::hkVector4(from.x * s, from.y * s, from.z * s, 0.0f);
			pick.rayInput.to = RE::hkVector4(to.x * s, to.y * s, to.z * s, 0.0f);
			pick.rayInput.filterInfo.SetCollisionLayer(RE::COL_LAYER::kProjectile);
			{
				RE::BSReadLockGuard lock(world->worldLock);
				world->PickObject(pick);
			}
			if (!pick.rayOutput.HasHit()) {
				break;
			}
			const float dist = start + (a_maxDist - start) * pick.rayOutput.hitFraction;
			auto*       ref = RE::TESHavokUtilities::FindCollidableRef(*pick.rayOutput.rootCollidable);
			if (ref == a_player) {
				start = dist + 2.0f;  // through the player's own body
				continue;
			}
			a_hit = true;
			a_dist = dist;
			return a_origin + a_dir * dist;
		}
		return a_origin + a_dir * a_maxDist;
	}

	RE::NiMatrix3 Identity()
	{
		RE::NiMatrix3 m;
		for (int r = 0; r < 3; ++r) {
			for (int c = 0; c < 3; ++c) {
				m.entry[r][c] = r == c ? 1.0f : 0.0f;
			}
		}
		return m;
	}

	// Rotation by a_angle (radians) about a_axis, for column vectors (NiMatrix3 * NiPoint3)
	RE::NiMatrix3 AxisAngle(RE::NiPoint3 a_axis, float a_angle)
	{
		if (a_axis.Unitize() < 1e-6f || std::abs(a_angle) < 1e-7f) {
			return Identity();
		}
		const float   c = std::cos(a_angle), s = std::sin(a_angle), t = 1.0f - c;
		const float   x = a_axis.x, y = a_axis.y, z = a_axis.z;
		RE::NiMatrix3 m;
		m.entry[0][0] = t * x * x + c;
		m.entry[0][1] = t * x * y - s * z;
		m.entry[0][2] = t * x * z + s * y;
		m.entry[1][0] = t * x * y + s * z;
		m.entry[1][1] = t * y * y + c;
		m.entry[1][2] = t * y * z - s * x;
		m.entry[2][0] = t * x * z - s * y;
		m.entry[2][1] = t * y * z + s * x;
		m.entry[2][2] = t * z * z + c;
		return m;
	}

	// The shortest rotation taking unit a_from onto unit a_to, a_weight of the way
	RE::NiMatrix3 RotationBetween(const RE::NiPoint3& a_from, const RE::NiPoint3& a_to, float a_weight)
	{
		const auto  axis = a_from.Cross(a_to);
		const float angle = std::atan2(axis.Length(), a_from.Dot(a_to));
		return AxisAngle(axis, angle * a_weight);
	}

	// A bone pose this plugin wrote, and what it replaced
	struct Applied
	{
		RE::NiPointer<RE::NiAVObject> node;
		RE::NiPointer<RE::NiAVObject> root;  // keeps the whole tree (and so every parent pointer) alive until put back
		RE::NiTransform               before;
		RE::NiTransform               wrote;
	};
	// 1.8.3: by pass, each put back by its own pass: [0] the player update (third person), [1] before drawing (first person)
	std::array<std::vector<Applied>, 2> g_applied;

	bool SameTransform(const RE::NiTransform& a, const RE::NiTransform& b)
	{
		return std::memcmp(&a.rotate, &b.rotate, sizeof(a.rotate)) == 0 && std::memcmp(&a.translate, &b.translate, sizeof(a.translate)) == 0 &&
		       a.scale == b.scale;
	}

	// 1.8.2: motion vectors. NiAVObject::UpdateWorldData (ID 70539) copies world into previousWorld only on a node's
	// first update in a frame (lastUpdatedFrameCounter against the counter Renderer::End, ID 77246, increments), and the
	// renderer draws motion from previousWorld to world: DLSS and frame generation use it. 1.8.1's aimed gun was crisp in
	// every real frame and smeared in every generated one, even with the camera still (recording 2026-12-06 15.53): our
	// Update was the frame's first, so it recorded this frame's UNCORRECTED pose as "last frame" and the gun seemed to
	// jump by the whole correction every frame. Where our Update did that copy, previousWorld is set to the world this
	// plugin left on the node last frame (what was drawn); where the engine had already copied, nothing is touched.
	std::unordered_map<RE::NiAVObject*, RE::NiTransform> g_leftLast, g_leftNow;  // node -> world at the end of our hook
	std::uint64_t                                        g_aimFrame{ 0 }, g_leftNowFrame{ 0 };
	std::uint32_t g_prevCopied{ 0 }, g_prevFixed{ 0 };  // nodes whose previousWorld our Update overwrote / that got last frame's world
	float         g_prevError{ 0.0f };                  // largest distance between the two (units): how far the gun "jumped"

	template <class F>
	void VisitTree(RE::NiAVObject* a_obj, F&& a_fn)
	{
		a_fn(a_obj);
		if (auto* node = a_obj->AsNode()) {
			for (auto& child : node->GetChildren()) {
				if (child) {
					VisitTree(child.get(), a_fn);
				}
			}
		}
	}

	void UpdateKeepPrevious(RE::NiAVObject* a_node)
	{
		static std::vector<std::pair<RE::NiAVObject*, RE::NiTransform>> before;
		before.clear();
		VisitTree(a_node, [](RE::NiAVObject* a_obj) { before.emplace_back(a_obj, a_obj->previousWorld); });
		RE::NiUpdateData update{};
		a_node->Update(update);
		for (const auto& [obj, prev] : before) {
			if (!SameTransform(obj->previousWorld, prev)) {
				++g_prevCopied;
				if (const auto it = g_leftLast.find(obj); it != g_leftLast.end()) {
					g_prevError = std::max(g_prevError, (obj->previousWorld.translate - it->second.translate).Length());
					obj->previousWorld = it->second;
					++g_prevFixed;
				}
			}
			g_leftNow[obj] = obj->world;
		}
	}

	// Moves a bone in the world: rotated by a_rot about a_center, then shifted by a_shift. Written as the bone's local
	// transform (its parent stays), and its subtree updated, so the arms and the gun follow.
	void MoveBone(int a_pass, RE::NiAVObject* a_root, RE::NiAVObject* a_node, const RE::NiMatrix3& a_rot, const RE::NiPoint3& a_center, const RE::NiPoint3& a_shift)
	{
		auto* parent = a_node->parent;
		if (!parent) {
			return;
		}
		auto& applied = g_applied[a_pass];
		const auto earlier = std::ranges::find_if(applied, [&](const Applied& a) { return a.node.get() == a_node; });
		const auto&     W = a_node->world;
		RE::NiTransform target = W;
		target.rotate = a_rot * W.rotate;
		target.translate = a_rot * (W.translate - a_center) + a_center + a_shift;
		const auto& P = parent->world;
		const auto  Pt = P.rotate.Transpose();
		const float ps = P.scale != 0.0f ? P.scale : 1.0f;
		Applied     done{ RE::NiPointer<RE::NiAVObject>(a_node), RE::NiPointer<RE::NiAVObject>(a_root), a_node->local, {} };
		auto        local = a_node->local;
		local.rotate = Pt * target.rotate;
		local.translate = (Pt * (target.translate - P.translate)) / ps;
		a_node->local = local;
		done.wrote = local;
		UpdateKeepPrevious(a_node);
		if (earlier != applied.end()) {
			earlier->wrote = local;  // moved twice in one pass: the first move's "before" is what goes back
		} else {
			applied.push_back(std::move(done));
		}
	}

	// One hand's correction: blend weight, what it is on, and a trace window
	struct AimSlot
	{
		float                    weight{ 0.0f };
		const RE::TESObjectWEAP* weap{ nullptr };
		bool                     on{ false };
		std::string              mode;
		std::uint32_t            frames{ 0 };
		float                    lastAngle{ 0.0f }, lastOffset{ 0.0f };
		float                    maxAngle{ 0.0f }, maxOffset{ 0.0f }, maxResidual{ 0.0f };
		float                    lastDist{ 0.0f };   // the crosshair point's distance (point mode)
		std::uint32_t            unsolved{ 0 };      // frames whose turn would not reach the crosshair (not applied)
		// trace: what is left on the gun when the first-person pass reads its camera (-1: never read)
		float                    maxDrawResidual{ -1.0f };
		// this frame's first-person move, read back there (the target relative to the camera position it was aimed from)
		RE::NiAVObject*          doneMount{ nullptr };
		RE::NiAVObject*          doneRoot{ nullptr };
		const BarrelLine*        doneLine{ nullptr };
		bool                     doneSights{ false };
		RE::NiPoint3             doneTargetRel{};
	};
	std::array<AimSlot, 2> g_slots;  // right, left
	std::uint32_t          g_poseRewritten{ 0 };
	std::uint32_t          g_poseKept{ 0 };
	std::uint64_t          g_aimTraceMs{ 0 };
	float                  g_crossDist{ -1.0f };  // the crosshair point's distance along the camera ray, smoothed
	std::chrono::steady_clock::time_point g_aimLast{};
	std::unordered_map<std::string, bool> g_missingBone;
	// The frame's passes. The player update decides the view and does third person; first person is done right before
	// drawing (RendererBegin, 1.8.3), once per player update, and read back when the first-person pass reads its camera.
	float         g_frameDt{ 0.0f };
	bool          g_view1P{ false };
	bool          g_beginHooked{ false };
	bool          g_beginPending{ false };
	bool          g_drawPending{ false };
	RE::NiPoint3  g_aimedFrom{};          // the first-person camera position this frame's correction used
	RE::NiPoint3  g_aimedFwd{};           // and the forward
	float         g_camAxisDiff{ 0.0f };  // largest angle between the camera root's forward and the rendering camera's (deg)
	float         g_viewGap{ 0.0f };      // largest distance between the first-person camera and the world camera (units)
	float         g_drawDrift{ -1.0f };   // largest move of the first-person camera between the correction and the draw
	std::uint32_t g_beginPasses{ 0 };     // first-person passes run before drawing in the trace window
	std::uint32_t g_drawReads{ 0 };       // first-person camera reads checked in the trace window

	// What is left between a gun's line and where it should be: sights = the larger of the angle to the camera's forward
	// (deg) and the distance from its ray (units); point = the angle to a_target (deg)
	float Residual(const RE::NiAVObject* a_mount, const BarrelLine& a_line, bool a_sights, const CameraFrame& a_cam, const RE::NiPoint3& a_target)
	{
		RE::NiPoint3 o, d;
		if (!LineInWorld(a_mount, a_line, o, d)) {
			return 0.0f;
		}
		if (a_sights) {
			const auto onRay = a_cam.pos + a_cam.fwd * (o - a_cam.pos).Dot(a_cam.fwd);
			return std::max(AngleDeg(d, a_cam.fwd), (o - onRay).Length());
		}
		auto to = a_target - o;
		return to.Unitize() > 1e-4f ? AngleDeg(d, to) : 0.0f;
	}

	// A pose written last frame that the game did not write again (no animation update in between) goes back first, so
	// corrections never pile up; one it did write again needs nothing.
	void PutBackUntouched(RE::PlayerCharacter* a_player, int a_pass)
	{
		auto& applied = g_applied[a_pass];
		for (auto& a : applied) {
			// a tree the game has since replaced (a load, a race change) is left as it is
			if (!a.node || !a.root || (a.root.get() != a_player->Get3D(true) && a.root.get() != a_player->Get3D(false))) {
				continue;
			}
			if (SameTransform(a.node->local, a.wrote)) {
				a.node->local = a.before;
				UpdateKeepPrevious(a.node.get());
				++g_poseKept;
			} else {
				++g_poseRewritten;
			}
		}
		applied.clear();
	}

	RE::NiAVObject* FindBone(RE::NiAVObject* a_root, std::string_view a_name)
	{
		auto* bone = a_root ? a_root->GetObjectByName(RE::BSFixedString(a_name)) : nullptr;
		if (!bone && !g_missingBone[std::string(a_name)]) {
			g_missingBone[std::string(a_name)] = true;
			SKSE::log::warn("Gun aim: bone '{}' not found in the player's skeleton", a_name);
		}
		return bone;
	}

	void AimPass(RE::PlayerCharacter* a_player, int a_pass);

	// The player update: the frame's bookkeeping, then third person (first person waits for RendererBegin)
	void AimGuns(RE::PlayerCharacter* a_player)
	{
		// what this plugin left on each node last frame (only if that was the frame just before)
		++g_aimFrame;
		if (g_leftNowFrame + 1 == g_aimFrame) {
			g_leftLast.swap(g_leftNow);
		} else {
			g_leftLast.clear();
		}
		g_leftNow.clear();
		g_leftNowFrame = g_aimFrame;
		const auto now = std::chrono::steady_clock::now();
		float      dt = g_aimLast.time_since_epoch().count() ? std::chrono::duration<float>(now - g_aimLast).count() : 0.0f;
		g_aimLast = now;
		g_frameDt = std::clamp(dt, 0.0f, 0.1f);

		PutBackUntouched(a_player, 0);
		auto* pcam = RE::PlayerCamera::GetSingleton();
		g_view1P = pcam && pcam->IsInFirstPerson();
		if (g_view1P && g_beginHooked) {
			g_beginPending = true;
			return;
		}
		if (!g_beginHooked) {
			PutBackUntouched(a_player, 1);  // no draw hook: first person here, as 1.8.2 did
		}
		AimPass(a_player, g_view1P ? 1 : 0);
	}

	// Right before the frame is drawn (Main::Draw's Renderer::Begin call): first person, after Improved Camera has
	// moved the gun in the camera update. Once per player update; pauses and loading screens draw without one.
	void AimBeforeDrawing()
	{
		if (!g_beginPending) {
			return;
		}
		g_beginPending = false;
		auto* player = RE::PlayerCharacter::GetSingleton();
		auto* pcam = RE::PlayerCamera::GetSingleton();
		if (!player) {
			return;
		}
		PutBackUntouched(player, 1);
		if (g_view1P && pcam && pcam->IsInFirstPerson()) {
			++g_beginPasses;
			AimPass(player, 1);
		}
	}

	// The first-person pass reads its camera position (trace only): what is left on the gun as seen from there
	void CheckAtFirstPersonDraw(const RE::NiPoint3& a_pos)
	{
		if (!g_drawPending) {
			return;
		}
		g_drawPending = false;
		++g_drawReads;
		g_drawDrift = std::max(g_drawDrift, (a_pos - g_aimedFrom).Length());
		auto*             player = RE::PlayerCharacter::GetSingleton();
		auto*             root = player ? player->Get3D(true) : nullptr;
		const CameraFrame view{ a_pos, {}, g_aimedFwd, {} };
		for (auto& slot : g_slots) {
			if (slot.doneMount && slot.doneLine && root && slot.doneRoot == root) {
				slot.maxDrawResidual = std::max(slot.maxDrawResidual,
					Residual(slot.doneMount, *slot.doneLine, slot.doneSights, view, a_pos + slot.doneTargetRel));
			}
			slot.doneMount = nullptr;
		}
	}

	// Main::Draw (ID 36555) calls BSGraphics::Renderer::Begin (ID 77245) at +0x47, on the main thread, after every update
	// of the frame. Every register argument is passed on untouched.
	struct RendererBegin
	{
		static void thunk(std::uintptr_t a1, std::uintptr_t a2, std::uintptr_t a3, std::uintptr_t a4)
		{
			AimBeforeDrawing();
			func(a1, a2, a3, a4);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	// ID 36561 +0x368 calls ID 50786 (PlayerCamera, NiPoint3* out): the first-person camera node's world position, which
	// becomes the 1P NiCamera's position in ID 107123. Trace only.
	struct FirstPersonCameraRead
	{
		static void thunk(RE::PlayerCamera* a_camera, RE::NiPoint3* a_out)
		{
			func(a_camera, a_out);
			if (a_out) {
				CheckAtFirstPersonDraw(*a_out);
			}
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	// Writes the call hook if the site is still a 5-byte call; says where it pointed (another plugin may own it already)
	template <class T>
	bool HookDrawCall(std::uint64_t a_fnId, std::ptrdiff_t a_offset, std::uint64_t a_calleeId, std::string_view a_what)
	{
		const auto site = REL::ID(a_fnId).address() + a_offset;
		const auto bytes = reinterpret_cast<const std::uint8_t*>(site);
		if (bytes[0] != 0xE8) {
			SKSE::log::warn("{}: ID {} +0x{:X} is not a call (0x{:02X}); not hooked", a_what, a_fnId, a_offset, bytes[0]);
			return false;
		}
		const auto target = site + 5 + *reinterpret_cast<const std::int32_t*>(site + 1);
		const auto callee = REL::ID(a_calleeId).address();
		T::func = SKSE::GetTrampoline().write_call<5>(site, T::thunk);
		SKSE::log::info("{} hooked at ID {} +0x{:X} (it called {})", a_what, a_fnId, a_offset,
			target == callee ? std::format("ID {} as the game does", a_calleeId) : std::format("0x{:X}, not ID {}: another plugin's hook, chained", target, a_calleeId));
		return true;
	}

	// a_pass 0: the player update, third person; 1: first person (before drawing when hooked)
	void AimPass(RE::PlayerCharacter* a_player, int a_pass)
	{
		const float dt = g_frameDt;
		auto*       pcam = RE::PlayerCamera::GetSingleton();
		const auto  cam = GetCameraFrame();
		std::array<bool, 2> seen{};
		std::string         why = "off";
		if (g_gunAim && !g_barrels.empty() && pcam && cam && (a_pass == 1 ? pcam->IsInFirstPerson() : pcam->IsInThirdPerson())) {
			const bool firstPerson = a_pass == 1;
			auto*      root = a_player->Get3D(firstPerson);
			auto       guns = FindGuns(a_player, firstPerson, *cam, why);
			// 1.8.4: first person is drawn from its own camera, at the first-person camera node with the world camera's
			// rotation (FirstPersonCameraNode); the dot is the world camera's. Third person: the world camera.
			CameraFrame view = *cam;
			if (firstPerson) {
				if (auto* node = FirstPersonCameraNode()) {
					view.pos = node->world.translate;
					g_viewGap = std::max(g_viewGap, (view.pos - cam->pos).Length());
				}
			}

			// what the crosshair is on (only traced when a gun points at it). At least MinAimDistance past the pivot, so turning
			// the gun about it always reaches the line (1.8.0 allowed 100 units past the muzzle and the turn then missed by up to
			// 22 deg); smoothed, so an edge passing under the dot does not snap the gun.
			std::optional<RE::NiPoint3> crossPoint;
			const auto                  crosshairPoint = [&](const RE::NiPoint3& a_pivot) {
				if (!crossPoint) {
					bool  hit = false;
					float dist = g_aimDistance;
					TraceRay(a_player, cam->pos, cam->fwd, g_aimDistance, hit, dist);
					dist = std::max(dist, (a_pivot - view.pos).Dot(view.fwd) + g_minAimDistance);
					g_crossDist = g_crossDist < 0.0f ? dist : g_crossDist + (dist - g_crossDist) * std::min(1.0f, dt / 0.1f);
					// as far along the drawing camera's ray (first person: the 1P camera, parallel to the world camera's)
					crossPoint = view.pos + view.fwd * g_crossDist;
				}
				return *crossPoint;
			};
			const bool sprinting = a_player->AsActorState()->IsSprinting();

			for (const auto& gun : guns) {
				auto& slot = g_slots[gun.left ? 1 : 0];
				if (seen[gun.left ? 1 : 0]) {
					continue;
				}
				const bool sights = firstPerson && !gun.line->pistol;  // a first-person musket at the eye
				if (sights ? !g_aimSights : !g_aimPoint) {
					continue;
				}
				seen[gun.left ? 1 : 0] = true;
				RE::NiAVObject* pivot = gun.line->pistol ? FindBone(root, gun.left ? "NPC L UpperArm [LUar]"sv : "NPC R UpperArm [RUar]"sv) :
				                                           FindBone(root, "NPC Spine2 [Spn2]"sv);
				if (!pivot) {
					why = "no bone to turn";
					continue;
				}
				// error and the full correction
				float        angle = 0.0f, offset = 0.0f, miss = 0.0f;
				RE::NiPoint3 center = pivot->world.translate, shift{}, want = view.fwd;
				if (sights) {
					// the eye line onto the drawing camera's ray: turned about its own point, then slid onto the ray
					const auto onRay = view.pos + view.fwd * (gun.origin - view.pos).Dot(view.fwd);
					angle = AngleDeg(gun.dir, view.fwd);
					offset = (gun.origin - onRay).Length();
					center = gun.origin;
					shift = onRay - gun.origin;
				} else {
					// the barrel at the crosshair's point, turned about the pivot (iterated: turning moves the muzzle)
					const auto target = crosshairPoint(center);
					auto       rot = Identity();
					for (int k = 0; k < 8; ++k) {
						const auto muzzle = rot * (gun.origin - center) + center;
						auto       to = target - muzzle;
						if (to.Unitize() < 1e-4f) {
							break;
						}
						want = to;
						rot = RotationBetween(gun.dir, want, 1.0f);
					}
					auto to = target - (rot * (gun.origin - center) + center);
					miss = to.Unitize() > 1e-4f ? AngleDeg(rot * gun.dir, to) : 0.0f;
					angle = AngleDeg(gun.dir, want);
				}
				// 1.8.1: held by state alone. 1.8.0 faded the correction with the error itself, so a walk or a quick look up
				// that carried the raw pose past the fade dropped the gun ~120 px in one frame and back (frame generation
				// showed it as a ghosted flicker), and third person flapped on and off at the fade's edge.
				std::string_view off;
				if (!gun.aimed) {
					off = "not aimed";
				} else if (sprinting) {
					off = "sprinting";
				} else if (sights ? (angle > g_sightsMaxAngle || offset > g_sightsMaxOffset) : angle > g_pointMaxAngle) {
					off = "gun far off the crosshair";
				} else if (!sights && miss > 1.0f) {
					off = "turn does not reach the crosshair";
				}
				const float step = g_aimBlendTime > 0.0f ? dt / g_aimBlendTime : 1.0f;
				slot.weight = off.empty() ? std::min(1.0f, slot.weight + step) : std::max(0.0f, slot.weight - step);
				// a turn that misses is never applied; anything else eases out over BlendTime with the current correction
				const float       w = (!sights && miss > 1.0f) ? 0.0f : slot.weight;
				const std::string mode = std::format("{} {}", firstPerson ? "1P" : "3P", sights ? "sights" : "point");
				if (w > 0.001f) {
					MoveBone(a_pass, root, pivot, RotationBetween(gun.dir, want, w), center, shift * w);
					// what is left after the move (should be ~0 at weight 1)
					const auto target = sights ? RE::NiPoint3{} : crosshairPoint(center);
					if (w > 0.999f) {
						slot.maxResidual = std::max(slot.maxResidual, Residual(gun.mount, *gun.line, sights, view, target));
						if (firstPerson) {
							// read back when the first-person pass reads its camera
							slot.doneMount = gun.mount;
							slot.doneRoot = root;
							slot.doneLine = gun.line;
							slot.doneSights = sights;
							slot.doneTargetRel = target - view.pos;
							g_aimedFrom = view.pos;
							g_aimedFwd = view.fwd;
							g_drawPending = true;
						}
					}
					if (auto* rendering = RE::Main::WorldRootCamera()) {
						const auto&        r = rendering->world.rotate;  // a NiCamera looks down its x axis
						const RE::NiPoint3 dir{ r.entry[0][0], r.entry[1][0], r.entry[2][0] };
						g_camAxisDiff = std::max(g_camAxisDiff, AngleDeg(dir, cam->fwd));
					}
					if (!slot.on || slot.weap != gun.weap || slot.mode != mode) {
						if (g_log) {
							SKSE::log::info("Gun aim on: {:08X} '{}' ({}, {} hand, {}), barrel {:.1f} deg{} off, turning '{}'", gun.weap->GetFormID(),
								gun.weap->GetName(), gun.line->pistol ? "pistol" : "musket", gun.left ? "left" : "right", mode, angle,
								sights ? std::format(" / {:.1f} units", offset) : ""s, pivot->name.c_str());
						}
						slot.on = true;
						slot.weap = gun.weap;
						slot.mode = mode;
					}
					++slot.frames;
					slot.lastAngle = angle;
					slot.lastOffset = offset;
					slot.maxAngle = std::max(slot.maxAngle, angle);
					slot.maxOffset = std::max(slot.maxOffset, offset);
					if (!sights) {
						slot.lastDist = g_crossDist;
					}
				} else if (slot.on) {
					if (g_log) {
						SKSE::log::info("Gun aim off: {:08X} {} ({}; barrel {:.1f} deg{} off)", gun.weap->GetFormID(), mode,
							off.empty() ? "turn misses"sv : off, angle, sights ? std::format(" / {:.1f} units", offset) : ""s);
					}
					slot.on = false;
				}
				if (!sights && miss > 1.0f) {
					++slot.unsolved;
				}
			}
		}
		for (int s = 0; s < 2; ++s) {
			if (!seen[s]) {
				if (g_slots[s].on && g_log) {
					SKSE::log::info("Gun aim off ({} hand): {}", s ? "left" : "right", why);
				}
				g_slots[s].on = false;
				g_slots[s].weight = 0.0f;
				g_slots[s].weap = nullptr;
			}
		}
		if (!g_slots[0].on && !g_slots[1].on) {
			g_crossDist = -1.0f;  // the next gun raised starts from its own crosshair distance
		}

		const auto ms = NowMs();
		if (g_log && g_aimTraceSeconds > 0.0f && ms - g_aimTraceMs >= static_cast<std::uint64_t>(g_aimTraceSeconds * 1000.0f)) {
			g_aimTraceMs = ms;
			for (int s = 0; s < 2; ++s) {
				auto& slot = g_slots[s];
				if (slot.frames) {
					SKSE::log::info("  gun aim {} hand {}: {} frames, weight {:.2f}; barrel off {:.1f} deg / {:.1f} units now, at most {:.1f} / {:.1f}; "
									"left after the move at most {:.2f}; crosshair point {:.0f} out, turns that missed {}; poses the game wrote again {}, left alone {}; "
									"previous positions our update overwrote {} (set back to last frame's {}, error up to {:.1f} units)",
						s ? "left" : "right", slot.mode, slot.frames, slot.weight, slot.lastAngle, slot.lastOffset, slot.maxAngle, slot.maxOffset,
						slot.maxResidual, slot.lastDist, slot.unsolved, g_poseRewritten, g_poseKept, g_prevCopied, g_prevFixed, g_prevError);
					if (a_pass == 1) {
							SKSE::log::info("    1P: corrected before drawing in {} frames; first-person camera vs Improved Camera's world camera up to {:.1f} units; "
										"left when the first-person pass reads its camera at most {:.2f}{} ({} reads; that camera moved since the correction up to {:.2f} units); "
										"camera root vs rendering camera up to {:.2f} deg",
							g_beginPasses, g_viewGap, slot.maxDrawResidual, slot.maxDrawResidual < 0.0f ? " (not read)"sv : ""sv, g_drawReads,
							g_drawDrift, g_camAxisDiff);
					}
				}
				slot.frames = 0;
				slot.maxAngle = slot.maxOffset = slot.maxResidual = 0.0f;
				slot.unsolved = 0;
				slot.maxDrawResidual = -1.0f;
			}
			g_poseRewritten = g_poseKept = 0;
			g_prevCopied = g_prevFixed = 0;
			g_prevError = 0.0f;
			g_beginPasses = 0;
			g_drawReads = 0;
			g_viewGap = 0.0f;
			g_drawDrift = -1.0f;
			g_camAxisDiff = 0.0f;
		}
	}

	void OnSave(SKSE::SerializationInterface* a_intfc)
	{
		// Normally 0 here: kSaveGame lifted the penalty before the game wrote the save.
		if (a_intfc->OpenRecord(kCosaveSlow, kCosaveVersion)) {
			a_intfc->WriteRecordData(g_appliedPenalty);
		}
		// empty muskets stay empty in a save: the one in hand (0: none) and whether it is, then the ones put away
		if (a_intfc->OpenRecord(kCosaveEmpty, kCosaveEmptyVersion)) {
			const RE::FormID    hand = g_handForm;
			const std::uint8_t  handEmpty = g_handEmpty ? 1 : 0;
			const std::uint32_t kinds = static_cast<std::uint32_t>(g_stowedEmpty.size());
			a_intfc->WriteRecordData(hand);
			a_intfc->WriteRecordData(handEmpty);
			a_intfc->WriteRecordData(kinds);
			for (const auto& [form, count] : g_stowedEmpty) {
				a_intfc->WriteRecordData(form);
				a_intfc->WriteRecordData(count);
			}
		}
	}

	void OnLoad(SKSE::SerializationInterface* a_intfc)
	{
		std::uint32_t type, version, length;
		while (a_intfc->GetNextRecordInfo(type, version, length)) {
			if (type == kCosaveEmpty && version == 1) {
				// 1.2.0: the one musket the last shot emptied, in hand or not; the first frame's SyncHand takes it up
				RE::FormID saved = 0, resolved = 0;
				if (a_intfc->ReadRecordData(saved) && saved && a_intfc->ResolveFormID(saved, resolved)) {
					g_stowedEmpty[resolved] = 1;
					SKSE::log::info("Save (1.2.0) carried empty musket {:08X}", resolved);
				}
				continue;
			}
			if (type == kCosaveEmpty && version == kCosaveEmptyVersion) {
				RE::FormID    hand = 0, resolved = 0;
				std::uint8_t  handEmpty = 0;
				std::uint32_t kinds = 0;
				if (!a_intfc->ReadRecordData(hand) || !a_intfc->ReadRecordData(handEmpty) || !a_intfc->ReadRecordData(kinds)) {
					continue;
				}
				if (hand && a_intfc->ResolveFormID(hand, resolved)) {
					g_handForm = resolved;
					g_handEmpty = handEmpty != 0;
				}
				for (std::uint32_t i = 0; i < kinds; ++i) {
					RE::FormID    form = 0;
					std::uint32_t count = 0;
					if (!a_intfc->ReadRecordData(form) || !a_intfc->ReadRecordData(count)) {
						break;
					}
					if (count && a_intfc->ResolveFormID(form, resolved)) {
						g_stowedEmpty[resolved] += count;
					}
				}
				SKSE::log::info("Save carried musket {:08X} in hand{}, {} kinds put away empty", g_handForm.load(),
					g_handEmpty ? " (empty)" : "", g_stowedEmpty.size());
				continue;
			}
			float saved = 0.0f;
			if (type != kCosaveSlow || version != kCosaveVersion || !a_intfc->ReadRecordData(saved) || saved == 0.0f) {
				continue;
			}
			if (auto* player = RE::PlayerCharacter::GetSingleton()) {
				player->AsActorValueOwner()->ModActorValue(RE::ACTOR_VALUE_MODIFIER::kTemporary, RE::ActorValue::kSpeedMult, saved);
				NudgeMovementSpeed(player);
				SKSE::log::info("Save carried a {} SpeedMult aim penalty; restored", saved);
			}
		}
	}

	void OnRevert(SKSE::SerializationInterface*)
	{
		// The game state about to be loaded (or a new game) never carries our in-memory penalty.
		g_appliedPenalty = 0.0f;
		g_shotAtMs = 0;
		g_handForm = 0;
		g_handEmpty = false;
		g_stowedEmpty.clear();
		g_prevState = RE::ATTACK_STATE_ENUM::kNone;
		g_applied[0].clear();  // section 5: the old game's skeletons
		g_applied[1].clear();
		g_leftLast.clear();
		g_leftNow.clear();
	}

	// GetPrivateProfileString can't be used: a relative path is looked up in the Windows directory, and a
	// UTF-8 BOM glues itself to the first section header (ZenBlockReleaseFix 1.0.0). Parse it ourselves.
	std::optional<std::string> ReadIniValue(const char* a_path, std::string_view a_section, std::string_view a_key)
	{
		std::ifstream file{ a_path };
		if (!file) {
			return std::nullopt;
		}
		const auto trim = [](std::string_view s) {
			const auto b = s.find_first_not_of(" \t\r");
			const auto e = s.find_last_not_of(" \t\r");
			return b == std::string_view::npos ? std::string_view{} : s.substr(b, e - b + 1);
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
				inSection = end != std::string_view::npos && IEquals(trim(view.substr(1, end - 1)), a_section);
				continue;
			}
			const auto eq = view.find('=');
			if (inSection && eq != std::string_view::npos && IEquals(trim(view.substr(0, eq)), a_key)) {
				return std::string{ trim(view.substr(eq + 1)) };
			}
		}
		return std::nullopt;
	}

	template <class T>
	T ReadIniNumber(std::string_view a_section, std::string_view a_key, T a_default)
	{
		const auto value = ReadIniValue(kIniPath, a_section, a_key);
		T          result{};
		if (value && std::from_chars(value->data(), value->data() + value->size(), result).ec == std::errc{}) {
			return result;
		}
		return a_default;
	}

	std::vector<std::string> ReadIniList(std::string_view a_section, std::string_view a_key, std::vector<std::string> a_default)
	{
		const auto value = ReadIniValue(kIniPath, a_section, a_key);
		if (!value) {
			return a_default;
		}
		std::vector<std::string> result;
		for (const auto part : std::views::split(*value, ',')) {
			std::string_view item{ part.begin(), part.end() };
			const auto       b = item.find_first_not_of(" \t");
			const auto       e = item.find_last_not_of(" \t");
			if (b != std::string_view::npos) {
				result.emplace_back(item.substr(b, e - b + 1));
			}
		}
		return result;
	}

	std::string Join(const std::vector<std::string>& a_items)
	{
		std::string out;
		for (const auto& item : a_items) {
			out += out.empty() ? item : ", " + item;
		}
		return out;
	}

	void LoadSettings()
	{
		g_musketPlugins = ReadIniList("Muskets"sv, "Plugins"sv, { "OrdoLegionisMuskets.esp" });
		g_lockAfterShotMs = ReadIniNumber<std::uint32_t>("Dodge"sv, "LockAfterShotMs"sv, 2300);
		g_maxLockMs = std::max(g_lockAfterShotMs, ReadIniNumber<std::uint32_t>("Dodge"sv, "MaxLockMs"sv, 5000));
		g_blockedEventPrefixes = ReadIniList("Dodge"sv, "BlockedEvents"sv, { "TKDodge" });
		g_speedMultPenalty = std::max(0.0f, ReadIniNumber<float>("Aim"sv, "SpeedMultPenalty"sv, 35.0f));
		g_noPenaltyPerkSpec = ReadIniValue(kIniPath, "Aim"sv, "NoPenaltyPerk"sv).value_or("");
		g_log = ReadIniNumber<std::uint32_t>("General"sv, "Log"sv, 1) != 0;
		g_onDemand = ReadIniNumber<std::uint32_t>("Reload"sv, "OnDemand"sv, 1) != 0;
		g_attackEvents = ReadIniList("Reload"sv, "AttackEvents"sv, { "crossbowAttackStart" });
		g_reloadEvent = ReadIniValue(kIniPath, "Reload"sv, "ReloadEvent"sv).value_or("reloadStart");
		g_loadedEvent = ReadIniValue(kIniPath, "Reload"sv, "LoadedEvent"sv).value_or("reloadStop");
		g_npcPistolReload = ReadIniNumber<std::uint32_t>("Pistols"sv, "NpcReloadCast"sv, 1) != 0;
		g_npcReloadBlockedEvents = ReadIniList("Pistols"sv, "NpcReloadBlockedEvents"sv,
			{ "attackStart", "attackPowerStart", "bashStart", "bashPowerStart", "blockStart" });
		SKSE::log::info("Muskets=[{}] LockAfterShotMs={} MaxLockMs={} BlockedEvents=[{}] SpeedMultPenalty={} Log={}",
			Join(g_musketPlugins), g_lockAfterShotMs, g_maxLockMs, Join(g_blockedEventPrefixes), g_speedMultPenalty, g_log);
		SKSE::log::info("Reload OnDemand={} AttackEvents=[{}] ReloadEvent={} LoadedEvent={}", g_onDemand, Join(g_attackEvents),
			g_reloadEvent, g_loadedEvent);
		SKSE::log::info("Pistols NpcReloadCast={} NpcReloadBlockedEvents=[{}]", g_npcPistolReload, Join(g_npcReloadBlockedEvents));
		g_gunAim = ReadIniNumber<std::uint32_t>("GunAim"sv, "Enabled"sv, 1) != 0;
		g_aimSights = ReadIniNumber<std::uint32_t>("GunAim"sv, "Sights"sv, 1) != 0;
		g_aimPoint = ReadIniNumber<std::uint32_t>("GunAim"sv, "Point"sv, 1) != 0;
		g_sightsMaxAngle = std::clamp(ReadIniNumber<float>("GunAim"sv, "SightsMaxAngle"sv, 45.0f), 1.0f, 90.0f);
		g_sightsMaxOffset = std::clamp(ReadIniNumber<float>("GunAim"sv, "SightsMaxOffset"sv, 60.0f), 1.0f, 500.0f);
		g_pointMaxAngle = std::clamp(ReadIniNumber<float>("GunAim"sv, "PointMaxAngle"sv, 45.0f), 1.0f, 90.0f);
		g_minAimDistance = std::clamp(ReadIniNumber<float>("GunAim"sv, "MinAimDistance"sv, 400.0f), 100.0f, 5000.0f);
		g_aimBlendTime = std::max(0.0f, ReadIniNumber<float>("GunAim"sv, "BlendTime"sv, 0.15f));
		g_aimDistance = std::clamp(ReadIniNumber<float>("GunAim"sv, "MaxDistance"sv, 8000.0f), 500.0f, 50000.0f);
		g_aimTraceSeconds = std::max(0.0f, ReadIniNumber<float>("GunAim"sv, "TraceSeconds"sv, 2.0f));
		SKSE::log::info("GunAim Enabled={} Sights={} (max {} deg, {} units) Point={} (max {} deg, at least {} out) BlendTime={} MaxDistance={} TraceSeconds={}",
			g_gunAim, g_aimSights, g_sightsMaxAngle, g_sightsMaxOffset, g_aimPoint, g_pointMaxAngle, g_minAimDistance, g_aimBlendTime, g_aimDistance,
			g_aimTraceSeconds);
	}
}

SKSE_PLUGIN_LOAD(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse);
	SKSE::log::info("ZenMusketHandling 1.8.4 loading, runtime {}", REL::Module::get().version().string());
	LoadSettings();
	LoadBarrels();

	REL::Relocation<std::uintptr_t> vtbl{ RE::VTABLE_PlayerCharacter[0] };
	PlayerUpdate::func = vtbl.write_vfunc(0xAD, PlayerUpdate::thunk);
	REL::Relocation<std::uintptr_t> graphVtbl{ RE::VTABLE_PlayerCharacter[3] };
	PlayerNotifyAnimationGraph::func = graphVtbl.write_vfunc(0x1, PlayerNotifyAnimationGraph::thunk);
	REL::Relocation<std::uintptr_t> sinkVtbl{ RE::VTABLE_PlayerCharacter[2] };
	PlayerGraphEvent::func = sinkVtbl.write_vfunc(0x1, PlayerGraphEvent::thunk);
	SKSE::log::info("PlayerCharacter::Update, NotifyAnimationGraph and its graph event sink hooked");
	REL::Relocation<std::uintptr_t> npcSinkVtbl{ RE::VTABLE_Character[2] };
	NpcGraphEvent::func = npcSinkVtbl.write_vfunc(0x1, NpcGraphEvent::thunk);
	REL::Relocation<std::uintptr_t> npcGraphVtbl{ RE::VTABLE_Character[3] };
	NpcNotifyAnimationGraph::func = npcGraphVtbl.write_vfunc(0x1, NpcNotifyAnimationGraph::thunk);
	SKSE::log::info("Character graph event sink and NotifyAnimationGraph hooked (section 4: enemies' pistol reloads)");
	if (g_gunAim) {
		SKSE::AllocTrampoline(64);
		g_beginHooked = HookDrawCall<RendererBegin>(36555, 0x47, 77245, "Renderer::Begin (section 5: first person before drawing)"sv);
		if (g_beginHooked) {
			HookDrawCall<FirstPersonCameraRead>(36561, 0x368, 50786, "First-person camera read (section 5 trace)"sv);
		} else {
			SKSE::log::warn("Section 5: first person stays in the player update");
		}
	}

	const auto* serialization = SKSE::GetSerializationInterface();
	serialization->SetUniqueID(kCosaveId);
	serialization->SetSaveCallback(OnSave);
	serialization->SetLoadCallback(OnLoad);
	serialization->SetRevertCallback(OnRevert);

	SKSE::GetMessagingInterface()->RegisterListener([](SKSE::MessagingInterface::Message* a_msg) {
		if (a_msg->type == SKSE::MessagingInterface::kSaveGame && g_appliedPenalty != 0.0f) {
			if (auto* player = RE::PlayerCharacter::GetSingleton()) {
				SetPenalty(player, 0.0f);  // re-applied next frame if still aiming
			}
		}
	});
	return true;
}
