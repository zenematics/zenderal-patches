#include "pch.h"
#include "TrueDirectionalMovementAPI.h"   // 1.68.0: ersh1's header ("For modders: Copy this file into your own project if you wish to use this API")

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstring>
#include <map>
#include <unordered_map>
#include <set>
#include <mutex>
#include <optional>
#include <random>
#include <thread>

#include <nlohmann/json.hpp>

// One trampoline for every call-site hook in this DLL (SKSE::AllocTrampoline replaces an earlier allocation): 14 bytes a write_call<5>.
static void EnsureTrampoline()
{
	static bool done = false;
	if (!done) {
		SKSE::AllocTrampoline(14 * 4);
		done = true;
	}
}

namespace FWSpearOrigin
{
	// 1.62.0 (curator 2026-12-31: "the spear spell projectile also DOES NOT come from the orb like I asked"): Forbidden Witchcraft's DLL
	// (1.0.6) never reads a hand for the spear. Its `cast without hands: request N` line is an event-ordering note only (a
	// TESSpellCastEvent for the spear within 350 ms of the effect-apply event silences it; the request it dispatches is the same
	// either way), and its hand-state check (`Sostiene`) is only ever asked about two of its own spells (0x80A/0x81D). The spear
	// gathers at a point its own function computes from the PLAYER: RVA 0xAB860 = `NiPoint3* f(NiPoint3* out, PlayerCharacter*)`
	// (position + 92 up + an offset along the heading), called from the gathering (LanzaLanza, RVA 0x4D901) and the launch
	// (MueveLanzas, RVA 0x5DD4B). Both call sites are re-pointed here: within a second of an orb Spear cast the point is the orb
	// stone's own world position. Guarded byte for byte (the two E8 rel32 calls must reach 0xAB860, which must start with FW's
	// prologue); another build of FW logs and leaves its code alone.
	using Origin_t = RE::NiPoint3* (*)(RE::NiPoint3*, RE::PlayerCharacter*);
	Origin_t g_orig[2]{ nullptr, nullptr };
	// 1.62.1 / 1.62.2: CommonLib's trampoline cannot serve these sites. SKSE's own lives next to SkyrimSE.exe, out of rel32 range of FW's
	// DLL; one created with `create(size, fwModule)` scans upward from 2 GB BELOW the module and takes the first free block, which sits
	// just outside the range of call sites that lie above the base. Both abort the whole game ("displacement is out of range", curator
	// 14:50 and 14:55). So the stubs (jmp [rip]; 8-byte address) are placed by hand: scan upward from 2 GB below the LOWER site, keep the
	// first free granule that is within rel32 range of BOTH sites, and patch the two rel32 displacements with VirtualProtect.
	std::uint8_t* g_stubs{ nullptr };
	constexpr std::uintptr_t ORIGIN_RVA = 0xAB860;
	constexpr std::uintptr_t SITE_RVA[2]{ 0x4D901, 0x5DD4B };
	constexpr std::uint8_t ORIGIN_HEAD[9]{ 0x41, 0x56, 0x56, 0x57, 0x53, 0x48, 0x81, 0xEC, 0xF8 };   // push r14; push rsi; push rdi; push rbx; sub rsp, 0xF8
	std::atomic<std::int64_t> g_orbSpearMs{ -100000 };   // steady-clock ms of the last orb Spear cast
	std::atomic<int> g_moved{ 0 };

	void Mark()
	{
		g_orbSpearMs = std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now().time_since_epoch()).count();
	}

	RE::NiPoint3* Redirect(int a_which, RE::NiPoint3* a_out, RE::PlayerCharacter* a_player)
	{
		auto* r = g_orig[a_which](a_out, a_player);
		const auto now = std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now().time_since_epoch()).count();
		if (!a_out || !a_player) {
			return r;
		}
		if (now - g_orbSpearMs.load() > 1000) {
			static std::atomic<int> late{ 0 };
			if (late.fetch_add(1) < 4) SKSE::log::info("Orb: FW's spear {} point kept: the last orb Spear was {} ms ago", a_which == 0 ? "gathering" : "launch", now - g_orbSpearMs.load());
			return r;
		}
		// 1.62.3: the orb of the view the player is IN (the hidden model's nodes are not kept in the world: 15:00 taps never moved,
		// the third-person stone sat somewhere stale while the player was in first person); every bail logs its reason a few times
		auto* cam = RE::PlayerCamera::GetSingleton();
		const bool first = cam && cam->IsInFirstPerson();
		auto* root = a_player->Get3D(first);
		auto* hand0 = root ? root->GetObjectByName("ZP_OrbHand0") : nullptr;
		RE::NiAVObject* stone = hand0 && hand0->parent ? hand0->parent : (root ? root->GetObjectByName("ZP_OccultOrb") : nullptr);
		static std::atomic<int> bails{ 0 };
		if (!stone) {
			if (bails.fetch_add(1) < 6) SKSE::log::info("Orb: FW's spear {} point kept: no orb node in the {}-person model", a_which == 0 ? "gathering" : "launch", first ? "first" : "third");
			return r;
		}
		const auto p = stone->world.translate;
		const auto d = p - a_player->GetPosition();
		if (d.Length() > 400.0f) {   // a stale or detached node: leave FW's own point
			if (bails.fetch_add(1) < 6) SKSE::log::info("Orb: FW's spear {} point kept: the {}-person orb node is {:.0f} from the player (FW's point {:.0f}, {:.0f}, {:.0f})", a_which == 0 ? "gathering" : "launch", first ? "first" : "third", d.Length(), a_out->x, a_out->y, a_out->z);
			return r;
		}
		*a_out = p;
		if (g_moved.fetch_add(1) < 6) {
			SKSE::log::info("Orb: FW's spear {} point moved to the {}-person orb ({:.0f}, {:.0f}, {:.0f}; {:.0f} from the player; FW's was {:.0f}, {:.0f}, {:.0f})", a_which == 0 ? "gathering" : "launch", first ? "first" : "third", p.x, p.y, p.z, d.Length(), r->x, r->y, r->z);
		}
		return r;
	}

	RE::NiPoint3* Gather(RE::NiPoint3* a_out, RE::PlayerCharacter* a_player) { return Redirect(0, a_out, a_player); }
	RE::NiPoint3* Launch(RE::NiPoint3* a_out, RE::PlayerCharacter* a_player) { return Redirect(1, a_out, a_player); }

	void Install()
	{
		const auto mod = REX::W32::GetModuleHandleW(L"MarvelliteForbiddenWitchcraft.dll");
		if (!mod) {
			SKSE::log::info("Orb: Forbidden Witchcraft's DLL is not loaded; the spear keeps FW's own gathering point");
			return;
		}
		const auto base = reinterpret_cast<std::uintptr_t>(mod);
		const auto origin = base + ORIGIN_RVA;
		if (std::memcmp(reinterpret_cast<const void*>(origin), ORIGIN_HEAD, sizeof(ORIGIN_HEAD)) != 0) {
			SKSE::log::error("Orb: FW's DLL is not the 1.0.6 build this DLL knows (RVA 0x{:X} does not start FW's origin function); the spear keeps FW's own point", ORIGIN_RVA);
			return;
		}
		for (int i = 0; i < 2; ++i) {
			const auto site = base + SITE_RVA[i];
			const auto* bytes = reinterpret_cast<const std::uint8_t*>(site);
			const auto target = site + 5 + static_cast<std::int32_t>(*reinterpret_cast<const std::uint32_t*>(site + 1));
			if (bytes[0] != 0xE8 || target != origin) {
				SKSE::log::error("Orb: FW RVA 0x{:X} is not a call to 0x{:X} ({:02X}, -> 0x{:X}); the spear keeps FW's own point", SITE_RVA[i], ORIGIN_RVA, bytes[0], target - base);
				return;
			}
		}
		const std::uintptr_t siteLo = base + SITE_RVA[0], siteHi = base + SITE_RVA[1];
		auto inRange = [&](std::uintptr_t a_mem) {
			const auto dLo = static_cast<std::int64_t>(a_mem) - static_cast<std::int64_t>(siteLo + 5);
			const auto dHi = static_cast<std::int64_t>(a_mem + 14) - static_cast<std::int64_t>(siteHi + 5);
			constexpr std::int64_t lim = 0x7FF00000;   // 1 MB inside the rel32 limit
			return dLo > -lim && dLo < lim && dHi > -lim && dHi < lim;
		};
		REX::W32::SYSTEM_INFO si;
		REX::W32::GetSystemInfo(&si);
		const std::uintptr_t gran = si.allocationGranularity;
		std::uintptr_t cursor = siteLo > 0x7FF00000 ? (siteLo - 0x7FF00000) / gran * gran : 0;
		const std::uintptr_t stop = siteHi + 0x7FF00000;
		REX::W32::MEMORY_BASIC_INFORMATION mbi{};
		while (!g_stubs && cursor < stop && REX::W32::VirtualQuery(reinterpret_cast<void*>(cursor), std::addressof(mbi), sizeof(mbi))) {
			const auto regionBase = reinterpret_cast<std::uintptr_t>(mbi.baseAddress);
			const auto regionEnd = regionBase + mbi.regionSize;
			if (mbi.state == 0x10000u) {   // MEM_FREE (Windows.h, pulled in by Detours, makes the REX::W32 names macros)
				const auto addr = (regionBase + gran - 1) / gran * gran;
				if (addr + 28 <= regionEnd && inRange(addr)) {
					g_stubs = static_cast<std::uint8_t*>(REX::W32::VirtualAlloc(reinterpret_cast<void*>(addr), 28, 0x1000u | 0x2000u, 0x40u));   // MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE
				}
			}
			cursor = regionEnd;
		}
		if (!g_stubs) {
			SKSE::log::error("Orb: no free memory within rel32 range of FW's spear call sites; the spear keeps FW's own point");
			return;
		}
		const std::uintptr_t hooks[2]{ reinterpret_cast<std::uintptr_t>(&Gather), reinterpret_cast<std::uintptr_t>(&Launch) };
		for (int i = 0; i < 2; ++i) {
			std::uint8_t* stub = g_stubs + 14 * i;
			stub[0] = 0xFF; stub[1] = 0x25; std::memset(stub + 2, 0, 4);          // jmp qword ptr [rip+0]
			std::memcpy(stub + 6, &hooks[i], 8);
			const auto site = base + SITE_RVA[i];
			const auto disp = static_cast<std::int32_t>(reinterpret_cast<std::intptr_t>(stub) - static_cast<std::intptr_t>(site + 5));
			std::uint32_t old = 0;
			if (!REX::W32::VirtualProtect(reinterpret_cast<void*>(site), 5, 0x40u, &old)) {   // PAGE_EXECUTE_READWRITE
				SKSE::log::error("Orb: VirtualProtect failed on FW RVA 0x{:X}; the spear keeps FW's own point", SITE_RVA[i]);
				return;
			}
			std::memcpy(reinterpret_cast<void*>(site + 1), &disp, 4);
			REX::W32::VirtualProtect(reinterpret_cast<void*>(site), 5, old, &old);
			REX::W32::FlushInstructionCache(REX::W32::GetCurrentProcess(), reinterpret_cast<void*>(site), 5);
			g_orig[i] = reinterpret_cast<Origin_t>(origin);
		}
		SKSE::log::info("Orb: stubs at 0x{:X} ({} MB from FW's base)", reinterpret_cast<std::uintptr_t>(g_stubs), (static_cast<std::int64_t>(reinterpret_cast<std::uintptr_t>(g_stubs)) - static_cast<std::int64_t>(base)) / (1024 * 1024));
		SKSE::log::info("Orb: FW's spear gathering (RVA 0x{:X}) and launch (RVA 0x{:X}) points hooked: an orb Spear starts at the orb", SITE_RVA[0], SITE_RVA[1]);
	}
}

// Prophecy's Rage tree (curator 2026-10-27). Rage stacks come from hit events: every melee hit the player lands and
// every hit the player takes adds one, up to Max (Untempered: MaxUntempered). After FadeAfter seconds without a hit
// Rage fades one stack every FadeEvery seconds (Untempered: twice that), and CombatGrace seconds out of combat it is
// gone. The count is written to the ZP_Rage global (Bloodied Fury's per-stack damage entries read it) and into the
// magnitude of the Rage ability's effect ("You have <mag> stacks of Rage." in Active Effects).
//
// A power attack that lands fires the player's Rage talents for its direction - the attack's PowerAttackType keyword
// (Standing/Forward/Side/Back), or "sprint" when the player is sprinting or stopped sprinting less than SprintGrace
// seconds before - when Rage covers the talent's cost: each owned talent of that trigger is cast (A Dark Warrior's
// Tale's damage spell and its visual, from the player at the target, as the pack's _CDW_MagicCastMultipleSpellsScript
// cast them; never its Health "rebound") and the largest cost among them is spent once. Hits come from TESHitEvent,
// not a perk's ApplyCombatHitSpell: the engine applies only one of those per hit, and EGO's XionPowerStagger and
// Enderal's class talents already use it on melee hits.
//
// Vehemence (the capstone): Rage at its peak casts the Vehemence spell on the player; while its effect is on, power
// attacks cost no Stamina (a perk entry) and actions spend no Rage. When it ends, Rage is spent.
// Rage is not saved: a load starts at 0.
//
// Dragon's Breath (Martial Arts, 1.1.0): every Every-th unarmed hit the player lands (one per swing, whatever it hits;
// Rage tree or not) casts one of its three spells, at random, from the player at the target: short elemental cones.
// 1.1.1 also sets off that element's harmless blast at the target; 1.1.2 a small one at the punching fist.
//
// Twin Effigies (Sorcery, 1.2.0): Shatterveil's DLL dresses its effigies in the player's armor and weapons only, so a
// caster's effigies punched. When the player casts Twin Effigies, the spells in their hands then (not Twin Effigies
// itself, not summons) are remembered; each effigy that appears within SpawnWindow seconds casts them in turn, every
// CastEvery seconds, at its combat target or the nearest foe of the player within Range - from the effigy, blamed on
// the player, at no cost. Self-delivered spells land on the effigy.
// 1.3.2: with "castSpell" set (curator: casting any of the player's spells for free was terrible for balance) the
// effigies cast only that spell - Flow State's Chain Lightning - whatever the player holds.
//
// Ricochet Rounds (Firearms, 1.3.0): a pistol hit (its source a staff whose enchantment - or the enchantment itself -
// has an effect with the Flintlock Overhaul's ZP_FlintlockShot keyword) has Chance% to re-cast that shot enchantment
// from the target at the nearest other foe of the player within Range, blamed on the player. The bounce's own hit
// cannot bounce again (that target is ignored for Cooldown seconds).
// 1.3.3: the bounce is a real bullet - the shot's own projectile launched from just past the first target towards the
// second (Projectile::Launch, shooter the player). 1.3.0's CastSpellImmediate from the target's instant caster fired
// (logged) but showed no projectile (curator 2026-10-29). Each shot's hit arrives twice; one bounce per victim per
// 0.15 s.
//
// The pistol branch (Firearms, 1.4.0, curator 2026-11-01). On a pistol hit (as Ricochet's, once per shot):
// - Hair Trigger casts its hit spell at the target (Elemental Rounds' fire and Bleeding Shot's bleed, each gated on
//   its own perk in the record);
// - Point Blank (target within PointBlankRange of the player) and Coup de Grace (target staggered, knocked down,
//   bleeding out or below CoupHealth of its Health) add fractions of the shot's damage, dealt as one extra damage
//   spell. The shot's damage is each keyworded effect's magnitude through the ModSpellMagnitude entry point, as the
//   engine computes it (ID 34053 calls HandleEntryPoint 0x1D with caster, spell, target, &magnitude); Point Blank also
//   casts the Utility Droid's stagger;
// - Blade and Barrel adds its marker ability (its perk's ModAttackDamage entry reads it) until the next melee hit or
//   BladeSeconds; a melee hit with a pistol in either hand sends mod event ZP_FlintlockReload, which the Flintlock
//   Overhaul's reload script answers by loading every fired pistol at once.
// Fan the Hammer's effect makes every pistol hit ricochet (Ricochet Rounds owned or not); Hair Trigger raises the chance
// (2026-11-02: its faster reload went - the ramrod reload sets the pace).
//
// Arcane Arsenal's elemental arrows (Arcane Archery, 1.6.0, curator 2026-11-02): with Arcane Arsenal's element global
// at 1-3, that element's art object (a shrunk spell-menu orb: fire, frost, lightning) burns on the arrowhead
// - while the player holds a bow with an arrow nocked (attack state BowAttached/BowDrawn), and
// - on every arrow the player shoots from a bow, from launch until it hits something or is gone.
// The art is attached (ApplyArtObject with an attach node) to a node of ours placed at the arrow's head: the head is
// the end of the arrow mesh's bound along its Y axis that points the way the player faces (nocked) or the way the
// arrow flies. 1.5.0 used the enchantment shaders, which the engine draws over the whole actor whatever the node.
// Every 20 ms; our art effects are stopped before a save and after a load (an endless art would be saved).
// 1.6.1 (2026-11-05, player crash log): the engine's ApplyArtObject (ID 22769) returns a BOOL on 1.7.104, not the
// ModelReferenceEffect* CommonLib's header says (rax = 1 at the call, disassembled); 1.6.0 kept that 1 as a pointer and
// crashed on its refcount at every first draw. The effect is never kept now: it is found again when it has to stop
// (ProcessLists::ForEachModelEffect: our art object on that reference).
// Log: My Games/Skyrim Special Edition/SKSE/ZenProphecyRage.log

SKSEPluginInfo(
	.Version = REL::Version{ 1, 74, 0, 0 },   // keep in step with CMakeLists VERSION: this is what the log and SKSE report
	.Name = "ZenProphecyRage"sv,
	.Author = "Zenderal"sv,
	.StructCompatibility = SKSE::StructCompatibility::Independent,
	.RuntimeCompatibility = SKSE::VersionIndependence::AddressLibrary)

namespace AimNatives
{
	struct GroundHit;
	float GroundZ(RE::bhkWorld* a_world, float a_x, float a_y, float a_top, float a_bottom);
	GroundHit CastGround(RE::bhkWorld* a_world, float a_x, float a_y, float a_top, float a_bottom);
}

namespace
{
	using Clock = std::chrono::steady_clock;
	constexpr auto kConfigPath = "Data/SKSE/Plugins/ZenProphecyRage.json"sv;

	struct Action
	{
		std::string                name;
		RE::BGSPerk*               perk{ nullptr };
		std::string                trigger;
		int                        cost{ 0 };
		std::vector<RE::SpellItem*> spells;
		std::vector<RE::SpellItem*> spellsLeft;    // 1.17.0: cast with `spells` when the side power attack strafed left
		std::vector<RE::SpellItem*> spellsRight;   //         ... right (Bloodletter's one blood stroke per direction)
		struct TargetArt { RE::BGSArtObject* art{ nullptr }; float duration{ 1.0f }; bool facePlayer{ false }; };
		struct TargetShader { RE::TESEffectShader* shader{ nullptr }; float duration{ 1.0f }; };
		std::vector<TargetArt>    targetArts;      // 1.18.0: art objects applied on the struck enemy for `duration` s
		std::vector<TargetShader> targetShaders;   //         (Soulrender's brief dark-blood soul trap)
		RE::BGSExplosion*          explosion{ nullptr };   // 1.16.2: placed at the player's feet, facing their heading
		float                      explosionLife{ 4.0f };
	};

	struct Config
	{
		RE::TESGlobal*     rageGlobal{ nullptr };
		RE::SpellItem*     vehemenceSpell{ nullptr };
		RE::EffectSetting* vehemenceEffect{ nullptr };
		RE::EffectSetting* rageEffect{ nullptr };
		RE::BGSPerk*       root{ nullptr };
		RE::BGSPerk*       untempered{ nullptr };
		RE::BGSPerk*       vehemence{ nullptr };
		int                max{ 10 };
		int                maxUntempered{ 15 };
		double             fadeAfter{ 6.0 };
		double             fadeEvery{ 3.0 };
		double             combatGrace{ 3.0 };
		double             sprintGrace{ 1.0 };
		double             hitDedupe{ 0.25 };
		double             swingWindow{ 0.5 };   // one action per swing
		double             whiffDelay{ 0.45 };   // 1.16.0: seconds after a power attack's start the actions fire without a hit
		std::map<RE::BGSKeyword*, std::string> directions;   // PowerAttackType keyword -> trigger
		std::vector<Action> actions;
		// the meter: Oxygen Meter 2's movie, our own copy of its menu (setLocation's arguments, two colours)
		double             meterX{ 50.0 }, meterY{ 21.0 }, meterRot{ 0.0 }, meterXScale{ 50.0 }, meterYScale{ 50.0 };
		double             meterBar{ 0xE8400C }, meterFlash{ 0xFF2A00 };
		bool               meterFollowsCastingBar{ true };
		double             meterXOffset{ 0.0 };     // percent of the stage width, added after following the casting bar
		// 1.19.0: critical hit chance cap (curator 2026-12-08: "cap it to 75% in total"). The engine has no cap: the roll is
		// rand() % 1000 < chance x 10, so 100+ always crits. Applied after the attacker's and the target's perks have run.
		float                        critCap{ 0.0f };          // 0 = off
		// 1.20.0: reflect (the Fog Wood's Irlanda, curator 2026-12-08: "reflect all damage mechanic when her ward is up"). An
		// actor holding `reflectPerk` takes no weapon hit and no hostile magic Health loss: each is dealt to its attacker.
		RE::BGSPerk*                 reflectPerk{ nullptr };
		std::vector<RE::TESGlobal*>  critCapExemptGlobals;      // any == 1 on the player's hit: no cap (the Owl Bow's 5th shot)
		double             meterWidth{ 0.0 };       // an xscale of its own (0: the casting bar's); the height keeps the casting bar's
		bool               ready{ false };
		// Dragon's Breath
		RE::BGSPerk*       dragonPerk{ nullptr };
		RE::BGSPerk*       hissingPerk{ nullptr };   // 1.7.0: Hissing Dragon's cone, once per landed punch
		RE::BGSListForm*   hissingList{ nullptr };   // ORD_Lia_HissingDragon_FormList: the chosen cone spell
		std::vector<RE::SpellItem*> dragonSpells;
		std::vector<RE::BGSExplosion*> dragonBlasts;   // 1.1.1: each spell's look, set off at the target with it
		int                dragonEvery{ 5 };
		// Twin Effigies
		std::vector<RE::FormID> effigySpells;     // Shatterveil's Twin Effigies spells (all tiers)
		RE::TESFaction*    effigyFaction{ nullptr };
		RE::TESFaction*    allyFaction{ nullptr };   // 1.44.0: ZP_PlayerAllies, an ally of itself: everyone on the player's side
		bool               allyNoDamage{ false };    // 1.45.0: their blows and spells take no Health off each other
		// 1.46.0: the thrown gadgets (Landmines, Cryo Grenade): their shoutStart never reaches the graph, the power is cast
		// at once and ZP_GadgetThrow plays the throw on the GPMA overlay (tools/14's clips, one per entry of these tables)
		std::vector<RE::SpellItem*>       throwPowers;
		std::vector<float>                throwHips;     // hips turned from the crosshair, degrees, + = left
		std::vector<std::array<float, 4>> throwViews;    // first-person Spine2 in the camera's frame: right, forward, up, turn
		int                               throwCode{ 0 };
		RE::TESNPC*        effigyBase{ nullptr };
		double             effigyCastEvery{ 3.0 };
		double             effigyRange{ 2048.0 };
		double             effigySpawnWindow{ 3.0 };
		RE::SpellItem*     effigyCastSpell{ nullptr };   // 1.3.2: the one spell they cast (none: the player's)
		RE::TESObjectWEAP* effigyStaff{ nullptr };       // 1.36.0: the Arcane Bladestaff, put in every effigy's right hand
		RE::TESPackage*    effigyFollow{ nullptr };      // 1.38.0: the follow-the-player package, given at runtime (the effigies are on the player's base)
		RE::TESCombatStyle* effigyStyle{ nullptr };      // 1.38.0: the melee-first style, set on the combat controller
		// Ricochet Rounds
		RE::BGSPerk*       ricochetPerk{ nullptr };
		RE::BGSKeyword*    ricochetKeyword{ nullptr };
		int                ricochetChance{ 25 };
		int                ricochetHairTriggerBonus{ 25 };   // added to the chance with Hair Trigger (2026-11-02)
		double             ricochetRange{ 960.0 };
		double             ricochetCooldown{ 1.0 };
		// the pistol branch
		RE::BGSPerk*       hairTrigger{ nullptr };
		RE::BGSPerk*       pointBlank{ nullptr };
		RE::BGSPerk*       bladeBarrel{ nullptr };
		RE::BGSPerk*       coup{ nullptr };
		RE::SpellItem*     pistolHitSpell{ nullptr };
		RE::SpellItem*     bonusSpell{ nullptr };
		RE::SpellItem*     staggerSpell{ nullptr };
		RE::SpellItem*     bladeAbility{ nullptr };
		RE::EffectSetting* fanEffect{ nullptr };
		double             pointBlankRange{ 256.0 };
		double             pointBlankBonus{ 0.5 };
		double             coupBonus{ 1.0 };
		double             coupHealth{ 0.25 };
		double             bladeSeconds{ 3.0 };
		// 1.73.0 (curator 2027-01-01, "a scaling damage curve with pistols with the marksman stat"): every pistol shot
		// by the player does + marksmanMax x (Marksman / 100) ^ marksmanPower of the shot's damage - the shot is an
		// enchantment's flat magnitude, so the skill never reached it (bows and muskets scale through the weapon formula)
		double             marksmanMax{ 0.0 };
		double             marksmanPower{ 1.5 };
		RE::EffectSetting* bleedEffect{ nullptr };       // 1.73.0: Bleeding Shot's bleed, read back after a hit for the log
		// muskets (1.73.0, curator 2027-01-01 "Bleeding shot doesn't apply its Damage over time"): Bleeding Shot's bleed is
		// cast here on the musket hit event, the way Hair Trigger's pistol hit spell is; the gun hit spell's Papyrus relay
		// (2026-11-08) never showed in game
		RE::BGSPerk*       bleedingShot{ nullptr };
		RE::BGSPerk*       elementalRounds{ nullptr };   // logged with each musket hit
		RE::SpellItem*     musketBleedSpell{ nullptr };
		RE::SpellItem*     musketSunderSpell{ nullptr };   // 1.74.0: Elemental Rounds' armor strip (half, 10 s), on the musket hit
		// Firearms' graph flags (1.13.0): the SetBooleanGraphVariable perk entries' conditions are evaluated once, at
		// graph initialisation (HandleEntryPoint 54's only call site, 37982), so the flag = ours && musket rule runs here
		struct GraphFlag
		{
			RE::BSFixedString variable;
			RE::BGSPerk*      ours{ nullptr };      // Quick Reload / Run and Gun
			RE::BGSPerk*      enderal{ nullptr };   // Rapid Shot / Ranger: with it the engine's own value stands
		};
		std::vector<GraphFlag> graphFlags;
		// Arcane Bladestaff's Shatter Step (1.22.0): a dodge start with the keyworded staff drawn + an attunement
		RE::BGSKeyword*           bladestaffKeyword{ nullptr };
		RE::TESGlobal*            bladestaffGlobal{ nullptr };
		RE::SpellItem*            bladestaffDodge{ nullptr };
		RE::SpellItem*            bladestaffVeil{ nullptr };     // 1.23.0: the invisibility, cast veilDelay after the shatter
		std::vector<RE::EffectSetting*> bladestaffWatch;   // 1.38.2 diagnostic: active effects on the player whose life is logged
		// 1.40.0 (curator 2026-12-11, Sorcery's non-bladestaff talents retired): taken off the player at every load, one point back per perk
		RE::TESGlobal*                  retiredPoints{ nullptr };
		std::vector<std::pair<std::string, RE::BGSPerk*>>   retiredPerks;
		std::vector<std::pair<std::string, RE::SpellItem*>> retiredSpells;
		std::vector<std::pair<std::string, RE::TESShout*>>  retiredShouts;
		// 1.42.0 (curator 2026-12-11): a kill by the player's lightning damage (a spell, enchantment or weapon whose effects are
		// resisted by Shock, or any form of a listed plugin - Clockwork Thunder) charges the Gadget Battery by batteryPerKill
		RE::TESGlobal*                  batteryGlobal{ nullptr };
		float                           batteryPerKill{ 5.0f };
		float                           batteryWindow{ 3.0f };       // the kill must follow the lightning hit within this
		// 1.43.0 (curator 2026-12-26: "lets have Lightning damage hits also charge a small % of battery"): every lightning hit
		// adds batteryPerHit; one enemy counts once per batteryHitGap (a weapon's blow and its enchantment are two events), a
		// channelled spell once per batteryStreamGap
		float                           batteryPerHit{ 0.0f };
		float                           batteryHitGap{ 0.25f };
		float                           batteryStreamGap{ 1.0f };
		std::vector<RE::FormID>         lightningForms;              // whole forms that count (the Clockwork Thunder rifle)
		std::vector<const RE::TESFile*> lightningPlugins;            // every form of these plugins counts (its bolts)
		float                     bladestaffVeilDelay{ 0.15f };
		RE::BGSPerk*              bladestaffDodgePerk{ nullptr };   // 1.35.0: Shatter Step talent; without it the roll is plain
		float                     bladestaffReformDelay{ 1.0f };   // the second shatter, as the body re-forms
		Action::TargetShader     bladestaffShatterShader;        // 1.23.2: laid on the player by the DLL
		Action::TargetShader     bladestaffGlassShader;
		bool                      bladestaffHoldInHand{ false };  // 1.23.0: move the staff's 3D WEAPON <-> its Prn node ourselves
		std::uint32_t             bladestaffDashKey{ 0 };          // 1.24.0: Shatterveil's dash-dodge key (0 since 1.25.0: the TK roll stays)
		struct BladestaffElement { RE::TESEffectShader* cloak{ nullptr }; RE::BGSArtObject* cloakArt{ nullptr }; RE::TESBoundObject* trail{ nullptr }; float scale{ 0.5f }; };
		std::map<RE::BGSPerk*, int> bladestaffStancePerks;   // 1.26.0: stance perk -> attunement
		int                       bladestaffStanceNone{ 0 };     // the attunement of no stance perk (0 = none)
		std::map<int, RE::BGSPerk*> bladestaffAttunePerks;     // attunement -> the perk that teaches it
		std::map<int, BladestaffElement> bladestaffElements;      // 1.25.0: by attunement (global value)
		float                     bladestaffCloakSeconds{ 1.2f };
		float                     bladestaffHideStaffSeconds{ 1.0f };
		bool                      bladestaffSprintDodge{ true };   // 1.30.0: the dodge key while sprinting = the staff's dodge   // 1.27.0: the staff's 3D culled while the roll's veil hides the player
		int                       bladestaffMistCount{ 5 };       // the trail: how many, when, how long
		float                     bladestaffMistDelay{ 0.45f };
		float                     bladestaffMistSeconds{ 2.5f };
		float                     bladestaffTrailSpacing{ 150.0f };
		std::vector<std::string>  bladestaffDodgeEvents;
		struct BladestaffCast { RE::SpellItem* spell{ nullptr }; float mana{ 0.0f }; float health{ 0.0f }; RE::BGSPerk* perk{ nullptr }; bool self{ false }; std::vector<std::string> also; std::vector<std::string> unlessRecent; float unlessSeconds{ 1.0f }; bool fromHand{ false }; RE::BGSSoundDescriptorForm* tell{ nullptr }; };   // 1.65.0: `tell` = a one-shot played when a charged orb hold's direction picks this cast   // 1.28.0: perk gate, self casts; 1.58.0: `fromHand` = the payload's own spell is equipped in the orb's hand for the cast (FW sees the hand); 1.48.0: `also` = tags cast after this one (their own gates); 1.50.0: `unlessRecent` = skipped when one of these tags fired within `unlessSeconds`
		std::unordered_map<std::string, BladestaffCast> bladestaffCasts;   // 1.23.0: PIE payload -> right-hand cast
		// 1.47.0 (curator 2026-12-29: Hogwarts in Skyrim's wands as Sorcery's other implement): a second table of PIE payloads,
		// read from ZenProphecyRage.wand.json, used when the right-hand weapon carries the wand keyword (no attunement global)
		RE::BGSKeyword*                                 wandKeyword{ nullptr };
		std::unordered_map<std::string, BladestaffCast> wandCasts;
		std::unordered_map<const RE::MagicItem*, float> wandScalePower;   // 1.49.0: a scaled spell's own curve power (the full charges: steeper)
		std::vector<std::pair<float, float>> wandScale;                    // 1.51.0: the wand's own (Elementalism up to, effectiveness) steps
		std::set<const RE::MagicItem*> wandSpells;                         // 1.51.0: every spell the wand table casts or lists as scaled
		// 1.52.0 (curator 2026-12-31: the Occult orb casts Forbidden Witchcraft's soul spells like the wand; its own DLL scales them)
		// A third table of PIE payloads, read from ZenProphecyRage.orb.json, used when the right-hand weapon carries the orb keyword.
		// Its spells are NOT entered in bladestaffScaledSet / wandSpells / wandScalePower: Elementalism never touches them.
		RE::BGSKeyword*                                 orbKeyword{ nullptr };
		std::unordered_map<std::string, BladestaffCast> orbCasts;
		// 1.66.0 (curator 2026-12-31: "keep the spear as the light attack; everything else make a spell you normally select in the magic menu for the
		// Right hand, they can only be cast when the Orb is in the left hand"; "you can give the right hand the effects the base spell mod gives";
		// "make cursed bond be the charged spell for the left hand Orb"): Forbidden Witchcraft's own spells, granted while their talent is owned
		// (OrbSpellsSync), their Mana cost overridden from the json, and interrupted with a notice when cast without the orb in the left hand
		struct OrbRightSpell { std::string tag; RE::SpellItem* spell{ nullptr }; float mana{ 0.0f }; float health{ 0.0f }; RE::BGSPerk* perk{ nullptr }; std::string perkName; RE::BGSSoundDescriptorForm* tell{ nullptr }; };
		std::vector<OrbRightSpell> orbRightHand;
		// 1.67.0 (curator 2026-12-31: "add a small health cost to the actual spells (not the orb light attack)"; "add a small health leech from the damage
		// dealt by the Spear on enemies effected by cursed bond"): `health` per cast / right-hand spell (the Wave's per second); the Bond's victims are
		// remembered by the DLL (the crosshair actor and everyone within bondRadius of it, for bondSeconds, as FW binds them) and for bondWindow s
		// after a Spear every drop in a bound victim's Health heals the player bondShare of it
		float orbBondRadius{ 900.0f }, orbBondSeconds{ 20.0f }, orbBondShare{ 0.5f }, orbBondWindow{ 2.0f };
		// 1.72.0 (curator 2026-12-31 21:50: the Spear is "Eldritch Blast" and gets "the same bonus synergy we had with Witchbolt"): Reversal Shadow's
		// rule, +blastDamage flat Health damage to a victim burning with Witch Bolt (Triumvirate's effect). FW deals the Blast's damage itself, so
		// the DLL snapshots every live actor within blastRadius that carries the effect at the tap and, for blastWindow s, pays the bonus to each
		// whose Health has dropped since (once per Blast); the Bond leech sees that damage like any other
		RE::EffectSetting* orbBlastEffect{ nullptr };
		float orbBlastDamage{ 20.0f }, orbBlastRadius{ 5000.0f }, orbBlastWindow{ 2.0f };
		// 1.68.0 (curator 2026-12-31: "make Waves of subjugation not be able to lift / stun lock Bosses / unique enemies"): the Wave is refused
		// (interrupted with a notice) while it is charged or channelled at a unique actor or one carrying any of these keywords
		bool                         orbWaveImmuneUnique{ true };
		std::vector<RE::BGSKeyword*> orbWaveImmuneKeywords;
		std::vector<RE::SpellItem*>  orbWaveImmuneSpells;
		bool                         orbWaveImmuneAboveLevel{ true };   // 1.71.0: only lesser enemies (the Cryo Grenade's rule: level <= the player's)    // 1.70.0: an actor carrying one of these is immune too (Legendary Enemies' MutationMonitor marks its legendaries)
		// 1.69.0 (curator 2026-12-31: "I only have 5 entropy stat and the damage of things is too high for only 5 ... it needs to hit 25 before
		// dealing ok damage"): Forbidden Witchcraft's damage settings are rewritten every second from the player's Entropy (Conjuration) on a
		// curve like Elementalism's. FW's own SkillScaling gain (1 + s * (skill - 15) / 85 from level 15) is divided out so the curve is the whole
		// story for damage; durations and reach keep FW's gain. Each entry: an ini key, its global's RVA in FW 1.0.6, and the shipped ini value
		// (the base; checked once against the live value, so a different FW build leaves everything alone).
		struct OrbDamageKnob { std::string key; std::uintptr_t rva; float base; };
		std::vector<OrbDamageKnob> orbDamageKnobs;
		float orbDamageMin{ 0.15f }, orbDamageMax{ 1.0f }, orbDamageFrom{ 1.0f }, orbDamageTo{ 100.0f }, orbDamagePower{ 1.5f }, orbFwSkillScaling{ 1.0f };
		// 1.53.0 (curator 2026-12-31: the orb 'glows / flares with energy' while casting): the orb json's optional "flare"
		// object - these nodes of the equipped orb's 3D are scaled up by their factor for this many seconds on every orb cast
		float                                        orbFlareSeconds{ 0.5f };
		std::vector<std::pair<std::string, float>>   orbFlare;   // (node name under WEAPON, scale factor); empty = no flare
		// 1.55.0 (curator 2026-12-31: the orb is a staff-class focus; its staff cast picks the payload): the orb is a Staff-class WEAP whose no-op
		// enchantment the game casts with the staff charge/release animations; that cast (TESSpellCastEvent) picks the payload:
		// sprinting = $SpectralStep, held >= orbHoldSeconds = the direction's spell ($SoulReap standing), a tap = $Spear
		// 1.56.0 (curator 2026-12-31: the orb is a worn item that puts a hidden spell in the left hand; its cast picks the payload): the orb is a worn ARMO (orbArmor) that
		// puts a hidden Self fire-and-forget SPELL (orbSpell, whose casting art is the orb) in the player's left hand; the game plays
		// the real spell charge/release and its cast (TESSpellCastEvent) picks the payload: sprinting = $SpectralStep, the cast button
		// held >= orbHoldSeconds = the direction's spell ($SoulReap standing), a tap = $Spear
		RE::TESObjectARMO*                           orbArmor{ nullptr };
		RE::SpellItem*                               orbSpell{ nullptr };
		float                                        orbHoldSeconds{ 1.0f };
		float orbSpearCooldown{ 2.0f };   // 1.63.0: seconds between Spear taps
		// 1.59.0 (curator 2026-12-31: "tiny little hands with smoke reach out of the orb as part of its effects"): the orb's hand mesh carries
		// `count` holders ZP_OrbHand0.. (local +z radially out of the stone), each a tiny copy of FW's Hands of the Grave arm (bones
		// ZP_OrbHand{i}_X00..X25: X10 the wrist, X11/14/17/20/23 the finger roots) plus smoke billboards ZP_OrbHand{i}_Smoke0..2 authored
		// at their own base scale and translate. The DLL poses them from the 20 ms task: at random, at most `maxOut` arms rise out of the
		// stone, curl and sway, then sink back.
		struct OrbHands
		{
			bool  enabled{ false };
			int   count{ 6 };
			int   maxOut{ 3 };
			int   smokeCount{ 3 };
			float everyMin{ 2.0f }, everyMax{ 6.0f };   // seconds between one hand's appearances
			float rise{ 0.9f }, hold{ 1.6f }, sink{ 0.7f };
			float curlDegrees{ 35.0f }, swayDegrees{ 12.0f };
			float smokeRise{ 1.5f }, smokeScale{ 2.0f };   // smoke: scale = base * smokeScale * (0.4 + 0.6 phase), z = base + smokeRise * phase * 40
			float inset{ 10.0f };   // how far (holder-parent units) inside the stone the arm starts
		} orbHands;
		// 1.60.0 (curator 2026-12-31: "add small dark clouds around the orb, use the same clouds as the spells from the talents"): billboards
		// ZP_OrbCloud0.. (FW's smoke quads, children of the stone's ordered node, authored on a sphere round the stone) orbit the stone's local
		// Z, bob and pulse, from the 20 ms task.
		struct OrbClouds
		{
			bool  enabled{ false };
			int   count{ 8 };
			float orbitSeconds{ 9.0f };
			float bob{ 1.5f };
			float pulse{ 0.15f };
		} orbClouds;
		// 1.64.0 (curator 2026-12-31: "add this sound when the Orb casting is charging and loop it while the spells are held charged"): a looping
		// sound descriptor (Prophecy's ZP_Prophecy_SoulglassWhisperLP) started on the player when a hold of the orb's cast button becomes a
		// charge (held >= holdSeconds while the orb hand's caster is charging/ready) and faded out when the caster leaves that state.
		RE::BGSSoundDescriptorForm*                  orbWhisper{ nullptr };
		float                                        orbWhisperFadeMs{ 250.0f };
		RE::BGSArtObject*                            orbArt{ nullptr };   // 1.58.0 (curator 2026-12-31: the projectile spells fire from the orb: FW's spell is equipped in the hand for the cast): the orb's hand art, given at load to every fromHand payload's effect that has none
		struct BladestaffStage { RE::BGSPerk* perk{ nullptr }; int lights{ 1 }; std::set<int> powers; };
		std::map<int, std::vector<BladestaffStage>> bladestaffStages;   // 1.31.0: attunement -> the moveset's stages, in talent order
		std::vector<std::pair<float, float>> bladestaffScale;   // 1.32.0: (Elementalism up to, cast effectiveness) steps
		float bladestaffScaleMin{ 1.0f }, bladestaffScaleMax{ 1.0f }, bladestaffScaleFrom{ 1.0f }, bladestaffScaleTo{ 100.0f };   // 1.33.0: or a line
		float bladestaffScalePower{ 1.0f };   // 1.34.0: the line bent (progress ** power)
		float bladestaffVeilSeconds{ 0.0f };  // 1.34.0: the veil dispelled this long after it is cast (0 = the record's duration)
		std::vector<RE::SpellItem*> bladestaffScaledSpells;   // 1.33.0: placed damage (cloak auras, the blizzard's hazard) scaled in ModifyActorValue
		std::set<const RE::MagicItem*> bladestaffScaledSet;   // 1.33.1: EVERY staff spell (casts + placed), scaled where its effects change a value
		// Starling Power Armor's right-arm power swing (1.9.0)
		RE::TESGlobal*     armGlobal{ nullptr };
		RE::SpellItem*     armChain{ nullptr };
		RE::TESRace*       armRace{ nullptr };    // 1.41.0: the armor's race (the player piloting it, or the companion)
		RE::SpellItem*     armWave{ nullptr };    // its shockwave, cast by every blow an armor lands
		float              armWaveSwing{ 0.5f };  // hits closer than this from one armor are one swing
		// Orbit Ward's shield (1.8.0)
		RE::EffectSetting* wardEffect{ nullptr };
		int                wardHits{ 2 };
		float              wardFraction{ 0.5f };
		// Arcane Arsenal's elemental arrows
		RE::BGSPerk*       arsenalPerk{ nullptr };
		RE::TESGlobal*     arsenalGlobal{ nullptr };
		std::vector<RE::BGSArtObject*> arsenalArts;   // fire, frost, lightning
		float              arsenalScale{ 0.3f };
		// Prophecy Armor Sets (1.14.0, 2026-11-19): each set's piece counter (Prophecy's ZP_SetCount_* globals, written
		// by Enderal's _00E_ArmorSetScript) and the pieces its last tier needs. Bloodsworn: Rage builds rageBonus faster
		// (a fraction carried from hit to hit); Powder Duelist: Ricochet Rounds' chance + ricochetBonus; Dust Pit
		// Brawler: Invoker every invokerEvery-th unarmed hit instead of Dragon's Breath's every
		RE::TESGlobal*     setRage{ nullptr };
		int                setRagePieces{ 4 };
		double             setRageBonus{ 0.2 };
		RE::TESGlobal*     setFirearms{ nullptr };
		int                setFirearmsPieces{ 4 };
		int                setRicochetBonus{ 20 };
		RE::TESGlobal*     setMartial{ nullptr };
		int                setMartialPieces{ 3 };
		int                setInvokerEvery{ 5 };
		// Second Wind (1.15.0, curator 2026-11-20: "stop poison affecting Stamina"; on Second Wind since 1.15.1): while the player
		// holds this perk, no poison-resisted value-modifier effect touches their Stamina (ModifyActorValue hook)
		RE::BGSPerk*       poisonImmunePerk{ nullptr };
		// Surrounded (1.15.1, curator 2026-11-20: "regen the stamina immediately instead of when the regen decay is
		// ready"): paid here, every tick, instead of by the ability's Papyrus OnUpdate once a second
		RE::BGSPerk*       surroundedPerk{ nullptr };
		float              surroundedRadius{ 400.0f };
		int                surroundedMin{ 3 };
		float              surroundedPerSecond{ 2.0f };
	} g_cfg;

	bool SetWorn(const RE::TESGlobal* a_count, int a_pieces) { return a_count && a_count->value >= static_cast<float>(a_pieces); }

	// state - touched only on the game's main thread (hit events and the tick task both run there)
	int               g_rage = 0;
	Clock::time_point g_lastHit{};
	Clock::time_point g_lastFade{};
	Clock::time_point g_lastSprint{};
	Clock::time_point g_leftCastPressedAt{}, g_rightCastPressedAt{};   // 1.56.0 (curator 2026-12-31: the orb is a worn item that puts a hidden spell in the left hand; its cast picks the payload): when each hand's cast button went down (the input sink)
	bool g_orbBinding{ false };
	Clock::time_point g_orbGameCastIgnoreUntil{};
	Clock::time_point g_orbSpearAt{};               // 1.63.0: the last tap that fired the Spear (its cooldown)
	std::string       g_orbTellTag;                 // 1.65.0: the tag the last tell was played for in this hold (1.66.0: the hold is always $CursedBond)
	Clock::time_point g_orbSyncAt{};                // 1.66.0: the last OrbSpellsSync
	Clock::time_point g_orbDeniedAt{};              // 1.66.0: the last "Soulglass must be in your left hand" notice
	const void*       g_orbRightTold{ nullptr };    // 1.66.0: the right-hand spell whose tell played for this charge
	// 1.69.0: FW's damage knobs scaled by Entropy
	std::uintptr_t g_fwBase{ 0 };          // FW's module base, 0 until looked up
	int            g_fwKnobState{ 0 };     // 0 unchecked, 1 live (bases matched the shipped ini), -1 off (mismatch or no FW)
	float          g_fwKnobScale{ -1.0f }; // the last multiplier written
	float OrbDamageCurve(float a_entropy)
	{
		const auto& c = g_cfg;
		const float span = std::max(c.orbDamageTo - c.orbDamageFrom, 1.0f);
		const float x = std::clamp((a_entropy - c.orbDamageFrom) / span, 0.0f, 1.0f);
		return c.orbDamageMin + (c.orbDamageMax - c.orbDamageMin) * std::pow(x, c.orbDamagePower);
	}
	void OrbDamageTick(RE::PlayerCharacter* a_player)   // once a second from OrbHoldTick
	{
		if (g_cfg.orbDamageKnobs.empty() || g_fwKnobState < 0) return;
		if (!g_fwBase) {
			const auto mod = REX::W32::GetModuleHandleW(L"MarvelliteForbiddenWitchcraft.dll");
			if (!mod) { g_fwKnobState = -1; SKSE::log::info("Orb: damage curve off, Forbidden Witchcraft's DLL is not loaded"); return; }
			g_fwBase = reinterpret_cast<std::uintptr_t>(mod);
		}
		if (g_fwKnobState == 0) {   // the live values must be the shipped ini's before anything is written
			for (const auto& k : g_cfg.orbDamageKnobs) {
				const float live = *reinterpret_cast<const float*>(g_fwBase + k.rva);
				if (std::fabs(live - k.base) > 0.01f) {
					g_fwKnobState = -1;
					SKSE::log::info("Orb: damage curve OFF: FW's {} reads {} where the shipped ini says {} (other FW build or ini?)", k.key, live, k.base);
					return;
				}
			}
			g_fwKnobState = 1;
			SKSE::log::info("Orb: damage curve live on {} FW settings", g_cfg.orbDamageKnobs.size());
		}
		const float entropy = a_player->AsActorValueOwner()->GetActorValue(RE::ActorValue::kConjuration);
		const float gain = 1.0f + g_cfg.orbFwSkillScaling * std::clamp((entropy - 15.0f) / 85.0f, 0.0f, 1.0f);   // FW's own, divided out
		const float scale = OrbDamageCurve(entropy) / gain;
		if (std::fabs(scale - g_fwKnobScale) < 0.001f) return;
		g_fwKnobScale = scale;
		for (const auto& k : g_cfg.orbDamageKnobs) *reinterpret_cast<float*>(g_fwBase + k.rva) = k.base * scale;
		SKSE::log::info("Orb: Entropy {:.0f}: FW damage x{:.3f} after its own gain x{:.2f} (= {:.0f}% of the full values)", entropy, scale, gain, OrbDamageCurve(entropy) * 100.0f);
	}
	TDM_API::IVTDM1* g_tdm{ nullptr };              // 1.68.0: True Directional Movement's API (its target lock), requested at kPostPostLoad
	Clock::time_point g_orbWaveRefusedAt{};          // 1.68.0: the last "the souls cannot hold this one" notice
	struct OrbBound { Clock::time_point until; float lastHealth; };
	std::unordered_map<RE::FormID, OrbBound> g_orbBound;   // 1.67.0: the Bond's victims, by the DLL's own reckoning
	std::unordered_map<RE::FormID, float> g_orbBlastWatch;   // 1.72.0: Witch-Bolted actors and their Health at the last Blast tap
	float             g_orbLeeched{ 0.0f };          // 1.67.0: Health leeched since the last Spear
	Clock::time_point g_orbWaveCostAt{};             // 1.67.0: the Wave's per-second Health cost clock
	Clock::time_point g_orbHeldAt{};                 // 1.57.0 (curator 2026-12-31: a tap fires the Spear at once; a hold charges and the direction picks the spell at the fire): when a real hold was released (the direction sampled then)
	std::string       g_orbHeldDirection;             // 1.57.0 (curator 2026-12-31: a tap fires the Spear at once; a hold charges and the direction picks the spell at the fire): forward / back / left / right / none
	void OrbBlastWatch(RE::PlayerCharacter* a_player);   // 1.72.0: defined with the Bond leech below
	void CastOrbTag(RE::PlayerCharacter* player, const std::string& tag, bool leftHand);   // 1.57.0 (curator 2026-12-31: a tap fires the Spear at once; a hold charges and the direction picks the spell at the fire): defined below the PIE handler
	const char* OrbDirectionNow(float& x, float& y)   // 1.57.0 (curator 2026-12-31: a tap fires the Spear at once; a hold charges and the direction picks the spell at the fire): the movement input's direction (the 1.55.0 rule: forward/back take precedence)
	{
		const auto in = RE::PlayerControls::GetSingleton()->data.moveInputVec;
		x = in.x; y = in.y;
		constexpr float kDead = 0.3f;
		if (in.y > kDead && in.y >= std::abs(in.x)) return "forward";
		if (in.y < -kDead && -in.y >= std::abs(in.x)) return "back";
		if (in.x < -kDead) return "left";
		if (in.x > kDead) return "right";
		return "none";
	}
	const char* OrbTagForDirection(const std::string& d)   // 1.57.0 (curator 2026-12-31: a tap fires the Spear at once; a hold charges and the direction picks the spell at the fire)
	{
		(void)d;
		return "$CursedBond";   // 1.66.0 (curator 2026-12-31: "make cursed bond be the charged spell for the left hand Orb"): the hold is always the Bond; the other spells are the right hand's
	}   // 1.56.0 (curator 2026-12-31: the orb is a worn item that puts a hidden spell in the left hand; its cast picks the payload): the equip-binding re-entrancy guard
	Clock::time_point g_outOfCombatSince{};
	bool              g_wasInCombat = false;
	bool              g_vehemenceOn = false;
	std::map<std::pair<RE::FormID, RE::FormID>, Clock::time_point> g_recentHits;   // (cause, target) -> last counted
	std::atomic<bool> g_running{ false };

	double Seconds(Clock::duration a_d) { return std::chrono::duration<double>(a_d).count(); }

	RE::FormID Hex(const nlohmann::json& a_j) { return static_cast<RE::FormID>(std::stoul(a_j.get<std::string>(), nullptr, 16)); }

	template <class T>
	T* Lookup(std::string_view a_plugin, const nlohmann::json& a_id, std::string_view a_what)
	{
		auto* form = RE::TESDataHandler::GetSingleton()->LookupForm<T>(Hex(a_id), a_plugin);
		if (!form) {
			SKSE::log::warn("{} {:06X} not found in {}", a_what, Hex(a_id), a_plugin);
		}
		return form;
	}

	void FollowCastingBar();

	void LoadConfig()
	{
		std::ifstream in{ std::string(kConfigPath) };
		if (!in) {
			SKSE::log::error("{} missing - Rage is off", kConfigPath);
			return;
		}
		nlohmann::json j;
		try {
			j = nlohmann::json::parse(in);
		} catch (const std::exception& e) {
			SKSE::log::error("{}: {} - Rage is off", kConfigPath, e.what());
			return;
		}
		const auto plugin = j["plugin"].get<std::string>();
		const auto actionPlugin = j["actionPlugin"].get<std::string>();
		auto& c = g_cfg;
		c.rageGlobal = Lookup<RE::TESGlobal>(plugin, j["rageGlobal"], "ZP_Rage global");
		if (j.contains("retiredTalents")) {
			auto& r = j["retiredTalents"];
			c.retiredPoints = Lookup<RE::TESGlobal>(plugin, r["points"], "ZP_ProphecyPoints global");
			for (auto& e : r["perks"]) {
				if (auto* f = Lookup<RE::BGSPerk>(plugin, e["id"], "retired talent perk")) c.retiredPerks.emplace_back(e["name"].get<std::string>(), f);
			}
			for (auto& e : r["spells"]) {
				if (auto* f = Lookup<RE::SpellItem>(e["plugin"].get<std::string>(), e["id"], "retired talent spell")) c.retiredSpells.emplace_back(e["name"].get<std::string>(), f);
			}
			for (auto& e : r["shouts"]) {
				if (auto* f = Lookup<RE::TESShout>(e["plugin"].get<std::string>(), e["id"], "retired talent shout")) c.retiredShouts.emplace_back(e["name"].get<std::string>(), f);
			}
			SKSE::log::info("retired talents: {} perks, {} spells, {} shouts come off the player at every load", c.retiredPerks.size(), c.retiredSpells.size(), c.retiredShouts.size());
		}
		if (j.contains("batteryCharge")) {
			auto& b = j["batteryCharge"];
			c.batteryGlobal = Lookup<RE::TESGlobal>(plugin, b["global"], "ZP_GadgetBattery global");
			c.batteryPerKill = b.value("perKill", 5.0f);
			c.batteryWindow = b.value("window", 3.0f);
			c.batteryPerHit = b.value("perHit", 0.0f);
			c.batteryHitGap = b.value("hitGap", 0.25f);
			c.batteryStreamGap = b.value("streamGap", 1.0f);
			auto* dh = RE::TESDataHandler::GetSingleton();
			for (auto& e : b["forms"]) {
				const auto pl = e["plugin"].get<std::string>();
				if (!dh->LookupModByName(pl)) { SKSE::log::info("battery charge: {} not loaded, its forms skipped", pl); continue; }
				// the untyped lookup: LookupForm<TESForm> compares the form's type with "none" and never finds anything (1.42.0's log)
				if (auto* f = dh->LookupForm(Hex(e["id"]), pl)) c.lightningForms.push_back(f->GetFormID());
				else SKSE::log::warn("lightning form {:06X} not found in {}", Hex(e["id"]), pl);
			}
			for (auto& e : b["plugins"]) {
				const auto pl = e.get<std::string>();
				if (auto* f = dh->LookupModByName(pl)) c.lightningPlugins.push_back(f);
				else SKSE::log::info("battery charge: {} not loaded", pl);
			}
			SKSE::log::info("battery charge: +{}% per lightning hit (one per enemy each {} s, channelled {} s), +{}% per lightning kill within {} s, {} listed forms, {} listed plugins",
				c.batteryPerHit, c.batteryHitGap, c.batteryStreamGap, c.batteryPerKill, c.batteryWindow, c.lightningForms.size(), c.lightningPlugins.size());
		}
		c.vehemenceSpell = Lookup<RE::SpellItem>(plugin, j["vehemenceSpell"], "Vehemence spell");
		c.vehemenceEffect = Lookup<RE::EffectSetting>(plugin, j["vehemenceEffect"], "Vehemence effect");
		c.rageEffect = Lookup<RE::EffectSetting>(plugin, j["rageEffect"], "Rage effect");
		c.root = Lookup<RE::BGSPerk>(plugin, j["perks"]["root"], "Bloodied Fury perk");
		c.untempered = Lookup<RE::BGSPerk>(plugin, j["perks"]["untempered"], "Untempered perk");
		c.vehemence = Lookup<RE::BGSPerk>(plugin, j["perks"]["vehemence"], "Vehemence perk");
		c.max = j["max"].get<int>();
		c.maxUntempered = j["maxUntempered"].get<int>();
		c.fadeAfter = j["fadeAfter"].get<double>();
		c.fadeEvery = j["fadeEvery"].get<double>();
		c.combatGrace = j["combatGrace"].get<double>();
		c.sprintGrace = j["sprintGrace"].get<double>();
		c.hitDedupe = j["hitDedupe"].get<double>();
		c.swingWindow = j.value("swingWindow", 0.5);
		c.whiffDelay = j.value("whiffDelay", 0.45);
		if (j.contains("dragonsBreath")) {
			auto& d = j["dragonsBreath"];
			c.dragonPerk = Lookup<RE::BGSPerk>(plugin, d["perk"], "Dragon's Breath perk");
			c.dragonEvery = d["every"].get<int>();
			for (auto& s : d["spells"]) {
				if (auto* spell = Lookup<RE::SpellItem>(plugin, s, "Dragon's Breath spell")) {
					c.dragonSpells.push_back(spell);
				}
			}
			if (d.contains("explosions")) {
				for (auto& s : d["explosions"]) {
					c.dragonBlasts.push_back(Lookup<RE::BGSExplosion>(plugin, s, "Dragon's Breath blast"));
				}
			}
			SKSE::log::info("Dragon's Breath: every {} unarmed hits, {} spells, {} blasts", c.dragonEvery,
				c.dragonSpells.size(), c.dragonBlasts.size());
		}
		if (j.contains("hissingDragon")) {
			auto& h = j["hissingDragon"];
			c.hissingPerk = Lookup<RE::BGSPerk>(plugin, h["perk"], "Hissing Dragon perk");
			c.hissingList = Lookup<RE::BGSListForm>(plugin, h["list"], "Hissing Dragon form list");
			SKSE::log::info("Hissing Dragon: cone per landed punch, list {}", c.hissingList ? "found" : "MISSING");
		}
		if (j.contains("ricochet")) {
			auto& r = j["ricochet"];
			c.ricochetPerk = Lookup<RE::BGSPerk>(plugin, r["perk"], "Ricochet Rounds perk");
			c.ricochetKeyword = Lookup<RE::BGSKeyword>(r["keywordPlugin"].get<std::string>(), r["keyword"], "ZP_FlintlockShot keyword");
			c.ricochetChance = r["chance"].get<int>();
			c.ricochetHairTriggerBonus = r.value("hairTriggerBonus", 0);
			c.ricochetRange = r["range"].get<double>();
			c.ricochetCooldown = r["cooldown"].get<double>();
			SKSE::log::info("Ricochet Rounds: {}% (+{}% with Hair Trigger) within {} units", c.ricochetChance,
				c.ricochetHairTriggerBonus, c.ricochetRange);
		}
		if (j.contains("pistols")) {
			auto& p = j["pistols"];
			c.hairTrigger = Lookup<RE::BGSPerk>(plugin, p["hairTrigger"], "Hair Trigger perk");
			c.pointBlank = Lookup<RE::BGSPerk>(plugin, p["pointBlank"], "Point Blank perk");
			c.bladeBarrel = Lookup<RE::BGSPerk>(plugin, p["bladeBarrel"], "Blade and Barrel perk");
			c.coup = Lookup<RE::BGSPerk>(plugin, p["coup"], "Coup de Grace perk");
			c.pistolHitSpell = Lookup<RE::SpellItem>(plugin, p["hitSpell"], "Hair Trigger hit spell");
			c.bonusSpell = Lookup<RE::SpellItem>(plugin, p["bonusSpell"], "pistol bonus damage spell");
			c.staggerSpell = Lookup<RE::SpellItem>(plugin, p["staggerSpell"], "Point Blank stagger spell");
			c.bladeAbility = Lookup<RE::SpellItem>(plugin, p["bladeAbility"], "Blade and Barrel ability");
			c.fanEffect = Lookup<RE::EffectSetting>(plugin, p["fanEffect"], "Fan the Hammer effect");
			c.pointBlankRange = p["pointBlankRange"].get<double>();
			c.pointBlankBonus = p["pointBlankBonus"].get<double>();
			c.coupBonus = p["coupBonus"].get<double>();
			c.coupHealth = p["coupHealth"].get<double>();
			c.bladeSeconds = p["bladeSeconds"].get<double>();
			c.marksmanMax = p.value("marksmanMax", 0.0);       // 1.73.0
			c.marksmanPower = p.value("marksmanPower", 1.5);
			if (p.contains("bleedEffect")) {
				c.bleedEffect = Lookup<RE::EffectSetting>(plugin, p["bleedEffect"], "Bleeding Shot bleed effect");
			}
			SKSE::log::info("pistol talents: point blank {} units +{}, coup +{} below {}, blade {} s, Marksman +{:.0f}% x (skill/100)^{}", c.pointBlankRange,
				c.pointBlankBonus, c.coupBonus, c.coupHealth, c.bladeSeconds, c.marksmanMax * 100.0, c.marksmanPower);
		}
		if (j.contains("muskets")) {   // 1.73.0
			auto& m = j["muskets"];
			c.bleedingShot = Lookup<RE::BGSPerk>(plugin, m["bleedingShot"], "Bleeding Shot perk");
			c.elementalRounds = Lookup<RE::BGSPerk>(plugin, m["elementalRounds"], "Elemental Rounds perk");
			c.musketBleedSpell = Lookup<RE::SpellItem>(plugin, m["bleedSpell"], "Bleeding Shot bleed spell");
			if (m.contains("sunderSpell")) {   // 1.74.0
				c.musketSunderSpell = Lookup<RE::SpellItem>(plugin, m["sunderSpell"], "Elemental Rounds sunder spell");
			}
			SKSE::log::info("musket talents: Bleeding Shot's bleed {:08X} and Elemental Rounds' armor strip {:08X} cast on the musket hit event",
				c.musketBleedSpell ? c.musketBleedSpell->GetFormID() : 0u, c.musketSunderSpell ? c.musketSunderSpell->GetFormID() : 0u);
		}
		if (j.contains("arsenal")) {
			auto& a = j["arsenal"];
			c.arsenalPerk = Lookup<RE::BGSPerk>(plugin, a["perk"], "Arcane Arsenal perk");
			c.arsenalGlobal = Lookup<RE::TESGlobal>(plugin, a["global"], "Arcane Arsenal element global");
			for (auto& s : a["arts"]) {
				c.arsenalArts.push_back(Lookup<RE::BGSArtObject>(plugin, s, "Arcane Arsenal arrow art"));
			}
			c.arsenalScale = a.value("scale", 0.3f);
			SKSE::log::info("Arcane Arsenal arrows: {} arts, scale {}", c.arsenalArts.size(), c.arsenalScale);
		}
		if (j.contains("centurion")) {
			auto& a = j["centurion"];
			c.armGlobal = Lookup<RE::TESGlobal>(plugin, a["armGlobal"], "Starling Power Armor right-arm global");
			c.armChain = Lookup<RE::SpellItem>(plugin, a["chainSpell"], "Starling Power Armor chain lightning");
			SKSE::log::info("Starling Power Armor: right-arm power hits cast {}", c.armChain ? c.armChain->GetName() : "(none)");
			if (a.contains("shockwave")) {
				c.armRace = Lookup<RE::TESRace>(plugin, a["race"], "Starling Power Armor race");
				c.armWave = Lookup<RE::SpellItem>(plugin, a["shockwave"], "Starling Power Armor shockwave");
				c.armWaveSwing = a.value("swingSeconds", 0.5f);
				SKSE::log::info("Starling Power Armor: every landed blow casts {} (one per {} s)",
					c.armWave ? c.armWave->GetName() : "(none)", c.armWaveSwing);
			}
		}
		{   // 1.47.0: the wand's payload table (the Sorcery Wand overlay mod writes it); same fields as the bladestaff's casts
			constexpr auto kWandPath = "Data/SKSE/Plugins/ZenProphecyRage.wand.json"sv;
			if (std::ifstream win{ std::string(kWandPath) }) {
				try {
					nlohmann::json wj = nlohmann::json::parse(win);
					if (wj.contains("keyword")) {
						c.wandKeyword = Lookup<RE::BGSKeyword>(wj["keyword"]["plugin"].get<std::string>(), wj["keyword"]["id"], "wand keyword");
					}
					for (auto& [tag, v] : wj["casts"].items()) {
						Config::BladestaffCast bc;
						bc.spell = Lookup<RE::SpellItem>(v["plugin"].get<std::string>(), v["id"], tag.c_str());
						bc.mana = v.value("mana", 0.0f);
						bc.self = v.value("self", false);
						if (v.contains("perk")) {
							bc.perk = Lookup<RE::BGSPerk>(v["perk"]["plugin"].get<std::string>(), v["perk"]["id"], tag.c_str());
						}
						if (v.contains("also")) {   // 1.48.0 (curator: Protego's bubble on the standard power attack): tags cast after this one
							for (auto& a : v["also"]) bc.also.push_back(a.get<std::string>());
						}
						if (v.contains("unlessRecent")) {   // 1.50.0 (curator: the ward "at the beginning of the power attack charge", the no-direction one):
							// the charge start tag is shared by every direction; the direction tags fire just before it, so a cast can be
							// skipped when one of them did within the last second
							for (auto& a : v["unlessRecent"]["tags"]) bc.unlessRecent.push_back(a.get<std::string>());
							bc.unlessSeconds = v["unlessRecent"].value("seconds", 1.0f);
						}
						if (bc.spell) {
							c.wandCasts[tag] = bc;
							c.bladestaffScaledSet.insert(bc.spell);   // the wand's damage scales with Elementalism like the staff's
							c.wandSpells.insert(bc.spell);
						}
					}
					// 1.49.0 (curator 2026-12-29: the full charges "do a little too much damage out of the box, nerf them by 40%, curve them
					// to be better at higher Elementalism"): the damage spells the full-charge scripts and hazards cast are not the cast
					// spell, so they never met the Elementalism scale; listed here they join it, with their own (steeper) curve power
					// 1.51.0 (curator 2026-12-30: "the damage of wands needs to be higher, around 25 / 50 / 75 / 100 these breakpoints should
					// see the damage curve raise by a decent chunk"): the wand's own step table, [Elementalism up to, effectiveness] pairs in
					// rising order; the last pair's effectiveness holds above it. Used for every wand spell instead of the staff's curve.
					if (wj.contains("scale") && wj["scale"].contains("steps")) {
						for (auto& st : wj["scale"]["steps"]) c.wandScale.emplace_back(st[0].get<float>(), st[1].get<float>());
						std::string desc;
						for (auto& [upTo, eff] : c.wandScale) desc += fmt::format("{}:{:.2f} ", upTo, eff);
						SKSE::log::info("Wand: {} effectiveness steps: {}", c.wandScale.size(), desc);
					}
					if (wj.contains("scaled")) {
						for (auto& sp : wj["scaled"]) {
							if (auto* spell = Lookup<RE::SpellItem>(sp["plugin"].get<std::string>(), sp["id"], sp.value("name", "scaled spell").c_str())) {
								c.bladestaffScaledSet.insert(spell);
								c.wandSpells.insert(spell);
								if (sp.contains("power")) c.wandScalePower[spell] = sp.value("power", 1.0f);
							}
						}
					}
					SKSE::log::info("Wand: keyword {}, {} payloads cast from the right hand, {} extra scaled spells", c.wandKeyword ? "found" : "MISSING", c.wandCasts.size(), c.wandScalePower.size());
				} catch (const std::exception& e) {
					SKSE::log::error("ZenProphecyRage.wand.json: {}", e.what());
				}
			}
		}
		{   // 1.52.0 (curator 2026-12-31: the Occult orb casts Forbidden Witchcraft's soul spells like the wand; its own DLL scales them)
			// Same schema as the wand json (keyword, casts: perk gate, self, also, unlessRecent); no scale/scaled: the orb's spells keep
			// Forbidden Witchcraft's own Conjuration scaling and are never rescaled here
			constexpr auto kOrbPath = "Data/SKSE/Plugins/ZenProphecyRage.orb.json"sv;
			if (std::ifstream oin{ std::string(kOrbPath) }) {
				try {
					nlohmann::json oj = nlohmann::json::parse(oin);
					if (oj.contains("keyword")) {
						c.orbKeyword = Lookup<RE::BGSKeyword>(oj["keyword"]["plugin"].get<std::string>(), oj["keyword"]["id"], "orb keyword");
					}
					if (oj.contains("casts")) {
						for (auto& [tag, v] : oj["casts"].items()) {
							Config::BladestaffCast bc;
							bc.spell = Lookup<RE::SpellItem>(v["plugin"].get<std::string>(), v["id"], tag.c_str());
							bc.mana = v.value("mana", 0.0f);
							bc.health = v.value("health", 0.0f);   // 1.67.0
							bc.self = v.value("self", false);
							if (v.contains("perk")) {
								bc.perk = Lookup<RE::BGSPerk>(v["perk"]["plugin"].get<std::string>(), v["perk"]["id"], tag.c_str());
							}
							if (v.contains("also")) {
								for (auto& a : v["also"]) bc.also.push_back(a.get<std::string>());
							}
							if (v.contains("unlessRecent")) {
								for (auto& a : v["unlessRecent"]["tags"]) bc.unlessRecent.push_back(a.get<std::string>());
								bc.unlessSeconds = v["unlessRecent"].value("seconds", 1.0f);
							}
							if (v.contains("tell")) {   // 1.65.0 (curator 2026-12-31: "when Ravenous swarm is charged and ready to fire play this sound as a tell")
								bc.tell = Lookup<RE::BGSSoundDescriptorForm>(v["tell"]["plugin"].get<std::string>(), v["tell"]["id"], (tag + " tell").c_str());
							}
							bc.fromHand = v.value("fromHand", false);   // 1.58.0 (curator 2026-12-31: the projectile spells fire from the orb: FW's spell is equipped in the hand for the cast)
							if (bc.spell) {
								c.orbCasts[tag] = bc;   // deliberately NOT in bladestaffScaledSet / wandSpells
							}
						}
					}
					if (oj.contains("rightHand")) {   // 1.66.0
						for (auto& [tag, v] : oj["rightHand"].items()) {
							Config::OrbRightSpell rs;
							rs.tag = tag;
							rs.spell = Lookup<RE::SpellItem>(v["plugin"].get<std::string>(), v["id"], tag.c_str());
							rs.mana = v.value("mana", 0.0f);
							rs.health = v.value("health", 0.0f);   // 1.67.0
							if (v.contains("perk")) {
								rs.perk = Lookup<RE::BGSPerk>(v["perk"]["plugin"].get<std::string>(), v["perk"]["id"], tag.c_str());
								rs.perkName = v["perk"].value("name", "");
							}
							if (v.contains("tell")) {
								rs.tell = Lookup<RE::BGSSoundDescriptorForm>(v["tell"]["plugin"].get<std::string>(), v["tell"]["id"], (tag + " tell").c_str());
							}
							if (!rs.spell) continue;
							if (rs.mana > 0.0f) {   // the cost: FW's spells carry ManualCostCalc already, so the override IS the cost (a runtime edit of FW's record, its file untouched)
								const auto was = rs.spell->data.costOverride;
								rs.spell->data.costOverride = static_cast<std::int32_t>(rs.mana);
								rs.spell->data.flags.set(RE::SpellItem::SpellFlag::kCostOverride);
								SKSE::log::info("Orb: right-hand spell {} = {} ({:08X}), Mana {} -> {}, talent {}", tag, rs.spell->GetName(), rs.spell->GetFormID(), was, rs.spell->data.costOverride, rs.perkName);
							}
							c.orbRightHand.push_back(rs);
						}
					}
					if (oj.contains("armor")) {   // 1.56.0 (curator 2026-12-31: the orb is a worn item that puts a hidden spell in the left hand; its cast picks the payload)
						c.orbArmor = Lookup<RE::TESObjectARMO>(oj["armor"]["plugin"].get<std::string>(), oj["armor"]["id"], "orb armor");
					}
					if (oj.contains("spell")) {   // 1.56.0 (curator 2026-12-31: the orb is a worn item that puts a hidden spell in the left hand; its cast picks the payload)
						c.orbSpell = Lookup<RE::SpellItem>(oj["spell"]["plugin"].get<std::string>(), oj["spell"]["id"], "orb spell");
					}
					c.orbHoldSeconds = oj.value("holdSeconds", 1.0f);
					if (oj.contains("waveImmune")) {   // 1.68.0
						auto& wi = oj["waveImmune"];
						c.orbWaveImmuneUnique = wi.value("unique", true);
						c.orbWaveImmuneAboveLevel = wi.value("aboveLevel", true);   // 1.71.0
						if (wi.contains("keywords")) {
							for (auto& k : wi["keywords"]) {
								const auto edid = k.get<std::string>();
								auto* kw = RE::TESForm::LookupByEditorID<RE::BGSKeyword>(edid);
								if (kw) c.orbWaveImmuneKeywords.push_back(kw);
								SKSE::log::info("Orb: Wave-immune keyword {} {}", edid, kw ? "found" : "NOT FOUND");
							}
						}
						if (wi.contains("spells")) {   // 1.70.0 (curator: legendary enemies too): [{plugin, id, name}], a missing plugin is just logged
							for (auto& s : wi["spells"]) {
								if (auto* sp = Lookup<RE::SpellItem>(s["plugin"].get<std::string>(), s["id"], "Wave-immune marker spell")) {
									c.orbWaveImmuneSpells.push_back(sp);
									SKSE::log::info("Orb: Wave-immune marker spell {} found", s.value("name", ""));
								}
							}
						}
					}
					if (oj.contains("damageCurve")) {   // 1.69.0
						auto& dc = oj["damageCurve"];
						c.orbDamageMin = dc.value("min", 0.15f); c.orbDamageMax = dc.value("max", 1.0f);
						c.orbDamageFrom = dc.value("from", 1.0f); c.orbDamageTo = dc.value("to", 100.0f);
						c.orbDamagePower = dc.value("power", 1.5f); c.orbFwSkillScaling = dc.value("fwSkillScaling", 1.0f);
						if (dc.contains("knobs")) {
							for (auto& k : dc["knobs"]) {
								c.orbDamageKnobs.push_back({ k.value("key", ""), static_cast<std::uintptr_t>(std::stoull(k.value("rva", "0"), nullptr, 16)), k.value("base", 0.0f) });
							}
						}
						SKSE::log::info("Orb: damage curve {}..{} over Entropy {}..{} power {} (FW SkillScaling {}), {} knobs", c.orbDamageMin, c.orbDamageMax, c.orbDamageFrom, c.orbDamageTo, c.orbDamagePower, c.orbFwSkillScaling, c.orbDamageKnobs.size());
					}
					if (oj.contains("bondLeech")) {   // 1.67.0
						auto& bl = oj["bondLeech"];
						c.orbBondRadius = bl.value("radius", 900.0f); c.orbBondSeconds = bl.value("seconds", 20.0f);
						c.orbBondShare = bl.value("share", 0.5f); c.orbBondWindow = bl.value("window", 2.0f);
						SKSE::log::info("Orb: Bond leech: victims within {:.0f} of the aimed one for {:.0f} s, {:.0f}% of a Spear's damage to them for {:.1f} s after the tap", c.orbBondRadius, c.orbBondSeconds, c.orbBondShare * 100.0f, c.orbBondWindow);
					}
					c.orbSpearCooldown = oj.value("spearCooldownSeconds", 2.0f);   // 1.63.0
					if (oj.contains("blastBonus")) {   // 1.72.0
						auto& bb = oj["blastBonus"];
						c.orbBlastEffect = Lookup<RE::EffectSetting>(bb["plugin"].get<std::string>(), bb["id"], "Eldritch Blast bonus marker effect");
						c.orbBlastDamage = bb.value("damage", 20.0f); c.orbBlastRadius = bb.value("radius", 5000.0f); c.orbBlastWindow = bb.value("window", 2.0f);
						SKSE::log::info("Orb: Eldritch Blast bonus: +{:.0f} Health damage to a victim under {} ({}), snapshot within {:.0f}, paid within {:.1f} s of the tap",
							c.orbBlastDamage, bb.value("name", ""), c.orbBlastEffect ? "found" : "NOT FOUND", c.orbBlastRadius, c.orbBlastWindow);
					}
					if (oj.contains("whisper")) {   // 1.64.0
						c.orbWhisper = Lookup<RE::BGSSoundDescriptorForm>(oj["whisper"]["plugin"].get<std::string>(), oj["whisper"]["id"], "orb whisper");
						c.orbWhisperFadeMs = oj["whisper"].value("fadeMs", 250.0f);
						SKSE::log::info("Orb: charge whisper {}", c.orbWhisper ? c.orbWhisper->GetFormEditorID() : "MISSING");
					}
					if (oj.contains("art")) {   // 1.58.0 (curator 2026-12-31: the projectile spells fire from the orb: FW's spell is equipped in the hand for the cast)
						c.orbArt = Lookup<RE::BGSArtObject>(oj["art"]["plugin"].get<std::string>(), oj["art"]["id"], "orb art");
					}
					SKSE::log::info("Orb: keyword {}, armor {}, spell {}, art {}, {} payloads, a cast held {:.2f} s is a power cast",
						c.orbKeyword ? "found" : "MISSING", c.orbArmor ? "found" : "MISSING", c.orbSpell ? "found" : "MISSING", c.orbArt ? "found" : "missing", c.orbCasts.size(), c.orbHoldSeconds);
					// 1.60.0 (curator 2026-12-31: the spear fires from the orb): the 1.58.0 runtime edit of a fromHand payload's casting art is gone with
					// the hand swap it served (FW's hand check is answered in CastTags now); `fromHand` in the json is read and ignored.
					if (oj.contains("hands")) {   // 1.59.0 (curator 2026-12-31: tiny hands with smoke reach out of the orb)
						auto& h = oj["hands"];
						auto& oh = c.orbHands;
						oh.enabled = h.value("enabled", true);
						oh.count = h.value("count", 6);
						oh.maxOut = h.value("maxOut", 3);
						oh.smokeCount = h.value("smokeCount", 3);
						oh.everyMin = h.value("everyMin", 2.0f);
						oh.everyMax = h.value("everyMax", 6.0f);
						oh.rise = h.value("rise", 0.9f);
						oh.hold = h.value("hold", 1.6f);
						oh.sink = h.value("sink", 0.7f);
						oh.curlDegrees = h.value("curlDegrees", 35.0f);
						oh.swayDegrees = h.value("swayDegrees", 12.0f);
						oh.smokeRise = h.value("smokeRise", 1.5f);
						oh.smokeScale = h.value("smokeScale", 2.0f);
						oh.inset = h.value("inset", 10.0f);
						SKSE::log::info("Orb: hands {}: {} holders, at most {} out, every {:.1f}-{:.1f} s, rise {:.2f} hold {:.2f} sink {:.2f} s, curl {:.0f} sway {:.0f} deg, smoke x{} rise {:.1f} scale {:.1f}, inset {:.1f}",
							oh.enabled ? "on" : "off", oh.count, oh.maxOut, oh.everyMin, oh.everyMax, oh.rise, oh.hold, oh.sink, oh.curlDegrees, oh.swayDegrees, oh.smokeCount, oh.smokeRise, oh.smokeScale, oh.inset);
					}
					if (oj.contains("clouds")) {   // 1.60.0 (curator 2026-12-31: small dark clouds around the orb)
						auto& cj = oj["clouds"];
						auto& oc = c.orbClouds;
						oc.enabled = cj.value("enabled", true);
						oc.count = cj.value("count", 8);
						oc.orbitSeconds = std::max(cj.value("orbitSeconds", 9.0f), 0.1f);
						oc.bob = cj.value("bob", 1.5f);
						oc.pulse = cj.value("pulse", 0.15f);
						SKSE::log::info("Orb: clouds {}: {} billboards, one orbit in {:.1f} s, bob {:.2f}, pulse {:.2f}", oc.enabled ? "on" : "off", oc.count, oc.orbitSeconds, oc.bob, oc.pulse);
					}
					if (oj.contains("flare")) {   // 1.53.0 (curator 2026-12-31: the orb 'glows / flares with energy' while casting)
						c.orbFlareSeconds = oj["flare"].value("seconds", 0.5f);
						if (oj["flare"].contains("nodes")) {
							for (auto& n : oj["flare"]["nodes"]) {
								c.orbFlare.emplace_back(n["node"].get<std::string>(), n.value("scale", 1.0f));
							}
						}
						SKSE::log::info("Orb: flare {} nodes for {:.2f} s", c.orbFlare.size(), c.orbFlareSeconds);
					}
				} catch (const std::exception& e) {
					SKSE::log::error("ZenProphecyRage.orb.json: {}", e.what());
				}
			}
		}
		if (j.contains("poisonStaminaImmunity")) {
			c.poisonImmunePerk = Lookup<RE::BGSPerk>(plugin, j["poisonStaminaImmunity"]["perk"], "poison Stamina immunity perk");
			SKSE::log::info("Poison immunity: poison never changes the player's Stamina while perk {} is held",
				c.poisonImmunePerk ? c.poisonImmunePerk->GetName() : "(none)");
		}
		if (j.contains("reflect")) {
			auto& r = j["reflect"];
			c.reflectPerk = Lookup<RE::BGSPerk>(r["perk"]["plugin"].get<std::string>(), r["perk"]["id"], "reflect perk");
			SKSE::log::info("Reflect: weapon hits and hostile magic Health loss on a holder of perk {} go to the attacker",
				c.reflectPerk ? c.reflectPerk->GetName() : "(none)");
		}
		if (j.contains("critCap")) {
			auto& s = j["critCap"];
			c.critCap = s.value("max", 75.0f);
			for (auto& g : s.value("exemptGlobals", nlohmann::json::array())) {
				if (auto* gl = Lookup<RE::TESGlobal>(g["plugin"].get<std::string>(), g["id"], "crit cap exempt global")) {
					c.critCapExemptGlobals.push_back(gl);
				}
			}
			SKSE::log::info("Crit cap: critical hit chance capped at {}% after perks ({} exempt globals)", c.critCap, c.critCapExemptGlobals.size());
		}
		if (j.contains("surrounded")) {
			auto& s = j["surrounded"];
			c.surroundedPerk = Lookup<RE::BGSPerk>(plugin, s["perk"], "Surrounded perk");
			c.surroundedRadius = s.value("radius", 400.0f);
			c.surroundedMin = s.value("minEnemies", 3);
			c.surroundedPerSecond = s.value("perSecond", 2.0f);
			SKSE::log::info("Surrounded: perk {} pays {} Stamina/s while {}+ hostiles are within {} (DLL tick)",
				c.surroundedPerk ? c.surroundedPerk->GetName() : "(none)", c.surroundedPerSecond, c.surroundedMin, c.surroundedRadius);
		}
		if (j.contains("bladestaffDodge")) {
			auto& d = j["bladestaffDodge"];
			c.bladestaffKeyword = Lookup<RE::BGSKeyword>(plugin, d["keyword"], "Bladestaff keyword");
			c.bladestaffGlobal = Lookup<RE::TESGlobal>(plugin, d["global"], "Bladestaff attunement global");
			c.bladestaffDodge = Lookup<RE::SpellItem>(plugin, d["spell"], "Shatter Step spell");
			for (auto& e : d["events"]) {
				c.bladestaffDodgeEvents.push_back(e.get<std::string>());
			}
			if (d.contains("veil")) {
				c.bladestaffVeil = Lookup<RE::SpellItem>(plugin, d["veil"], "Shatter Step Veil spell");
			}
			if (d.contains("watchEffects")) {
				for (auto& w : d["watchEffects"]) {
					if (auto* e = Lookup<RE::EffectSetting>(plugin, w, "watched effect")) {
						c.bladestaffWatch.push_back(e);
					}
				}
			}
			c.bladestaffVeilDelay = d.value("veilDelay", 0.15f);
			if (d.contains("perk")) {
				c.bladestaffDodgePerk = Lookup<RE::BGSPerk>(plugin, d["perk"], "Shatter Step talent perk");
			}
			c.bladestaffVeilSeconds = d.value("veilSeconds", 0.0f);
			c.bladestaffReformDelay = d.value("reformDelay", 1.0f);
			for (auto [key, slot] : { std::pair{ "shatterShader", &c.bladestaffShatterShader }, std::pair{ "glassShader", &c.bladestaffGlassShader } }) {
				if (d.contains(key)) {
					auto& s = d[key];
					slot->shader = Lookup<RE::TESEffectShader>(s["plugin"].get<std::string>(), s["id"], key);
					slot->duration = s.value("duration", 1.0f);
				}
			}
			c.bladestaffHoldInHand = d.value("holdInHand", false);
			c.bladestaffDashKey = d.value("dashKey", 0u);
			if (d.contains("elements")) {
				for (auto& [key, e] : d["elements"].items()) {
					Config::BladestaffElement el;
					if (e.contains("cloak")) {
						auto& ck = e["cloak"];
						el.cloak = Lookup<RE::TESEffectShader>(ck["plugin"].get<std::string>(), ck["id"], "Bladestaff cloak shader");
					}
					if (e.contains("cloakArt")) {
						auto& ck = e["cloakArt"];
						el.cloakArt = Lookup<RE::BGSArtObject>(ck["plugin"].get<std::string>(), ck["id"], "Bladestaff cloak art");
					}
					if (e.contains("trail")) {   // 1.26.2: optional (curator 2026-12-11: the fire / frost / shock trails removed)
						auto& tr = e["trail"];
						auto* form = RE::TESDataHandler::GetSingleton()->LookupForm(Hex(tr["id"]), tr["plugin"].get<std::string>());
						el.trail = form ? form->As<RE::TESBoundObject>() : nullptr;   // movable statics / activators: no typed lookup
						if (!el.trail) {
							SKSE::log::warn("Bladestaff trail {} not found in {}", tr["id"].get<std::string>(), tr["plugin"].get<std::string>());
						}
						el.scale = tr.value("scale", 0.5f);
					}
					c.bladestaffElements[std::stoi(key)] = el;
				}
			}
			if (d.contains("stances")) {
				auto& s = d["stances"];
				const auto sp = s["plugin"].get<std::string>();
				for (auto& [id, el] : s["perks"].items()) {
					if (auto* perk = Lookup<RE::BGSPerk>(sp, id, "stance perk")) {
						c.bladestaffStancePerks[perk] = el.get<int>();
					}
				}
				c.bladestaffStanceNone = s.value("none", 0);
				for (auto& [el, id] : s["attunePerks"].items()) {
					c.bladestaffAttunePerks[std::stoi(el)] = Lookup<RE::BGSPerk>(plugin, id, "attunement perk");
				}
				SKSE::log::info("Bladestaff: {} stance perks set the attunement (no stance = {})", c.bladestaffStancePerks.size(), c.bladestaffStanceNone);
			}
			c.bladestaffCloakSeconds = d.value("cloakSeconds", 1.2f);
			c.bladestaffHideStaffSeconds = d.value("hideStaffSeconds", 1.0f);
			c.bladestaffSprintDodge = d.value("sprintDodge", true);
			if (d.contains("scaledSpells")) {
				for (auto& sp : d["scaledSpells"]) {
					if (auto* spell = Lookup<RE::SpellItem>(plugin, sp["id"], sp.value("name", "scaled spell").c_str())) {
						c.bladestaffScaledSpells.push_back(spell);
					}
				}
			}
			c.bladestaffMistCount = d.value("trailCount", 5);
			c.bladestaffMistDelay = d.value("trailDelay", 0.45f);
			c.bladestaffMistSeconds = d.value("trailSeconds", 2.5f);
			c.bladestaffTrailSpacing = d.value("trailSpacing", 150.0f);
			SKSE::log::info("Bladestaff: dash key {} (0 = the TK dodge stays), {} element looks (cloak {} s, trail x{} after {} s for {} s)",
				c.bladestaffDashKey, c.bladestaffElements.size(), c.bladestaffCloakSeconds, c.bladestaffMistCount, c.bladestaffMistDelay, c.bladestaffMistSeconds);
			// the overlay mod's table of moveset payloads this DLL casts from the right hand (Storm's beams)
			constexpr auto kCastsPath = "Data/SKSE/Plugins/ZenProphecyRage.bladestaff.json"sv;
			if (std::ifstream cin{ std::string(kCastsPath) }) {
				try {
					nlohmann::json cj = nlohmann::json::parse(cin);
					for (auto& [tag, v] : cj["casts"].items()) {
						Config::BladestaffCast bc;
						bc.spell = Lookup<RE::SpellItem>(v["plugin"].get<std::string>(), v["id"], tag.c_str());
						bc.mana = v.value("mana", 0.0f);
						bc.self = v.value("self", false);
						if (v.contains("perk")) {   // 1.28.0 (curator 2026-12-11: the staff's spells as talent unlocks): locked without it
							bc.perk = Lookup<RE::BGSPerk>(v["perk"]["plugin"].get<std::string>(), v["perk"]["id"], tag.c_str());
						}
						if (bc.spell) {
							c.bladestaffCasts[tag] = bc;
						}
					}
					// 1.31.0 (curator 2026-12-11: the attunement alone loops one light and one power attack, each talent after it opens
					// the next stage of the moveset): the stages, clamped in PlayerNotifyAnimationGraph
					if (cj.contains("stages")) {
						for (auto& [el, arr] : cj["stages"].items()) {
							for (auto& st : arr) {
								Config::BladestaffStage bs;
								bs.perk = Lookup<RE::BGSPerk>(st["perk"]["plugin"].get<std::string>(), st["perk"]["id"], "bladestaff stage");
								bs.lights = st.value("lights", 1);
								for (auto& p : st["powers"]) {
									bs.powers.insert(p.get<int>());
								}
								c.bladestaffStages[std::stoi(el)].push_back(bs);
							}
						}
					}
					// 1.32.0 (curator 2026-12-11: a new character two-shot a spider and a bandit with the flame staff; "make the damage
					// scale with Elementalism, very weak early on and the default at 100"): every hostile effect the staff casts is
					// scaled by the step the player's Elementalism (Destruction) falls in
					if (cj.contains("scale")) {
						auto& sc = cj["scale"];
						if (sc.contains("steps")) {
							for (auto& st : sc["steps"]) {
								c.bladestaffScale.emplace_back(st[0].get<float>(), st[1].get<float>());
							}
						}
						c.bladestaffScaleMin = sc.value("min", 1.0f);
						c.bladestaffScaleMax = sc.value("max", 1.0f);
						c.bladestaffScaleFrom = sc.value("from", 1.0f);
						c.bladestaffScaleTo = sc.value("to", 100.0f);
						c.bladestaffScalePower = sc.value("power", 1.0f);
					}
					for (auto& [k, bc] : c.bladestaffCasts) {
						c.bladestaffScaledSet.insert(bc.spell);
					}
					for (auto* sp : c.bladestaffScaledSpells) {
						c.bladestaffScaledSet.insert(sp);
					}
					SKSE::log::info("Bladestaff: {} moveset payloads cast from the right hand, {} attunements with moveset stages, {} Elementalism steps ({})",
						c.bladestaffCasts.size(), c.bladestaffStages.size(), c.bladestaffScale.size(),
						kCastsPath);
				} catch (const std::exception& e) {
					SKSE::log::error("{}: {}", kCastsPath, e.what());
				}
			}
			SKSE::log::info("Bladestaff: {} dodge event prefixes cast {} with the keyworded staff drawn and attuned",
				c.bladestaffDodgeEvents.size(), c.bladestaffDodge ? c.bladestaffDodge->GetName() : "(none)");
		}
		if (j.contains("graphFlags")) {
			for (auto& f : j["graphFlags"]) {
				decltype(c.graphFlags)::value_type g;
				g.variable = f["variable"].get<std::string>();
				g.ours = Lookup<RE::BGSPerk>(plugin, f["perk"], "graph flag perk");
				g.enderal = Lookup<RE::BGSPerk>(f["enderalPlugin"].get<std::string>(), f["enderalPerk"], "graph flag Enderal perk");
				c.graphFlags.push_back(std::move(g));
			}
			SKSE::log::info("Firearms: {} graph flags owned", c.graphFlags.size());
		}
		if (j.contains("orbitWard")) {
			auto& w = j["orbitWard"];
			c.wardEffect = Lookup<RE::EffectSetting>(plugin, w["effect"], "Orbit Ward shield effect");
			c.wardHits = w.value("hits", 2);
			c.wardFraction = w.value("fraction", 0.5f);
			SKSE::log::info("Orbit Ward: {} hits at {:.0f}% damage while the shield is on", c.wardHits, (1.0f - c.wardFraction) * 100.0f);
		}
		if (j.contains("throw")) {
			auto& t = j["throw"];
			for (auto& p : t["powers"]) {
				if (auto* spell = Lookup<RE::SpellItem>(plugin, p, "thrown gadget's power")) {
					c.throwPowers.push_back(spell);
				}
			}
			c.throwHips = t["hips"].get<std::vector<float>>();
			c.throwViews = t["views"].get<std::vector<std::array<float, 4>>>();
			c.throwCode = t["code"].get<int>();
			SKSE::log::info("throws: {} powers thrown over any stance ({} hip turns, {} first-person places)",
				c.throwPowers.size(), c.throwHips.size(), c.throwViews.size());
		}
		if (j.contains("allies")) {
			c.allyFaction = Lookup<RE::TESFaction>(plugin, j["allies"]["faction"], "ZP_PlayerAllies faction");
			c.allyNoDamage = j["allies"].value("noDamage", false);
			SKSE::log::info("allies: teammates and summons never fight each other (faction {}), their stray hits {}",
				c.allyFaction ? "found" : "missing: fights are only stopped", c.allyNoDamage ? "do no damage" : "still do damage");
		}
		if (j.contains("effigies")) {
			auto& e = j["effigies"];
			const auto ep = e["plugin"].get<std::string>();
			for (auto& s : e["spells"]) {
				if (auto* spell = Lookup<RE::SpellItem>(ep, s, "Twin Effigies spell")) {
					c.effigySpells.push_back(spell->GetFormID());
				}
			}
			c.effigyFaction = Lookup<RE::TESFaction>(ep, e["faction"], "effigy faction");
			c.effigyBase = Lookup<RE::TESNPC>(ep, e["base"], "effigy record");
			c.effigyCastEvery = e["castEvery"].get<double>();
			c.effigyRange = e["range"].get<double>();
			c.effigySpawnWindow = e["spawnWindow"].get<double>();
			if (e.contains("castSpell")) {
				c.effigyCastSpell = Lookup<RE::SpellItem>(plugin, e["castSpell"], "effigy cast spell");
			}
			if (e.contains("staff")) {
				c.effigyStaff = Lookup<RE::TESObjectWEAP>(plugin, e["staff"], "effigy bladestaff");
			}
			if (e.contains("follow")) {
				c.effigyFollow = Lookup<RE::TESPackage>(plugin, e["follow"], "effigy follow package");
			}
			if (e.contains("style")) {
				c.effigyStyle = Lookup<RE::TESCombatStyle>(plugin, e["style"], "effigy combat style");
			}
			SKSE::log::info("Twin Effigies: {} spells, cast every {} s{}", c.effigySpells.size(), c.effigyCastEvery,
				c.effigyStaff ? ", the Arcane Bladestaff in hand (its storm payloads cast from the effigy's right hand)" : "");
		}
		if (j.contains("meter")) {
			auto& m = j["meter"];
			c.meterX = m["x"].get<double>();
			c.meterY = m["y"].get<double>();
			c.meterRot = m["rotation"].get<double>();
			c.meterXScale = m["xscale"].get<double>();
			c.meterYScale = m["yscale"].get<double>();
			c.meterBar = static_cast<double>(std::stoul(m["barColour"].get<std::string>(), nullptr, 16));
			c.meterFlash = static_cast<double>(std::stoul(m["flashColour"].get<std::string>(), nullptr, 16));
			c.meterFollowsCastingBar = m.value("followCastingBar", true);
			c.meterXOffset = m.value("xOffset", 0.0);
			c.meterWidth = m.value("width", 0.0);
		}
		for (auto& [trigger, id] : j["powerAttackTypes"].items()) {
			if (auto* kw = Lookup<RE::BGSKeyword>("Skyrim.esm"sv, id, "PowerAttackType keyword")) {
				c.directions[kw] = trigger;
			}
		}
		const bool havePack = RE::TESDataHandler::GetSingleton()->LookupModByName(actionPlugin) != nullptr;
		if (!havePack) {
			SKSE::log::warn("{} is not loaded: Rage builds, but its talents' actions are off", actionPlugin);
		}
		for (auto& ja : j["actions"]) {
			Action a;
			a.name = ja["name"].get<std::string>();
			a.perk = Lookup<RE::BGSPerk>(plugin, ja["perk"], a.name + " perk");
			a.trigger = ja["trigger"].get<std::string>();
			a.cost = ja["cost"].get<int>();
			if (havePack) {
				for (auto& s : ja["spells"]) {
					if (auto* spell = Lookup<RE::SpellItem>(actionPlugin, s, a.name + " spell")) {
						a.spells.push_back(spell);
					}
				}
			}
			for (auto [key, list] : { std::pair{ "spellsLeft", &a.spellsLeft }, std::pair{ "spellsRight", &a.spellsRight } }) {
				if (!ja.contains(key)) {
					continue;
				}
				for (auto& s : ja[key]) {   // a string = the pack's ID; an object = { "plugin", "id" }
					auto* spell = s.is_object() ? Lookup<RE::SpellItem>(s["plugin"].get<std::string>(), s["id"], a.name + " " + key)
					                            : (havePack ? Lookup<RE::SpellItem>(actionPlugin, s, a.name + " " + key) : nullptr);
					if (spell) {
						list->push_back(spell);
					}
				}
			}
			for (auto& t : ja.value("targetArts", nlohmann::json::array())) {
				if (auto* art = Lookup<RE::BGSArtObject>(t["plugin"].get<std::string>(), t["id"], a.name + " target art")) {
					a.targetArts.push_back({ art, t.value("duration", 1.0f), t.value("facePlayer", false) });
				}
			}
			for (auto& t : ja.value("targetShaders", nlohmann::json::array())) {
				if (auto* sh = Lookup<RE::TESEffectShader>(t["plugin"].get<std::string>(), t["id"], a.name + " target shader")) {
					a.targetShaders.push_back({ sh, t.value("duration", 1.0f) });
				}
			}
			if (ja.contains("explosion")) {
				// 1.16.2: Heavenfall's fissure. A Cone projectile from the instant caster drew its mesh scaled down (~0.3)
				// and at the caster's height (two tests, 2026-12-08: a 3 m patch under the player); an explosion placed at
				// the actor is at the feet, unscaled, and takes the heading set below.
				auto& je = ja["explosion"];
				const auto plugin = je["plugin"].get<std::string>();
				a.explosion = Lookup<RE::BGSExplosion>(plugin, je["id"], a.name + " explosion");
				a.explosionLife = je.value("lifetime", 4.0f);
			}
			SKSE::log::info("action {}: trigger {}, cost {}, {} spells (+{} left / {} right), {} target arts, {} target shaders{}", a.name, a.trigger, a.cost, a.spells.size(),
				a.spellsLeft.size(), a.spellsRight.size(), a.targetArts.size(), a.targetShaders.size(), a.explosion ? fmt::format(", explosion {:08X} for {} s", a.explosion->GetFormID(), a.explosionLife) : std::string());
			c.actions.push_back(std::move(a));
		}
		if (c.meterFollowsCastingBar) {
			FollowCastingBar();
		}
		// matched to the health bar (curator 2026-10-27): the movie's bar is centre-anchored (its shape spans -181.7..182.6),
		// so a wider bar also needs its centre moved
		c.meterX += c.meterXOffset;
		if (c.meterWidth > 0.0) {
			c.meterXScale = c.meterWidth;
		}
		if (j.contains("sets")) {
			auto& s = j["sets"];
			c.setRage = Lookup<RE::TESGlobal>(plugin, s["rage"]["global"], "Bloodsworn set counter");
			c.setRagePieces = s["rage"]["pieces"].get<int>();
			c.setRageBonus = s["rage"]["bonus"].get<double>();
			c.setFirearms = Lookup<RE::TESGlobal>(plugin, s["firearms"]["global"], "Powder Duelist set counter");
			c.setFirearmsPieces = s["firearms"]["pieces"].get<int>();
			c.setRicochetBonus = s["firearms"]["ricochetBonus"].get<int>();
			c.setMartial = Lookup<RE::TESGlobal>(plugin, s["martialArts"]["global"], "Dust Pit Brawler set counter");
			c.setMartialPieces = s["martialArts"]["pieces"].get<int>();
			c.setInvokerEvery = s["martialArts"]["invokerEvery"].get<int>();
			SKSE::log::info("armor sets: Rage +{:.0f}% at {} pieces, Ricochet +{}% at {}, Invoker every {} at {}",
				c.setRageBonus * 100.0, c.setRagePieces, c.setRicochetBonus, c.setFirearmsPieces, c.setInvokerEvery,
				c.setMartialPieces);
		}
		c.ready = c.rageGlobal && c.root;
		SKSE::log::info("config loaded: max {}/{}, fade after {} s every {} s, {} actions{}", c.max, c.maxUntempered,
			c.fadeAfter, c.fadeEvery, c.actions.size(), c.ready ? "" : " - NOT READY (global or root perk missing)");
	}

	RE::PlayerCharacter* Player() { return RE::PlayerCharacter::GetSingleton(); }

	bool Has(RE::BGSPerk* a_perk) { return a_perk && Player()->HasPerk(a_perk); }

	bool Untempered() { return Has(g_cfg.untempered); }

	int MaxRage() { return Untempered() ? g_cfg.maxUntempered : g_cfg.max; }

	bool VehemenceActive()
	{
		return g_cfg.vehemenceEffect && Player()->AsMagicTarget()->HasMagicEffect(g_cfg.vehemenceEffect);
	}

	// ---------------------------------------------------------------- the meter
	// Oxygen Meter 2 (in the list) has no API, but its movie interface/oxygenMeter2.swf takes calls on "main." -
	// setLocation(xpos, ypos, rot, xscale, yscale), setBarAndFlashColor(bar, flash), setMeterPercent /
	// updateMeterPercent(percent), doShow, doFadeOut, doFlash (names from oxygenMeter2.dll's strings, parameters from
	// the SWF's function definitions). This opens that movie in a menu of our own, so the air meter is untouched.
	constexpr auto kMeterMenu = "ZenProphecyRageMeter"sv;
	constexpr auto kMeterMovie = "oxygenMeter2"sv;
	bool g_meterRegistered = false;
	bool g_meterShown = false;
	Clock::time_point g_meterZeroSince{};   // when Rage last reached 0 while the meter was shown
	constexpr double  kMeterHideDelay = 1.0;   // seconds at 0 before the meter hides (no flicker on spend-then-hit)
	bool g_meterLaidOut = false;   // 1.0.0 laid it out from a task queued with the menu's kShow - before the menu existed,
	                               // so the meter stayed at the movie's own default spot (top left); now on first use

	// Casting Bar 4.0's live CastingBar.ini (Aspect Layout writes it per screen shape): the centre slot's position and
	// the spell widget's scale, so the Rage meter sits where the casting bar does. Same movie lineage ("meter." /
	// "main." setLocation): percent of the 16:9 stage, which a wider screen extends past (X -5.2 at 21:9 is on screen).
	void FollowCastingBar()
	{
		std::ifstream in{ "Data/SKSE/Plugins/CastingBar.ini" };
		if (!in) {
			SKSE::log::info("meter: no CastingBar.ini - using the configured position");
			return;
		}
		std::string line, section;
		std::optional<double> x, y, scale;
		while (std::getline(in, line)) {
			if (auto c = line.find(';'); c != std::string::npos) {
				line.erase(c);
			}
			std::erase_if(line, [](unsigned char ch) { return std::isspace(ch); });
			if (line.empty()) {
				continue;
			}
			if (line.front() == '[') {
				section = line;
				continue;
			}
			const auto eq = line.find('=');
			if (eq == std::string::npos) {
				continue;
			}
			const auto key = line.substr(0, eq);
			double v = 0.0;
			try {
				v = std::stod(line.substr(eq + 1));
			} catch (...) {
				continue;
			}
			if (section == "[CenterSlot]" && key == "fPositionX") x = v;
			if (section == "[CenterSlot]" && key == "fPositionY") y = v;
			if (section == "[Spell]" && key == "fScale") scale = v;
		}
		if (x && y) {
			g_cfg.meterX = *x;
			g_cfg.meterY = *y;
		}
		if (scale) {
			g_cfg.meterXScale = g_cfg.meterYScale = *scale;
		}
		SKSE::log::info("meter: following CastingBar.ini - {}", x && y ? "centre slot found" : "no [CenterSlot] position");
	}

	RE::GPtr<RE::GFxMovieView> MeterView()
	{
		return g_meterRegistered ? RE::UI::GetSingleton()->GetMovieView(kMeterMenu) : nullptr;
	}

	void MeterCall(const char* a_fn, std::initializer_list<double> a_args = {})
	{
		auto view = MeterView();
		if (!view) {
			return;
		}
		std::vector<RE::GFxValue> args;
		for (double v : a_args) {
			args.emplace_back(v);
		}
		view->Invoke(a_fn, nullptr, args.empty() ? nullptr : args.data(), static_cast<std::uint32_t>(args.size()));
	}

	class RageMeter : public RE::IMenu
	{
	public:
		RageMeter()
		{
			depthPriority = 0;
			menuFlags.set(RE::UI_MENU_FLAGS::kAlwaysOpen, RE::UI_MENU_FLAGS::kRequiresUpdate, RE::UI_MENU_FLAGS::kAllowSaving);
			inputContext = Context::kNone;
			if (!RE::BSScaleformManager::GetSingleton()->LoadMovieEx(this, kMeterMovie, [](RE::GFxMovieDef*) {})) {
				SKSE::log::error("could not load Interface/{}.swf (Oxygen Meter 2): no Rage meter", kMeterMovie);
			}
		}

		static RE::IMenu* Create() { return new RageMeter(); }
	};

	// position, colours, empty - once the menu really exists (MeterView() is null until the queued kShow is processed)
	bool MeterSetUp()
	{
		if (g_meterLaidOut) {
			return true;
		}
		auto view = MeterView();
		if (!view) {
			return false;
		}
		auto& c = g_cfg;
		// the movie's setLocation sets _x/_y straight from its arguments (its bytecode), so the percentages become
		// stage pixels here, as Oxygen Meter's and Casting Bar's own plugins do (both movies' stages are 1920x1080).
		// 1.0.1 passed the percentages through: (-5.2, 90.7) px is the stage's top-left corner, off a 21:9 screen.
		const auto* def = view->GetMovieDef();
		const double w = def ? def->GetWidth() : 1920.0;
		const double h = def ? def->GetHeight() : 1080.0;
		MeterCall("main.setLocation", { c.meterX / 100.0 * w, c.meterY / 100.0 * h, c.meterRot, c.meterXScale, c.meterYScale });
		MeterCall("main.setBarAndFlashColor", { c.meterBar, c.meterFlash });
		MeterCall("main.setMeterPercent", { 0.0 });
		MeterCall("main.doHide");
		g_meterShown = false;
		g_meterLaidOut = true;
		SKSE::log::info("meter laid out at ({}%, {}%) = ({:.0f}, {:.0f}) px of a {}x{} stage, scale {} x {}", c.meterX, c.meterY,
			c.meterX / 100.0 * w, c.meterY / 100.0 * h, w, h, c.meterXScale, c.meterYScale);
		return true;
	}

	void MeterOpen()
	{
		if (!g_meterRegistered) {
			return;
		}
		g_meterLaidOut = false;
		RE::UIMessageQueue::GetSingleton()->AddMessage(kMeterMenu, RE::UI_MESSAGE_TYPE::kShow, nullptr);
	}

	// 1.3.1: something closes the always-open menu (seen 2026-10-29 at a save + message box in Dal'valstaag's vault);
	// open it again, at most once a second, outside loading screens
	Clock::time_point g_meterReopenAt{};

	// Zenderal: Ultimate Immersion Toggle hides the HUD by setting "HUD Menu" _root._alpha to 0 (its Papyrus script names
	// the menus it knows; ours is not one of them). Follow it, as CastingBarAE does.
	bool HudHidden()
	{
		auto* ui = RE::UI::GetSingleton();
		if (!ui) {
			return false;
		}
		if (auto hud = ui->GetMenu(RE::HUDMenu::MENU_NAME); hud && hud->uiMovie) {
			RE::GFxValue alpha;
			if (hud->uiMovie->GetVariable(&alpha, "_root._alpha") && alpha.IsNumber() && alpha.GetNumber() <= 0.0) {
				return true;
			}
		}
		return false;
	}

	void MeterKeepOpen()
	{
		auto* ui = RE::UI::GetSingleton();
		if (!g_meterRegistered || !Player() || !Player()->Is3DLoaded() || ui->IsMenuOpen(RE::LoadingMenu::MENU_NAME) ||
			ui->IsMenuOpen(kMeterMenu) || Seconds(Clock::now() - g_meterReopenAt) < 1.0) {
			return;
		}
		g_meterReopenAt = Clock::now();
		SKSE::log::info("meter menu was closed - opening it again");
		MeterOpen();
	}

	void MeterUpdate(int a_rage, int a_max)
	{
		if (!MeterSetUp()) {
			return;
		}
		const double pct = a_max > 0 ? 100.0 * a_rage / a_max : 0.0;
		MeterCall("main.updateMeterPercent", { pct });
		// never doFadeOut: it appends a 1 s fade-to-0 to the movie's FaderTimeline and replays the whole timeline, and doShow
		// does not stop it - each fight added a fade that later hid the shown meter again (1.0.2: "mostly doesn't show").
		// doShow sets _visible/_alpha 100; doHide sets _visible false. The hide waits kMeterHideDelay at 0 (Tick).
		if (a_rage > 0 && !g_meterShown) {
			MeterCall("main.doShow");
			g_meterShown = true;
		} else if (a_rage == 0) {
			g_meterZeroSince = Clock::now();
		}
	}

	// the global (perk conditions), the Rage ability's magnitude (the Active Effects menu) and the meter
	void Publish()
	{
		MeterUpdate(g_rage, MaxRage());
		if (g_cfg.rageGlobal) {
			g_cfg.rageGlobal->value = static_cast<float>(g_rage);
		}
		if (!g_cfg.rageEffect) {
			return;
		}
		if (auto* list = Player()->AsMagicTarget()->GetActiveEffectList()) {
			for (auto* ae : *list) {
				if (ae && ae->GetBaseObject() == g_cfg.rageEffect) {
					ae->magnitude = static_cast<float>(g_rage);
				}
			}
		}
	}

	double g_rageSetCarry = 0.0;   // 1.14.0: the Bloodsworn set's extra Rage, a fraction a hit

	int RageGain()
	{
		if (!SetWorn(g_cfg.setRage, g_cfg.setRagePieces)) {
			return 1;
		}
		g_rageSetCarry += g_cfg.setRageBonus;
		const int extra = static_cast<int>(g_rageSetCarry);
		g_rageSetCarry -= extra;
		return 1 + extra;
	}

	void SetRage(int a_value, std::string_view a_why)
	{
		const int v = std::clamp(a_value, 0, MaxRage());
		if (v == g_rage) {
			return;
		}
		SKSE::log::info("Rage {} -> {} ({})", g_rage, v, a_why);
		g_rage = v;
		Publish();
		if (g_rage >= MaxRage() && Has(g_cfg.vehemence) && g_cfg.vehemenceSpell && !VehemenceActive()) {
			Player()->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant)
				->CastSpellImmediate(g_cfg.vehemenceSpell, false, Player(), 1.0f, false, 0.0f, Player());
			g_vehemenceOn = true;
			MeterCall("main.doFlash");
			SKSE::log::info("Vehemence");
		}
	}

	// ---------------------------------------------------------------- the power attack's direction
	// 1.0.4's second test: every non-sprint power attack under MCO/For Honor Reforged reports PowerAttackTypeStanding in
	// its attack data, so the keyword only ever said "standing" (24 Shadowbringers, no other action). The direction is in
	// the event the game sends the player's graph to start the attack (the IDLE's AnimationEvent): attackPowerStartInPlace,
	// ...Forward, ...Backward, ...Left/Right, ..._Sprint / _2HMSprint / _2HWSprint, with LeftHand/RightHand/H2H suffixes,
	// and mods' attackStart...Power... names (AttackStartLeftRunningPower: Left is the hand there). Recorded here, read
	// when the hit lands.
	std::string       g_paDirection;
	std::string       g_paSide;          // 1.17.0: "left" / "right" for a side power attack (DMK cycle 7 / 3, else the stick)
	Clock::time_point g_paAt{};
	constexpr double  kPaWindow = 2.5;   // seconds from the start event to the hit
	// 1.6.3 (curator, 2026-11-09: "a lot of Rage talents aren't triggering in first person, especially one-handed"):
	// the log showed power attacks whose hits landed, with Rage to spare, and fired nothing - the hit event came
	// without its PowerAttack flag. The flag is read from the attacker's current attack data at the hit, and in first
	// person that is not reliably the power attack's. So the graph hook also remembers whether the LAST attack start
	// of any kind was a power attack, and a melee hit inside kPaWindow of a power start with no light start since
	// counts as a power-attack hit whatever the flag says.
	bool              g_lastStartPower = false;
	Clock::time_point g_lastStartAt{};
	// 1.16.0 (curator 2026-12-08: "I want the Rage combos to also trigger without requiring a hit ... as long as I have
	// the Rage"): a power attack's start arms a whiff: whiffDelay seconds later (the 20 ms task thread, WhiffTick) the
	// actions fire at the actor under the crosshair, else the player's combat target, else along the swing (no target),
	// unless a hit already fired them or a light attack started since. g_swingFired keeps the later hit from firing
	// them again (swingWindow alone would not cover a slow two-hander's hit).
	bool              g_whiffArmed = false;
	Clock::time_point g_whiffDue{};
	bool              g_swingFired = false;

	// an attack start of any kind (light or power, either hand), never a bash
	bool IsAttackStart(std::string a_event)
	{
		std::ranges::transform(a_event, a_event.begin(), [](unsigned char c) { return static_cast<char>(std::tolower(c)); });
		return (a_event.starts_with("attackstart") || a_event.starts_with("attackpowerstart")) && !a_event.starts_with("bash");
	}

	std::string DirectionOf(std::string a_event)
	{
		std::ranges::transform(a_event, a_event.begin(), [](unsigned char c) { return static_cast<char>(std::tolower(c)); });
		if (a_event.find("power") == std::string::npos || a_event.starts_with("bash")) {
			return {};
		}
		std::string rest;
		if (a_event.starts_with("attackpowerstart")) {
			rest = a_event.substr(16);
		} else if (a_event.starts_with("attackstart")) {
			rest = a_event.substr(11);
			for (std::string_view hand : { "left"sv, "right"sv }) {     // the hand, not a direction
				if (rest.starts_with(hand)) {
					rest = rest.substr(hand.size());
				}
			}
		} else {
			return {};
		}
		for (std::string_view hand : { "lefthand"sv, "righthand"sv }) {
			if (auto p = rest.find(hand); p != std::string::npos) {
				rest.erase(p, hand.size());
			}
		}
		if (rest.find("sprint") != std::string::npos || rest.find("running") != std::string::npos) return "sprint";
		if (rest.find("back") != std::string::npos) return "back";
		if (rest.find("left") != std::string::npos || rest.find("right") != std::string::npos) return "side";
		if (rest.find("forward") != std::string::npos) return "forward";
		return "standing";
	}

	struct NotifyPlayerGraph
	{
		static bool thunk(RE::IAnimationGraphManagerHolder* a_this, const RE::BSFixedString& a_event)
		{
			if (a_event.c_str()) {
				if (IsAttackStart(a_event.c_str())) {
					g_lastStartPower = !DirectionOf(a_event.c_str()).empty();
					g_lastStartAt = Clock::now();
					if (!g_lastStartPower) {
						g_whiffArmed = false;   // a light attack started: the power attack never swung
					}
				}
				if (auto dir = DirectionOf(a_event.c_str()); !dir.empty()) {
					// 1.0.5's test: every non-sprint power attack starts as attackPowerStartInPlace - the list picks
					// the directional swing itself, from the movement input at the attack (OAR: For Honor Reforged in
					// third person, SIGMA in first). So "standing" is read from that input too: forward / back /
					// left-right, or nothing held. Works the same in both views.
					std::string from = "event";
					g_paSide.clear();
					if (dir == "standing") {
						const auto in = RE::PlayerControls::GetSingleton()->data.moveInputVec;
						constexpr float kDead = 0.3f;
						// 1.7.1 (GreaseLord, 2026-11-14: "Bloodletter ... will sometimes not proc"): For Honor Reforged picks
						// its Left / Right / Backward power attack by Directional Movement Keys' graph int
						// DirecionalCycleMoveset (8-way: 1 forward, 3 right, 5 back, 7 left, even = the diagonals, on which
						// FHR plays its normal power attack), not by the raw input - the rule below called a diagonal
						// (-1, 1) "forward" and a diagonal back "back" while FHR swung forward, and a stick just off the
						// axis "side" while FHR did not. Where DMK's variable is set, it decides side / back; forward /
						// standing still come from the input (FHR's normal attack is the same clip for both).
						std::int32_t cycle = 0;
						const bool haveCycle = Player()->GetGraphVariableInt("DirecionalCycleMoveset", cycle) && cycle != 0;
						g_paSide = haveCycle ? (cycle == 7 ? "left" : cycle == 3 ? "right" : (cycle == 6 || cycle == 8) ? "left" : (cycle == 2 || cycle == 4) ? "right" : "")
						                     : (in.x < -kDead ? "left" : in.x > kDead ? "right" : "");
						if (haveCycle && (cycle == 3 || cycle == 7)) {
							dir = "side";
						} else if (haveCycle && cycle == 5) {
							dir = "back";
						} else if (in.y > kDead && (haveCycle || in.y >= std::abs(in.x))) {
							dir = "forward";
						} else if (!haveCycle && in.y < -kDead && -in.y >= std::abs(in.x)) {
							dir = "back";
						} else if (!haveCycle && std::abs(in.x) > kDead) {
							dir = "side";
						}
						from = haveCycle ? fmt::format("DMK cycle {}, input ({:.2f}, {:.2f})", cycle, in.x, in.y)
						                 : fmt::format("input ({:.2f}, {:.2f})", in.x, in.y);
					}
					g_paDirection = dir;
					g_paAt = Clock::now();
					g_whiffArmed = true;
					g_whiffDue = g_paAt + std::chrono::milliseconds(static_cast<int>(g_cfg.whiffDelay * 1000.0));
					g_swingFired = false;
					SKSE::log::info("power attack start '{}' -> {}{} (from {})", a_event.c_str(), dir,
						g_paSide.empty() ? std::string() : " " + g_paSide, from);
				}
			}
			return func(a_this, a_event);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	std::string Trigger(bool a_sprint)
	{
		if (!g_paDirection.empty() && Seconds(Clock::now() - g_paAt) <= kPaWindow) {
			return (a_sprint && g_paDirection == "forward") ? "sprint" : g_paDirection;
		}
		if (a_sprint) {
			return "sprint";
		}
		auto* proc = Player()->GetActorRuntimeData().currentProcess;
		if (proc && proc->high && proc->high->attackData) {
			auto* kw = proc->high->attackData->data.attackType;
			if (auto it = g_cfg.directions.find(kw); it != g_cfg.directions.end()) {
				return it->second;
			}
			SKSE::log::info("power attack with attack type {:08X} ({}): treated as standing", kw ? kw->GetFormID() : 0,
				kw ? kw->GetFormEditorID() : "none");
		}
		return "standing";
	}

	Clock::time_point g_lastAction{};

	void FireActions(RE::Actor* a_target, const char* a_how = "hit")
	{
		const auto now = Clock::now();
		// once per swing: a power attack that strikes several enemies raises a hit event for each (1.0.1 fired
		// Shadowbringer twice 16 ms apart and spent Rage twice, 10 -> 5 -> 0); 1.16.0: nor after the whiff fired them
		if (Seconds(now - g_lastAction) < g_cfg.swingWindow || g_swingFired) {
			return;
		}
		g_lastAction = now;
		g_swingFired = true;
		g_whiffArmed = false;
		const bool sprint = Player()->AsActorState()->IsSprinting() || Seconds(now - g_lastSprint) <= g_cfg.sprintGrace;
		const auto trigger = Trigger(sprint);
		const bool free = VehemenceActive();
		int spend = 0;
		for (auto& a : g_cfg.actions) {
			if (a.trigger != trigger || !Has(a.perk) || a.spells.empty() || (!free && g_rage < a.cost)) {
				continue;
			}
			auto* caster = Player()->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant);
			for (auto* s : a.spells) {
				caster->CastSpellImmediate(s, false, a_target, 1.0f, false, 0.0f, Player());
			}
			// 1.17.0: the strafe direction's own spells (Bloodletter: one blood stroke, left or right); an unknown side
			// (no stick, no DMK cycle) takes the right-hand set
			for (auto* s : (g_paSide == "left" ? a.spellsLeft : a.spellsRight)) {
				caster->CastSpellImmediate(s, false, a_target, 1.0f, false, 0.0f, Player());
			}
			if (a_target) {   // 1.18.0: brief art / shader on the struck enemy (a whiff has no target)
				for (auto& t : a.targetArts) {
					a_target->ApplyArtObject(t.art, t.duration, t.facePlayer ? Player() : nullptr, t.facePlayer);
				}
				for (auto& t : a.targetShaders) {
					a_target->ApplyEffectShader(t.shader, t.duration);
				}
			}
			if (a.explosion) {
				auto ref = Player()->PlaceObjectAtMe(a.explosion, false);
				if (ref) {
					ref->data.angle = RE::NiPoint3(0.0f, 0.0f, Player()->data.angle.z);
					if (auto* ex = ref->AsExplosion()) {
						auto& rd = ex->GetExplosionRuntimeData();
						rd.lifetime = a.explosionLife;
						rd.flags.set(RE::Explosion::Flags::kNonHostile);
					}
					const auto& p = ref->data.location;
					SKSE::log::info("{}: explosion {:08X} placed at ({:.0f}, {:.0f}, {:.0f}) heading {:.2f}", a.name,
						ref->GetFormID(), p.x, p.y, p.z, Player()->data.angle.z);
				} else {
					SKSE::log::warn("{}: explosion {:08X} could not be placed", a.name, a.explosion->GetFormID());
				}
			}
			spend = std::max(spend, a.cost);
			SKSE::log::info("{} ({} power attack, {}{}){}", a.name, trigger, a_how,
				a_target ? fmt::format(" on {:08X}", a_target->GetFormID()) : std::string(", no target"), free ? ", Vehemence: free" : "");
		}
		if (spend > 0 && !free) {
			SetRage(g_rage - spend, "spent");
		}
	}

	// 1.16.0: the armed whiff, on the 20 ms task thread
	void WhiffTick()
	{
		if (!g_whiffArmed || Clock::now() < g_whiffDue) {
			return;
		}
		g_whiffArmed = false;
		if (!g_cfg.ready || !Has(g_cfg.root) || g_swingFired || !g_lastStartPower) {
			return;
		}
		auto* player = Player();
		if (!player || !player->Is3DLoaded() || RE::UI::GetSingleton()->GameIsPaused()) {
			return;
		}
		RE::Actor* target = nullptr;
		const auto live = [](RE::Actor* a) { return a && !a->IsDead() && a->Is3DLoaded(); };
		if (auto* pick = RE::CrosshairPickData::GetSingleton()) {
			if (auto ref = pick->target.get(); ref && live(ref->As<RE::Actor>())) {
				target = ref->As<RE::Actor>();
			}
		}
		if (!target) {
			if (auto ct = player->GetActorRuntimeData().currentCombatTarget.get(); live(ct.get())) {
				target = ct.get();
			}
		}
		FireActions(target, "whiff");
	}

	// true once per (cause, target) per HitDedupe: one swing can raise several hit events (enchantments, cleaves)
	bool Counts(RE::TESObjectREFR* a_cause, RE::TESObjectREFR* a_target)
	{
		const auto now = Clock::now();
		auto& last = g_recentHits[{ a_cause->GetFormID(), a_target->GetFormID() }];
		const bool counts = Seconds(now - last) > g_cfg.hitDedupe;
		if (counts) {
			last = now;
		}
		if (g_recentHits.size() > 256) {
			std::erase_if(g_recentHits, [&](auto& kv) { return Seconds(now - kv.second) > 5.0; });
		}
		return counts;
	}

	bool IsMeleeWeapon(RE::FormID a_source)
	{
		auto* weap = RE::TESForm::LookupByID<RE::TESObjectWEAP>(a_source);
		return weap && !weap->IsBow() && !weap->IsCrossbow() && !weap->IsStaff();
	}

	// ---------------------------------------------------------------- Dragon's Breath
	int               g_dragonHits = 0;
	Clock::time_point g_dragonLastHit{};
	constexpr double  kDragonSwing = 0.15;  // hit events closer than this are one swing (several targets)

	// 1.1.2: the blast bursts from the punch - at whichever hand node is nearer the target's chest (the current 3D:
	// first or third person). Without 3D, or if the engine will not create the reference there, at the target
	void FistBurst(RE::Actor* a_player, RE::Actor* a_victim, RE::BGSExplosion* a_blast)
	{
		auto aim = a_victim->GetPosition();
		aim.z += a_victim->GetHeight() * 0.6f;
		std::optional<RE::NiPoint3> fist;
		float best = std::numeric_limits<float>::max();
		if (auto* root = a_player->Get3D()) {
			for (auto name : { "NPC R Hand [RHnd]"sv, "NPC L Hand [LHnd]"sv }) {
				if (auto* node = root->GetObjectByName(name)) {
					const auto d = node->world.translate.GetDistance(aim);
					if (d < best) {
						best = d;
						fist = node->world.translate;
					}
				}
			}
		}
		if (fist) {
			const auto ref = RE::TESDataHandler::GetSingleton()->CreateReferenceAtLocation(a_blast, *fist,
				a_player->data.angle, a_player->GetParentCell(), a_player->GetWorldspace(), nullptr, nullptr,
				RE::ObjectRefHandle{}, false, false);
			if (ref) {
				return;
			}
			SKSE::log::warn("Dragon's Breath: no blast reference at the fist - placing it at the target");
		}
		a_victim->PlaceObjectAtMe(a_blast, false);
	}

	void DragonsBreath(const RE::TESHitEvent* a_event)
	{
		auto& c = g_cfg;
		auto* player = Player();
		if (a_event->cause.get() != player || a_event->target.get() == player) {
			return;
		}
		// 1.7.0 (Martial Arts balance pass, 2026-11-12): Hissing Dragon's cone used to be cast by Ordinator's script
		// from the swing animation event - every swing, hit or miss. Now it is cast here, once per punch that lands,
		// from the same unarmed checks as Invoker (both hands free, one cast per swing), never while sneaking.
		const bool invoker = c.dragonPerk && !c.dragonSpells.empty() && Has(c.dragonPerk);
		const bool hissing = c.hissingPerk && c.hissingList && Has(c.hissingPerk) && !player->IsSneaking();
		if (!invoker && !hissing) {
			return;
		}
		auto* victim = a_event->target->As<RE::Actor>();
		auto* weap = RE::TESForm::LookupByID<RE::TESObjectWEAP>(a_event->source);
		// 1.1.3: every player hit is logged while the perk is owned (the curator counted more than 5 punches)
		const auto* form = RE::TESForm::LookupByID(a_event->source);
		const auto  kind = form ? static_cast<int>(form->GetFormType()) : -1;
		if (!victim || !weap || !weap->IsHandToHandMelee()) {
			SKSE::log::info("Dragon's Breath: hit on {:08X} by {:08X} (form type {}) - not unarmed",
				a_event->target->GetFormID(), a_event->source, kind);
			return;
		}
		// 1.6.2 (cptflame, 2026-11-06: the Staff of Electrospheres fired Invoker): a hit the engine blames on the
		// player with no weapon of its own (a staff's spheres, a placed hazard) carries the empty hand's fist as its
		// source, so the source alone does not prove a punch. Both hands must be free of weapons (spells are fine).
		for (const bool left : { false, true }) {
			auto* held = player->GetEquippedObject(left);
			auto* heldWeap = held ? held->As<RE::TESObjectWEAP>() : nullptr;
			if (heldWeap && !heldWeap->IsHandToHandMelee()) {
				SKSE::log::info("Dragon's Breath: hit on {:08X} blamed on the fist while {:08X} is in the {} hand - not a punch",
					victim->GetFormID(), heldWeap->GetFormID(), left ? "left" : "right");
				return;
			}
		}
		const auto now = Clock::now();
		if (Seconds(now - g_dragonLastHit) < kDragonSwing) {
			SKSE::log::info("Dragon's Breath: punch on {:08X} - same swing, not counted", victim->GetFormID());
			return;
		}
		g_dragonLastHit = now;
		if (hissing) {
			RE::SpellItem* cone = nullptr;
			for (auto* f : c.hissingList->forms) {
				if (f && (cone = f->As<RE::SpellItem>())) break;
			}
			if (cone) {
				player->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant)
					->CastSpellImmediate(cone, false, victim, 1.0f, false, 0.0f, player);
				SKSE::log::info("Hissing Dragon: {:08X} at {:08X}", cone->GetFormID(), victim->GetFormID());
			}
		}
		if (!invoker) {
			return;
		}
		++g_dragonHits;
		const int every = SetWorn(c.setMartial, c.setMartialPieces) ? c.setInvokerEvery : c.dragonEvery;   // 1.14.0
		SKSE::log::info("Dragon's Breath: punch on {:08X} (flags {:X}) - {}/{}", victim->GetFormID(),
			a_event->flags.underlying(), g_dragonHits, every);
		if (g_dragonHits < every) {
			return;
		}
		g_dragonHits = 0;
		static std::mt19937 rng{ std::random_device{}() };
		const auto pick = std::uniform_int_distribution<std::size_t>(0, c.dragonSpells.size() - 1)(rng);
		auto* spell = c.dragonSpells[pick];
		player->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant)
			->CastSpellImmediate(spell, false, victim, 1.0f, false, 0.0f, player);
		if (pick < c.dragonBlasts.size() && c.dragonBlasts[pick]) {
			FistBurst(player, victim, c.dragonBlasts[pick]);
		}
		SKSE::log::info("Dragon's Breath: {:08X} at {:08X}", spell->GetFormID(), victim->GetFormID());
	}

	// ---------------------------------------------------------------- Ricochet Rounds
	RE::FormID        g_ricochetTarget = 0;
	Clock::time_point g_ricochetAt{};
	RE::FormID        g_ricochetVictim = 0;     // 1.3.3: the same shot's second hit event
	Clock::time_point g_ricochetVictimAt{};

	void LaunchBounce(RE::MagicItem* a_shot, RE::Actor* a_from, RE::Actor* a_to, RE::Actor* a_player)
	{
		auto* mgef = a_shot->GetAVEffect();
		auto* proj = mgef ? mgef->data.projectileBase : nullptr;
		if (!proj) {
			SKSE::log::info("Ricochet: {:08X} has no projectile - cast instead", a_shot->GetFormID());
			a_from->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant)
				->CastSpellImmediate(a_shot, false, a_to, 1.0f, false, 0.0f, a_player);
			return;
		}
		RE::NiPoint3 from = a_from->GetPosition();
		from.z += a_from->GetHeight() * 0.6f;
		RE::NiPoint3 to = a_to->GetPosition();
		to.z += a_to->GetHeight() * 0.6f;
		RE::NiPoint3 d = to - from;
		const float len = d.Length();
		if (len < 1.0f) {
			return;
		}
		d /= len;
		const float clear = std::min(60.0f, len * 0.5f);   // start outside the first target's body
		from += d * clear;
		RE::Projectile::ProjectileRot rot{ std::atan2(-d.z, std::hypot(d.x, d.y)), std::atan2(d.x, d.y) };
		RE::Projectile::LaunchData data(a_player, from, rot, a_shot);
		data.projectileBase = proj;
		data.parentCell = a_from->GetParentCell();
		data.desiredTarget = a_to;
		data.castingSource = RE::MagicSystem::CastingSource::kInstant;
		data.autoAim = false;
		data.useOrigin = true;
		RE::ProjectileHandle handle{};
		RE::Projectile::Launch(&handle, data);
		SKSE::log::info("Ricochet: launched {:08X} ({}) {:.0f} units", proj->GetFormID(), handle ? "ok" : "no handle", len);
	}

	RE::MagicItem* PistolShot(RE::FormID a_source)
	{
		auto* form = RE::TESForm::LookupByID(a_source);
		if (!form) {
			return nullptr;
		}
		RE::MagicItem* shot = nullptr;
		if (auto* weap = form->As<RE::TESObjectWEAP>()) {
			shot = weap->formEnchanting;
		} else {
			shot = form->As<RE::MagicItem>();
		}
		if (!shot) {
			return nullptr;
		}
		for (auto* e : shot->effects) {
			if (e && e->baseEffect && e->baseEffect->HasKeyword(g_cfg.ricochetKeyword)) {
				return shot;
			}
		}
		return nullptr;
	}

	bool FanActive()
	{
		return g_cfg.fanEffect && Player()->AsMagicTarget()->HasMagicEffect(g_cfg.fanEffect);
	}

	// ---------------------------------------------------------------- the pistol branch
	RE::FormID        g_pistolVictim = 0;       // each shot's hit arrives twice: one per victim per 0.15 s
	Clock::time_point g_pistolVictimAt{};
	bool              g_bladeOn = false;        // Blade and Barrel's ability is on the player
	Clock::time_point g_bladeUntil{};

	// the shot's damage on this target: its keyworded effects' magnitudes after the caster's ModSpellMagnitude perks
	float ShotDamage(RE::MagicItem* a_shot, RE::Actor* a_player, RE::Actor* a_victim)
	{
		float total = 0.0f;
		for (auto* e : a_shot->effects) {
			if (e && e->baseEffect && e->baseEffect->HasKeyword(g_cfg.ricochetKeyword)) {
				float m = e->effectItem.magnitude;
				RE::BGSEntryPoint::HandleEntryPoint(RE::BGSEntryPoint::ENTRY_POINT::kModSpellMagnitude, a_player,
					a_shot, a_victim, &m);
				total += m;
			}
		}
		return total;
	}

	bool Vulnerable(RE::Actor* a_victim)
	{
		auto* st = a_victim->AsActorState();
		if (st->IsBleedingOut() || st->IsStaggered() || st->GetKnockState() != RE::KNOCK_STATE_ENUM::kNormal) {
			return true;
		}
		auto*       av = a_victim->AsActorValueOwner();
		const float max = av->GetPermanentActorValue(RE::ActorValue::kHealth);
		return max > 0.0f && av->GetActorValue(RE::ActorValue::kHealth) < max * static_cast<float>(g_cfg.coupHealth);
	}

	void BladeOff(const char* a_why)
	{
		if (g_bladeOn && g_cfg.bladeAbility) {
			Player()->RemoveSpell(g_cfg.bladeAbility);
			SKSE::log::info("Blade and Barrel: marker off ({})", a_why);
		}
		g_bladeOn = false;
	}

	bool PistolInHand(RE::Actor* a_player)
	{
		for (bool left : { false, true }) {
			if (auto* obj = a_player->GetEquippedObject(left); obj && PistolShot(obj->GetFormID())) {
				return true;
			}
		}
		return false;
	}

	// ---------------------------------------------------------------- muskets (1.73.0)
	// Bleeding Shot's bleed on a musket hit (curator 2027-01-01: "Bleeding shot doesn't apply its Damage over time"; the
	// gun hit spell's Papyrus relay of 2026-11-08 never showed in game). Cast the way Hair Trigger's pistol hit spell
	// is: once per victim per hit event, gated on the perk here, no condition on the bleed itself, so it runs its 5 s
	// whatever the player holds next. Every musket hit is logged, with whether the bleed took (Elemental Rounds' fire is
	// the gun hit spell's own effect - instant, so it cannot be read back here).
	RE::FormID        g_musketVictim = 0;
	Clock::time_point g_musketVictimAt{};

	void MusketTalents(const RE::TESHitEvent* a_event)
	{
		auto& c = g_cfg;
		auto* player = Player();
		if (!c.musketBleedSpell || a_event->cause.get() != player || a_event->target.get() == player) {
			return;
		}
		auto* weap = RE::TESForm::LookupByID<RE::TESObjectWEAP>(a_event->source);
		if (!weap || !weap->IsCrossbow()) {
			return;
		}
		auto* victim = a_event->target->As<RE::Actor>();
		if (!victim) {
			return;
		}
		const auto now = Clock::now();
		if (victim->GetFormID() == g_musketVictim && Seconds(now - g_musketVictimAt) < 0.15) {
			return;
		}
		g_musketVictim = victim->GetFormID();
		g_musketVictimAt = now;
		const bool owned = Has(c.bleedingShot);
		const bool cast = owned && !victim->IsDead();
		auto*      caster = player->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant);
		if (cast) {
			caster->CastSpellImmediate(c.musketBleedSpell, false, victim, 1.0f, false, 0.0f, player);
		}
		// 1.74.0 (curator 2027-01-01 20:30): Elemental Rounds strips half the target's armor for its spell's duration; the
		// fire itself stays the gun hit spell's own effect
		const bool sunder = c.musketSunderSpell && Has(c.elementalRounds) && !victim->IsDead();
		if (sunder) {
			caster->CastSpellImmediate(c.musketSunderSpell, false, victim, 1.0f, false, 0.0f, player);
		}
		SKSE::log::info("musket hit on {:08X} with {:08X}: Bleeding Shot {} (bleeding now: {}), Elemental Rounds {} (armor {:.0f})",
			victim->GetFormID(), weap->GetFormID(), cast ? "cast" : (owned ? "skipped, target dead" : "not owned"),
			c.bleedEffect && victim->AsMagicTarget()->HasMagicEffect(c.bleedEffect),
			sunder ? "armor strip cast" : (Has(c.elementalRounds) ? "owned, no strip" : "not owned"),
			victim->AsActorValueOwner()->GetActorValue(RE::ActorValue::kDamageResist));
	}

	void PistolTalents(const RE::TESHitEvent* a_event)
	{
		auto& c = g_cfg;
		auto* player = Player();
		if (!c.ricochetKeyword || a_event->cause.get() != player || a_event->target.get() == player) {
			return;
		}
		auto* victim = a_event->target->As<RE::Actor>();
		if (!victim) {
			return;
		}
		// a melee hit: Blade and Barrel spends its bonus (the hit's damage already had it) and reloads the pistols
		if (IsMeleeWeapon(a_event->source)) {
			BladeOff("melee hit");
			if (Has(c.bladeBarrel) && PistolInHand(player)) {
				SKSE::ModCallbackEvent ev{ "ZP_FlintlockReload", "", 0.0f, nullptr };
				SKSE::GetModCallbackEventSource()->SendEvent(&ev);
				SKSE::log::info("Blade and Barrel: melee hit on {:08X} - reload sent", victim->GetFormID());
			}
			return;
		}
		auto* shot = PistolShot(a_event->source);
		if (!shot) {
			return;
		}
		const auto now = Clock::now();
		if (victim->GetFormID() == g_pistolVictim && Seconds(now - g_pistolVictimAt) < 0.15) {
			return;
		}
		g_pistolVictim = victim->GetFormID();
		g_pistolVictimAt = now;
		auto* caster = player->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant);
		if (Has(c.hairTrigger) && c.pistolHitSpell) {
			caster->CastSpellImmediate(c.pistolHitSpell, false, victim, 1.0f, false, 0.0f, player);
			SKSE::log::info("Hair Trigger: hit spell on {:08X} (Bleeding Shot {}, Elemental Rounds {}; bleeding now: {})",   // 1.73.0
				victim->GetFormID(), Has(c.bleedingShot) ? "owned" : "not owned", Has(c.elementalRounds) ? "owned" : "not owned",
				c.bleedEffect && victim->AsMagicTarget()->HasMagicEffect(c.bleedEffect));
		}
		double     bonus = 0.0;
		const bool coup = Has(c.coup) && Vulnerable(victim);   // before Point Blank's own stagger
		const auto dist = player->GetPosition().GetDistance(victim->GetPosition());
		const bool close = Has(c.pointBlank) && dist <= c.pointBlankRange;
		if (coup) {
			bonus += c.coupBonus;
		}
		if (close) {
			bonus += c.pointBlankBonus;
		}
		double marks = 0.0;   // 1.73.0: the Marksman curve, every pistol shot, talent or not
		if (c.marksmanMax > 0.0) {
			const double skill = std::clamp(static_cast<double>(player->AsActorValueOwner()->GetActorValue(RE::ActorValue::kArchery)), 0.0, 100.0);
			marks = c.marksmanMax * std::pow(skill / 100.0, c.marksmanPower);
			bonus += marks;
		}
		if (bonus > 0.0 && c.bonusSpell && !victim->IsDead()) {
			const float dmg = ShotDamage(shot, player, victim) * static_cast<float>(bonus);
			if (dmg > 0.0f) {
				caster->CastSpellImmediate(c.bonusSpell, false, victim, 1.0f, false, dmg, player);
			}
			SKSE::log::info("pistol hit on {:08X} ({:.0f} units){}{} marksman +{:.0f}%: +{:.1f} (shot {:.1f})", victim->GetFormID(), dist,
				coup ? " coup de grace" : "", close ? " point blank" : "", marks * 100.0, dmg, ShotDamage(shot, player, victim));
		}
		if (close && c.staggerSpell && !victim->IsDead()) {
			caster->CastSpellImmediate(c.staggerSpell, false, victim, 1.0f, false, 0.0f, player);
		}
		if (Has(c.bladeBarrel) && c.bladeAbility) {
			if (!g_bladeOn) {
				player->AddSpell(c.bladeAbility);
			}
			g_bladeOn = true;
			g_bladeUntil = now + std::chrono::milliseconds(static_cast<long long>(c.bladeSeconds * 1000));
		}
	}

	void Ricochet(const RE::TESHitEvent* a_event)
	{
		auto& c = g_cfg;
		auto* player = Player();
		if (!c.ricochetKeyword || a_event->cause.get() != player || a_event->target.get() == player) {
			return;
		}
		const bool fan = FanActive();   // 1.4.0: Fan the Hammer - every pistol hit ricochets
		if (!fan && !Has(c.ricochetPerk)) {
			return;
		}
		auto* victim = a_event->target->As<RE::Actor>();
		auto* shot = victim ? PistolShot(a_event->source) : nullptr;
		if (!shot) {
			return;
		}
		const auto now = Clock::now();
		if (victim->GetFormID() == g_ricochetTarget && Seconds(now - g_ricochetAt) < c.ricochetCooldown) {
			return;   // the bounce's own hit
		}
		if (victim->GetFormID() == g_ricochetVictim && Seconds(now - g_ricochetVictimAt) < 0.15) {
			return;   // the same shot's second hit event
		}
		g_ricochetVictim = victim->GetFormID();
		g_ricochetVictimAt = now;
		static std::mt19937 rng{ std::random_device{}() };
		const int chance = c.ricochetChance + (Has(c.hairTrigger) ? c.ricochetHairTriggerBonus : 0) +
		                   (SetWorn(c.setFirearms, c.setFirearmsPieces) ? c.setRicochetBonus : 0);   // 1.14.0
		if (!fan && std::uniform_int_distribution<int>(1, 100)(rng) > chance) {
			return;
		}
		RE::Actor* next = nullptr;
		float      bestD = static_cast<float>(c.ricochetRange);
		for (auto& h : RE::ProcessLists::GetSingleton()->highActorHandles) {
			auto a = h.get();
			if (!a || a.get() == victim || a.get() == player || a->IsDead() || !a->IsHostileToActor(player)) {
				continue;
			}
			const auto d = a->GetPosition().GetDistance(victim->GetPosition());
			if (d < bestD) {
				bestD = d;
				next = a.get();
			}
		}
		if (!next) {
			SKSE::log::info("Ricochet: no other foe within {} of {:08X}", c.ricochetRange, victim->GetFormID());
			return;
		}
		g_ricochetTarget = next->GetFormID();
		g_ricochetAt = now;
		LaunchBounce(shot, victim, next, player);
		SKSE::log::info("Ricochet: {:08X} bounced off {:08X} into {:08X} ({:.0f} units)", shot->GetFormID(),
			victim->GetFormID(), next->GetFormID(), bestD);
	}

	// ---------------------------------------------------------------- Arcane Arsenal's elemental arrows
	struct ArrowArt
	{
		RE::NiPointer<RE::NiNode> tip;              // our node at the arrowhead the art hangs on
		RE::BGSArtObject*         art{ nullptr };
		RE::FormID                on{ 0 };          // the reference the art was applied to
		bool                      applied{ false };
		bool                      done{ false };    // flying arrow that hit: never again
	};
	ArrowArt                                   g_nocked;
	RE::NiPointer<RE::NiAVObject>              g_nockedArrow;   // the arrow mesh g_nocked sits on
	std::map<RE::FormID, ArrowArt>             g_flying;        // the player's arrows in flight
	std::vector<RE::NiPointer<RE::NiNode>>     g_staleTips;     // detached on the next tick (after the art let go)
	int                                        g_arrowMisses = 0;

	std::string Lower(std::string_view a_s)
	{
		std::string s(a_s);
		std::transform(s.begin(), s.end(), s.begin(), [](unsigned char ch) { return static_cast<char>(std::tolower(ch)); });
		return s;
	}

	RE::NiAVObject* FindArrowIn(RE::NiAVObject* a_obj, const std::string& a_stem, int a_depth)
	{
		if (!a_obj || a_depth > 4) {
			return nullptr;
		}
		const auto name = Lower(a_obj->name.c_str());
		if (!name.empty() && ((!a_stem.empty() && name.find(a_stem) != std::string::npos) || name.find("arrow") != std::string::npos)) {
			return a_obj;
		}
		if (auto* node = a_obj->AsNode()) {
			for (auto& child : node->GetChildren()) {
				if (auto* hit = FindArrowIn(child.get(), a_stem, a_depth + 1)) {
					return hit;
				}
			}
		}
		return nullptr;
	}

	// The arrow's own mesh under a_obj: a lit (BSLightingShaderProperty) shape, preferring one named like an arrow;
	// a flight model also holds effect-shader tracer shapes (trailShort, Flow), which are never picked.
	RE::BSGeometry* ArrowMesh(RE::NiAVObject* a_obj, int a_depth = 0)
	{
		if (!a_obj || a_depth > 5) {
			return nullptr;
		}
		if (auto* g = a_obj->AsGeometry()) {
			return g->lightingShaderProp_cast() ? g : nullptr;
		}
		RE::BSGeometry* any = nullptr;
		if (auto* node = a_obj->AsNode()) {
			for (auto& child : node->GetChildren()) {
				if (auto* g = ArrowMesh(child.get(), a_depth + 1)) {
					const auto n = Lower(g->name.c_str());
					if (n.find("arrow") != std::string::npos || n.find("bolt") != std::string::npos) {
						return g;
					}
					if (!any) {
						any = g;
					}
				}
			}
		}
		return any;
	}

	void LogChildren(RE::NiAVObject* a_root, const char* a_name)
	{
		auto* at = a_root ? a_root->GetObjectByName(a_name) : nullptr;
		auto* node = at ? at->AsNode() : nullptr;
		std::string names;
		if (node) {
			for (auto& child : node->GetChildren()) {
				if (child) {
					names += fmt::format("'{}' ", child->name.c_str());
				}
			}
		}
		SKSE::log::info("Arcane Arsenal: {} {} children: {}", a_name, node ? "has" : "not found -", names);
	}

	RE::BSGeometry* NockedArrow(RE::PlayerCharacter* a_player)
	{
		auto* root = a_player->Get3D();
		if (!root) {
			return nullptr;
		}
		std::string stem;
		if (auto* ammo = a_player->GetCurrentAmmo()) {
			std::string m = Lower(ammo->GetModel() ? ammo->GetModel() : "");
			if (auto s = m.find_last_of("\\/"); s != std::string::npos) {
				m = m.substr(s + 1);
			}
			if (auto d = m.rfind('.'); d != std::string::npos) {
				m = m.substr(0, d);
			}
			stem = m;
		}
		auto* weapon = root->GetObjectByName("WEAPON");
		if (auto* hit = FindArrowIn(weapon, stem, 0); hit && hit != weapon) {
			if (auto* mesh = ArrowMesh(hit)) {
				return mesh;
			}
		}
		if (g_arrowMisses++ < 5) {
			SKSE::log::info("Arcane Arsenal: no nocked arrow mesh (ammo model '{}')", stem);
			LogChildren(root, "WEAPON");
		}
		return nullptr;
	}

	// Our node at the arrowhead, under the mesh's parent. a_forward picks which end of the mesh is the head.
	RE::NiNode* MakeTip(RE::BSGeometry* a_mesh, const RE::NiPoint3& a_forward)
	{
		auto* parent = a_mesh->parent;
		if (!parent) {
			return nullptr;
		}
		const auto& b = a_mesh->worldBound;
		auto        axis = a_mesh->world.rotate * RE::NiPoint3{ 0.0f, 1.0f, 0.0f };
		if (axis.Dot(a_forward) < 0.0f) {
			axis = -axis;
		}
		const auto head = b.center + axis * (b.radius * 0.85f);   // on the arrowhead, not past its point
		auto*      tip = RE::NiNode::Create(0);
		tip->name = "ZP_ArcaneArrowHead";
		tip->local.translate = parent->world.Invert() * head;
		tip->local.rotate = a_mesh->local.rotate;
		tip->local.scale = g_cfg.arsenalScale;
		parent->AttachChild(tip, true);
		RE::NiUpdateData ud{};
		tip->Update(ud);
		return tip;
	}

	// Ends every model effect carrying a_art on reference a_on (none kept: see the top).
	void FinishArt(RE::BGSArtObject* a_art, RE::FormID a_on)
	{
		if (!a_art || !a_on) {
			return;
		}
		RE::ProcessLists::GetSingleton()->ForEachModelEffect([&](RE::ModelReferenceEffect* a_effect) {
			if (a_effect && a_effect->artObject == a_art) {
				auto target = a_effect->target.get();
				if (target && target->GetFormID() == a_on) {
					a_effect->finished = true;
				}
			}
			return RE::BSContainer::ForEachResult::kContinue;
		});
	}

	void StopArt(ArrowArt& a_art)
	{
		if (a_art.applied) {
			FinishArt(a_art.art, a_art.on);
		}
		if (a_art.tip) {
			g_staleTips.push_back(a_art.tip);
		}
		a_art.tip.reset();
		a_art.art = nullptr;
		a_art.on = 0;
		a_art.applied = false;
	}

	bool StartArt(ArrowArt& a_art, RE::TESObjectREFR* a_on, RE::BSGeometry* a_mesh, const RE::NiPoint3& a_forward,
		RE::BGSArtObject* a_artObject)
	{
		auto* tip = MakeTip(a_mesh, a_forward);
		if (!tip) {
			return false;
		}
		a_art.tip.reset(tip);
		a_art.art = a_artObject;
		a_art.on = a_on->GetFormID();
		// the engine returns a bool here (1.6.1): never treat it as a pointer
		a_art.applied = a_on->ApplyArtObject(a_artObject, -1.0f, nullptr, false, false, tip, false) != nullptr;
		return true;
	}

	// Before a save and after a load: no art of ours may be saved, or come back from a save without its node.
	void StopAllArrowArts()
	{
		StopArt(g_nocked);
		g_nockedArrow.reset();
		for (auto& [id, a] : g_flying) {
			StopArt(a);
		}
		g_flying.clear();
		const auto& arts = g_cfg.arsenalArts;
		if (arts.empty()) {
			return;
		}
		RE::ProcessLists::GetSingleton()->ForEachModelEffect([&](RE::ModelReferenceEffect* a_effect) {
			if (a_effect && std::find(arts.begin(), arts.end(), a_effect->artObject) != arts.end()) {
				a_effect->finished = true;
			}
			return RE::BSContainer::ForEachResult::kContinue;
		});
	}

	void ArsenalTick()
	{
		auto& c = g_cfg;
		auto* player = Player();
		for (auto& tip : g_staleTips) {
			if (tip && tip->parent) {
				tip->parent->DetachChild2(tip.get());
			}
		}
		g_staleTips.clear();
		if (!c.arsenalGlobal || c.arsenalArts.empty() || !player || !player->Is3DLoaded()) {
			return;
		}
		RE::BGSArtObject* want = nullptr;
		const auto element = static_cast<int>(c.arsenalGlobal->value);
		if (element >= 1 && element <= static_cast<int>(c.arsenalArts.size()) && Has(c.arsenalPerk)) {
			want = c.arsenalArts[element - 1];
		}

		// the nocked arrow
		using AS = RE::ATTACK_STATE_ENUM;
		const auto state = player->AsActorState()->GetAttackState();
		auto*      weap = player->GetEquippedObject(false);
		auto*      bow = weap ? weap->As<RE::TESObjectWEAP>() : nullptr;
		RE::BSGeometry* mesh = nullptr;
		if (want && bow && bow->IsBow() && (state == AS::kBowAttached || state == AS::kBowDrawn)) {
			mesh = NockedArrow(player);
		}
		if (g_nocked.tip && (!mesh || g_nockedArrow.get() != mesh || g_nocked.art != want)) {
			StopArt(g_nocked);
			g_nockedArrow.reset();
		}
		if (mesh && !g_nocked.tip) {
			const float h = player->GetAngleZ();
			if (StartArt(g_nocked, player, mesh, { std::sin(h), std::cos(h), 0.0f }, want)) {
				g_nockedArrow.reset(mesh);
				SKSE::log::info("Arcane Arsenal: {:08X} on nocked '{}' ({})", want->GetFormID(), mesh->name.c_str(),
					g_nocked.applied ? "applied" : "NOT applied");
			}
		}

		// arrows in flight
		std::vector<RE::FormID> seen;
		auto*                   mgr = RE::Projectile::Manager::GetSingleton();
		for (auto* list : { &mgr->unlimited, &mgr->limited, &mgr->pending }) {
			for (auto& handle : *list) {
				auto ptr = handle.get();
				auto* proj = ptr.get();
				if (!proj) {
					continue;
				}
				auto& rd = proj->GetProjectileRuntimeData();
				if (!rd.ammoSource || !rd.weaponSource || !rd.weaponSource->IsBow() || rd.shooter.get().get() != player) {
					continue;
				}
				const auto id = proj->GetFormID();
				seen.push_back(id);
				auto it = g_flying.find(id);
				if (it != g_flying.end()) {
					if (!it->second.done && !rd.impacts.empty()) {
						StopArt(it->second);
						it->second.done = true;
					}
					continue;
				}
				if (!want || !rd.impacts.empty() || rd.livingTime > 0.5f) {
					g_flying[id].done = true;   // shot without an element, or already old: leave it be
					continue;
				}
				auto* root = proj->Get3D();
				auto* flightMesh = root ? ArrowMesh(root) : nullptr;
				if (!flightMesh) {
					continue;   // its model may still be loading: next tick
				}
				auto fwd = rd.linearVelocity.SqrLength() > 1.0f ? rd.linearVelocity : rd.velocity;
				ArrowArt a;
				if (StartArt(a, proj, flightMesh, fwd, want)) {
					SKSE::log::info("Arcane Arsenal: {:08X} on arrow {:08X} '{}' ({})", want->GetFormID(), id,
						flightMesh->name.c_str(), a.applied ? "applied" : "NOT applied");
					g_flying[id] = std::move(a);
				}
			}
		}
		for (auto it = g_flying.begin(); it != g_flying.end();) {
			if (std::find(seen.begin(), seen.end(), it->first) == seen.end()) {
				StopArt(it->second);
				it = g_flying.erase(it);
			} else {
				++it;
			}
		}
	}

	// ---- Orbit Ward's shield (1.8.0, 2026-11-14). evLRise: Shatterveil's Orbit Ward (one whole hit negated per glass
	// ward) made a pistol caster "literally immune to damage while reloading"; the curator: "only block 1 or 2 hits and
	// only mitigate some of the damage not block it all". The talent's script now casts Prophecy's own shield spell, and
	// this detour on the engine's hit processing (ID 38586: every weapon, arrow and claw hit, before damage is dealt)
	// takes wardFraction off each of the next wardHits hits on the player while that effect is on, then dispels it. The
	// charges are reset by the effect's apply event. Detours, so a plugin already at the entry stays chained.
	int g_wardCharges = 0;
	using ProcessHit_t = void (*)(RE::Actor*, RE::HitData&);
	ProcessHit_t g_processHit = nullptr;

	void WardDispel()
	{
		auto* player = Player();
		auto* list = player ? player->AsMagicTarget()->GetActiveEffectList() : nullptr;
		if (!list) {
			return;
		}
		for (auto* ae : *list) {
			if (ae && ae->GetBaseObject() == g_cfg.wardEffect && !ae->flags.any(RE::ActiveEffect::Flag::kDispelled)) {
				ae->Dispel(false);
			}
		}
	}

	// 1.45.0 (curator 2026-12-26: "No damage"): a blow, arrow or spell of one ally of the player's on another takes no Health.
	// The player's own hits on allies are the game's business
	bool IsAlly(RE::Actor* a_player, RE::Actor* a_actor);
	bool AllyOnAlly(RE::Actor* a_by, RE::Actor* a_target)
	{
		auto* player = Player();
		return g_cfg.allyNoDamage && a_by && a_target && a_by != a_target && player && IsAlly(player, a_by) && IsAlly(player, a_target);
	}

	void AllyHitLog(RE::Actor* a_by, RE::Actor* a_target, float a_damage, const char* a_with)
	{
		static std::mutex        lock;
		static Clock::time_point last{};
		const auto               now = Clock::now();
		std::scoped_lock         l{ lock };
		if (Seconds(now - last) >= 1.0) {
			last = now;
			SKSE::log::info("allies: '{}' hit '{}' with {}: {:.1f} -> 0", a_by->GetName(), a_target->GetName(), a_with, a_damage);
		}
	}

	void ProcessHitHook(RE::Actor* a_target, RE::HitData& a_data)
	{
		if (a_target && a_data.totalDamage > 0.0f) {
			const auto by = a_data.aggressor.get();
			if (AllyOnAlly(by.get(), a_target)) {
				AllyHitLog(by.get(), a_target, a_data.totalDamage, "a blow");
				a_data.totalDamage = 0.0f;
				a_data.physicalDamage = 0.0f;
			}
		}
		if (a_target && g_cfg.reflectPerk && a_data.totalDamage > 0.0f && a_target->HasPerk(g_cfg.reflectPerk)) {
			auto* by = a_data.aggressor.get().get();
			if (by && by != a_target && !by->IsDead()) {
				// 1.20.0: the hit is dealt to its attacker instead (Irlanda's Ward of Judgement)
				const float dmg = a_data.totalDamage;
				by->AsActorValueOwner()->DamageActorValue(RE::ActorValue::kHealth, dmg);
				a_data.totalDamage = 0.0f;
				a_data.physicalDamage = 0.0f;
				static auto lastLog = std::chrono::steady_clock::now() - std::chrono::seconds(10);
				const auto  now = std::chrono::steady_clock::now();
				if (now - lastLog >= std::chrono::seconds(1)) {
					lastLog = now;
					SKSE::log::info("Reflect: '{}' hit '{}' for {:.1f}: dealt to the attacker", by->GetName(), a_target->GetName(), dmg);
				}
			}
		}
		if (a_target && g_cfg.wardEffect && g_wardCharges > 0 && a_target == Player() && a_data.totalDamage > 0.0f &&
			a_target->AsMagicTarget()->HasMagicEffect(g_cfg.wardEffect)) {
			const float before = a_data.totalDamage;
			a_data.totalDamage *= 1.0f - g_cfg.wardFraction;
			a_data.physicalDamage *= 1.0f - g_cfg.wardFraction;
			--g_wardCharges;
			auto* by = a_data.aggressor.get().get();
			SKSE::log::info("Orbit Ward: hit from {:08X} '{}' {:.1f} -> {:.1f}, {} charge(s) left", by ? by->GetFormID() : 0,
				by ? by->GetName() : "?", before, a_data.totalDamage, g_wardCharges);
			if (g_wardCharges == 0) {
				SKSE::GetTaskInterface()->AddTask([] { WardDispel(); });
			}
		}
		// 1.39.0 (curator 2026-12-11: "the bladestaff still deals melee damage while casting during combos. stop it from
		// dealing damage unless it's in F4 Neutral stance or sprint power attack"): an attuned Arcane Bladestaff's weapon hit
		// deals nothing; the staff hits as a weapon only unattuned (stance 4 = attunement 0) or in a sprint power attack
		if (a_target && g_cfg.bladestaffKeyword && g_cfg.bladestaffGlobal && a_data.totalDamage > 0.0f && a_data.weapon &&
			a_data.weapon->HasKeyword(g_cfg.bladestaffKeyword) && g_cfg.bladestaffGlobal->value > 0.0f) {
			auto* by = a_data.aggressor.get().get();
			if (by && by == Player()) {
				const auto now = Clock::now();
				const bool power = a_data.flags.any(RE::HitData::Flag::kPowerAttack);
				const bool recent = Seconds(now - g_paAt) <= kPaWindow;
				const bool sprintPower = power && recent && (g_paDirection == "sprint" || (g_paDirection == "forward" && Seconds(g_paAt - g_lastSprint) <= g_cfg.sprintGrace));
				if (!sprintPower) {
					const float before = a_data.totalDamage;
					a_data.totalDamage = 0.0f;
					a_data.physicalDamage = 0.0f;
					static Clock::time_point lastLog{};
					if (Seconds(now - lastLog) >= 1.0) {
						lastLog = now;
						SKSE::log::info("Bladestaff hit on '{}': {:.1f} -> 0 (attunement {:.0f}, {}{})", a_target->GetName(), before, g_cfg.bladestaffGlobal->value,
							power ? "power attack " : "light attack", power ? fmt::format("'{}' {:.1f} s ago", g_paDirection, Seconds(now - g_paAt)) : std::string());
					}
				} else {
					SKSE::log::info("Bladestaff hit on '{}': {:.1f} kept (sprint power attack)", a_target->GetName(), a_data.totalDamage);
				}
			}
		}
		g_processHit(a_target, a_data);
	}

	// 1.22.0: the player's NotifyAnimationGraph (IAnimationGraphManagerHolder vfunc 1, PlayerCharacter vtable [3]): TK Dodge
	// RE starts a dodge by sending TKDodge<Dir> to the graph (no clip annotation marks it; the list's roll dodges are
	// Dynamic Dodge's clips). With the Arcane Bladestaff drawn in the right hand and an attunement set, Shatter Step is
	// cast on the player as the dodge starts. Never blocks the event.
	void BladestaffShatterLook(const char* a_why);
	inline std::optional<Clock::time_point> g_mistAt;
	inline RE::NiPoint3 g_mistFrom;
	inline RE::TESBoundObject* g_mistTrail{ nullptr };
	inline float g_mistScale{ 0.5f };
	struct MistRef { RE::NiPointer<RE::TESObjectREFR> ref; Clock::time_point until; };
	inline std::vector<MistRef> g_mists;

	// 1.24.0: a key press + release handed to every input sink (Shatterveil's dash key); the sinks see a keyboard key
	void PressKey(std::uint32_t a_scanCode)
	{
		auto* mgr = RE::BSInputDeviceManager::GetSingleton();
		if (!mgr) {
			return;
		}
		for (float value : { 1.0f, 0.0f }) {
			auto* ev = RE::ButtonEvent::Create(RE::INPUT_DEVICE::kKeyboard, "", a_scanCode, value, value > 0.0f ? 0.0f : 0.05f);
			RE::InputEvent* list = ev;
			mgr->SendEvent(&list);
			delete ev;
		}
	}

	// 1.30.1 diagnostics for the Storm casts that "stop working" (curator's recording 2026-12-11 09:01): the DLL logged a cast
	// each time while the player's Magicka never moved for 10 s; counts the projectiles the player owns before / after a cast
	int PlayerProjectiles()
	{
		auto* mgr = RE::Projectile::Manager::GetSingleton();
		auto* player = Player();
		if (!mgr || !player) {
			return -1;
		}
		int n = 0;
		for (auto* arr : { &mgr->unlimited, &mgr->limited, &mgr->pending }) {
			for (auto& h : *arr) {
				auto p = h.get();
				if (p && p->GetProjectileRuntimeData().shooter.get().get() == player) {
					++n;
				}
			}
		}
		return n;
	}

	// 1.30.0 (curator 2026-12-11: "make it so I can use the staff dodge while sprinting"): TK Dodge RE takes no dodge from a
	// sprint (the list runs it with a separate dodge key). With the attuned staff in hand, the dodge key's press while
	// sprinting ends the sprint and, on the next frame, sends TKDodgeForward to the graph itself (through the hook above, so
	// the veil and the hidden staff follow); TK's own Stamina cost is charged. Keys from TK's ini, read at data load
	inline int g_tkDodgeKey{ -1 };
	inline float g_tkDodgeStamina{ 0.0f };
	inline std::optional<Clock::time_point> g_sprintDodgeAt;
	void ReadTkDodgeIni()
	{
		std::ifstream in{ "Data/SKSE/Plugins/TK Dodge RE.ini" };
		std::string line;
		while (std::getline(in, line)) {
			auto eq = line.find('=');
			if (eq == std::string::npos || line.empty() || line[0] == ';') {
				continue;
			}
			auto key = line.substr(0, eq);
			auto val = line.substr(eq + 1);
			auto trim = [](std::string& s) { s.erase(0, s.find_first_not_of(" \t")); s.erase(s.find_last_not_of(" \t\r") + 1); };
			trim(key); trim(val);
			try {
				if (_stricmp(key.c_str(), "DodgeHotkey") == 0) {
					g_tkDodgeKey = std::stoi(val);
				} else if (_stricmp(key.c_str(), "DodgeStamina") == 0) {
					g_tkDodgeStamina = std::stof(val);
				}
			} catch (...) {}
		}
		SKSE::log::info("Bladestaff sprint dodge: TK Dodge RE hotkey {} (Stamina {}), {}", g_tkDodgeKey, g_tkDodgeStamina,
			g_cfg.bladestaffSprintDodge && g_tkDodgeKey > 0 ? "on" : "off");
	}

	class InputSink : public RE::BSTEventSink<RE::InputEvent*>
	{
	public:
		static InputSink* Get() { static InputSink s; return &s; }
		RE::BSEventNotifyControl ProcessEvent(RE::InputEvent* const* a_event, RE::BSTEventSource<RE::InputEvent*>*) override
		{
			if (a_event && g_cfg.orbSpell) {   // 1.56.0 (curator 2026-12-31: the orb is a worn item that puts a hidden spell in the left hand; its cast picks the payload)
				if (auto* ue = RE::UserEvents::GetSingleton()) {
					for (auto* e = *a_event; e; e = e->next) {
						auto* btn = e->AsButtonEvent();
						if (!btn) {
							continue;
						}
						const bool isLeft = btn->GetUserEvent() == ue->leftAttack, isRight = btn->GetUserEvent() == ue->rightAttack;
						if (!isLeft && !isRight) {
							continue;
						}
						if (btn->IsDown()) {
							(isLeft ? g_leftCastPressedAt : g_rightCastPressedAt) = Clock::now();
							continue;
						}
						// 1.57.0 (curator 2026-12-31: a tap fires the Spear at once; a hold charges and the direction picks the spell at the fire): the RELEASE (value 0 after a hold) of the hand that holds the orb spell, while that hand's caster is mid-cast
						if (btn->IsPressed() || btn->HeldDuration() <= 0.0f) {
							continue;
						}
						auto* player = Player();
						if (!player || !player->Is3DLoaded() || RE::UI::GetSingleton()->GameIsPaused() || g_cfg.orbCasts.empty()) {
							continue;
						}
						const bool left = player->GetEquippedObject(true) == g_cfg.orbSpell;
						if ((left && !isLeft) || (!left && (player->GetEquippedObject(false) != g_cfg.orbSpell || !isRight))) {
							continue;
						}
						auto* caster = player->GetMagicCaster(left ? RE::MagicSystem::CastingSource::kLeftHand : RE::MagicSystem::CastingSource::kRightHand);
						// 1.60.0 (curator 2026-12-31: a tap fires the Spear whatever the caster's state): a quick tap released before the engine had even
						// started the charge left the caster in state 0 and was skipped here, so the Spear waited for the bar; only the null check and
						// the "another spell is in this hand" check remain
						g_orbTellTag.clear();
						if (!caster || (caster->currentSpell && caster->currentSpell != g_cfg.orbSpell)) {
							continue;
						}
						const auto now = Clock::now();
						const float held = btn->HeldDuration();
						// 1.66.0 (curator 2026-12-31: "keep spear as the left click light tap"; "make cursed bond be the charged spell"); 1.67.0: "Spectral step ...
						// something you can trigger by sprinting and tapping left hand attack while holding the orb, like it was before"
						const bool sprint = player->AsActorState()->IsSprinting() || Seconds(now - g_lastSprint) <= g_cfg.sprintGrace;
						if (sprint || held < g_cfg.orbHoldSeconds) {
							const std::string tag = sprint ? "$SpectralStep" : "$Spear";
							if (!sprint && Seconds(now - g_orbSpearAt) < g_cfg.orbSpearCooldown) {   // 1.63.0 (curator 2026-12-31: no spamming the Spear every tap)
								SKSE::log::info("Orb: tap ignored, the Spear is cooling ({:.2f} of {:.1f} s)", Seconds(now - g_orbSpearAt), g_cfg.orbSpearCooldown);
								g_orbGameCastIgnoreUntil = now + std::chrono::milliseconds(2500);
								g_orbHeldAt = {};
								continue;
							}
							if (!sprint) { g_orbSpearAt = now; g_orbLeeched = 0.0f; for (auto& [id, b] : g_orbBound) { if (auto* a = RE::TESForm::LookupByID<RE::Actor>(id)) b.lastHealth = a->AsActorValueOwner()->GetActorValue(RE::ActorValue::kHealth); } }
							SKSE::log::info("Orb: {} {:.2f} s from the {} hand -> {} (the game's own cast that follows is ignored)", sprint ? "sprint release" : "tap", held, left ? "left" : "right", tag);
							g_orbGameCastIgnoreUntil = now + std::chrono::milliseconds(2500);
							g_orbHeldAt = {};
							SKSE::GetTaskInterface()->AddTask([tag, left] { if (tag == "$Spear") OrbBlastWatch(Player()); CastOrbTag(Player(), tag, left); });   // 1.72.0: the Witch Bolt snapshot first
						} else {
							float x = 0.0f, y = 0.0f;
							g_orbHeldDirection = OrbDirectionNow(x, y);
							g_orbHeldAt = now;
							SKSE::log::info("Orb: hold {:.2f} s released, input ({:.2f}, {:.2f}) -> {}; waiting for the cast (caster state {}, spell {})", held, x, y, g_orbHeldDirection,
								static_cast<int>(caster->state.get()), caster->currentSpell ? caster->currentSpell->GetName() : "(none)");   // 1.65.4 diagnostic
							if (caster->state.get() == RE::MagicCaster::State::kNone) {   // 1.65.4 (17:05 log: after the first Wave no hold ever charged): what the graph believes
								bool cl = false, cr = false, cd = false, wl = false, wr = false;
								player->GetGraphVariableBool("IsCastingLeft", cl); player->GetGraphVariableBool("IsCastingRight", cr); player->GetGraphVariableBool("IsCastingDual", cd);
								player->GetGraphVariableBool("bWantCastLeft", wl); player->GetGraphVariableBool("bWantCastRight", wr);
								SKSE::log::info("Orb: the hand never charged during that hold: graph IsCastingLeft {} IsCastingRight {} IsCastingDual {} bWantCastLeft {} bWantCastRight {}", cl, cr, cd, wl, wr);
							}
						}
					}
				}
			}
			if (!a_event || !g_cfg.bladestaffSprintDodge || g_tkDodgeKey <= 0 || !g_cfg.bladestaffKeyword) {
				return RE::BSEventNotifyControl::kContinue;
			}
			for (auto* e = *a_event; e; e = e->next) {
				auto* btn = e->AsButtonEvent();
				if (!btn || !btn->IsDown() || btn->GetDevice() != RE::INPUT_DEVICE::kKeyboard || static_cast<int>(btn->GetIDCode()) != g_tkDodgeKey) {
					continue;
				}
				auto* player = Player();
				if (!player || !player->Is3DLoaded() || RE::UI::GetSingleton()->GameIsPaused() || !player->AsActorState()->IsSprinting() ||
					(g_cfg.bladestaffDodgePerk && !player->HasPerk(g_cfg.bladestaffDodgePerk))) {   // 1.35.0: the Shatter Step talent
					continue;
				}
				auto* weap = player->GetEquippedObject(false);
				auto* kwf = weap ? weap->As<RE::BGSKeywordForm>() : nullptr;
				const float att = g_cfg.bladestaffGlobal ? g_cfg.bladestaffGlobal->value : 1.0f;
				if (!kwf || !kwf->HasKeyword(g_cfg.bladestaffKeyword) || att < 0.5f) {
					continue;
				}
				if (g_tkDodgeStamina > 0.0f && player->AsActorValueOwner()->GetActorValue(RE::ActorValue::kStamina) < g_tkDodgeStamina) {
					SKSE::log::info("Bladestaff sprint dodge: refused, Stamina below {}", g_tkDodgeStamina);
					continue;
				}
				player->AsActorState()->actorState1.sprinting = 0;
				player->NotifyAnimationGraph("SprintStop");
				g_sprintDodgeAt = Clock::now();
				SKSE::log::info("Bladestaff sprint dodge: dodge key {} while sprinting, sprint ended, roll next frame", g_tkDodgeKey);
			}
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	void SprintDodgeTick(RE::PlayerCharacter* a_player)
	{
		if (!g_sprintDodgeAt) {
			return;
		}
		if (Seconds(Clock::now() - *g_sprintDodgeAt) > 1.0) {   // a frame that never came: drop it
			g_sprintDodgeAt.reset();
			return;
		}
		g_sprintDodgeAt.reset();
		const bool ok = a_player->NotifyAnimationGraph("TKDodgeForward");
		if (ok && g_tkDodgeStamina > 0.0f) {
			a_player->AsActorValueOwner()->DamageActorValue(RE::ActorValue::kStamina, g_tkDodgeStamina);
		}
		SKSE::log::info("Bladestaff sprint dodge: TKDodgeForward {}", ok ? "sent" : "refused by the graph");
	}

	// 1.26.0: the stance in force picks the attunement while the keyworded staff is in the right hand (F4 = no stance perk)
	inline int g_lastStance{ -1 };
	void StanceAttuneTick(RE::PlayerCharacter* a_player)
	{
		const auto& c = g_cfg;
		if (c.bladestaffStancePerks.empty() || !c.bladestaffGlobal || !c.bladestaffKeyword) {
			return;
		}
		auto* weap = a_player->GetEquippedObject(false);
		auto* kwf = weap ? weap->As<RE::BGSKeywordForm>() : nullptr;
		if (!kwf || !kwf->HasKeyword(c.bladestaffKeyword)) {
			g_lastStance = -1;   // re-applied at the next equip
			return;
		}
		int stance = c.bladestaffStanceNone;
		for (const auto& [perk, el] : c.bladestaffStancePerks) {
			if (a_player->HasPerk(perk)) {
				stance = el;
				break;
			}
		}
		if (stance == g_lastStance) {
			return;
		}
		g_lastStance = stance;
		auto it = c.bladestaffAttunePerks.find(stance);
		const bool learned = it != c.bladestaffAttunePerks.end() && it->second && a_player->HasPerk(it->second);
		if (stance == 0) {   // 1.27.1 (curator 2026-12-11): no stance perk (F4) = plain melee, the staff carries no element
			c.bladestaffGlobal->value = 0.0f;
			SKSE::log::info("Bladestaff stance -> no attunement (melee)");
			return;
		}
		if (learned) {
			c.bladestaffGlobal->value = static_cast<float>(stance);
		}
		SKSE::log::info("Bladestaff stance -> attunement {}: {}", stance, learned ? "set" : "not learned, kept");
	}

	// 1.24.0: low mist on the ground from where the dodge began to where the player stands now (the dash has landed)
	void MistTick()
	{
		const auto now = Clock::now();
		for (auto it = g_mists.begin(); it != g_mists.end();) {
			if (now >= it->until) {
				if (it->ref) {
					it->ref->Disable();
					it->ref->SetDelete(true);
				}
				it = g_mists.erase(it);
			} else {
				++it;
			}
		}
		if (!g_mistAt || now < *g_mistAt) {
			return;
		}
		g_mistAt.reset();
		auto* player = Player();
		const auto& c = g_cfg;
		if (!player || !g_mistTrail || c.bladestaffMistCount < 1) {
			return;
		}
		const auto to = player->GetPosition();
		auto* cell = player->GetParentCell();
		auto* world = cell ? cell->GetbhkWorld() : nullptr;
		int placed = 0;
		const float dx = to.x - g_mistFrom.x, dy = to.y - g_mistFrom.y;
		const float len = std::sqrt(dx * dx + dy * dy);
		const int count = std::clamp(static_cast<int>(std::lround(len / std::max(c.bladestaffTrailSpacing, 1.0f))), 2, std::max(2, c.bladestaffMistCount));
		const float yaw = std::atan2(dx, dy);   // 1.25.2: the segment faces along the roll (the first guess, X along it, laid them across it)
		for (int i = 0; i < count; ++i) {
			const float f = (i + 0.5f) / count;
			RE::NiPoint3 p{ g_mistFrom.x + (to.x - g_mistFrom.x) * f, g_mistFrom.y + (to.y - g_mistFrom.y) * f, g_mistFrom.z + (to.z - g_mistFrom.z) * f };
			if (world) {
				const float gz = AimNatives::GroundZ(world, p.x, p.y, p.z + 100.0f, p.z - 300.0f);
				if (gz > -1.0e8f) {
					p.z = gz;
				}
			}
			auto ref = player->PlaceObjectAtMe(g_mistTrail, false);
			if (!ref) {
				continue;
			}
			ref->SetPosition(p);
			ref->SetAngle(RE::NiPoint3{ 0.0f, 0.0f, yaw });
			ref->SetScale(g_mistScale);
			g_mists.push_back({ ref, now + std::chrono::milliseconds(static_cast<int>(c.bladestaffMistSeconds * 1000.0f)) });
			++placed;
		}
		SKSE::log::info("Bladestaff dodge: {} x {} laid over {:.0f} units, yaw {:.2f}", placed, g_mistTrail->GetName(), len, yaw);
	}
	inline std::optional<Clock::time_point> g_veilAt;     // 1.23.0: when Shatter Step's veil is due
	inline std::optional<Clock::time_point> g_reformAt;   // 1.23.1: when the re-forming shatter is due
	inline std::optional<Clock::time_point> g_veilEndAt;  // 1.34.0: when the veil is dispelled
	inline std::unordered_map<std::string, Clock::time_point> g_recentPayloads;   // 1.50.0: when each PIE payload last fired (unlessRecent)
	// 1.55.0 (curator 2026-12-31: the orb is a staff-class focus; its staff cast picks the payload): when each hand's cast button went down
	// (the game sends the graph BeginCastLeft / BeginCastRight), and when the orb's staff cast last fired (double-fire guard)
	inline Clock::time_point g_beginCastLeft{}, g_beginCastRight{}, g_orbStaffCastAt{};
	inline std::optional<Clock::time_point> g_staffHiddenUntil;   // 1.27.0: the staff's 3D is culled until then (the orb stayed visible through the veil)
	inline bool g_staffCulled{ false };

	// 1.46.0 (curator 2026-12-26: "I don't see any throw animation", "it needs to be done even with a weapon in hand"): a
	// lesser power plays the shout, whose wind-up is cut off when the key is let go and whose arms are half-blended with
	// the run. With one of the thrown gadgets as the power, its shoutStart is kept from the graph and the power is cast
	// here (its only effect is the battery gate, ZP_GadgetGateEffect, which plays the throw and deploys). True = taken.
	inline std::optional<Clock::time_point> g_throwAt;
	bool ThrowInstead()
	{
		auto* player = Player();
		auto* form = player ? player->GetActorRuntimeData().selectedPower : nullptr;
		auto* power = form ? form->As<RE::SpellItem>() : nullptr;
		if (!power || std::find(g_cfg.throwPowers.begin(), g_cfg.throwPowers.end(), power) == g_cfg.throwPowers.end()) {
			return false;
		}
		if (player->IsInKillMove() || player->IsBleedingOut() || player->IsInRagdollState()) {
			return false;
		}
		const auto now = Clock::now();
		if (g_throwAt && now - *g_throwAt < std::chrono::milliseconds(400)) {
			return true;        // the same press again
		}
		g_throwAt = now;
		SKSE::log::info("throw: {} pressed, cast without the shout", power->GetName());
		SKSE::GetTaskInterface()->AddTask([power]() {
			auto* p = Player();
			auto* caster = p ? p->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant) : nullptr;
			if (caster) {
				caster->CastSpellImmediate(power, false, p, 1.0f, false, 0.0f, p);
			}
		});
		return true;
	}

	struct PlayerNotifyAnimationGraph
	{
		static bool thunk(RE::IAnimationGraphManagerHolder* a_this, const RE::BSFixedString& a_eventName)
		{
			const auto& c = g_cfg;
			if (a_eventName.c_str()) {   // 1.55.0 (curator 2026-12-31: the orb is a staff-class focus; its staff cast picks the payload)
				if (_stricmp(a_eventName.c_str(), "BeginCastLeft") == 0) g_beginCastLeft = Clock::now();
				else if (_stricmp(a_eventName.c_str(), "BeginCastRight") == 0) g_beginCastRight = Clock::now();
			}
			if (!c.throwPowers.empty() && a_eventName.c_str() && _stricmp(a_eventName.c_str(), "shoutStart") == 0 && ThrowInstead()) {
				return false;   // as when the graph refuses a shout: nothing has started
			}
			// 1.31.0: the moveset's reach is the highest stage talent held. The clips set MCO_nextattack / MCO_nextpowerattack
			// (Payload Interpreter @SGVI) and the graph reads them as the attack starts; past the stage they become 1 here,
			// before the graph sees the event: the attunement alone loops attack 1 and power attack 1
			if (!c.bladestaffStages.empty() && c.bladestaffKeyword && c.bladestaffGlobal && a_eventName.c_str()) {
				const bool light = _strnicmp(a_eventName.c_str(), "attackStart", 11) == 0;
				const bool power = !light && _strnicmp(a_eventName.c_str(), "attackPowerStart", 16) == 0;
				if (light || power) {
					auto* player = Player();
					auto* weap = player ? player->GetEquippedObject(false) : nullptr;
					auto* kwf = weap ? weap->As<RE::BGSKeywordForm>() : nullptr;
					auto stages = c.bladestaffStages.find(static_cast<int>(c.bladestaffGlobal->value + 0.5f));
					if (kwf && kwf->HasKeyword(c.bladestaffKeyword) && stages != c.bladestaffStages.end()) {
						const Config::BladestaffStage* reach = nullptr;
						for (const auto& st : stages->second) {
							if (st.perk && player->HasPerk(st.perk)) {
								reach = &st;
							}
						}
						int next = 0;
						if (reach && light && player->GetGraphVariableInt("MCO_nextattack", next) && next > reach->lights) {
							player->SetGraphVariableInt("MCO_nextattack", 1);
							SKSE::log::info("Bladestaff moveset: light attack {} past stage {} (reach {}), attack 1 plays", next, reach->perk->GetName(), reach->lights);
						} else if (reach && power && player->GetGraphVariableInt("MCO_nextpowerattack", next) && !reach->powers.contains(next)) {
							player->SetGraphVariableInt("MCO_nextpowerattack", 1);
							SKSE::log::info("Bladestaff moveset: power attack {} outside stage {}, power attack 1 plays", next, reach->perk->GetName());
						}
					}
				}
			}
			if (c.bladestaffDodge && c.bladestaffKeyword && a_eventName.c_str()) {
				const std::string_view name{ a_eventName.c_str() };
				bool hit = false;
				for (const auto& pfx : c.bladestaffDodgeEvents) {
					if (name.size() >= pfx.size() && _strnicmp(name.data(), pfx.c_str(), pfx.size()) == 0) {
						hit = true;
						break;
					}
				}
				if (hit) {
					auto* player = Player();
					auto* weap = player ? player->GetEquippedObject(false) : nullptr;
					auto* kwf = weap ? weap->As<RE::BGSKeywordForm>() : nullptr;
					const bool hasKw = kwf && kwf->HasKeyword(c.bladestaffKeyword) && (!c.bladestaffDodgePerk || player->HasPerk(c.bladestaffDodgePerk));   // 1.35.0: the talent
					const bool drawn = player && player->IsWeaponDrawn();
					const float att = c.bladestaffGlobal ? c.bladestaffGlobal->value : -1.0f;
					SKSE::log::info("Bladestaff dodge: {} right hand {} ({:08X}) keyword {} drawn {} attunement {}", name,
						weap ? weap->GetName() : "(none)", weap ? weap->GetFormID() : 0, hasKw, drawn, att);
					if (player && hasKw && (!c.bladestaffGlobal || att > 0.5f) && c.bladestaffDashKey) {
						// 1.24.0: the staff's dodge IS Shatterveil's dash dodge (shatter, vanish, glass comet, re-form, untouchable):
						// the TK dodge is dropped (TK charges Stamina only on the roll it gets back, as MusketHandling found) and
						// Shatterveil's dash key is pressed for the player; the ground mist follows once the dash has landed
						g_mistFrom = player->GetPosition();
						g_mistAt = Clock::now() + std::chrono::milliseconds(static_cast<int>(c.bladestaffMistDelay * 1000.0f));
						PressKey(c.bladestaffDashKey);
						SKSE::log::info("Bladestaff dodge: {} dropped, Shatterveil dash key {} pressed", name, c.bladestaffDashKey);
						return false;
					}
					auto elIt = c.bladestaffElements.find(static_cast<int>(att + 0.5f));
					if (player && hasKw && elIt != c.bladestaffElements.end()) {
						// 1.25.0: the roll runs as it is; the player is veiled under the element's cloak, its trail follows
						const auto& el = elIt->second;
						if (c.bladestaffVeil) {
							player->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant)
								->CastSpellImmediate(c.bladestaffVeil, false, player, 1.0f, false, 0.0f, player);
							if (c.bladestaffVeilSeconds > 0.0f) {   // 1.34.1: this path never armed the dispel (1.34.0 only armed it in VeilTick)
								g_veilEndAt = Clock::now() + std::chrono::milliseconds(static_cast<int>(c.bladestaffVeilSeconds * 1000.0f));
							}
						}
						if (el.cloak) {
							player->ApplyEffectShader(el.cloak, c.bladestaffCloakSeconds);
						}
						if (el.cloakArt) {
							player->ApplyArtObject(el.cloakArt, c.bladestaffCloakSeconds);
						}
						if (c.bladestaffHideStaffSeconds > 0.0f) {
							g_staffHiddenUntil = Clock::now() + std::chrono::milliseconds(static_cast<int>(c.bladestaffHideStaffSeconds * 1000.0f));
						}
						g_mistFrom = player->GetPosition();
						g_mistTrail = el.trail;
						g_mistScale = el.scale;
						g_mistAt = Clock::now() + std::chrono::milliseconds(static_cast<int>(c.bladestaffMistDelay * 1000.0f));
						SKSE::log::info("Bladestaff dodge: {} with element {}: veil {}, cloak {}, trail {}", name, elIt->first, c.bladestaffVeil != nullptr,
							el.cloak ? el.cloak->GetFormEditorID() : "(none)", el.trail ? el.trail->GetName() : "(none)");
						return func(a_this, a_eventName);
					}
					if (player && hasKw && (!c.bladestaffGlobal || att > 0.5f)) {   // 1.22.1: drawn or not (TK Dodge dodges sheathed too)
						player->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant)
							->CastSpellImmediate(c.bladestaffDodge, false, player, 1.0f, false, 0.0f, player);
						if (c.bladestaffVeil) {   // 1.23.0: the vanishing follows the shatter, so the shards are seen
							g_veilAt = Clock::now() + std::chrono::milliseconds(static_cast<int>(c.bladestaffVeilDelay * 1000.0f));
						}
						g_reformAt = Clock::now() + std::chrono::milliseconds(static_cast<int>(c.bladestaffReformDelay * 1000.0f));
						BladestaffShatterLook("press");
						SKSE::log::info("Bladestaff dodge: Shatter Step cast, veil in {:.2f} s, re-form in {:.2f} s", c.bladestaffVeilDelay, c.bladestaffReformDelay);
					}
				}
			}
			return func(a_this, a_eventName);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	// 1.23.2: Shatterveil's shatter (glass shards) and glass-body shaders on the player, by the DLL (a magic effect's hit
	// shader is stripped at load by Glow Be Gone Redone's RemoveActorFX)
	void BladestaffShatterLook(const char* a_why)
	{
		auto* player = Player();
		if (!player) {
			return;
		}
		for (auto* s : { &g_cfg.bladestaffShatterShader, &g_cfg.bladestaffGlassShader }) {
			if (s->shader) {
				player->ApplyEffectShader(s->shader, s->duration);
			}
		}
		SKSE::log::info("Bladestaff dodge: shaders laid ({}): shatter {} glass {}", a_why, g_cfg.bladestaffShatterShader.shader != nullptr,
			g_cfg.bladestaffGlassShader.shader != nullptr);
	}

	// 1.23.0: Shatter Step's invisibility, cast veilDelay after the shatter shader went on (both at once hid the shards)
	void VeilTick()
	{
		if (!g_veilAt || Clock::now() < *g_veilAt) {
			return;
		}
		g_veilAt.reset();
		auto* player = Player();
		if (player && g_cfg.bladestaffVeil) {
			player->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant)
				->CastSpellImmediate(g_cfg.bladestaffVeil, false, player, 1.0f, false, 0.0f, player);
			if (g_cfg.bladestaffVeilSeconds > 0.0f) {
				g_veilEndAt = Clock::now() + std::chrono::milliseconds(static_cast<int>(g_cfg.bladestaffVeilSeconds * 1000.0f));
			}
			SKSE::log::info("Bladestaff dodge: veil cast");
		}
	}

	// 1.34.0: the veil's record lasts a whole second (an Effect's Duration is an integer); dispelled after veilSeconds so
	// the body is back as the roll ends (curator 2026-12-11: invisible about a second too long)
	void VeilEndTick()
	{
		if (!g_veilEndAt || Clock::now() < *g_veilEndAt) {
			return;
		}
		g_veilEndAt.reset();
		auto* player = Player();
		if (player && g_cfg.bladestaffVeil) {
			auto handle = player->GetHandle();
			const bool gone = player->AsMagicTarget()->DispelEffect(g_cfg.bladestaffVeil, handle);
			SKSE::log::info("Bladestaff dodge: veil dispelled after {:.2f} s ({})", g_cfg.bladestaffVeilSeconds, gone ? "found" : "not active");
		}
	}

	// 1.23.1: the body re-forms: Shatter Step again as the veil runs out
	void ReformTick()
	{
		if (!g_reformAt || Clock::now() < *g_reformAt) {
			return;
		}
		g_reformAt.reset();
		auto* player = Player();
		if (player && g_cfg.bladestaffDodge) {
			player->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant)
				->CastSpellImmediate(g_cfg.bladestaffDodge, false, player, 1.0f, false, 0.0f, player);
			BladestaffShatterLook("re-form");
			SKSE::log::info("Bladestaff dodge: re-form shatter cast");
		}
	}

	// 1.23.0: the keyworded staff's 3D (the biped's two-hand / staff / one-hand weapon clone) and where it should hang:
	// WEAPON while the weapon state is drawing / drawn, its mesh's Prn node (WeaponBack if none) otherwise. On Pretty's
	// Staff of Ice Spikes mesh (Prn WeaponStaff on a two-handed record) the engine never moved it at weaponDraw: the
	// player swung with empty hands (traced 2026-12-10, parent WeaponStaff through every swing at weapon state 3).
	RE::NiAVObject* BladestaffObject(RE::PlayerCharacter* a_player, bool a_firstPerson)
	{
		auto* weap = a_player ? a_player->GetEquippedObject(false) : nullptr;
		auto* kwf = weap ? weap->As<RE::BGSKeywordForm>() : nullptr;
		if (!kwf || !g_cfg.bladestaffKeyword || !kwf->HasKeyword(g_cfg.bladestaffKeyword)) {
			return nullptr;
		}
		auto biped = a_player->GetBiped(a_firstPerson);
		if (!biped) {
			return nullptr;
		}
		for (auto slot : { RE::BIPED_OBJECT::kTwoHandMelee, RE::BIPED_OBJECT::kStaff, RE::BIPED_OBJECT::kOneHandSword,
				 RE::BIPED_OBJECT::kOneHandAxe, RE::BIPED_OBJECT::kOneHandMace, RE::BIPED_OBJECT::kOneHandDagger }) {
			auto& o = biped->objects[slot];
			if (o.partClone && o.item == weap) {
				return o.partClone.get();
			}
		}
		return nullptr;
	}

	// 1.32.0: the staff's cast effectiveness from the player's Elementalism (Destruction): the first step whose ceiling the
	// skill does not pass, the last step above all of them; 1 with no steps
	float BladestaffEffectiveness(RE::PlayerCharacter* a_player, float& a_skill, float a_power = 0.0f)   // 1.49.0: a_power > 0 overrides the curve's power
	{
		a_skill = a_player->AsActorValueOwner()->GetActorValue(RE::ActorValue::kDestruction);
		if (!g_cfg.bladestaffScale.empty() && a_power <= 0.0f) {
			for (const auto& [upTo, eff] : g_cfg.bladestaffScale) {
				if (a_skill <= upTo) {
					return eff;
				}
			}
			return g_cfg.bladestaffScale.back().second;
		}
		// 1.33.0: a straight line from min at 'from' to max at 'to' (curator: "a smooth curve")
		const auto& c = g_cfg;
		const float span = c.bladestaffScaleTo - c.bladestaffScaleFrom;
		float f = span > 0.0f ? std::clamp((a_skill - c.bladestaffScaleFrom) / span, 0.0f, 1.0f) : 1.0f;
		const float power = a_power > 0.0f ? a_power : c.bladestaffScalePower;
		if (power > 0.0f && power != 1.0f) {
			f = std::pow(f, power);
		}
		return c.bladestaffScaleMin + (c.bladestaffScaleMax - c.bladestaffScaleMin) * f;
	}

	// 1.51.0: one resolver for every scaled spell: the wand's steps for a wand spell (when the wand json has them), else the
	// spell's own curve power (1.49.0), else the staff's curve
	float EffectivenessFor(RE::PlayerCharacter* a_player, const RE::MagicItem* a_spell, float& a_skill)
	{
		if (a_spell && !g_cfg.bladestaffScaledSet.contains(a_spell)) {   // 1.52.0 (curator 2026-12-31: the Occult orb casts Forbidden Witchcraft's soul spells like the wand; its own DLL scales them)
			return 1.0f;   // the orb's spells are not scaled (ModifyActorValue only consults the set, so this is the log's value only)
		}
		if (a_spell && !g_cfg.wandScale.empty() && g_cfg.wandSpells.contains(a_spell)) {
			a_skill = a_player->AsActorValueOwner()->GetActorValue(RE::ActorValue::kDestruction);
			for (const auto& [upTo, eff] : g_cfg.wandScale) {
				if (a_skill <= upTo) return eff;
			}
			return g_cfg.wandScale.back().second;
		}
		const auto pw = a_spell ? g_cfg.wandScalePower.find(a_spell) : g_cfg.wandScalePower.end();
		return BladestaffEffectiveness(a_player, a_skill, pw != g_cfg.wandScalePower.end() ? pw->second : 0.0f);
	}

	// 1.27.0 (curator 2026-12-11: "the orb on the bladestaff stays visible when dodging"): invisibility leaves the weapon's
	// glowing orb (an effect-shader shape) drawn, so the staff's 3D is culled for the veil's second and shown again after
	void HideStaffTick(RE::PlayerCharacter* a_player)
	{
		const bool hide = g_staffHiddenUntil && Clock::now() < *g_staffHiddenUntil;
		if (!hide && !g_staffCulled) {
			g_staffHiddenUntil.reset();
			return;
		}
		for (bool fp : { false, true }) {
			if (auto* obj = BladestaffObject(a_player, fp)) {
				obj->SetAppCulled(hide);
			}
		}
		if (hide != g_staffCulled) {
			g_staffCulled = hide;
			SKSE::log::info("Bladestaff dodge: staff 3D {}", hide ? "hidden" : "shown again");
		}
	}

	void HoldBladestaff(bool a_firstPerson, const char* a_why)
	{
		auto* player = Player();
		if (!player || !g_cfg.bladestaffHoldInHand) {
			return;
		}
		auto* root = player->Get3D(a_firstPerson);
		auto* obj = BladestaffObject(player, a_firstPerson);
		if (!root || !obj || !obj->parent) {
			return;
		}
		const auto state = player->AsActorState()->actorState2.weaponState;
		const bool wantHand = state == RE::WEAPON_STATE::kDrawing || state == RE::WEAPON_STATE::kDrawn;
		const char* sheathName = "WeaponBack";
		if (auto* prn = obj->GetExtraData<RE::NiStringExtraData>("Prn"); prn && prn->value) {
			sheathName = prn->value;
		}
		const char* wantName = wantHand ? "WEAPON" : sheathName;
		if (obj->parent->name == wantName) {
			return;
		}
		auto* target = root->GetObjectByName(wantName);
		auto* targetNode = target ? target->AsNode() : nullptr;
		if (!targetNode) {
			return;
		}
		const std::string from = obj->parent->name.c_str() ? obj->parent->name.c_str() : "?";
		RE::NiPointer<RE::NiAVObject> keep{ obj };   // DetachChild2 drops the parent's reference
		obj->parent->DetachChild2(obj);
		obj->local = RE::NiTransform{};
		targetNode->AttachChild(obj, true);
		RE::NiUpdateData ud;
		obj->Update(ud);
		SKSE::log::info("Bladestaff hold ({}, {}): {} -> {} at weapon state {}", a_firstPerson ? "1P" : "3P", a_why, from, wantName,
			static_cast<int>(state));
	}

	// 1.22.2 diagnostic: the name of the player skeleton node that holds the right-hand weapon's 3D (the weapon's
	// root is a child of WEAPON when drawn, of the sheath node (WeaponBack / WeaponStaff ...) otherwise)
	std::string WeaponParent(RE::PlayerCharacter* a_player)
	{
		auto* root = a_player ? a_player->Get3D(false) : nullptr;
		auto* weap = a_player ? a_player->GetEquippedObject(false) : nullptr;
		auto* bound = weap ? weap->As<RE::TESBoundObject>() : nullptr;
		if (!root || !bound) {
			return "(no 3D / no weapon)";
		}
		std::string out;
		for (const char* nodeName : { "WEAPON", "WeaponBack", "WeaponStaff", "WeaponSword", "WeaponAxe", "WeaponMace", "WeaponDagger", "SHIELD" }) {
			auto* node = root->GetObjectByName(nodeName);
			auto* nn = node ? node->AsNode() : nullptr;
			if (!nn) {
				continue;
			}
			for (auto& ch : nn->GetChildren()) {
				if (ch) {
					out += std::string(nodeName) + ":" + (ch->name.c_str() ? ch->name.c_str() : "?") + " ";
				}
			}
		}
		return out.empty() ? "(weapon 3D under none of the known nodes)" : out;
	}

	// 1.38.1 (curator 2026-12-11: a refused payload still plays the clip's casting pose, with no sign of why): the engine's own
	// insufficient-Mana feedback - the Mana bar flashes and sMagicCastInsufficientMagicka is shown
	void BladestaffNoMana()
	{
		RE::FlashHUDMeter(RE::ActorValue::kMagicka);
		if (auto* gs = RE::GameSettingCollection::GetSingleton()) {
			if (auto* st = gs->GetSetting("sMagicCastInsufficientMagicka"); st && st->GetString()) {
				RE::SendHUDMessage::ShowHUDMessage(st->GetString());
			}
		}
	}

	void ArmEffigies(RE::PlayerCharacter* a_player, RE::SpellItem* a_spell);

	// 1.53.0 (curator 2026-12-31: the orb 'glows / flares with energy' while casting): on every orb cast the stone's own
	// flare / darkness shells (SigilStoneFlareFx, SigilStoneDarkness: named in the orb json) are scaled up for a moment and
	// put back by the DLL tick. Nodes are looked up by name under WEAPON each time, never held: a 3D rebuild (sheathe,
	// race menu, a load) replaces them, and a held pointer would dangle. Base scales are remembered per node name per view.
	struct OrbFlareNode { std::string name; float base{ 1.0f }; bool first{ false }; };
	std::vector<OrbFlareNode> g_orbFlareNodes;
	Clock::time_point         g_orbFlareUntil{};
	bool                      g_orbFlaring{ false };

	RE::NiAVObject* OrbFlareFind(RE::PlayerCharacter* a_player, bool a_first, const std::string& a_name)
	{
		auto* root = a_player ? a_player->Get3D(a_first) : nullptr;
		if (!root) {
			return nullptr;
		}
		// 1.54.0 (curator 2026-12-31: the orb in the left hand): a left-hand weapon hangs from SHIELD; WEAPON first, then SHIELD
		for (const char* hand : { "WEAPON", "SHIELD" }) {
			auto* holder = root->GetObjectByName(hand);
			auto* node = holder ? holder->GetObjectByName(a_name) : nullptr;
			if (node) {
				return node;
			}
		}
		return nullptr;
	}

	void OrbFlareApply(RE::NiAVObject* a_node, float a_scale)
	{
		a_node->local.scale = a_scale;
		RE::NiUpdateData ud{};
		a_node->Update(ud);
	}

	void OrbFlareStart(RE::PlayerCharacter* a_player)
	{
		if (g_cfg.orbFlare.empty() || !a_player) {
			return;
		}
		g_orbFlareUntil = Clock::now() + std::chrono::duration_cast<Clock::duration>(std::chrono::duration<float>(g_cfg.orbFlareSeconds));
		if (g_orbFlaring) {
			return;   // a cast while flaring only extends it: never multiply an already swollen scale
		}
		g_orbFlareNodes.clear();
		int found = 0;
		for (bool first : { false, true }) {
			for (auto& [name, factor] : g_cfg.orbFlare) {
				auto* node = OrbFlareFind(a_player, first, name);
				if (!node) {
					continue;
				}
				g_orbFlareNodes.push_back({ name, node->local.scale, first });
				OrbFlareApply(node, node->local.scale * factor);
				++found;
			}
		}
		g_orbFlaring = found > 0;
		SKSE::log::info("Orb flare: {} nodes swollen for {:.2f} s", found, g_cfg.orbFlareSeconds);
	}

	void OrbFlareTick(RE::PlayerCharacter* a_player)
	{
		if (!g_orbFlaring || Clock::now() < g_orbFlareUntil) {
			return;
		}
		int restored = 0;
		for (auto& n : g_orbFlareNodes) {
			if (auto* node = OrbFlareFind(a_player, n.first, n.name)) {   // re-looked-up: a rebuilt 3D already has its base scale
				OrbFlareApply(node, n.base);
				++restored;
			}
		}
		SKSE::log::info("Orb flare: {} of {} nodes restored", restored, g_orbFlareNodes.size());
		g_orbFlareNodes.clear();
		g_orbFlaring = false;
	}

	// 1.59.0 (curator 2026-12-31: "tiny little hands with smoke reach out of the orb as part of its effects, randomise multiple hands from
	// different angles"): the hand animation. State is per hand (shared by both views, so the same hand is out whichever camera is up);
	// nodes are looked up by name every tick from each view's 3D root (the casting art is rebuilt whenever the hand is lowered and raised,
	// a held pointer would dangle). The authored transforms are read as the bases the first time a holder pointer is seen.
	struct OrbHandState
	{
		enum class Phase { Idle, Rising, Holding, Sinking } phase{ Phase::Idle };
		float phaseAt{ 0.0f };    // animation clock when the phase began
		float nextAt{ -1.0f };    // animation clock at which the hand next rises (< 0 = not yet scheduled)
		float curl{ 1.0f };       // this appearance's curl share (0.5..1)
		float swayPhase{ 0.0f };  // this appearance's sway offset
		float swaySpeed{ 1.0f };
		RE::NiPoint3 dir{ 0.0f, 0.0f, 1.0f };   // 1.65.3 (curator 2026-12-31: "varied in placement"): this appearance's direction out of the stone, drawn at the rise
	};
	struct OrbHandBase
	{
		RE::NiAVObject*            holder{ nullptr };   // the pointer the bases were read from
		float                      scale{ 1.0f };
		RE::NiPoint3               translate{};
		RE::NiMatrix3              rotate{};
		RE::NiMatrix3              wrist{};
		std::vector<RE::NiMatrix3> fingers;
		std::vector<float>         smokeScale;       // the billboards' authored scale (12 in the shipped mesh)
		std::vector<RE::NiPoint3>  smokeTranslate;   // and translate ((0, 0, 131) in holder units)
	};
	std::vector<OrbHandState>              g_orbHands;
	std::vector<OrbHandBase>               g_orbHandBases[2];   // [first person]
	float                                  g_orbHandsClock{ 0.0f };
	Clock::time_point                      g_orbHandsLastTick{};
	Clock::time_point                      g_orbHandsNextLookup{};
	bool                                   g_orbHandsFound[2]{ false, false };

	RE::NiMatrix3 OrbRotX(float a_rad)
	{
		RE::NiMatrix3 m;
		const float c = std::cos(a_rad), s = std::sin(a_rad);
		m.entry[1][1] = c; m.entry[1][2] = -s;
		m.entry[2][1] = s; m.entry[2][2] = c;
		return m;
	}

	RE::NiMatrix3 OrbRotZ(float a_rad)
	{
		RE::NiMatrix3 m;
		const float c = std::cos(a_rad), s = std::sin(a_rad);
		m.entry[0][0] = c; m.entry[0][1] = -s;
		m.entry[1][0] = s; m.entry[1][1] = c;
		return m;
	}

	float OrbEaseOut(float a_t) { a_t = std::clamp(a_t, 0.0f, 1.0f); return 1.0f - (1.0f - a_t) * (1.0f - a_t); }
	float OrbEaseIn(float a_t) { a_t = std::clamp(a_t, 0.0f, 1.0f); return a_t * a_t; }

	float OrbRand(float a_lo, float a_hi)
	{
		static std::mt19937 rng{ std::random_device{}() };
		return std::uniform_real_distribution<float>(a_lo, a_hi)(rng);
	}

	// the phase bookkeeping: shared by both views, run once per tick
	void OrbHandsAdvance()
	{
		const auto& h = g_cfg.orbHands;
		if (static_cast<int>(g_orbHands.size()) != h.count) {
			g_orbHands.assign(static_cast<size_t>(std::max(h.count, 0)), {});
		}
		int out = 0;
		for (auto& st : g_orbHands) {
			if (st.phase != OrbHandState::Phase::Idle) ++out;
		}
		const float t = g_orbHandsClock;
		for (auto& st : g_orbHands) {
			switch (st.phase) {
			case OrbHandState::Phase::Idle:
				if (st.nextAt < 0.0f) {
					st.nextAt = t + OrbRand(0.0f, h.everyMax);   // the first appearances are staggered over one period
				} else if (t >= st.nextAt) {
					if (out >= h.maxOut) {
						st.nextAt = t + OrbRand(0.3f, 1.0f);   // the stone is busy: try again shortly
					} else {
						st.phase = OrbHandState::Phase::Rising;
						st.phaseAt = t;
						st.curl = OrbRand(0.5f, 1.0f);
						st.swayPhase = OrbRand(0.0f, 6.2831853f);
						st.swaySpeed = OrbRand(1.5f, 3.0f);
						{   // 1.65.3: a random direction on the stone, never into the palm (the palm is at +y of the stone's frame: HAND_OFFSET puts the stone at the hand's -y)
							const float z = OrbRand(-0.6f, 1.0f), az = OrbRand(0.0f, 6.2831853f), r = std::sqrt(std::max(0.0f, 1.0f - z * z));
							float x = r * std::cos(az), y = r * std::sin(az);
							if (y > 0.15f) y = 0.15f - (y - 0.15f);
							const float n = std::sqrt(x * x + y * y + z * z);
							st.dir = { x / n, y / n, z / n };
						}
						++out;
					}
				}
				break;
			case OrbHandState::Phase::Rising:
				if (t - st.phaseAt >= h.rise) { st.phase = OrbHandState::Phase::Holding; st.phaseAt = t; }
				break;
			case OrbHandState::Phase::Holding:
				if (t - st.phaseAt >= h.hold) { st.phase = OrbHandState::Phase::Sinking; st.phaseAt = t; }
				break;
			case OrbHandState::Phase::Sinking:
				if (t - st.phaseAt >= h.sink) {
					st.phase = OrbHandState::Phase::Idle;
					st.phaseAt = t;
					st.nextAt = t + OrbRand(h.everyMin, h.everyMax);
				}
				break;
			}
		}
	}

	// how far out (0..1) and how curled (0..1) a hand is right now, and its smoke progress (0..1 over the whole appearance)
	void OrbHandPose(const OrbHandState& a_st, float& a_out, float& a_curl, float& a_smoke)
	{
		const auto& h = g_cfg.orbHands;
		const float t = g_orbHandsClock - a_st.phaseAt;
		const float total = std::max(h.rise + h.hold + h.sink, 0.01f);
		switch (a_st.phase) {
		case OrbHandState::Phase::Rising:
			a_out = OrbEaseOut(t / std::max(h.rise, 0.01f));
			a_curl = 0.0f;   // fingers spread as it reaches out
			a_smoke = t / total;
			break;
		case OrbHandState::Phase::Holding: {
			a_out = 1.0f;
			const float u = t / std::max(h.hold, 0.01f);   // curl in over the first half, hold
			a_curl = a_st.curl * OrbEaseOut(u * 2.0f);
			a_smoke = (h.rise + t) / total;
			break;
		}
		case OrbHandState::Phase::Sinking:
			a_out = 1.0f - OrbEaseIn(t / std::max(h.sink, 0.01f));
			a_curl = a_st.curl;
			a_smoke = (h.rise + h.hold + t) / total;
			break;
		default:
			a_out = 0.0f; a_curl = 0.0f; a_smoke = 0.0f;
			break;
		}
	}

	void OrbNodeUpdate(RE::NiAVObject* a_node)
	{
		RE::NiUpdateData ud{};
		a_node->Update(ud);
	}

	// one view's holders: look them up, read the bases on a new pointer, pose them
	void OrbHandsPoseView(RE::PlayerCharacter* a_player, bool a_first)
	{
		const auto& h = g_cfg.orbHands;
		auto* root = a_player->Get3D(a_first);
		auto& bases = g_orbHandBases[a_first ? 1 : 0];
		bool& found = g_orbHandsFound[a_first ? 1 : 0];
		if (!root) {
			found = false;
			return;
		}
		if (static_cast<int>(bases.size()) != h.count) {
			bases.assign(static_cast<size_t>(std::max(h.count, 0)), {});
		}
		int seen = 0;
		for (int i = 0; i < h.count; ++i) {
			auto* holder = root->GetObjectByName(fmt::format("ZP_OrbHand{}", i));
			if (!holder) {
				bases[i].holder = nullptr;
				continue;
			}
			++seen;
			auto& b = bases[i];
			if (b.holder != holder) {   // a fresh copy of the mesh: its transforms are the authored ones
				b.holder = holder;
				b.scale = holder->local.scale;
				b.translate = holder->local.translate;
				b.rotate = holder->local.rotate;
				b.fingers.clear();
				b.smokeScale.clear();
				b.smokeTranslate.clear();
				if (auto* wrist = holder->GetObjectByName(fmt::format("ZP_OrbHand{}_X10", i))) {
					b.wrist = wrist->local.rotate;
				}
				for (int f : { 11, 14, 17, 20, 23 }) {
					auto* finger = holder->GetObjectByName(fmt::format("ZP_OrbHand{}_X{:02}", i, f));
					b.fingers.push_back(finger ? finger->local.rotate : RE::NiMatrix3{});
				}
				for (int k = 0; k < h.smokeCount; ++k) {
					auto* smoke = holder->GetObjectByName(fmt::format("ZP_OrbHand{}_Smoke{}", i, k));
					b.smokeScale.push_back(smoke ? smoke->local.scale : 1.0f);
					b.smokeTranslate.push_back(smoke ? smoke->local.translate : RE::NiPoint3{});
				}
			}
			const auto& st = g_orbHands[i];
			if (st.phase == OrbHandState::Phase::Idle) {
				if (!holder->GetAppCulled()) {   // hidden: the holder (arm, bones and smoke alike) culled and shrunk to nothing
					holder->local.scale = 0.0001f;
					holder->SetAppCulled(true);
					OrbNodeUpdate(holder);
				}
				continue;
			}
			float out = 0.0f, curl = 0.0f, smokeT = 0.0f;
			OrbHandPose(st, out, curl, smokeT);
			const bool wasCulled = holder->GetAppCulled();
			if (wasCulled) {
				holder->SetAppCulled(false);
			}
			// the holder rises along its own +z (radially out of the stone) from `inset` inside it, growing from nothing. 1.65.3: the direction is the
			// appearance's own (OrbHandState::dir) at the authored radius, the holder's rotation rebuilt so its +z points that way (columns x, y, z)
			const RE::NiPoint3 axis = st.dir;
			{
				RE::NiPoint3 up = std::fabs(axis.z) < 0.9f ? RE::NiPoint3{ 0.0f, 0.0f, 1.0f } : RE::NiPoint3{ 1.0f, 0.0f, 0.0f };
				RE::NiPoint3 xa = up.Cross(axis); xa /= xa.Length();
				RE::NiPoint3 ya = axis.Cross(xa);
				RE::NiMatrix3 R;
				R.entry[0][0] = xa.x; R.entry[1][0] = xa.y; R.entry[2][0] = xa.z;
				R.entry[0][1] = ya.x; R.entry[1][1] = ya.y; R.entry[2][1] = ya.z;
				R.entry[0][2] = axis.x; R.entry[1][2] = axis.y; R.entry[2][2] = axis.z;
				holder->local.rotate = R;
			}
			const float radius = b.translate.Length();
			holder->local.translate = axis * (radius - h.inset * (1.0f - out));
			holder->local.scale = std::max(b.scale * out, 0.0001f);
			// the wrist sways
			const float swayRad = h.swayDegrees * 0.017453292f * std::sin(g_orbHandsClock * st.swaySpeed + st.swayPhase) * out;
			if (auto* wrist = holder->GetObjectByName(fmt::format("ZP_OrbHand{}_X10", i))) {
				wrist->local.rotate = b.wrist * OrbRotZ(swayRad);
			}
			// the fingers curl
			int fi = 0;
			for (int f : { 11, 14, 17, 20, 23 }) {
				if (auto* finger = holder->GetObjectByName(fmt::format("ZP_OrbHand{}_X{:02}", i, f))) {
					const float jitter = 0.8f + 0.2f * std::sin(g_orbHandsClock * (2.0f + 0.7f * fi) + st.swayPhase + fi);
					const float rad = h.curlDegrees * 0.017453292f * curl * jitter;
					finger->local.rotate = (fi < static_cast<int>(b.fingers.size()) ? b.fingers[fi] : RE::NiMatrix3{}) * OrbRotX(rad);
				}
				++fi;
			}
			// the smoke: each billboard cycles a third of the appearance apart, rising along the holder's +z from its authored spot and
			// swelling from 0.4 to 1.0 of smokeScale x its authored scale
			for (int k = 0; k < h.smokeCount; ++k) {
				auto* smoke = holder->GetObjectByName(fmt::format("ZP_OrbHand{}_Smoke{}", i, k));
				if (!smoke) continue;
				float phase = smokeT + static_cast<float>(k) / static_cast<float>(std::max(h.smokeCount, 1));
				phase -= std::floor(phase);
				const float bs = k < static_cast<int>(b.smokeScale.size()) ? b.smokeScale[k] : 1.0f;
				const auto& bt = k < static_cast<int>(b.smokeTranslate.size()) ? b.smokeTranslate[k] : RE::NiPoint3{};
				smoke->local.translate = bt + RE::NiPoint3{ 0.0f, 0.0f, h.smokeRise * phase * 40.0f };
				smoke->local.scale = std::max(bs * h.smokeScale * (0.4f + 0.6f * phase), 0.0001f);
			}
			OrbNodeUpdate(holder);
			// 1.64.1 trace (curator 2026-12-31 17:40: "I still don't see arms reaching out of the orb"): the first few rises per view, with
			// the holder's world transform and every child's culled flag / world scale after the update
			static int traced[2] = { 0, 0 };
			if (out >= 0.99f && st.phase == OrbHandState::Phase::Holding && g_orbHandsClock - st.phaseAt < 0.05f && traced[a_first ? 1 : 0] < 3) {   // 1.65.2: traced at FULL extension (the 1.64.1 trace at out 0 showed only the authored 0.0001)
				++traced[a_first ? 1 : 0];
				std::string kids;
				if (auto* node = holder->AsNode()) {
					for (auto& ch : node->GetChildren()) {
						if (!ch) continue;
						kids += fmt::format(" [{} culled={} ws={:.4f}]", ch->name.c_str(), ch->GetAppCulled() ? 1 : 0, ch->world.scale);
						if (auto* cn = ch->AsNode()) {
							for (auto& g : cn->GetChildren()) {
								if (g) kids += fmt::format(" ({} culled={} ws={:.4f} geo={})", g->name.c_str(), g->GetAppCulled() ? 1 : 0, g->world.scale, g->AsGeometry() ? 1 : 0);
							}
						}
					}
				}
				auto* stone = holder->parent;
				SKSE::log::info("Orb hands: {} fully out in the {} view (dir {:.2f}, {:.2f}, {:.2f}): base scale {:.4f} local scale {:.5f} world scale {:.5f} world ({:.1f}, {:.1f}, {:.1f}), stone node {} at ({:.1f}, {:.1f}, {:.1f}) scale {:.3f}, out {:.2f}{}",
					holder->name.c_str(), a_first ? "first-person" : "third-person", st.dir.x, st.dir.y, st.dir.z, b.scale, holder->local.scale, holder->world.scale,
					holder->world.translate.x, holder->world.translate.y, holder->world.translate.z, stone ? stone->name.c_str() : "?",
					stone ? stone->world.translate.x : 0.0f, stone ? stone->world.translate.y : 0.0f, stone ? stone->world.translate.z : 0.0f, stone ? stone->world.scale : 0.0f, out, kids);
			}
		}
		if (seen > 0 && !found) {
			found = true;
			SKSE::log::info("Orb hands: {} of {} holders found in the {} view", seen, h.count, a_first ? "first-person" : "third-person");
		} else if (seen == 0 && found) {
			found = false;
		}
	}

	// run from the 20 ms task (the 250 ms Tick is far too coarse for motion); skips while paused, animation clock runs on unpaused time only
	void OrbHandsTick()
	{
		const auto& h = g_cfg.orbHands;
		if (!h.enabled || h.count <= 0) {
			return;
		}
		auto* player = Player();
		const auto now = Clock::now();
		const bool paused = RE::UI::GetSingleton()->GameIsPaused();
		const float dt = g_orbHandsLastTick.time_since_epoch().count() ? static_cast<float>(Seconds(now - g_orbHandsLastTick)) : 0.0f;
		g_orbHandsLastTick = now;
		if (!player || !player->Is3DLoaded() || paused) {
			return;
		}
		g_orbHandsClock += std::clamp(dt, 0.0f, 0.1f);
		// nothing of ours in either view: look again only every half second
		if (!g_orbHandsFound[0] && !g_orbHandsFound[1]) {
			if (now < g_orbHandsNextLookup) {
				return;
			}
			g_orbHandsNextLookup = now + 500ms;
		}
		OrbHandsAdvance();
		OrbHandsPoseView(player, false);
		OrbHandsPoseView(player, true);
	}

	// 1.60.0 (curator 2026-12-31: "add small dark clouds around the orb, use the same clouds as the spells from the talents"): the cloud billboards
	// ZP_OrbCloud0.. orbit the stone. Bases (authored translate and scale) are read the first time a node pointer is seen per view; the
	// angle turns the authored radial translate about the parent's Z (the clouds are the ordered node's children), even clouds one way, odd
	// the other, each at its own pace; a bob along Z and a scale pulse on top.
	struct OrbCloudBase
	{
		RE::NiAVObject* node{ nullptr };
		RE::NiPoint3    translate{};
		float           scale{ 1.0f };
	};
	std::vector<OrbCloudBase> g_orbCloudBases[2];   // [first person]
	float                     g_orbCloudsClock{ 0.0f };
	Clock::time_point         g_orbCloudsLastTick{};
	Clock::time_point         g_orbCloudsNextLookup{};
	bool                      g_orbCloudsFound[2]{ false, false };

	void OrbCloudsPoseView(RE::PlayerCharacter* a_player, bool a_first)
	{
		const auto& cc = g_cfg.orbClouds;
		auto* root = a_player->Get3D(a_first);
		auto& bases = g_orbCloudBases[a_first ? 1 : 0];
		bool& found = g_orbCloudsFound[a_first ? 1 : 0];
		if (!root) {
			found = false;
			return;
		}
		if (static_cast<int>(bases.size()) != cc.count) {
			bases.assign(static_cast<size_t>(std::max(cc.count, 0)), {});
		}
		constexpr float twoPi = 6.283185307f;
		const float t = g_orbCloudsClock;
		int seen = 0;
		for (int i = 0; i < cc.count; ++i) {
			auto* node = root->GetObjectByName(fmt::format("ZP_OrbCloud{}", i));
			if (!node) {
				bases[i].node = nullptr;
				continue;
			}
			++seen;
			auto& b = bases[i];
			if (b.node != node) {   // a fresh copy of the mesh: its transforms are the authored ones
				b.node = node;
				b.translate = node->local.translate;
				b.scale = node->local.scale;
			}
			const float pace = 1.0f + 0.15f * static_cast<float>(i % 3);
			const float dir = (i % 2 == 0) ? 1.0f : -1.0f;
			const float angle = dir * (twoPi * t / cc.orbitSeconds * pace + static_cast<float>(i) * twoPi / static_cast<float>(std::max(cc.count, 1)));
			RE::NiPoint3 p = OrbRotZ(angle) * b.translate;
			p.z += cc.bob * std::sin(twoPi * t / (cc.orbitSeconds * 0.6f) + static_cast<float>(i));
			node->local.translate = p;
			node->local.scale = b.scale * (1.0f + cc.pulse * std::sin(twoPi * t / (cc.orbitSeconds * 0.4f) + 2.0f * static_cast<float>(i)));
			OrbNodeUpdate(node);
		}
		if (seen > 0 && !found) {
			found = true;
			SKSE::log::info("Orb clouds: {} of {} billboards found in the {}-person view", seen, cc.count, a_first ? "first" : "third");
		} else if (seen == 0 && found) {
			found = false;
		}
	}

	// 1.64.0: the charge whisper (Config::orbWhisper). One handle; started when the orb hand's caster has been charging/ready for
	// orbHoldSeconds since the button went down (a tap never hears it), faded out the moment the caster leaves those states
	// (release, interrupt, menu) or the spell leaves the hand. Logged on each start and stop.
	RE::BSSoundHandle g_orbWhisper;
	bool              g_orbWhisperOn{ false };
	void OrbWhisperStop(const char* a_why)
	{
		if (!g_orbWhisperOn) return;
		g_orbWhisperOn = false;
		if (g_orbWhisper.IsValid()) {
			g_orbWhisper.FadeOutAndRelease(static_cast<std::uint16_t>(std::clamp(g_cfg.orbWhisperFadeMs, 0.0f, 5000.0f)));
		}
		g_orbWhisper = {};
		SKSE::log::info("Orb: whisper stops ({})", a_why);
	}
	const Config::OrbRightSpell* OrbRightSpellFor(RE::MagicItem* a_spell)   // 1.66.0
	{
		if (!a_spell) return nullptr;
		for (const auto& rs : g_cfg.orbRightHand) {
			if (rs.spell == a_spell) return &rs;
		}
		return nullptr;
	}
	void OrbWhisperTick()
	{
		if (!g_cfg.orbWhisper || !g_cfg.orbSpell) return;
		auto* player = Player();
		if (!player || !player->Is3DLoaded() || RE::UI::GetSingleton()->GameIsPaused()) {
			OrbWhisperStop("no player or paused");
			return;
		}
		const bool left = player->GetEquippedObject(true) == g_cfg.orbSpell;
		if (!left && player->GetEquippedObject(false) != g_cfg.orbSpell) {
			OrbWhisperStop("the orb spell left the hand");
			return;
		}
		auto* caster = player->GetMagicCaster(left ? RE::MagicSystem::CastingSource::kLeftHand : RE::MagicSystem::CastingSource::kRightHand);
		const auto st = caster ? caster->state.get() : RE::MagicCaster::State::kNone;
		const auto pressed = left ? g_leftCastPressedAt : g_rightCastPressedAt;
		bool charging = caster && caster->currentSpell == g_cfg.orbSpell &&
		                (st == RE::MagicCaster::State::kCharging || st == RE::MagicCaster::State::kReady || st == RE::MagicCaster::State::kUnk02) &&
		                pressed.time_since_epoch().count() != 0 && Seconds(Clock::now() - pressed) >= g_cfg.orbHoldSeconds;   // the orb hand's hold, past the tap window
		if (!charging && left) {   // 1.66.0: or the right hand charging one of the orb's own spells (the Wave channels: kCasting)
			auto* rc = player->GetMagicCaster(RE::MagicSystem::CastingSource::kRightHand);
			const auto rst = rc ? rc->state.get() : RE::MagicCaster::State::kNone;
			if (rc && rc->currentSpell && OrbRightSpellFor(rc->currentSpell)) {
				charging = rst == RE::MagicCaster::State::kCharging || rst == RE::MagicCaster::State::kReady || rst == RE::MagicCaster::State::kUnk02 ||
				           (rst == RE::MagicCaster::State::kCasting && rc->currentSpell->GetCastingType() == RE::MagicSystem::CastingType::kConcentration);
			}
		}
		if (!charging) {
			OrbWhisperStop("the caster left the charge");
			return;
		}
		if (g_orbWhisperOn) return;
		RE::BSSoundHandle h;
		RE::BSAudioManager::GetSingleton()->GetSoundHandle(h, g_cfg.orbWhisper);
		if (!h.IsValid()) {
			static bool once = false;
			if (!once) { once = true; SKSE::log::info("Orb: the whisper {} gave no sound handle", g_cfg.orbWhisper->GetFormEditorID()); }
			return;
		}
		h.SetObjectToFollow(player->Get3D(false));
		h.Play();
		g_orbWhisper = h;
		g_orbWhisperOn = true;
		SKSE::log::info("Orb: whisper starts (held {:.2f} s, caster state {})", Seconds(Clock::now() - pressed), static_cast<int>(st));
	}

	// 1.65.0 / 1.66.0: the charged hold. Every 20 ms while the orb hand's caster has been charging/ready for holdSeconds the hold's tell plays once
	// (the Cursed Bond gasp); the game's cast at the release then fires the Bond (TESSpellCastEvent -> CastOrbTag). The right hand's spells are
	// synced to their talents, gated on the orb in the left hand, and get their own tells at the full bar.
	// 1.66.0: Forbidden Witchcraft's spells follow their talents: granted when the talent is owned, taken back when it is not (a respec)
	void OrbSpellsSync(RE::PlayerCharacter* a_player)
	{
		for (const auto& rs : g_cfg.orbRightHand) {
			const bool owned = !rs.perk || a_player->HasPerk(rs.perk);
			const bool known = a_player->HasSpell(rs.spell);
			if (owned && !known) {
				a_player->AddSpell(rs.spell);
				SKSE::log::info("Orb: {} learned ({} owned)", rs.spell->GetName(), rs.perkName);
			} else if (!owned && known) {
				a_player->RemoveSpell(rs.spell);
				SKSE::log::info("Orb: {} forgotten ({} not owned)", rs.spell->GetName(), rs.perkName);
			}
		}
	}
	// 1.68.0 (curator 2026-12-31: "Cursed bond doesn't target enemies with lock on"): TDM's locked target, when there is one
	RE::Actor* TdmLockTarget()
	{
		if (!g_tdm || !g_tdm->GetTargetLockState()) return nullptr;
		auto h = g_tdm->GetCurrentTarget();
		auto p = h.get();
		return p && !p->IsDead() && p->Is3DLoaded() ? p.get() : nullptr;
	}
	// 1.68.0: the crosshair pick is pointed at the locked target, so a mod that reads it at the cast (Forbidden Witchcraft's "whoever you aim at")
	// sees the lock; the engine rewrites the pick every frame, so this is done right before the orb's own casts and every tick while the right
	// hand charges an orb spell. Logged once per lock.
	void OrbAimAtLock(RE::Actor* a_target)
	{
		auto* pick = RE::CrosshairPickData::GetSingleton();
		if (!pick || !a_target) return;
		const auto h = a_target->GetHandle();
#if defined(EXCLUSIVE_SKYRIM_FLAT)
		pick->target = h;
		pick->targetActor = h;
#else
		pick->target[0] = h;
		pick->targetActor[0] = h;
#endif
	}
	RE::Actor* OrbAimedActor(RE::PlayerCharacter* a_player)   // 1.68.0: the lock, else the crosshair actor, else the combat target
	{
		const auto live = [](RE::Actor* a) { return a && !a->IsDead() && a->Is3DLoaded(); };
		if (auto* t = TdmLockTarget()) return t;
		if (auto* pick = RE::CrosshairPickData::GetSingleton()) {
			if (auto ref = pick->GetActiveTarget().get(); ref && live(ref->As<RE::Actor>()) && ref->As<RE::Actor>() != a_player) return ref->As<RE::Actor>();
		}
		if (auto ct = a_player->GetActorRuntimeData().currentCombatTarget.get(); live(ct.get())) return ct.get();
		return nullptr;
	}
	bool OrbWaveImmune(RE::Actor* a_actor)   // 1.68.0: a boss or a unique actor
	{
		if (!a_actor) return false;
		if (g_cfg.orbWaveImmuneAboveLevel) {   // 1.71.0 (curator: "only work on lesser enemies, the tag we have where they have to be under your level" = ZP_CryoFreezeEffect's test)
			auto* player = RE::PlayerCharacter::GetSingleton();
			if (player && a_actor->GetLevel() > player->GetLevel()) return true;
		}
		if (g_cfg.orbWaveImmuneUnique) {
			auto* base = a_actor->GetActorBase();
			if (base && base->IsUnique()) return true;
		}
		for (auto* kw : g_cfg.orbWaveImmuneKeywords) {
			if (kw && a_actor->HasKeyword(kw)) return true;
		}
		for (auto* sp : g_cfg.orbWaveImmuneSpells) {   // 1.70.0: a legendary (Legendary Enemies Enhanced adds LegendaryEnemies_MutationMonitor to every actor its roll picks)
			if (sp && a_actor->HasSpell(sp)) return true;
		}
		return false;
	}
	// 1.67.0: who the Bond binds, by the DLL's own reckoning (FW keeps its list to itself): the actor under the crosshair, else the current combat
	// target, else the nearest hostile within bondRadius x 2 in front; then every live actor within bondRadius of that one, for bondSeconds
	void OrbBondRemember(RE::PlayerCharacter* a_player)
	{
		const auto live = [](RE::Actor* a) { return a && !a->IsDead() && a->Is3DLoaded(); };
		RE::Actor* anchor = TdmLockTarget();   // 1.68.0: the lock first
		if (!anchor) if (auto* pick = RE::CrosshairPickData::GetSingleton()) {
			if (auto ref = pick->GetActiveTarget().get(); ref && live(ref->As<RE::Actor>()) && ref->As<RE::Actor>() != a_player) anchor = ref->As<RE::Actor>();
		}
		if (!anchor) {
			if (auto ct = a_player->GetActorRuntimeData().currentCombatTarget.get(); live(ct.get())) anchor = ct.get();
		}
		if (!anchor) {
			float bestD = g_cfg.orbBondRadius * 2.0f;
			const float heading = a_player->GetAimHeading();
			for (auto& h : RE::ProcessLists::GetSingleton()->highActorHandles) {
				auto a = h.get();
				if (!a || a.get() == a_player || !live(a.get()) || !a->IsHostileToActor(a_player)) continue;
				const auto d = a->GetPosition() - a_player->GetPosition();
				const float dist = d.Length();
				if (dist >= bestD || dist < 1.0f) continue;
				const float ang = std::atan2(d.x, d.y);
				float diff = std::fabs(ang - heading); if (diff > 3.14159f) diff = 6.28318f - diff;
				if (diff > 0.5f) continue;
				bestD = dist; anchor = a.get();
			}
		}
		if (!anchor) { SKSE::log::info("Orb: the Bond found nobody to remember"); return; }
		const auto until = Clock::now() + std::chrono::milliseconds(static_cast<int>(g_cfg.orbBondSeconds * 1000.0f));
		std::string names;
		int n = 0;
		for (auto& h : RE::ProcessLists::GetSingleton()->highActorHandles) {
			auto a = h.get();
			if (!a || a.get() == a_player || !live(a.get())) continue;
			if (a.get() != anchor && a->GetPosition().GetDistance(anchor->GetPosition()) > g_cfg.orbBondRadius) continue;
			g_orbBound[a->GetFormID()] = { until, a->AsActorValueOwner()->GetActorValue(RE::ActorValue::kHealth) };
			if (n++) names += ", ";
			names += a->GetName();
		}
		SKSE::log::info("Orb: the Bond remembers {} victim(s) round {} for {:.0f} s: {}", n, anchor->GetName(), g_cfg.orbBondSeconds, names);
	}
	// 1.72.0: at a Blast tap, remember every live actor within blastRadius that burns with Witch Bolt
	void OrbBlastWatch(RE::PlayerCharacter* a_player)
	{
		g_orbBlastWatch.clear();
		if (!g_cfg.orbBlastEffect || !a_player) return;
		for (auto& h : RE::ProcessLists::GetSingleton()->highActorHandles) {
			auto a = h.get();
			if (!a || a.get() == a_player || a->IsDead() || !a->Is3DLoaded()) continue;
			if (a->GetPosition().GetDistance(a_player->GetPosition()) > g_cfg.orbBlastRadius) continue;
			if (!a->AsMagicTarget()->HasMagicEffect(g_cfg.orbBlastEffect)) continue;
			g_orbBlastWatch[a->GetFormID()] = a->AsActorValueOwner()->GetActorValue(RE::ActorValue::kHealth);
		}
		if (!g_orbBlastWatch.empty()) SKSE::log::info("Orb: Eldritch Blast: {} Witch-Bolted actor(s) in reach", g_orbBlastWatch.size());
	}
	// 1.72.0: within blastWindow s of the tap, a watched actor whose Health dropped takes the bonus once
	void OrbBlastTick(RE::PlayerCharacter* a_player)
	{
		if (g_orbBlastWatch.empty()) return;
		const auto now = Clock::now();
		if (g_orbSpearAt.time_since_epoch().count() == 0 || Seconds(now - g_orbSpearAt) > g_cfg.orbBlastWindow) { g_orbBlastWatch.clear(); return; }
		for (auto it = g_orbBlastWatch.begin(); it != g_orbBlastWatch.end();) {
			auto* a = RE::TESForm::LookupByID<RE::Actor>(it->first);
			if (!a || a->IsDead()) { it = g_orbBlastWatch.erase(it); continue; }
			const float hp = a->AsActorValueOwner()->GetActorValue(RE::ActorValue::kHealth);
			if (hp < it->second - 0.5f) {
				a->AsActorValueOwner()->DamageActorValue(RE::ActorValue::kHealth, g_cfg.orbBlastDamage);
				SKSE::log::info("Orb: Eldritch Blast resonates with Witch Bolt: {} takes {:.0f} more (hit for {:.1f})", a->GetName(), g_cfg.orbBlastDamage, it->second - hp);
				it = g_orbBlastWatch.erase(it);
				continue;
			}
			++it;
		}
	}
	void OrbBondLeechTick(RE::PlayerCharacter* a_player)
	{
		if (g_orbBound.empty()) return;
		const auto now = Clock::now();
		const bool window = g_orbSpearAt.time_since_epoch().count() != 0 && Seconds(now - g_orbSpearAt) <= g_cfg.orbBondWindow;
		float gained = 0.0f;
		for (auto it = g_orbBound.begin(); it != g_orbBound.end();) {
			auto* a = RE::TESForm::LookupByID<RE::Actor>(it->first);
			if (!a || now > it->second.until || a->IsDead()) { it = g_orbBound.erase(it); continue; }
			const float hp = a->AsActorValueOwner()->GetActorValue(RE::ActorValue::kHealth);
			if (window && hp < it->second.lastHealth) gained += (it->second.lastHealth - hp) * g_cfg.orbBondShare;
			it->second.lastHealth = hp;
			++it;
		}
		if (gained > 0.0f) {
			a_player->AsActorValueOwner()->RestoreActorValue(RE::ActorValue::kHealth, gained);
			g_orbLeeched += gained;
			SKSE::log::info("Orb: the Spear leeches {:.1f} Health from the Bond's victims ({:.1f} this Spear)", gained, g_orbLeeched);
		}
	}
	void OrbHoldTick()
	{
		if (!g_cfg.orbSpell || g_cfg.orbCasts.empty()) return;
		auto* player = Player();
		if (!player || !player->Is3DLoaded() || RE::UI::GetSingleton()->GameIsPaused()) {
			return;
		}
		const auto now = Clock::now();
		if (!g_cfg.orbRightHand.empty() && Seconds(now - g_orbSyncAt) >= 1.0) {
			g_orbSyncAt = now;
			OrbSpellsSync(player);
			OrbDamageTick(player);   // 1.69.0
		}
		const bool left = player->GetEquippedObject(true) == g_cfg.orbSpell;
		OrbBondLeechTick(player);   // 1.67.0
		OrbBlastTick(player);   // 1.72.0
		// 1.66.0: the right hand's orb spells need the orb in the left hand; without it the charge is cut short with a notice
		if (auto* rc = player->GetMagicCaster(RE::MagicSystem::CastingSource::kRightHand)) {
			const auto rst = rc->state.get();
			const auto* rs = OrbRightSpellFor(rc->currentSpell);
			if (rs && left && rs->health > 0.0f && rst == RE::MagicCaster::State::kCasting && rs->spell->GetCastingType() == RE::MagicSystem::CastingType::kConcentration) {
				if (g_orbWaveCostAt.time_since_epoch().count() == 0) g_orbWaveCostAt = now;
				const double dt = Seconds(now - g_orbWaveCostAt);
				if (dt >= 0.25) {   // 1.67.0: the channel's Health cost, four times a second, never below 5
					g_orbWaveCostAt = now;
					auto* avo = player->AsActorValueOwner();
					const float hp = avo->GetActorValue(RE::ActorValue::kHealth);
					const float cost = std::min(static_cast<float>(rs->health * dt), std::max(hp - 5.0f, 0.0f));
					if (cost > 0.0f) avo->DamageActorValue(RE::ActorValue::kHealth, cost);
				}
			} else {
				g_orbWaveCostAt = {};
			}
			if (rs && left && rst != RE::MagicCaster::State::kNone) {
				if (auto* lock = TdmLockTarget()) OrbAimAtLock(lock);   // 1.68.0: every tick, against the engine's own rewrite
				if (rs->spell->GetCastingType() == RE::MagicSystem::CastingType::kConcentration && OrbWaveImmune(OrbAimedActor(player))) {   // 1.68.0
					rc->InterruptCast(false);
					if (Seconds(now - g_orbWaveRefusedAt) >= 1.0) {
						g_orbWaveRefusedAt = now;
						RE::SendHUDMessage::ShowHUDMessage("The souls cannot hold this one.");
						auto* who = OrbAimedActor(player);
						SKSE::log::info("Orb: {} refused: {} is no lesser enemy: level {} vs the player's {}, boss/legendary/unique otherwise (caster was in state {})", rs->spell->GetName(), who ? who->GetName() : "?", who ? who->GetLevel() : 0, player->GetLevel(), static_cast<int>(rst));
					}
					g_orbRightTold = nullptr;
					return;
				}
			}
			if (!rs) {
				g_orbRightTold = nullptr;
			} else if (!left) {
				if (rst != RE::MagicCaster::State::kNone) {
					rc->InterruptCast(false);
					if (Seconds(now - g_orbDeniedAt) >= 1.0) {
						g_orbDeniedAt = now;
						RE::SendHUDMessage::ShowHUDMessage("Soulglass must be in your left hand.");
						SKSE::log::info("Orb: {} refused, the orb is not in the left hand (right caster was in state {})", rs->spell->GetName(), static_cast<int>(rst));
					}
				}
			} else if (rst == RE::MagicCaster::State::kNone) {
				g_orbRightTold = nullptr;
			} else if (g_orbRightTold != rs && rs->tell &&
			           (rst == RE::MagicCaster::State::kReady || (rst == RE::MagicCaster::State::kCasting && rs->spell->GetCastingType() == RE::MagicSystem::CastingType::kConcentration))) {
				g_orbRightTold = rs;   // the tell once per charge: at the full bar, or as a channel begins
				RE::BSSoundHandle h;
				RE::BSAudioManager::GetSingleton()->GetSoundHandle(h, rs->tell);
				if (h.IsValid()) { h.SetObjectToFollow(player->Get3D(false)); h.Play(); SKSE::log::info("Orb: {} is charged in the right hand: its tell plays", rs->spell->GetName()); }
			}
		}
		if (!left && player->GetEquippedObject(false) != g_cfg.orbSpell) {
			g_orbTellTag.clear();
			return;
		}
		auto* caster = player->GetMagicCaster(left ? RE::MagicSystem::CastingSource::kLeftHand : RE::MagicSystem::CastingSource::kRightHand);
		const auto st = caster ? caster->state.get() : RE::MagicCaster::State::kNone;
		const auto pressed = left ? g_leftCastPressedAt : g_rightCastPressedAt;
		const bool held = pressed.time_since_epoch().count() != 0 && Seconds(now - pressed) >= g_cfg.orbHoldSeconds;
		const bool charged = caster && held && caster->currentSpell == g_cfg.orbSpell &&
		                     (st == RE::MagicCaster::State::kCharging || st == RE::MagicCaster::State::kReady || st == RE::MagicCaster::State::kUnk02);
		if (!charged) {
			return;
		}
		const std::string tag = OrbTagForDirection("none");
		auto it = g_cfg.orbCasts.find(tag);
		if (it == g_cfg.orbCasts.end() || !it->second.spell) return;
		if (tag != g_orbTellTag) {
			g_orbTellTag = tag;
			if (it->second.tell) {
				RE::BSSoundHandle h;
				RE::BSAudioManager::GetSingleton()->GetSoundHandle(h, it->second.tell);
				if (h.IsValid()) {
					h.SetObjectToFollow(player->Get3D(false));
					h.Play();
					SKSE::log::info("Orb: {} is charged: its tell plays", tag);
				} else {
					SKSE::log::info("Orb: {}'s tell gave no sound handle", tag);
				}
			}
		}
	}

	void OrbCloudsTick()
	{
		const auto& cc = g_cfg.orbClouds;
		if (!cc.enabled || cc.count <= 0) {
			return;
		}
		auto* player = Player();
		const auto now = Clock::now();
		const bool paused = RE::UI::GetSingleton()->GameIsPaused();
		const float dt = g_orbCloudsLastTick.time_since_epoch().count() ? static_cast<float>(Seconds(now - g_orbCloudsLastTick)) : 0.0f;
		g_orbCloudsLastTick = now;
		if (!player || !player->Is3DLoaded() || paused) {
			return;
		}
		g_orbCloudsClock += std::clamp(dt, 0.0f, 0.1f);
		if (!g_orbCloudsFound[0] && !g_orbCloudsFound[1]) {
			if (now < g_orbCloudsNextLookup) {
				return;
			}
			g_orbCloudsNextLookup = now + 500ms;
		}
		OrbCloudsPoseView(player, false);
		OrbCloudsPoseView(player, true);
	}

	// 1.55.0 (curator 2026-12-31: the orb is a staff-class focus; its staff cast picks the payload): the per-tag cast of a payload table (perk gate, Mana gate,
	// self or hand caster, `also` chain, `unlessRecent`, the orb flare), factored out of the PIE handler unchanged so the orb's
	// staff cast (CastSink) runs the same body. `orbInLeftHand` picks the left-hand caster (1.54.0: the orb in the left hand).
	// 1.60.0 (curator 2026-12-31: the payloads' release sounds, which an immediate cast skips): CastSpellImmediate bypasses the caster's state
	// machine, so a payload effect's SNDD sounds would never play. The effect's kRelease sound (else kCharge, else kReadyLoop) is played on
	// the player's 3D by hand after an orb cast. FW's payload effects carry no sounds at all (its DLL plays its own), so for them this logs
	// once per tag and does nothing; it is the generic fallback for any payload that does carry them.
	void OrbPlayReleaseSound(RE::PlayerCharacter* a_player, RE::SpellItem* a_spell, const std::string& a_tag)
	{
		static std::set<std::string> silent;
		if (!a_player || !a_spell || a_spell->effects.empty() || !a_spell->effects[0] || !a_spell->effects[0]->baseEffect) return;
		auto* me = a_spell->effects[0]->baseEffect;
		RE::BGSSoundDescriptorForm* pick = nullptr;
		for (auto want : { RE::MagicSystem::SoundID::kRelease, RE::MagicSystem::SoundID::kCharge, RE::MagicSystem::SoundID::kReadyLoop }) {
			for (auto& sp : me->effectSounds) {
				if (sp.id == want && sp.sound) { pick = sp.sound; break; }
			}
			if (pick) break;
		}
		if (!pick) {
			if (silent.insert(a_tag).second) SKSE::log::info("Orb: {} has no cast sounds of its own", a_tag);
			return;
		}
		RE::BSSoundHandle h;
		RE::BSAudioManager::GetSingleton()->GetSoundHandle(h, pick);   // this CommonLib's name for building a handle from a descriptor
		if (h.IsValid()) {
			h.SetObjectToFollow(a_player->Get3D(false));
			h.Play();
		} else {
			SKSE::log::info("Orb: {}'s release sound {} gave no handle", a_tag, pick->GetFormEditorID());
		}
	}

	void CastTags(RE::PlayerCharacter* player, std::unordered_map<std::string, Config::BladestaffCast>* casts, std::vector<std::string> tags, bool orbInLeftHand)
	{
		const bool implement = casts != nullptr;   // the handler already picked the table; every gate below stays as it was
		for (std::size_t ti = 0; ti < tags.size() && ti < 8; ++ti) {
		auto it = casts->find(tags[ti]);
		if (it != casts->end() && implement && !it->second.unlessRecent.empty()) {   // 1.50.0
			std::string recent;
			float ago = 0.0f;
			for (auto& u : it->second.unlessRecent) {
				auto r = g_recentPayloads.find(u);
				if (r == g_recentPayloads.end() || r->first == tags[ti]) continue;
				ago = std::chrono::duration<float>(Clock::now() - r->second).count();
				if (ago <= it->second.unlessSeconds) { recent = r->first; break; }
			}
			if (!recent.empty()) {
				SKSE::log::info("Bladestaff cast {}: skipped, {} fired {:.2f} s ago", it->first, recent, ago);
				continue;
			}
		}
		if (it != casts->end() && implement) {
			if (ti == 0 && !(it->second.perk && !player->HasPerk(it->second.perk))) {
				for (auto& a : it->second.also) tags.push_back(a);
			}
			auto* avo = player->AsActorValueOwner();
			const float magicka = avo->GetActorValue(RE::ActorValue::kMagicka);
			if (it->second.perk && !player->HasPerk(it->second.perk)) {
				SKSE::log::info("Bladestaff cast {}: {} locked (talent {} not learned), a plain swing", it->first, it->second.spell->GetName(),
					it->second.perk->GetName());
			} else if (it->second.self) {   // 1.28.0: cloaks, summons, the self-centred storms from the instant caster, as Payload Interpreter did
				auto* caster = player->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant);
				if (caster && magicka >= it->second.mana) {
					float skill = 0.0f;
					const float eff = EffectivenessFor(player, it->second.spell, skill);
					caster->CastSpellImmediate(it->second.spell, false, player, 1.0f, false, 0.0f, player);   // 1.33.1: scaled at the hit (ModifyActorValue), not here
					ArmEffigies(player, it->second.spell);   // 1.36.1: the staff's Twin Effigies never raised the spell-cast event, so the effigies cast nothing of their own
					if (it->second.mana > 0.0f) {
						avo->DamageActorValue(RE::ActorValue::kMagicka, it->second.mana);
					}
					SKSE::log::info("Bladestaff cast {}: {} on self, {} Mana, effectiveness {:.2f} (Elementalism {:.0f})", it->first, it->second.spell->GetName(), it->second.mana, eff, skill);
					if (casts == &g_cfg.orbCasts) OrbFlareStart(player);   // 1.53.0 (curator 2026-12-31: the orb 'glows / flares with energy' while casting)
				} else if (caster) {
					BladestaffNoMana();   // 1.38.1
					SKSE::log::info("Bladestaff cast {}: {} refused, Mana {:.0f} < {}", it->first, it->second.spell->GetName(), magicka, it->second.mana);
				}
			} else if (magicka >= it->second.mana) {
				auto* caster = player->GetMagicCaster(orbInLeftHand ? RE::MagicSystem::CastingSource::kLeftHand : RE::MagicSystem::CastingSource::kRightHand);   // 1.54.0 (curator 2026-12-31: the orb in the left hand)
				if (caster) {
					// 1.26.1 (curator 2026-12-11: the Storm bolts stop firing now and then, the swing and hit still
					// register): a hand caster left in a cast state refuses the next immediate cast; reset it first
					const auto before = caster->state.get();
					if (before != RE::MagicCaster::State::kNone) {
						caster->InterruptCast(false);
						SKSE::log::info("Bladestaff cast {}: {}-hand caster was in state {} (spell {}), interrupted first", it->first, orbInLeftHand ? "left" : "right",   // 1.54.0 (curator 2026-12-31: the orb in the left hand)
							static_cast<int>(before), caster->currentSpell ? caster->currentSpell->GetName() : "(none)");
					}
					const int projBefore = PlayerProjectiles();
					float skill = 0.0f;
					const float eff = EffectivenessFor(player, it->second.spell, skill);
					// 1.60.0 (curator 2026-12-31: "the projectile spells need to fire from the orb"): Forbidden Witchcraft's DLL decides the launch node
					// inside the effect's start, i.e. inside this CastSpellImmediate, with its `Sostiene(player, spell)` (disassembled: for each
					// casting source, GetMagicCaster(source)->currentSpell == the spell AND state in 5..7), else it logs `cast without hands` and
					// launches from a node of its own. Every orb cast so far failed it: the interrupt above leaves state 0 and currentSpell is
					// the hidden spell until the engine assigns the payload later. So for an orb cast the hand's caster is dressed as casting
					// the payload for the duration of the call and both fields are put back after, the game's own state machine untouched.
					const bool orbCast = casts == &g_cfg.orbCasts;
					RE::MagicItem* savedSpell = caster->currentSpell;
					const auto savedState = caster->state.get();
					// 1.61.0 (curator 2026-12-31: the spear leaves from the orb: FW's hand check passes only if the hand caster is left untouched during the cast):
					// 1.60.0's dressing was gone when FW looked (log 13:45: `state 0->6 ...; 0 after the call`, FW's line a millisecond BEFORE ours): the
					// engine resets a hand caster before it applies a fire-and-forget spell's effects. A concentration cast leaves the caster casting
					// (Wave passed at 13:27), so those keep casting from the hand; every other payload is cast through the INSTANT caster while
					// the hand caster, which nobody asks to cast, keeps reading the payload in state 6 for FW's loop over all four sources.
					RE::MagicCaster* instant = nullptr;
					const bool viaInstant = orbCast && it->second.spell->GetCastingType() != RE::MagicSystem::CastingType::kConcentration &&
					                        (instant = player->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant)) != nullptr;
					// 1.62.0: FW's disassembly (2026-12-31 14:30) showed its `cast without hands` is an event-ordering note, not a hand check, and that it
					// never reads a hand for the spear: the dressing stays only for the concentration path (FW's Sostiene asks the hand casters about
					// Wave), the fire-and-forget payloads go through the instant caster plainly, and an orb Spear marks itself for FWSpearOrigin.
					if (orbCast && !viaInstant) {
						caster->currentSpell = it->second.spell;
						const int s = static_cast<int>(savedState);
						if (s < 5 || s > 7) caster->state = RE::MagicCaster::State::kCasting;
					}
					if (orbCast && viaInstant && it->first == "$Spear") {
						FWSpearOrigin::Mark();
					}
					if (orbCast) {   // 1.68.0: a lock-on target becomes the crosshair pick for FW's own "whoever you aim at"
						if (auto* lock = TdmLockTarget()) { OrbAimAtLock(lock); SKSE::log::info("Orb: {} aimed at the lock-on target {}", it->first, lock->GetName()); }
					}
					(viaInstant ? instant : caster)->CastSpellImmediate(it->second.spell, false, nullptr, 1.0f, false, 0.0f, player);   // 1.33.1: a projectile's hit ignores the cast's effectiveness (log-verified 09:56): scaled at the hit instead
					if (orbCast) {
						const auto during = caster->state.get();
						caster->currentSpell = savedSpell;
						caster->state = savedState;
						if (viaInstant) {
							SKSE::log::info("Orb: {} cast through the instant caster ({} hand untouched, state {})", it->first, orbInLeftHand ? "left" : "right", static_cast<int>(savedState));
						} else {
							SKSE::log::info("Orb: {} cast from the {} caster as its current spell (state {}->6 for FW's hand check; {} after the call, restored to {})", it->first,
								orbInLeftHand ? "left" : "right", static_cast<int>(savedState), static_cast<int>(during), static_cast<int>(savedState));
						}
						OrbPlayReleaseSound(player, it->second.spell, it->first);   // 1.60.0 (curator 2026-12-31: the payloads' release sounds, which an immediate cast skips)
					}
					const int projAfter = PlayerProjectiles();
					auto* magicNode = caster->GetMagicNode();
					SKSE::log::info("Bladestaff cast {}: caster state after {} | player projectiles {} -> {} | god mode {} | aim pitch {:.2f} heading {:.2f} | node at ({:.0f}, {:.0f}, {:.0f}) | 3D {} | paused {}",
						it->first, static_cast<int>(caster->state.get()), projBefore, projAfter, RE::PlayerCharacter::IsGodMode(), player->GetAimAngle(),
						player->GetAimHeading(), magicNode ? magicNode->world.translate.x : 0.0f, magicNode ? magicNode->world.translate.y : 0.0f,
						magicNode ? magicNode->world.translate.z : 0.0f, player->Is3DLoaded(), RE::UI::GetSingleton()->GameIsPaused());
					if (it->second.mana > 0.0f) {
						avo->DamageActorValue(RE::ActorValue::kMagicka, it->second.mana);
					}
					if (orbCast && it->second.health > 0.0f) {   // 1.67.0: the spell's Health cost, never below 5
						const float hp = avo->GetActorValue(RE::ActorValue::kHealth);
						const float cost = std::min(it->second.health, std::max(hp - 5.0f, 0.0f));
						if (cost > 0.0f) avo->DamageActorValue(RE::ActorValue::kHealth, cost);
						SKSE::log::info("Orb: {} costs {:.0f} Health ({:.0f} left)", it->first, cost, hp - cost);
					}
					if (orbCast && it->first == "$CursedBond") OrbBondRemember(player);   // 1.67.0
					auto* node = caster->GetMagicNode();
					SKSE::log::info("Bladestaff cast {}: {} from the {} hand (node {}), {} Mana, effectiveness {:.2f} (Elementalism {:.0f})", it->first, it->second.spell->GetName(),
						orbInLeftHand ? "left" : "right", node && node->name.c_str() ? node->name.c_str() : "(none)", it->second.mana, eff, skill);   // 1.54.0 (curator 2026-12-31: the orb in the left hand)
					if (casts == &g_cfg.orbCasts) OrbFlareStart(player);   // 1.53.0 (curator 2026-12-31: the orb 'glows / flares with energy' while casting)
				}
			} else {
				BladestaffNoMana();   // 1.38.1
				SKSE::log::info("Bladestaff cast {}: {} refused, Mana {:.0f} < {}", it->first, it->second.spell->GetName(), magicka, it->second.mana);
			}
		}
		}   // 1.48.0 also-chain
	}

	// 1.55.0 (curator 2026-12-31: the orb is a staff-class focus; its staff cast picks the payload): one orb payload by tag, as a PIE payload of that tag would run
	void CastOrbTag(RE::PlayerCharacter* player, const std::string& tag, bool leftHand)
	{
		if (!player) return;
		if (g_recentPayloads.size() > 128) g_recentPayloads.clear();
		g_recentPayloads[tag] = Clock::now();
		// 1.60.0 (curator 2026-12-31: the spear fires from the orb): the 1.58.0 EquipSpell swap (FW's spell in the hand for the cast) is gone: EquipSpell
		// interrupted the caster (state 0) so FW's synchronous hand check failed anyway; CastTags now dresses the caster for that check.
		CastTags(player, &g_cfg.orbCasts, std::vector<std::string>{ tag }, leftHand);
	}

	// 1.22.1 diagnostic: every PIE.* annotation the player's graphs send (Payload Interpreter's input), with the state
	// the interpreter's cast depends on. PlayerCharacter vtable [2] = BSTEventSink<BSAnimationGraphEvent>, vfunc 1.
	struct PlayerGraphEventSink
	{
		static RE::BSEventNotifyControl thunk(RE::BSTEventSink<RE::BSAnimationGraphEvent>* a_this, const RE::BSAnimationGraphEvent* a_event,
			RE::BSTEventSource<RE::BSAnimationGraphEvent>* a_source)
		{
			if (a_event && a_event->tag.c_str() && g_cfg.bladestaffKeyword) {
				const std::string_view tg{ a_event->tag.c_str() };
				if (tg.size() >= 6 && (_strnicmp(tg.data(), "weapon", 6) == 0 || _strnicmp(tg.data(), "Weapon", 6) == 0)) {
					auto* player = Player();
					SKSE::log::info("graph event {} | weaponState raw {} | drawn {} | staff node {}", tg,
						player ? static_cast<int>(player->AsActorState()->actorState2.weaponState) : -1,
						player && player->IsWeaponDrawn(), WeaponParent(player));
				}
			}
			if (a_event && a_event->tag.c_str() && g_cfg.bladestaffHoldInHand) {
				const std::string_view tg{ a_event->tag.c_str() };
				if (_stricmp(tg.data(), "weaponDraw") == 0 || _stricmp(tg.data(), "WeaponSheathe") == 0 || _stricmp(tg.data(), "weaponSheathe") == 0) {
					HoldBladestaff(false, tg.data());
					HoldBladestaff(true, tg.data());
				}
			}
			if (a_event && a_event->tag.c_str() && _stricmp(a_event->tag.c_str(), "PIE") == 0) {
				auto* player = Player();
				auto* weap = player ? player->GetEquippedObject(false) : nullptr;
				auto* cam = RE::PlayerCamera::GetSingleton();
				// 1.23.0: the moveset payloads this DLL casts itself, from the staff hand's caster (beams need a node
				// with a forward; Payload Interpreter's kInstant caster has none)
				if (player && a_event->payload.c_str()) {
					if (g_recentPayloads.size() > 128) g_recentPayloads.clear();   // 1.50.0
					g_recentPayloads[a_event->payload.c_str()] = Clock::now();
					auto* kwf = weap ? weap->As<RE::BGSKeywordForm>() : nullptr;
					const float att = g_cfg.bladestaffGlobal ? g_cfg.bladestaffGlobal->value : 1.0f;
					// 1.47.0: the staff's table with the attuned staff, else the wand's table with a wand
					auto* casts = &g_cfg.bladestaffCasts;
					bool implement = kwf && g_cfg.bladestaffKeyword && kwf->HasKeyword(g_cfg.bladestaffKeyword) && att > 0.5f;
					if (!implement && kwf && g_cfg.wandKeyword && kwf->HasKeyword(g_cfg.wandKeyword)) {
						casts = &g_cfg.wandCasts;
						implement = true;
					}
					// 1.52.0 (curator 2026-12-31: the Occult orb casts Forbidden Witchcraft's soul spells like the wand; its own DLL scales them)
					else if (!implement && kwf && g_cfg.orbKeyword && kwf->HasKeyword(g_cfg.orbKeyword)) {
						casts = &g_cfg.orbCasts;
						implement = true;
					}
					// 1.54.0 (curator 2026-12-31: the orb in the left hand): the orb table when the LEFT hand holds it, its payloads cast from the left-hand caster
					bool orbInLeftHand = false;
					if (!implement && g_cfg.orbKeyword) {
						auto* leftWeap = player->GetEquippedObject(true);
						auto* leftKwf = leftWeap ? leftWeap->As<RE::BGSKeywordForm>() : nullptr;
						if (leftKwf && leftKwf->HasKeyword(g_cfg.orbKeyword)) {
							casts = &g_cfg.orbCasts;
							implement = true;
							orbInLeftHand = true;
						}
					}
					// 1.48.0: a tag may chain others (`also`): each runs through its own perk and Mana gate, one level deep
					if (implement) {   // 1.55.0 (curator 2026-12-31: the orb is a staff-class focus; its staff cast picks the payload): the loop lives in CastTags now
						CastTags(player, casts, std::vector<std::string>{ a_event->payload.c_str() }, orbInLeftHand);
					}
				}
				SKSE::log::info("PIE {} | right {} | weaponState raw {} drawn {} | attack state {} | staff node {} | Magicka {:.0f} | first person {} | attunement {}",
					a_event->payload.c_str() ? a_event->payload.c_str() : "", weap ? weap->GetName() : "(none)",
					player ? static_cast<int>(player->AsActorState()->actorState2.weaponState) : -1, player && player->IsWeaponDrawn(),
					player ? static_cast<int>(player->AsActorState()->GetAttackState()) : -1, WeaponParent(player),
					player ? player->AsActorValueOwner()->GetActorValue(RE::ActorValue::kMagicka) : 0.0f,
					cam && cam->IsInFirstPerson(), g_cfg.bladestaffGlobal ? g_cfg.bladestaffGlobal->value : -1.0f);
			}
			return func(a_this, a_event, a_source);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	// 1.36.0: the effigies' graphs (Character vtable [2], the same sink): a PIE payload the DLL casts for the player is
	// cast from the effigy's right hand too, blamed on the player (the Elementalism scale and the kill credit follow),
	// at no cost, no talent gate; self payloads on the effigy itself, never Twin Effigies (an effigy's effigies)
	bool IsEffigy(RE::Actor* a_actor);
	bool IsEffigySpell(RE::FormID a_id);
	struct EffigyGraphEventSink
	{
		static RE::BSEventNotifyControl thunk(RE::BSTEventSink<RE::BSAnimationGraphEvent>* a_this, const RE::BSAnimationGraphEvent* a_event,
			RE::BSTEventSource<RE::BSAnimationGraphEvent>* a_source)
		{
			if (a_event && a_event->holder && a_event->tag.c_str() && g_cfg.effigyStaff) {
				auto* actor = const_cast<RE::Actor*>(static_cast<const RE::Actor*>(a_event->holder));
				const std::string_view tg{ a_event->tag.c_str() };
				if ((tg.size() >= 6 && _strnicmp(tg.data(), "attack", 6) == 0) || (tg.size() >= 3 && _strnicmp(tg.data(), "MCO", 3) == 0) ||
					_stricmp(tg.data(), "PIE") == 0 || _stricmp(tg.data(), "weaponSwing") == 0) {
					if (IsEffigy(actor)) {   // 1.36.1 diagnostic: what an effigy's graph does
						SKSE::log::info("effigy {:08X}: graph event {} {}", actor->GetFormID(), tg, a_event->payload.c_str() ? a_event->payload.c_str() : "");
					}
				}
			}
			if (a_event && a_event->holder && a_event->tag.c_str() && a_event->payload.c_str() && g_cfg.effigyStaff &&
				_stricmp(a_event->tag.c_str(), "PIE") == 0) {
				auto* actor = const_cast<RE::Actor*>(static_cast<const RE::Actor*>(a_event->holder));
				if (IsEffigy(actor) && !actor->IsDead()) {
					auto it = g_cfg.bladestaffCasts.find(a_event->payload.c_str());
					auto* player = Player();
					if (it != g_cfg.bladestaffCasts.end() && player && it->second.spell && !IsEffigySpell(it->second.spell->GetFormID()) &&
						actor->GetEquippedObject(false) == g_cfg.effigyStaff) {
						if (it->second.self) {
							if (auto* caster = actor->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant)) {
								caster->CastSpellImmediate(it->second.spell, false, actor, 1.0f, false, 0.0f, player);
							}
						} else if (auto* caster = actor->GetMagicCaster(RE::MagicSystem::CastingSource::kRightHand)) {
							if (caster->state.get() != RE::MagicCaster::State::kNone) {
								caster->InterruptCast(false);
							}
							caster->CastSpellImmediate(it->second.spell, false, nullptr, 1.0f, false, 0.0f, player);
						}
						SKSE::log::info("effigy {:08X}: cast {} ({}) from its {}", actor->GetFormID(), it->first, it->second.spell->GetName(),
							it->second.self ? "instant caster" : "right hand");
					}
				}
			}
			return func(a_this, a_event, a_source);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	void InstallBladestaffDodgeHook()
	{
		if (!g_cfg.bladestaffDodge) {
			return;
		}
		REL::Relocation<std::uintptr_t> sinkVtbl{ RE::VTABLE_PlayerCharacter[2] };
		PlayerGraphEventSink::func = sinkVtbl.write_vfunc(0x1, PlayerGraphEventSink::thunk);
		REL::Relocation<std::uintptr_t> chSinkVtbl{ RE::VTABLE_Character[2] };
		EffigyGraphEventSink::func = chSinkVtbl.write_vfunc(0x1, EffigyGraphEventSink::thunk);
		REL::Relocation<std::uintptr_t> graphVtbl{ RE::VTABLE_PlayerCharacter[3] };
		PlayerNotifyAnimationGraph::func = graphVtbl.write_vfunc(0x1, PlayerNotifyAnimationGraph::thunk);
		SKSE::log::info("Bladestaff: player NotifyAnimationGraph hooked for Shatter Step");
	}

	void InstallWardHook()
	{
		if (!g_cfg.wardEffect && !g_cfg.reflectPerk && !g_cfg.bladestaffKeyword && !g_cfg.allyNoDamage) {   // 1.39.0: the bladestaff's melee-damage rule lives here too
			return;
		}
		const auto  target = REL::ID(38586).address();
		const auto* bytes = reinterpret_cast<const std::uint8_t*>(target);
		g_processHit = reinterpret_cast<ProcessHit_t>(target);
		DetourTransactionBegin();
		DetourUpdateThread(GetCurrentThread());
		DetourAttach(reinterpret_cast<PVOID*>(&g_processHit), reinterpret_cast<PVOID>(&ProcessHitHook));
		const auto err = DetourTransactionCommit();
		SKSE::log::info("Orbit Ward: hit processing (ID 38586, first bytes {:02X} {:02X}) detoured: {}", bytes[0], bytes[1],
			err == NO_ERROR ? "ok" : "FAILED");
		if (err != NO_ERROR) {
			g_processHit = nullptr;
		}
	}

	class ApplySink : public RE::BSTEventSink<RE::TESMagicEffectApplyEvent>
	{
	public:
		static ApplySink* Get()
		{
			static ApplySink sink;
			return &sink;
		}

		RE::BSEventNotifyControl ProcessEvent(const RE::TESMagicEffectApplyEvent* a_event, RE::BSTEventSource<RE::TESMagicEffectApplyEvent>*) override
		{
			if (a_event && g_cfg.wardEffect && a_event->magicEffect == g_cfg.wardEffect->GetFormID() && a_event->target &&
				a_event->target.get() == Player()) {
				g_wardCharges = g_cfg.wardHits;
				SKSE::log::info("Orbit Ward: shield up, {} charge(s)", g_wardCharges);
			}
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	// ---- Starling Power Armor (1.9.0, 2026-11-15; curator: "Chain Lightning on hit to the Right power attacks ... only
	// when piloting it"). The control script sets armGlobal to 1 as a right-arm power swing starts and back to 0 two
	// seconds later; the first hit the player lands meanwhile casts Dragon's Breath's chain lightning at the enemy
	// struck (as Invoker does) and clears the global, so one chain per swing.
	void ArmorChain(const RE::TESHitEvent* a_event)
	{
		auto& c = g_cfg;
		if (!c.armGlobal || !c.armChain || c.armGlobal->value < 0.5f) {
			return;
		}
		auto* player = Player();
		if (a_event->cause.get() != player || a_event->target.get() == player) {
			return;
		}
		auto* victim = a_event->target->As<RE::Actor>();
		if (!victim || victim->IsDead()) {
			SKSE::log::info("Starling Power Armor: right-arm power hit on {:08X} (form type {}, source {:08X}, flags {:#x}) - {}",
				a_event->target->GetFormID(), static_cast<int>(a_event->target->GetFormType()), a_event->source,
				a_event->flags.underlying(), victim ? "dead" : "not an actor");
			return;
		}
		c.armGlobal->value = 0.0f;
		player->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant)
			->CastSpellImmediate(c.armChain, false, victim, 1.0f, false, 0.0f, player);
		SKSE::log::info("Starling Power Armor: right-arm power hit on {:08X} '{}' - chain lightning", victim->GetFormID(),
			victim->GetName());
	}

	// ---- Starling Power Armor shockwave (1.41.0, 2026-12-11; curator: "add melee shockwaves similar to the martial
	// arts tree"). Every melee blow an actor of the armor race lands - the player piloting it or the companion - casts
	// armWave (Hissing Dragon's lightning cone, hostile-only) from that actor at the struck enemy, once per swing. Spell
	// hits (the nova, the chain, the shockwave itself) are not blows.
	std::unordered_map<RE::FormID, Clock::time_point> g_armWaveLast;

	void ArmorShockwave(const RE::TESHitEvent* a_event)
	{
		auto& c = g_cfg;
		if (!c.armRace || !c.armWave) {
			return;
		}
		auto* cause = a_event->cause->As<RE::Actor>();
		if (!cause || cause->GetRace() != c.armRace) {
			return;
		}
		auto* victim = a_event->target->As<RE::Actor>();
		if (!victim || victim == cause || victim->IsDead() || victim == Player()) {
			return;
		}
		if (!IsMeleeWeapon(a_event->source)) {
			return;
		}
		const auto now = Clock::now();
		auto& last = g_armWaveLast[cause->GetFormID()];
		if (Seconds(now - last) < c.armWaveSwing) {
			return;
		}
		last = now;
		cause->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant)
			->CastSpellImmediate(c.armWave, false, victim, 1.0f, false, 0.0f, cause);
		SKSE::log::info("Starling Power Armor: {} blow on {:08X} '{}' - shockwave",
			cause->IsPlayerRef() ? "piloted" : "companion", victim->GetFormID(), victim->GetName());
	}

	// ---------------------------------------------------------------- lightning hits (1.43.0) and kills (1.42.0) charge the Gadget Battery
	std::mutex                              g_lightningLock;      // hit and death events arrive on several threads
	std::map<RE::FormID, Clock::time_point> g_lightningHits;      // actors last struck by the player's lightning -> when
	std::map<RE::FormID, Clock::time_point> g_lightningCharged;   // actors whose last counted hit charged the battery -> when

	// Adds a_percent to the battery, 100 at most; returns what it gained. Call with g_lightningLock held.
	float ChargeBattery(float a_percent)
	{
		auto* g = g_cfg.batteryGlobal;
		const float before = g->value;
		g->value = std::max(before, std::min(100.0f, before + a_percent));
		return g->value - before;
	}

	// a channelled spell, or a staff that channels one: it strikes many times a second
	bool IsStream(RE::FormID a_source)
	{
		auto* form = RE::TESForm::LookupByID(a_source);
		const RE::MagicItem* magic = form ? form->As<RE::MagicItem>() : nullptr;
		if (!magic && form) {
			if (auto* weap = form->As<RE::TESObjectWEAP>()) magic = weap->formEnchanting;
		}
		return magic && magic->GetCastingType() == RE::MagicSystem::CastingType::kConcentration;
	}

	bool ShockEffects(const RE::MagicItem* a_item)
	{
		if (!a_item) return false;
		for (auto* e : a_item->effects) {
			if (e && e->baseEffect && e->baseEffect->data.resistVariable == RE::ActorValue::kResistShock) return true;
		}
		return false;
	}

	bool IsLightning(RE::FormID a_source)
	{
		auto* form = RE::TESForm::LookupByID(a_source);
		if (!form) return false;
		if (std::find(g_cfg.lightningForms.begin(), g_cfg.lightningForms.end(), a_source) != g_cfg.lightningForms.end()) return true;
		for (auto* pl : g_cfg.lightningPlugins) {
			if (pl->IsFormInMod(a_source)) return true;
		}
		if (auto* magic = form->As<RE::MagicItem>()) return ShockEffects(magic);
		if (auto* weap = form->As<RE::TESObjectWEAP>()) {
			if (ShockEffects(weap->formEnchanting)) return true;
			// a player-made enchantment lives on the inventory entry, not the base weapon
			if (auto* player = Player()) {
				for (bool left : { false, true }) {
					if (player->GetEquippedObject(left) == weap) {
						if (auto* entry = player->GetEquippedEntryData(left); entry && ShockEffects(entry->GetEnchantment())) return true;
					}
				}
			}
		}
		return false;
	}

	void LightningMark(const RE::TESHitEvent* a_event)
	{
		if (!g_cfg.batteryGlobal) return;
		auto* target = a_event->target.get();
		auto* victim = target ? target->As<RE::Actor>() : nullptr;
		if (!victim || victim == Player() || victim->IsDead()) return;
		const bool byPlayer = a_event->cause.get() == Player();
		bool listed = false;
		for (auto* pl : g_cfg.lightningPlugins) listed = listed || pl->IsFormInMod(a_event->source);
		if (!byPlayer && !listed) return;    // Clockwork Thunder's bolts leave an activator, not the player
		if (!IsLightning(a_event->source)) return;
		const auto id = victim->GetFormID();
		const auto now = Clock::now();
		std::scoped_lock lock{ g_lightningLock };
		g_lightningHits[id] = now;
		// the hit's own charge; zapping your own companions and summons fills nothing
		if (g_cfg.batteryPerHit > 0.0f && !victim->IsPlayerTeammate() && victim->GetCommandingActor().get() != Player()) {
			const bool stream = IsStream(a_event->source);
			auto& last = g_lightningCharged[id];
			if (Seconds(now - last) >= (stream ? g_cfg.batteryStreamGap : g_cfg.batteryHitGap)) {
				last = now;
				if (const float gain = ChargeBattery(g_cfg.batteryPerHit); gain > 0.0f) {
					SKSE::log::info("lightning hit on {:08X} by {:08X}{}: Gadget Battery +{:.1f} -> {:.1f}", id, a_event->source,
						stream ? " (channelled)" : "", gain, g_cfg.batteryGlobal->value);
				}
			}
		}
		// keep the books small: drop stale marks
		if (g_lightningHits.size() > 64) {
			std::erase_if(g_lightningHits, [&](auto& kv) { return Seconds(now - kv.second) > g_cfg.batteryWindow; });
		}
		if (g_lightningCharged.size() > 64) {
			std::erase_if(g_lightningCharged, [&](auto& kv) { return Seconds(now - kv.second) > 5.0; });
		}
	}

	class DeathSink : public RE::BSTEventSink<RE::TESDeathEvent>
	{
	public:
		static DeathSink* Get()
		{
			static DeathSink sink;
			return &sink;
		}

		RE::BSEventNotifyControl ProcessEvent(const RE::TESDeathEvent* a_event, RE::BSTEventSource<RE::TESDeathEvent>*) override
		{
			if (!a_event || !a_event->actorDying || !g_cfg.batteryGlobal) return RE::BSEventNotifyControl::kContinue;
			const auto id = a_event->actorDying->GetFormID();
			float gain = 0.0f;
			{
				std::scoped_lock lock{ g_lightningLock };
				auto it = g_lightningHits.find(id);
				if (it == g_lightningHits.end()) return RE::BSEventNotifyControl::kContinue;
				const auto since = Seconds(Clock::now() - it->second);
				g_lightningHits.erase(it);      // the dying and the dead event: count once
				if (since > g_cfg.batteryWindow) return RE::BSEventNotifyControl::kContinue;
				gain = ChargeBattery(g_cfg.batteryPerKill);
				SKSE::log::info("lightning kill of {:08X} {:.2f} s after the hit: Gadget Battery +{:.1f} -> {:.1f}", id, since, gain, g_cfg.batteryGlobal->value);
			}
			if (gain > 0.0f) {
				RE::SendHUDMessage::ShowHUDMessage(fmt::format("Gadget Battery +{:.0f}% (lightning kill).", gain).c_str());
			}
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	class HitSink : public RE::BSTEventSink<RE::TESHitEvent>
	{
	public:
		static HitSink* Get()
		{
			static HitSink sink;
			return &sink;
		}

		RE::BSEventNotifyControl ProcessEvent(const RE::TESHitEvent* a_event, RE::BSTEventSource<RE::TESHitEvent>*) override
		{
			using Flag = RE::TESHitEvent::Flag;
			if (!a_event || !a_event->cause || !a_event->target) {
				return RE::BSEventNotifyControl::kContinue;
			}
			DragonsBreath(a_event);
			ArmorChain(a_event);
			ArmorShockwave(a_event);
			MusketTalents(a_event);   // 1.73.0
			PistolTalents(a_event);
			Ricochet(a_event);
			LightningMark(a_event);
			if (!g_cfg.ready || !Has(g_cfg.root)) {
				return RE::BSEventNotifyControl::kContinue;
			}
			auto* player = Player();
			auto* cause = a_event->cause.get();
			auto* target = a_event->target.get();
			if (cause == player && target != player) {
				auto* victim = target->As<RE::Actor>();
				const bool melee = IsMeleeWeapon(a_event->source);
				const bool flagged = a_event->flags.any(Flag::kPowerAttack);
				const auto sinceStart = Seconds(Clock::now() - g_lastStartAt);
				const bool byStart = !flagged && g_lastStartPower && sinceStart <= kPaWindow;
				{   // 1.6.3 diagnostics: what the hit looked like (first person vs third, the engine's attack data)
					auto* proc = player->GetActorRuntimeData().currentProcess;
					auto* ad = (proc && proc->high) ? proc->high->attackData.get() : nullptr;
					auto* cam = RE::PlayerCamera::GetSingleton();
					SKSE::log::info("player hit on {:08X} by {:08X}: flags {:#x}{}{}, {}, attack data '{}'{}, {:.2f} s after a {} start{}",
						target->GetFormID(), a_event->source, a_event->flags.underlying(), flagged ? " power" : "",
						melee ? "" : " (not a melee weapon)", (cam && cam->IsInFirstPerson()) ? "1st person" : "3rd person",
						ad ? ad->event.c_str() : "none",
						(ad && ad->data.flags.any(RE::AttackData::AttackFlag::kPowerAttack)) ? " (power)" : "",
						sinceStart, g_lastStartPower ? "power" : "light", byStart ? " -> power attack by its start" : "");
				}
				// 1.6.4 (GreaseLord, 2026-11-12: "You can accumulate rage from dead bodies"): a corpse neither
				// builds Rage nor fires an action
				if (!victim || victim->IsDead() || !melee || !Counts(cause, target)) {
					return RE::BSEventNotifyControl::kContinue;
				}
				g_lastHit = Clock::now();
				// actions first, on the Rage the swing started with; then the hit's own stack
				if (flagged || byStart) {
					FireActions(victim);
				}
				SetRage(g_rage + RageGain(), "hit landed");
			} else if (target == player && cause != player && cause->As<RE::Actor>()) {
				if (!RE::TESForm::LookupByID<RE::TESObjectWEAP>(a_event->source) || !Counts(cause, target)) {
					return RE::BSEventNotifyControl::kContinue;   // weapon hits only: spells and hazards raise their own events
				}
				g_lastHit = Clock::now();
				SetRage(g_rage + RageGain(), "hit taken");
			}
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	// ---------------------------------------------------------------- Twin Effigies
	struct Effigy
	{
		std::vector<RE::SpellItem*> spells;
		Clock::time_point           next{};
		std::size_t                 turn{ 0 };
	};
	std::vector<RE::SpellItem*>       g_effigyLoadout;       // the hands' spells at the last Twin Effigies cast
	Clock::time_point                 g_effigyCastAt{};
	std::map<RE::FormID, Effigy>      g_effigies;            // live effigy refs -> what they cast

	bool IsEffigySpell(RE::FormID a_id)
	{
		return std::find(g_cfg.effigySpells.begin(), g_cfg.effigySpells.end(), a_id) != g_cfg.effigySpells.end();
	}

	bool CastsWell(RE::SpellItem* a_spell)
	{
		using Arch = RE::EffectArchetypes::ArchetypeID;
		if (!a_spell || a_spell->GetSpellType() != RE::MagicSystem::SpellType::kSpell || IsEffigySpell(a_spell->GetFormID())) {
			return false;
		}
		for (auto* e : a_spell->effects) {
			if (e && e->baseEffect) {
				const auto a = e->baseEffect->GetArchetype();
				if (a == Arch::kSummonCreature || a == Arch::kReanimate || a == Arch::kCommandSummoned) {
					return false;   // an effigy's summons would bypass the player's summon limit
				}
			}
		}
		return true;
	}

	class CastSink : public RE::BSTEventSink<RE::TESSpellCastEvent>
	{
	public:
		static CastSink* Get()
		{
			static CastSink sink;
			return &sink;
		}

		RE::BSEventNotifyControl ProcessEvent(const RE::TESSpellCastEvent* a_event, RE::BSTEventSource<RE::TESSpellCastEvent>*) override
		{
			auto* player = Player();
			if (a_event && a_event->object && a_event->object.get() == player && g_cfg.bladestaffKeyword) {
				auto* w = player->GetEquippedObject(false);
				auto* kf = w ? w->As<RE::BGSKeywordForm>() : nullptr;
				if (kf && kf->HasKeyword(g_cfg.bladestaffKeyword)) {
					auto* sp = RE::TESForm::LookupByID(a_event->spell);
					SKSE::log::info("spell cast event: {} ({:08X}) with the staff", sp ? sp->GetName() : "?", a_event->spell);   // 1.22.3 diagnostic
				}
			}
			// 1.56.0 (curator 2026-12-31: the orb is a worn item that puts a hidden spell in the left hand; its cast picks the payload)
			if (a_event && a_event->object && a_event->object.get() == player && g_cfg.orbSpell && !g_cfg.orbCasts.empty() &&
				a_event->spell == g_cfg.orbSpell->GetFormID()) {
				const bool left = player->GetEquippedObject(true) == g_cfg.orbSpell;
				const auto now = Clock::now();
				if (Seconds(now - g_orbStaffCastAt) >= 0.2) {
					g_orbStaffCastAt = now;
					// 1.57.0 (curator 2026-12-31: a tap fires the Spear at once; a hold charges and the direction picks the spell at the fire)
					if (now < g_orbGameCastIgnoreUntil) {
						SKSE::log::info("Orb: the game's cast after a tap/sprint, ignored");
					} else if (g_orbHeldAt.time_since_epoch().count() != 0 && Seconds(now - g_orbHeldAt) <= 3.0) {
						const std::string tag = OrbTagForDirection(g_orbHeldDirection);
						SKSE::log::info("Orb: held cast from the {} hand ({}) -> {}", left ? "left" : "right", g_orbHeldDirection, tag);
						g_orbHeldAt = {};
						CastOrbTag(player, tag, left);
					} else {
						const bool sprint = player->AsActorState()->IsSprinting() || Seconds(now - g_lastSprint) <= g_cfg.sprintGrace;
						const std::string tag = sprint ? "$SpectralStep" : OrbTagForDirection("none");   // 1.66.0: the game's cast means the charge filled: the Bond; 1.67.0: sprinting, the Step
						SKSE::log::info("Orb: cast from the {} hand (no release seen) -> {}", left ? "left" : "right", tag);
						CastOrbTag(player, tag, left);
					}
				}
			}
			if (a_event && a_event->object && a_event->object.get() == player && !g_cfg.orbRightHand.empty()) {   // 1.67.0: a right-hand orb spell's Health cost (the Wave's is per second, in OrbHoldTick)
				for (const auto& rs : g_cfg.orbRightHand) {
					if (rs.spell->GetFormID() != a_event->spell || rs.health <= 0.0f || rs.spell->GetCastingType() == RE::MagicSystem::CastingType::kConcentration) continue;
					auto* avo = player->AsActorValueOwner();
					const float hp = avo->GetActorValue(RE::ActorValue::kHealth);
					const float cost = std::min(rs.health, std::max(hp - 5.0f, 0.0f));
					if (cost > 0.0f) avo->DamageActorValue(RE::ActorValue::kHealth, cost);
					SKSE::log::info("Orb: {} costs {:.0f} Health ({:.0f} left)", rs.spell->GetName(), cost, hp - cost);
				}
			}
			if (!a_event || !a_event->object || a_event->object.get() != player || !IsEffigySpell(a_event->spell)) {
				return RE::BSEventNotifyControl::kContinue;
			}
			ArmEffigies(player, RE::TESForm::LookupByID<RE::SpellItem>(a_event->spell));
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	// 1.56.0 (curator 2026-12-31: the orb is a worn item that puts a hidden spell in the left hand; its cast picks the payload)
	// Worn <=> the spell is in a hand. Wearing the orb adds and equips the spell in the left hand; taking it off removes the spell
	// (RemoveSpell unequips it: this CommonLib has no UnequipSpell); putting the spell away by hand takes the orb off.
	bool OrbWorn(RE::PlayerCharacter* a_player)
	{
		if (!a_player || !g_cfg.orbArmor) {
			return false;
		}
		const auto inv = a_player->GetInventory([](RE::TESBoundObject& o) { return o.GetFormID() == g_cfg.orbArmor->GetFormID(); }, true);
		for (auto& [obj, data] : inv) {
			if (data.first > 0 && data.second && data.second->IsWorn()) {
				return true;
			}
		}
		return false;
	}

	bool OrbSpellInHand(RE::PlayerCharacter* a_player)
	{
		return a_player && g_cfg.orbSpell && (a_player->GetEquippedObject(true) == g_cfg.orbSpell || a_player->GetEquippedObject(false) == g_cfg.orbSpell);
	}

	void OrbBindSpell(RE::PlayerCharacter* a_player, const char* a_why)
	{
		if (!a_player || !g_cfg.orbSpell || g_orbBinding) {
			return;
		}
		g_orbBinding = true;
		if (!a_player->HasSpell(g_cfg.orbSpell)) {
			a_player->AddSpell(g_cfg.orbSpell);
		}
		auto* leftSlot = RE::TESForm::LookupByID<RE::BGSEquipSlot>(0x13F43);
		RE::ActorEquipManager::GetSingleton()->EquipSpell(a_player, g_cfg.orbSpell, leftSlot);
		SKSE::log::info("Orb: worn -> spell in the left hand ({})", a_why);
		g_orbBinding = false;
	}

	void OrbUnbindSpell(RE::PlayerCharacter* a_player, const char* a_why)
	{
		if (!a_player || !g_cfg.orbSpell || g_orbBinding) {
			return;
		}
		g_orbBinding = true;
		const bool had = a_player->HasSpell(g_cfg.orbSpell);
		if (had) {
			a_player->RemoveSpell(g_cfg.orbSpell);
		}
		SKSE::log::info("Orb: removed -> spell unequipped{} ({})", had ? " and forgotten" : "", a_why);
		g_orbBinding = false;
	}

	void OrbBindTick(RE::PlayerCharacter* a_player)
	{
		if (!g_cfg.orbArmor || !g_cfg.orbSpell || g_orbBinding) {
			return;
		}
		static Clock::time_point s_last{};
		const auto now = Clock::now();
		if (Seconds(now - s_last) < 1.0) {
			return;
		}
		s_last = now;
		if (OrbWorn(a_player) && !OrbSpellInHand(a_player)) {
			OrbBindSpell(a_player, "tick: worn without the spell");
		}
	}

	class EquipSink : public RE::BSTEventSink<RE::TESEquipEvent>
	{
	public:
		static EquipSink* Get()
		{
			static EquipSink sink;
			return &sink;
		}

		RE::BSEventNotifyControl ProcessEvent(const RE::TESEquipEvent* a_event, RE::BSTEventSource<RE::TESEquipEvent>*) override
		{
			auto* player = Player();
			if (!a_event || !a_event->actor || a_event->actor.get() != player || !g_cfg.orbArmor || !g_cfg.orbSpell || g_orbBinding) {
				return RE::BSEventNotifyControl::kContinue;
			}
			if (a_event->baseObject == g_cfg.orbArmor->GetFormID()) {
				if (a_event->equipped) {
					SKSE::GetTaskInterface()->AddTask([] { OrbBindSpell(Player(), "equip event"); });
				} else {
					SKSE::GetTaskInterface()->AddTask([] { OrbUnbindSpell(Player(), "unequip event"); });
				}
			} else if (a_event->baseObject == g_cfg.orbSpell->GetFormID() && !a_event->equipped) {
				SKSE::GetTaskInterface()->AddTask([] {
					auto* p = Player();
					if (p && OrbWorn(p) && !OrbSpellInHand(p) && !g_orbBinding) {
						g_orbBinding = true;
						RE::ActorEquipManager::GetSingleton()->UnequipObject(p, g_cfg.orbArmor, nullptr, 1, nullptr, true, false, true, false);
						g_orbBinding = false;
						SKSE::log::info("Orb: spell put away -> orb removed");
						OrbUnbindSpell(p, "spell put away");
					}
				});
			}
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	class LoadSink : public RE::BSTEventSink<RE::TESLoadGameEvent>
	{
	public:
		static LoadSink* Get()
		{
			static LoadSink sink;
			return &sink;
		}

		RE::BSEventNotifyControl ProcessEvent(const RE::TESLoadGameEvent*, RE::BSTEventSource<RE::TESLoadGameEvent>*) override
		{
			SKSE::GetTaskInterface()->AddTask([] {
				auto* p = Player();
				if (p && OrbWorn(p) && !OrbSpellInHand(p)) {
					OrbBindSpell(p, "load game: worn without the spell");
				}
			});
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	void ArmEffigies(RE::PlayerCharacter* player, RE::SpellItem* a_spell)
	{
		if (!a_spell || !IsEffigySpell(a_spell->GetFormID())) {
			return;
		}
		{
			g_effigyLoadout.clear();
			for (bool left : { false, true }) {
				if (g_cfg.effigyCastSpell) {
					g_effigyLoadout.push_back(g_cfg.effigyCastSpell);
					break;
				}
				auto* obj = player->GetEquippedObject(left);
				auto* spell = obj ? obj->As<RE::SpellItem>() : nullptr;
				if (CastsWell(spell) &&
					std::find(g_effigyLoadout.begin(), g_effigyLoadout.end(), spell) == g_effigyLoadout.end()) {
					g_effigyLoadout.push_back(spell);
				}
			}
			g_effigyCastAt = Clock::now();
			std::string names;
			for (auto* s : g_effigyLoadout) {
				names += (names.empty() ? "" : ", ") + std::string(s->GetName());
			}
			SKSE::log::info("Twin Effigies cast: the effigies will cast [{}]", names);
		}
	}

	bool IsEffigy(RE::Actor* a_actor)
	{
		auto& c = g_cfg;
		return a_actor && ((c.effigyFaction && a_actor->IsInFaction(c.effigyFaction)) ||
							  (c.effigyBase && a_actor->GetActorBase() == c.effigyBase));
	}

	// 1.38.3 (curator 2026-12-11: "make sure the Effigies only attack hostile enemies"): one test for every target an
	// effigy is sent at, pressed at, or found fighting: alive, not the player, not an effigy, not a teammate or a
	// commanded actor (summons), and hostile to the PLAYER
	bool EffigyFoe(RE::Actor* a_player, RE::Actor* a_effigy, RE::Actor* a)
	{
		return a && a != a_player && a != a_effigy && !a->IsDead() && !IsEffigy(a) && !a->IsPlayerTeammate() && !a->IsCommandedActor() &&
		       a->IsHostileToActor(a_player);
	}

	RE::Actor* EffigyTarget(RE::Actor* a_effigy, RE::Actor* a_player)
	{
		auto ok = [&](RE::Actor* a) {
			return EffigyFoe(a_player, a_effigy, a) && a->GetPosition().GetDistance(a_effigy->GetPosition()) <= g_cfg.effigyRange;
		};
		if (auto target = a_effigy->GetActorRuntimeData().currentCombatTarget.get(); ok(target.get())) {
			return target.get();
		}
		RE::Actor* best = nullptr;
		float      bestD = std::numeric_limits<float>::max();
		for (auto& h : RE::ProcessLists::GetSingleton()->highActorHandles) {
			auto a = h.get();
			if (ok(a.get())) {
				const auto d = a->GetPosition().GetDistance(a_effigy->GetPosition());
				if (d < bestD) {
					bestD = d;
					best = a.get();
				}
			}
		}
		return best;
	}

	// 1.14.1 (GreaseLord, 2026-11-20: "veil wyrm copies spawn in BALD"): Shatterveil's decoy base shvl_DecoyBase has no
	// head parts and its DLL gives each effigy the player's face but not the hair. Every effigy seen once gets the
	// player's hair, facial hair, scars and eyebrows (ChangeHeadPart on the shared base, which also carries the
	// hairline extra parts), the player's hair colour, and a 3D reset so it shows.
	std::set<RE::FormID> g_effigyHaired;

	// 1.21.0 (curator 2026-12-09: "Twin effigies clones are bald if you are hiding helmet"): Helmet Toggle 2 hides the
	// player's headgear through Dynamic Armor Variants, which swaps the helmet's slots 30/31 for a blank ARMO (Helmet
	// Toggle 2.esp|844, no model) and forces the player's head parts shown. Shatterveil dresses each effigy in what
	// the player wears, so the effigy gets the blank: it covers the hair slot, shows nothing, and no DAV variant tells
	// the effigy's head to show. Every worn head/hair-slot armor on an effigy whose addons have no model for its sex
	// is taken off, so the engine draws the hair 1.14.1 gave it. A real (visible) helmet stays, as on the player.
	int EffigyHeadgear(RE::Actor* a_effigy)
	{
		using Slot = RE::BGSBipedObjectForm::BipedObjectSlot;
		auto* base = a_effigy->GetActorBase();
		const int sex = base ? static_cast<int>(base->GetSex()) : 0;
		int removed = 0;
		for (auto slot : { Slot::kHead, Slot::kHair }) {
			auto* armor = a_effigy->GetWornArmor(slot, true);
			if (!armor) {
				continue;
			}
			bool blank = true;
			for (auto* arma : armor->armorAddons) {
				if (!arma) {
					continue;
				}
				const char* model = arma->bipedModels[sex == 1 ? 1 : 0].GetModel();
				if (model && *model) {
					blank = false;
					break;
				}
			}
			if (!blank) {
				continue;
			}
			RE::ActorEquipManager::GetSingleton()->UnequipObject(a_effigy, armor, nullptr, 1, nullptr, true, false, false, false);
			++removed;
			SKSE::log::info("effigy {:08X}: hidden headgear {:08X} ({}) taken off so its hair shows", a_effigy->GetFormID(),
				armor->GetFormID(), armor->GetFormEditorID() ? armor->GetFormEditorID() : "");
		}
		return removed;
	}

	// 1.36.0 (curator 2026-12-11: "make them also use shock attuned bladestaffs"): every effigy seen gets the Arcane
	// Bladestaff in its right hand (added if Shatterveil's dressing left it out, re-equipped whenever something else is
	// held); the OAR storm folder then plays the moveset for the decoy base, and EffigyGraphEventSink casts its payloads
	void EffigyStaff(RE::Actor* a_effigy)
	{
		auto* staff = g_cfg.effigyStaff;
		if (!staff || !a_effigy || a_effigy->IsDead()) {
			return;
		}
		if (a_effigy->GetEquippedObject(false) == staff) {
			return;
		}
		auto inv = a_effigy->GetInventoryCounts();
		if (!inv.contains(staff)) {
			a_effigy->AddObjectToContainer(staff, nullptr, 1, nullptr);
		}
		RE::ActorEquipManager::GetSingleton()->EquipObject(a_effigy, staff, nullptr, 1, nullptr, true, false, false, false);
		SKSE::log::info("effigy {:08X}: {} equipped (was {})", a_effigy->GetFormID(), staff->GetName(),
			a_effigy->GetEquippedObject(false) ? a_effigy->GetEquippedObject(false)->GetName() : "(nothing)");
	}

	void EffigyHair(RE::Actor* a_player)
	{
		auto* pbase = a_player->GetActorBase();
		if (!pbase || (!g_cfg.effigyFaction && !g_cfg.effigyBase)) {
			return;
		}
		for (auto it = g_effigyHaired.begin(); it != g_effigyHaired.end();) {
			auto* a = RE::TESForm::LookupByID<RE::Actor>(*it);
			it = (!a || a->IsDead() || a->IsDeleted() || !a->Is3DLoaded()) ? g_effigyHaired.erase(it) : std::next(it);
		}
		using Type = RE::BGSHeadPart::HeadPartType;
		for (auto& h : RE::ProcessLists::GetSingleton()->highActorHandles) {
			auto a = h.get();
			if (!a || !IsEffigy(a.get()) || a->IsDead() || !a->Is3DLoaded()) {
				continue;
			}
			if (g_effigyHaired.contains(a->GetFormID())) {
				EffigyHeadgear(a.get());   // 1.21.0: Shatterveil may dress it after we first saw it
				EffigyStaff(a.get());      // 1.36.0: and re-arm it
				continue;
			}
			g_effigyHaired.insert(a->GetFormID());
			EffigyStaff(a.get());
			auto* ebase = a->GetActorBase();
			if (!ebase) {
				continue;
			}
			int copied = 0;
			for (std::int8_t i = 0; i < pbase->numHeadParts; ++i) {
				auto* hp = pbase->headParts ? pbase->headParts[i] : nullptr;
				if (!hp) {
					continue;
				}
				const auto type = *hp->type;
				if (type != Type::kHair && type != Type::kFacialHair && type != Type::kScar && type != Type::kEyebrows) {
					continue;
				}
				if (ebase->GetHeadPartByType(type) == hp) {
					continue;
				}
				ebase->ChangeHeadPart(hp);
				++copied;
			}
			if (pbase->headRelatedData && pbase->headRelatedData->hairColor) {
				ebase->SetHairColor(pbase->headRelatedData->hairColor);
			}
			const int bare = EffigyHeadgear(a.get());   // 1.21.0
			if (copied || bare) {
				a->DoReset3D(false);
			}
			SKSE::log::info("effigy {:08X}: {} head part(s) copied from the player", a->GetFormID(), copied);
		}
	}

	// 1.36.1 (curator 2026-12-11: "effigies don't use the bladestaff spell combos, don't follow the player"): the Rage
	// DLL drives them. Every 250 ms, for every live effigy: a status line every 2 s (combat, target, attack state, package,
	// distance); the player's combat target handed to an effigy out of combat (StartCombat); an effigy in combat with its
	// target in reach and no attack running gets attackStart (one in five attackPowerStartInPlace) at most every 0.6 s,
	// so the staff's clips play and their payloads cast; out of combat, past followNudge units its packages are
	// re-evaluated (the follow package) and past followSnap units it is set down behind the player
	struct EffigyDriveState { Clock::time_point status{}, press{}, nudge{}; int aiOn{ 0 }; };
	std::map<RE::FormID, EffigyDriveState> g_effigyDrive;

	// 1.37.0 (log 12:59: every effigy "package 00000000", "drawn false", never a press): Shatterveil runs its decoys with
	// their AI off, so no package (our follow) ever runs and the combat AI never draws or swings; the swings seen were its
	// own. Their AI is switched on here (and again whenever it is found off), the teleport is gone (curator: "follow like
	// a companion"), the staff is drawn as soon as the player or the effigy is in combat, the effigy is turned to face its
	// target and pressed when the target is in reach
	void EffigyDrive(RE::PlayerCharacter* a_player)
	{
		auto* staff = g_cfg.effigyStaff;
		if (!staff) {
			return;
		}
		const auto now = Clock::now();
		for (auto it = g_effigyDrive.begin(); it != g_effigyDrive.end();) {
			auto* e = RE::TESForm::LookupByID<RE::Actor>(it->first);
			it = (!e || e->IsDead() || e->IsDeleted() || !e->Is3DLoaded()) ? g_effigyDrive.erase(it) : std::next(it);
		}
		const auto playerTarget = a_player->GetActorRuntimeData().currentCombatTarget.get();
		for (auto& h : RE::ProcessLists::GetSingleton()->highActorHandles) {
			auto a = h.get();
			if (!a || !IsEffigy(a.get()) || a->IsDead() || !a->Is3DLoaded()) {
				continue;
			}
			auto& st = g_effigyDrive[a->GetFormID()];
			if (!a->IsAIEnabled()) {
				a->EnableAI(true);
				++st.aiOn;
				if (st.aiOn <= 3 || st.aiOn % 40 == 0) {
					SKSE::log::info("effigy {:08X}: AI was off, switched on (time {})", a->GetFormID(), st.aiOn);
				}
			}
			const float dist = a->GetPosition().GetDistance(a_player->GetPosition());
			const bool inCombat = a->IsInCombat();
			auto target = a->GetActorRuntimeData().currentCombatTarget.get();
			const auto attack = a->AsActorState()->GetAttackState();
			auto* proc = a->GetActorRuntimeData().currentProcess;
			auto* pkg = proc ? proc->currentPackage.package : nullptr;
			if (Seconds(now - st.status) >= 2.0) {
				st.status = now;
				auto* base = a->GetActorBase();
				SKSE::log::info("effigy {:08X}: status | {:.0f} from the player | ai {} proc {} | combat {} target {:08X} | attack state {} | weapon state {} | right {} | package {:08X} | base {:08X} faction {} | attunement {:.0f} | player combat {} target {:08X}",
					a->GetFormID(), dist, a->IsAIEnabled(), proc != nullptr, inCombat, target ? target->GetFormID() : 0, static_cast<int>(attack), static_cast<int>(a->AsActorState()->GetWeaponState()),
					a->GetEquippedObject(false) ? a->GetEquippedObject(false)->GetName() : "(none)", pkg ? pkg->GetFormID() : 0,
					base ? base->GetFormID() : 0, g_cfg.effigyFaction && a->IsInFaction(g_cfg.effigyFaction),
					g_cfg.bladestaffGlobal ? g_cfg.bladestaffGlobal->value : -1.0f, a_player->IsInCombat(), playerTarget ? playerTarget->GetFormID() : 0);
			}
			// 1.38.3: an effigy fighting someone who is not hostile to the player (a neutral it was hit by, a companion, a
			// summon) is pulled out of that fight; its own AI may pick up anything that touches it
			if (inCombat && target && !EffigyFoe(a_player, a.get(), target.get())) {
				if (Seconds(now - st.press) >= 1.0) {
					st.press = now;
					a->StopCombat();
					SKSE::log::info("effigy {:08X}: combat with {:08X} stopped (not hostile to the player)", a->GetFormID(), target->GetFormID());
				}
				continue;
			}
			const bool fighting = inCombat || a_player->IsInCombat();
			// 1.38.0: the melee style on the combat controller (the base is the player's: no record of ours reaches it)
			if (g_cfg.effigyStyle) {
				if (auto* cc = a->GetActorRuntimeData().combatController; cc && cc->combatStyle != g_cfg.effigyStyle) {
					cc->combatStyle = g_cfg.effigyStyle;
					SKSE::log::info("effigy {:08X}: combat style set", a->GetFormID());
				}
			}
			if (!inCombat && a_player->IsInCombat()) {
				RE::Actor* foe = EffigyFoe(a_player, a.get(), playerTarget.get()) ? playerTarget.get() : EffigyTarget(a.get(), a_player);   // 1.38.3: hostile to the player, never a teammate/summon
				if (foe && Seconds(now - st.press) >= 1.0) {
					st.press = now;
					a->StartCombat(foe);
					SKSE::log::info("effigy {:08X}: sent against {:08X} ({})", a->GetFormID(), foe->GetFormID(), foe == playerTarget.get() ? "the player's target" : "the nearest foe");
				}
			}
			if (fighting && a->GetEquippedObject(false) == staff) {
				if (!a->IsWeaponDrawn()) {
					if (Seconds(now - st.press) >= 1.0) {
						st.press = now;
						a->DrawWeaponMagicHands(true);
						SKSE::log::info("effigy {:08X}: staff drawn (state {})", a->GetFormID(), static_cast<int>(a->AsActorState()->actorState2.weaponState));
					}
					continue;
				}
				RE::Actor* foe = EffigyFoe(a_player, a.get(), target.get()) ? target.get() : EffigyTarget(a.get(), a_player);   // 1.38.3
				if (foe) {
					const float reach = foe->GetPosition().GetDistance(a->GetPosition());
					if (reach <= 220.0f && attack == RE::ATTACK_STATE_ENUM::kNone && Seconds(now - st.press) >= 0.6) {
						st.press = now;
						const auto d = foe->GetPosition() - a->GetPosition();
						a->SetHeading(std::atan2(d.x, d.y));
						const bool power = (std::rand() % 5) == 0;
						const bool ok = a->NotifyAnimationGraph(power ? "attackPowerStartInPlace" : "attackStart");
						SKSE::log::info("effigy {:08X}: pressed {} at {:.0f} on {:08X} ({})", a->GetFormID(), power ? "power attack" : "attack", reach, foe->GetFormID(), ok ? "taken" : "refused");
					}
				}
				continue;
			}
			// 1.38.0: the follow package handed to the effigy itself (PutCreatedPackage, the engine's own way of giving an
			// actor a package no record of its own carries), whenever something else is current out of combat
			if (!fighting && g_cfg.effigyFollow && pkg != g_cfg.effigyFollow && Seconds(now - st.nudge) >= 2.0) {
				st.nudge = now;
				a->PutCreatedPackage(g_cfg.effigyFollow, false, true, true);
				a->EvaluatePackage(true, false);
				auto* after = proc ? proc->currentPackage.package : nullptr;
				SKSE::log::info("effigy {:08X}: follow package given (was {:08X}, now {:08X}), {:.0f} from the player", a->GetFormID(),
					pkg ? pkg->GetFormID() : 0, after ? after->GetFormID() : 0, dist);
			}
		}
	}

	// 1.38.2 diagnostic: the life of the watched effects on the player (the blizzard: its storm vanished ~6 s into a 30 s cast)
	struct WatchState { bool on{ false }; Clock::time_point last{}; float elapsed{ 0 }, duration{ 0 }; std::uint32_t flags{ 0 }; std::uint32_t cond{ 0 }; };
	std::map<RE::FormID, WatchState> g_watch;
	void WatchTick(RE::PlayerCharacter* a_player)
	{
		if (g_cfg.bladestaffWatch.empty()) {
			return;
		}
		const auto now = Clock::now();
		auto* list = a_player->AsMagicTarget()->GetActiveEffectList();
		for (auto* w : g_cfg.bladestaffWatch) {
			auto& st = g_watch[w->GetFormID()];
			RE::ActiveEffect* found = nullptr;
			if (list) {
				for (auto* ae : *list) {
					if (ae && ae->GetBaseObject() == w && !ae->flags.any(RE::ActiveEffect::Flag::kDispelled)) {
						found = ae;
						break;
					}
				}
			}
			if (found) {
				if (!st.on) {
					st.on = true; st.last = now;
					SKSE::log::info("watch {}: ON | duration {:.1f} magnitude {:.1f} | flags {:08X} | spell {} | caster {:08X}", w->GetFormID() & 0xFFFFFF, found->duration, found->magnitude,
						found->flags.underlying(), found->spell ? found->spell->GetName() : "?", found->GetCasterActor() ? found->GetCasterActor()->GetFormID() : 0);
				} else if (Seconds(now - st.last) >= 2.0) {
					st.last = now;
					SKSE::log::info("watch {}: {:.1f} / {:.1f} s | flags {:08X} | condition {:08X}", w->GetFormID() & 0xFFFFFF, found->elapsedSeconds, found->duration, found->flags.underlying(), found->conditionStatus.underlying());
				}
				st.elapsed = found->elapsedSeconds; st.duration = found->duration; st.flags = found->flags.underlying(); st.cond = found->conditionStatus.underlying();
			} else if (st.on) {
				st.on = false;
				// a dispelled one may still be in the list for a frame: say so
				RE::ActiveEffect* dead = nullptr;
				if (list) {
					for (auto* ae : *list) {
						if (ae && ae->GetBaseObject() == w) { dead = ae; break; }
					}
				}
				SKSE::log::info("watch {}: OFF after {:.1f} of {:.1f} s | last flags {:08X} condition {:08X}{}", w->GetFormID() & 0xFFFFFF, st.elapsed, st.duration, st.flags, st.cond,
					dead ? fmt::format(" | dispelled flag set (flags {:08X})", dead->flags.underlying()) : " | gone from the list");
			}
		}
	}

	void EffigyTick(RE::Actor* a_player)
	{
		auto& c = g_cfg;
		if (c.effigySpells.empty()) {
			return;
		}
		EffigyHair(a_player);
		if (auto* pc = Player(); pc && a_player == pc) {   // 1.36.2: As<PlayerCharacter>() came back null here (1.36.1 never drove them)
			EffigyDrive(pc);
			WatchTick(pc);
		}
		const auto now = Clock::now();
		// new effigies: the ones that appear just after a Twin Effigies cast take that cast's spells
		if (!g_effigyLoadout.empty() && Seconds(now - g_effigyCastAt) <= c.effigySpawnWindow) {
			for (auto& h : RE::ProcessLists::GetSingleton()->highActorHandles) {
				auto a = h.get();
				if (a && IsEffigy(a.get()) && !a->IsDead() && !g_effigies.contains(a->GetFormID())) {
					g_effigies[a->GetFormID()] = { g_effigyLoadout, now + std::chrono::milliseconds(750), 0 };
					SKSE::log::info("effigy {:08X}: casts {} spell(s)", a->GetFormID(), g_effigyLoadout.size());
				}
			}
		}
		for (auto it = g_effigies.begin(); it != g_effigies.end();) {
			auto* e = RE::TESForm::LookupByID<RE::Actor>(it->first);
			if (!e || e->IsDead() || e->IsDisabled() || e->IsDeleted() || !e->Is3DLoaded()) {
				it = g_effigies.erase(it);
				continue;
			}
			auto& st = it->second;
			if (now >= st.next && !st.spells.empty()) {
				if (auto* target = EffigyTarget(e, a_player)) {
					auto* spell = st.spells[st.turn++ % st.spells.size()];
					auto* at = spell->GetDelivery() == RE::MagicSystem::Delivery::kSelf ? e : target;
					e->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant)
						->CastSpellImmediate(spell, false, at, 1.0f, false, 0.0f, a_player);
					st.next = now + std::chrono::milliseconds(static_cast<long long>(c.effigyCastEvery * 1000));
				} else {
					st.next = now + std::chrono::milliseconds(500);
				}
			}
			++it;
		}
	}

	// ---- The player's allies never fight each other (1.44.0, curator 2026-12-26: "the utility droid and power armor started
	// fighting each other. stop this from happening to any allied creatures"). Teammates only share PlayerFaction, which has no
	// reaction to itself, so the game took them for strangers: the armor's swing at Tyr clipped the droid and the two fought on
	// (log 14:29:07). Every tick, each living teammate, summon of the player's or of a teammate's, and effigy
	//   - joins ZP_PlayerAllies (an ally of itself) and ignores friendly hits, the pair Enderal's own companions and the Fog
	//     Wood's hordes rely on: a stray blow no longer starts a fight;
	//   - is pulled out of combat if its target is another ally (a fight already running, a save made during one, a frenzy).
	// Someone who leaves the player's side leaves the faction. Fights with the player are the game's business.
	bool IsAlly(RE::Actor* a_player, RE::Actor* a_actor)
	{
		if (!a_actor || a_actor == a_player) {
			return false;
		}
		if (a_actor->IsPlayerTeammate() || IsEffigy(a_actor)) {
			return true;
		}
		if (!a_actor->IsCommandedActor()) {
			return false;
		}
		const auto by = a_actor->GetCommandingActor();
		return by && (by.get() == a_player || by->IsPlayerTeammate() || IsEffigy(by.get()));
	}

	std::map<RE::FormID, Clock::time_point> g_allyStopped;   // allies pulled out of a fight with an ally -> when

	void AllyTick(RE::Actor* a_player)
	{
		constexpr auto kIgnore = static_cast<std::uint32_t>(RE::TESObjectREFR::RecordFlags::kIgnoreFriendlyHits);
		auto* faction = g_cfg.allyFaction;
		const auto now = Clock::now();
		std::vector<std::pair<RE::NiPointer<RE::Actor>, RE::NiPointer<RE::Actor>>> fights;
		for (auto& h : RE::ProcessLists::GetSingleton()->highActorHandles) {
			auto a = h.get();
			if (!a || a.get() == a_player || a->IsDead() || a->IsDeleted()) {
				continue;
			}
			if (!IsAlly(a_player, a.get())) {
				if (faction && a->IsInFaction(faction)) {
					a->RemoveFromFaction(faction);
					a->formFlags &= ~kIgnore;
					SKSE::log::info("allies: {:08X} '{}' left the player's side", a->GetFormID(), a->GetName());
				}
				continue;
			}
			const bool ignored = (a->formFlags & kIgnore) != 0;
			a->formFlags |= kIgnore;
			if (faction && !a->IsInFaction(faction)) {
				a->AddToFaction(faction, 0);
				SKSE::log::info("allies: {:08X} '{}' joined (ignored friendly hits before: {})", a->GetFormID(), a->GetName(), ignored);
			}
			if (a->IsInCombat()) {
				auto target = a->GetActorRuntimeData().currentCombatTarget.get();
				if (target && IsAlly(a_player, target.get())) {
					fights.emplace_back(a, target);
				}
			}
		}
		for (auto& [a, target] : fights) {   // after the loop: stopping combat may move actors between the lists
			auto& last = g_allyStopped[a->GetFormID()];
			if (Seconds(now - last) < 1.0) {
				continue;
			}
			last = now;
			a->StopCombat();
			SKSE::log::info("allies: {:08X} '{}' stopped fighting {:08X} '{}'", a->GetFormID(), a->GetName(), target->GetFormID(), target->GetName());
		}
		if (g_allyStopped.size() > 64) {
			std::erase_if(g_allyStopped, [&](auto& kv) { return Seconds(now - kv.second) > 5.0; });
		}
	}

	// every 250 ms on the main thread: sprint memory, fading, combat end, Vehemence's end
	// 1.13.0 (curator 2026-11-16: "Firearms perks are working on Bows"): bPerkQuickdraw / bPerkQuickShot follow
	// our perk AND a crossbow-type weapon (Ordo's muskets) in the right hand. The engine wrote them once, from the
	// perk entries' conditions at graph initialisation, so a musket held at load left them on for every bow after.
	// Enderal's own Rapid Shot / Ranger set the same flags for bows too: with one of those the engine's value stands.
	void GraphFlagsTick(RE::PlayerCharacter* a_player)
	{
		if (g_cfg.graphFlags.empty()) {
			return;
		}
		bool musket = false;
		if (auto* obj = a_player->GetEquippedObject(false)) {
			if (auto* weap = obj->As<RE::TESObjectWEAP>()) {
				musket = weap->IsCrossbow();
			}
		}
		for (auto& f : g_cfg.graphFlags) {
			if (f.enderal && a_player->HasPerk(f.enderal)) {
				continue;
			}
			const bool want = f.ours && a_player->HasPerk(f.ours) && musket;
			bool cur = false;
			if (!a_player->GetGraphVariableBool(f.variable, cur) || cur == want) {
				continue;
			}
			a_player->SetGraphVariableBool(f.variable, want);
			SKSE::log::info("Firearms: {} {} -> {} (musket in hand: {})", f.variable.c_str(), cur, want, musket);
		}
	}

	// 1.15.1 Surrounded (curator 2026-11-20: "make surrounded regen the stamina immediately instead of when the regen
	// decay is ready"): the ability's Papyrus OnUpdate paid 2 Stamina once a second, on Papyrus's own clock, which in a
	// busy fight runs late. Now the player holding the perk, in combat, with minEnemies living hostiles within radius,
	// gets perSecond x the tick's length restored straight into the damage pool here, on the main thread, every tick.
	bool              g_surroundedOn = false;
	Clock::time_point g_surroundedLast{};

	void SurroundedTick(RE::PlayerCharacter* a_player)
	{
		auto* perk = g_cfg.surroundedPerk;
		const auto now = Clock::now();
		const auto dt = g_surroundedLast.time_since_epoch().count() ? std::min(Seconds(now - g_surroundedLast), 1.0) : 0.25;
		g_surroundedLast = now;
		bool on = false;
		if (perk && a_player->HasPerk(perk) && a_player->IsInCombat()) {
			int n = 0;
			const auto pos = a_player->GetPosition();
			for (auto& h : RE::ProcessLists::GetSingleton()->highActorHandles) {
				auto a = h.get();
				if (!a || a.get() == a_player || a->IsDead() || !a->IsHostileToActor(a_player)) {
					continue;
				}
				if (a->GetPosition().GetDistance(pos) <= g_cfg.surroundedRadius && ++n >= g_cfg.surroundedMin) {
					break;
				}
			}
			on = n >= g_cfg.surroundedMin;
		}
		if (on) {
			a_player->AsActorValueOwner()->RestoreActorValue(RE::ActorValue::kStamina, static_cast<float>(g_cfg.surroundedPerSecond * dt));
		}
		if (on != g_surroundedOn) {
			g_surroundedOn = on;
			SKSE::log::info("Surrounded: {} ({}+ hostiles within {}): Stamina {:.1f}", on ? "paying" : "stopped", g_cfg.surroundedMin,
				g_cfg.surroundedRadius, a_player->AsActorValueOwner()->GetActorValue(RE::ActorValue::kStamina));
		}
	}

	void Tick()
	{
		auto* player = Player();
		const bool paused = RE::UI::GetSingleton()->GameIsPaused();
		if (player && player->Is3DLoaded() && !paused) {
			GraphFlagsTick(player);
			HoldBladestaff(false, "tick");   // 1.23.0: equipped while drawn, a loaded save, a rebuilt 3D
			HoldBladestaff(true, "tick");
			StanceAttuneTick(player);
			HideStaffTick(player);
			SprintDodgeTick(player);
			SurroundedTick(player);
			OrbFlareTick(player);   // 1.53.0 (curator 2026-12-31: the orb 'glows / flares with energy' while casting)
			OrbBindTick(player);   // 1.56.0 (curator 2026-12-31: the orb is a worn item that puts a hidden spell in the left hand; its cast picks the payload)
			EffigyTick(player);
			AllyTick(player);
			if (g_bladeOn && Clock::now() >= g_bladeUntil) {
				BladeOff("timed out");
			}
		}
		MeterKeepOpen();
		if (auto view = MeterView()) {
			MeterSetUp();
			if (g_rage > 0 && !g_meterShown) {
				MeterUpdate(g_rage, MaxRage());   // after a reopen's layout hid it
			}
			if (g_meterShown && g_rage == 0 && Seconds(Clock::now() - g_meterZeroSince) >= kMeterHideDelay) {
				MeterCall("main.doHide");
				g_meterShown = false;
			}
			view->SetVisible(!paused && !HudHidden());   // always open: keep it out of the inventory, map and other menus, and hidden with the HUD (1.16.1)
			// 1.16.1: Casting Bar 4.0 (closed source, Nexus 80455) draws three slot menus Ultimate Immersion Toggle never heard
			// of; mirror the HUD's _root._alpha onto them the way the toggle does for the menus it knows (curator: "make the
			// casting bar, Rage and Shadow meter also hide with Ultimate Immersion Toggle"). Re-asserted once a second while
			// hidden, in case a slot reloads its movie.
			{
				static bool s_last = false;
				static Clock::time_point s_at{};
				const bool hidden = HudHidden();
				if (hidden != s_last || (hidden && Seconds(Clock::now() - s_at) >= 1.0)) {
					s_last = hidden;
					s_at = Clock::now();
					auto* ui = RE::UI::GetSingleton();
					for (const auto name : { "CastingBar"sv, "CastingBar_Left"sv, "CastingBar_Center"sv, "CastingBar_Right"sv }) {
						if (auto menu = ui->GetMenu(name); menu && menu->uiMovie) {
							RE::GFxValue alpha(hidden ? 0.0 : 100.0);
							menu->uiMovie->SetVariable("_root._alpha", alpha);
						}
					}
				}
			}
		}
		if (!g_cfg.ready || !player || !player->Is3DLoaded() || paused) {
			return;
		}
		const auto now = Clock::now();
		if (player->AsActorState()->IsSprinting()) {
			g_lastSprint = now;
		}
		if (g_vehemenceOn && !VehemenceActive()) {
			g_vehemenceOn = false;
			SetRage(0, "Vehemence ended");
		}
		if (g_rage == 0) {
			return;
		}
		// out of combat for CombatGrace - counted from the later of leaving combat and the last hit. 1.0.0 counted from
		// leaving combat only, and a fight the game had not flagged as combat yet (the first swings) had no such moment,
		// so Rage reset within 0.25 s of being built (5 -> 0 mid-fight in the first test).
		const bool inCombat = player->IsInCombat();
		if (!inCombat) {
			if (g_wasInCombat) {
				g_outOfCombatSince = now;
			}
			const auto since = std::max(g_outOfCombatSince, g_lastHit);
			if (Seconds(now - since) >= g_cfg.combatGrace) {
				SetRage(0, "out of combat");
			}
		}
		g_wasInCombat = inCombat;
		const double every = g_cfg.fadeEvery * (Untempered() ? 2.0 : 1.0);
		if (!VehemenceActive() && Seconds(now - g_lastHit) >= g_cfg.fadeAfter && Seconds(now - g_lastFade) >= every) {
			g_lastFade = now;
			SetRage(g_rage - 1, "fading");
		}
	}

	void StartTicker()
	{
		if (g_running.exchange(true)) {
			return;
		}
		std::thread([] {
			while (g_running) {
				std::this_thread::sleep_for(250ms);
				SKSE::GetTaskInterface()->AddTask([] { Tick(); });
			}
		}).detach();
		std::thread([] {   // Arcane Arsenal's arrows follow the draw and the launch closely
			while (g_running) {
				std::this_thread::sleep_for(20ms);
				SKSE::GetTaskInterface()->AddTask([] { ArsenalTick(); WhiffTick(); VeilTick(); VeilEndTick(); ReformTick(); MistTick(); OrbHandsTick(); OrbCloudsTick(); OrbWhisperTick(); OrbHoldTick(); });   // 1.59.0: the orb's hands need near-frame cadence; 1.60.0: the clouds too
			}
		}).detach();
	}

	void OnMessage(SKSE::MessagingInterface::Message* a_msg)
	{
		switch (a_msg->type) {
		case SKSE::MessagingInterface::kPostPostLoad:   // 1.68.0: TDM's API (every plugin has loaded)
			g_tdm = static_cast<TDM_API::IVTDM1*>(TDM_API::RequestPluginAPI(TDM_API::InterfaceVersion::V1));
			SKSE::log::info("Orb: True Directional Movement API {}", g_tdm ? "acquired (its target lock aims the orb's spells)" : "not available");
			break;
		case SKSE::MessagingInterface::kDataLoaded:
			LoadConfig();
			FWSpearOrigin::Install();   // 1.62.0: every SKSE DLL is loaded by now
			RE::ScriptEventSourceHolder::GetSingleton()->AddEventSink<RE::TESHitEvent>(HitSink::Get());
			RE::ScriptEventSourceHolder::GetSingleton()->AddEventSink<RE::TESDeathEvent>(DeathSink::Get());
			RE::ScriptEventSourceHolder::GetSingleton()->AddEventSink<RE::TESSpellCastEvent>(CastSink::Get());
			RE::ScriptEventSourceHolder::GetSingleton()->AddEventSink<RE::TESMagicEffectApplyEvent>(ApplySink::Get());
			RE::ScriptEventSourceHolder::GetSingleton()->AddEventSink<RE::TESEquipEvent>(EquipSink::Get());   // 1.56.0 (curator 2026-12-31: the orb is a worn item that puts a hidden spell in the left hand; its cast picks the payload)
			RE::ScriptEventSourceHolder::GetSingleton()->AddEventSink<RE::TESLoadGameEvent>(LoadSink::Get());   // 1.56.0 (curator 2026-12-31: the orb is a worn item that puts a hidden spell in the left hand; its cast picks the payload)
			InstallWardHook();
			InstallBladestaffDodgeHook();
			ReadTkDodgeIni();
			if (auto* idm = RE::BSInputDeviceManager::GetSingleton()) {
				idm->AddEventSink(InputSink::Get());
			}
			if (std::filesystem::exists("Data/Interface/oxygenMeter2.swf")) {
				RE::UI::GetSingleton()->Register(kMeterMenu, RageMeter::Create);
				g_meterRegistered = true;
			} else {
				SKSE::log::warn("Interface/oxygenMeter2.swf not found (Oxygen Meter 2 not installed): no Rage meter");
			}
			StartTicker();
			break;
		case SKSE::MessagingInterface::kSaveGame:
			StopAllArrowArts();   // sent on the main thread before the save is written
			break;
		case SKSE::MessagingInterface::kPostLoadGame:
		case SKSE::MessagingInterface::kNewGame:
			MeterOpen();
			SKSE::GetTaskInterface()->AddTask([] {
				g_rage = 0;
				g_vehemenceOn = false;
				g_effigies.clear();
				g_effigyLoadout.clear();
				{
					std::scoped_lock lock{ g_lightningLock };
					g_lightningHits.clear();
					g_lightningCharged.clear();
				}
				g_bladeOn = false;
				g_wardCharges = 0;
				StopAllArrowArts();
				if (g_cfg.bladeAbility && Player()->HasSpell(g_cfg.bladeAbility)) {
					Player()->RemoveSpell(g_cfg.bladeAbility);   // an ability is saved with the game
				}
				// 1.40.0: Sorcery's retired talents (Blink Step, Orbit Ward, Drowning Orb, Gravity Well, Veil Wyrm) leave the
				// save: perk off (its abilities with it) and one Prophecy point back each, their spells and shout removed
				if (auto* player = Player()) {
					int refunded = 0;
					for (auto& [name, perk] : g_cfg.retiredPerks) {
						if (player->HasPerk(perk)) {
							player->RemovePerk(perk);
							++refunded;
							SKSE::log::info("retired talent {} ({:08X}) removed from the player", name, perk->GetFormID());
						}
					}
					for (auto& [name, spell] : g_cfg.retiredSpells) {
						if (player->HasSpell(spell)) {
							player->RemoveSpell(spell);
							SKSE::log::info("retired talent spell {} ({:08X}) removed from the player", name, spell->GetFormID());
						}
					}
					if (auto* base = player->GetActorBase(); base && base->actorEffects) {   // TESSpellList::SpellData, where AddShout puts them
						for (auto& [name, shout] : g_cfg.retiredShouts) {
							if (base->actorEffects->RemoveShout(shout)) {
								SKSE::log::info("retired talent shout {} ({:08X}) removed from the player", name, shout->GetFormID());
							}
						}
					}
					if (refunded > 0 && g_cfg.retiredPoints) {
						g_cfg.retiredPoints->value += static_cast<float>(refunded);
						RE::SendHUDMessage::ShowHUDMessage(fmt::format("Prophecy: {} retired talent(s) forgotten, {} point(s) refunded.", refunded, refunded).c_str());
						SKSE::log::info("retired talents: {} point(s) refunded, ZP_ProphecyPoints now {:.0f}", refunded, g_cfg.retiredPoints->value);
					}
				}
				Publish();
			});
			break;
		default:
			break;
		}
	}
}

// Papyrus natives (script ZP_Aim, src/Prophecy/Scripts/source/ZP_Aim.psc). 1.10.0 (2026-11-15), for Whisper's Soul
// Cleave (curator: "make the projectile from the power attack fire where the player is aiming rather than always just
// horizontal to the player"): Papyrus has no camera, and in third person TDM turns the body away from the crosshair
// (bFaceCrosshairWhileAttacking = 0 in the list), so the player's own angles are not the aim.
namespace AimNatives
{
	// The render camera's position (WorldRootCamera) and its forward axis (the camera root's +Y), the frame
	// SpellAimTrace measured shots against: { x, y, z, forward x, y, z }, or empty with no camera.
	std::vector<float> CameraAim(RE::StaticFunctionTag*)
	{
		auto* camera = RE::PlayerCamera::GetSingleton();
		auto* world = RE::Main::WorldRootCamera();
		if (!camera || !camera->cameraRoot || !world) {
			return {};
		}
		const auto& r = camera->cameraRoot->world.rotate;
		const auto& p = world->world.translate;
		return { p.x, p.y, p.z, r.entry[0][1], r.entry[1][1], r.entry[2][1] };
	}

	// 1.11.0 (2026-11-16), for Caldera's eruption (curator: "make sure the Volcano spawns on the ground, sometimes it
	// spawns waist height"): rays straight down on the pathing-pick layer (L_PATHINGPICK: never bipeds, character
	// controllers, props or clutter, so actors and loose objects are not ground). 1.12.0 (curator, the same evening:
	// "make the fissures spawn on the ground sometimes they float up"; the log's first eruption on a dead goblin found
	// "ground" 20 units above the body): the pathing pick also meets trees, water, invisible walls, collision boxes,
	// large debris and the transparent layers, so a ray now passes through those and stops only on these.
	bool IsGroundLayer(RE::COL_LAYER a_layer)
	{
		switch (a_layer) {
		case RE::COL_LAYER::kUnidentified:
		case RE::COL_LAYER::kStatic:
		case RE::COL_LAYER::kAnimStatic:
		case RE::COL_LAYER::kTerrain:
		case RE::COL_LAYER::kGround:
			return true;
		default:
			return false;
		}
	}


	struct GroundHit
	{
		bool                hit{ false };
		float               z{ 0.0f };
		RE::COL_LAYER       layer{ RE::COL_LAYER::kUnidentified };
		std::uint32_t       refID{ 0 };
		std::uint32_t       baseID{ 0 };
		std::vector<int>    skipped;  // the layers passed through
	};
	// One ray from a_top down to a_bottom at (a_x, a_y); a hit on any other layer restarts it just below that hit
	// (at most 8 times). The VM thread and the task queue call it, so the world is read-locked (BSReadWriteLock
	// readers nest; the engine's step takes it for writing).
	GroundHit CastGround(RE::bhkWorld* a_world, float a_x, float a_y, float a_top, float a_bottom)
	{
		GroundHit out;
		const float s = RE::bhkWorld::GetWorldScale();
		float top = a_top;
		for (int i = 0; i < 8 && top > a_bottom; ++i) {
			RE::bhkPickData pick;
			pick.rayInput.from = RE::hkVector4(a_x * s, a_y * s, top * s, 0.0f);
			pick.rayInput.to = RE::hkVector4(a_x * s, a_y * s, a_bottom * s, 0.0f);
			pick.rayInput.filterInfo.SetCollisionLayer(RE::COL_LAYER::kPathPick);
			{
				RE::BSReadLockGuard lock(a_world->worldLock);
				a_world->PickObject(pick);
			}
			if (!pick.rayOutput.HasHit()) {
				return out;
			}
			const float z = top - (top - a_bottom) * pick.rayOutput.hitFraction;
			const auto layer = pick.rayOutput.rootCollidable->GetCollisionLayer();
			if (IsGroundLayer(layer)) {
				out.hit = true;
				out.z = z;
				out.layer = layer;
				if (auto* ref = RE::TESHavokUtilities::FindCollidableRef(*pick.rayOutput.rootCollidable)) {
					out.refID = ref->GetFormID();
					out.baseID = ref->GetBaseObject() ? ref->GetBaseObject()->GetFormID() : 0;
				}
				return out;
			}
			out.skipped.push_back(static_cast<int>(layer));
			top = z - 0.5f;
		}
		return out;
	}

	float GroundZ(RE::bhkWorld* a_world, float a_x, float a_y, float a_top, float a_bottom)
	{
		const auto h = CastGround(a_world, a_x, a_y, a_top, a_bottom);
		return h.hit ? h.z : -1.0e9f;
	}

	std::string Skipped(const GroundHit& a_hit)
	{
		std::string s;
		for (const int l : a_hit.skipped) {
			s += (s.empty() ? "" : ",") + std::to_string(l);
		}
		return s.empty() ? "none" : s;
	}

	// The ground straight below a reference: one CastGround from a_up above its position to a_down below.
	// { z, layer } of the ground hit, or empty with no world or no ground; each call logged.
	std::vector<float> GroundBelow(RE::StaticFunctionTag*, RE::TESObjectREFR* a_ref, float a_up, float a_down)
	{
		if (!a_ref || a_up + a_down <= 0.0f) {
			return {};
		}
		auto* cell = a_ref->GetParentCell();
		auto* world = cell ? cell->GetbhkWorld() : nullptr;
		if (!world) {
			return {};
		}
		const auto p = a_ref->GetPosition();
		const auto h = CastGround(world, p.x, p.y, p.z + a_up, p.z - a_down);
		SKSE::log::info("GroundBelow {:08X} at z {:.1f}: {} (layer {}, ref {:08X} base {:08X}; passed through layers {})",
			a_ref->GetFormID(), p.z, h.hit ? "ground " + std::to_string(h.z) : std::string("no ground"),
			static_cast<int>(h.layer), h.refID, h.baseID, Skipped(h));
		if (!h.hit) {
			return {};
		}
		return { h.z, static_cast<float>(h.layer) };
	}

	// 1.12.0: lays a flat, disk-shaped reference (Caldera's cracked field, 300 units across) on the ground's slope: a
	// flat disk on a slope floats on its downhill side. CastGround at its centre and on two rings (0.45 and 0.9 of
	// a_radius, 8 points each, from as high as a 40-degree slope reaches), a least-squares plane through the hits, then
	// again without the points more than 24 units off it (a rock, a wall, a ledge); its 3D turned so its +Z is the
	// plane's normal (the spin the script gave it kept, at most 35 degrees of tilt) and its centre a_lift above the
	// plane. The 3D is changed in place (the engine rebuilds it from the reference's angle only on a move or a reload:
	// the field lives 7 seconds) on the main thread (a task). False when it cannot start (no reference or 3D).
	bool LayOnGround(RE::StaticFunctionTag*, RE::TESObjectREFR* a_ref, float a_radius, float a_lift)
	{
		if (!a_ref || a_radius <= 0.0f || !a_ref->Get3D()) {
			return false;
		}
		auto handle = a_ref->CreateRefHandle();
		SKSE::GetTaskInterface()->AddTask([handle, a_radius, a_lift]() {
			auto ref = handle.get();
			auto* root = ref ? ref->Get3D() : nullptr;
			auto* cell = ref ? ref->GetParentCell() : nullptr;
			auto* world = cell ? cell->GetbhkWorld() : nullptr;
			if (!root || !world) {
				SKSE::log::info("LayOnGround: the reference or its 3D is gone");
				return;
			}
			const auto c = root->world.translate;
			struct P { float x, y, z; };
			std::vector<P> pts;
			int missed = 0;
			auto sample = [&](float a_x, float a_y, float a_reach) {
				const auto h = CastGround(world, a_x, a_y, c.z + a_reach, c.z - a_reach - 64.0f);
				if (h.hit) {
					pts.push_back({ a_x - c.x, a_y - c.y, h.z });
				} else {
					++missed;
				}
			};
			sample(c.x, c.y, 64.0f);
			constexpr float kPi = 3.14159265f;
			for (const float frac : { 0.45f, 0.9f }) {
				const float r = a_radius * frac;
				for (int k = 0; k < 8; ++k) {
					const float a = (static_cast<float>(k) + (frac > 0.5f ? 0.5f : 0.0f)) * 2.0f * kPi / 8.0f;
					sample(c.x + r * std::cos(a), c.y + r * std::sin(a), r * 0.84f + 48.0f);   // tan 40 = 0.84
				}
			}
			// z = p0 + p1 x + p2 y by least squares (x, y relative to the centre)
			auto fit = [](const std::vector<P>& a_pts, float a_out[3]) {
				double m[3][4] = {};
				for (const auto& q : a_pts) {
					const double v[3] = { 1.0, q.x, q.y };
					for (int i = 0; i < 3; ++i) {
						for (int j = 0; j < 3; ++j) {
							m[i][j] += v[i] * v[j];
						}
						m[i][3] += v[i] * q.z;
					}
				}
				for (int i = 0; i < 3; ++i) {   // Gauss-Jordan with partial pivoting
					int piv = i;
					for (int r = i + 1; r < 3; ++r) {
						if (std::abs(m[r][i]) > std::abs(m[piv][i])) {
							piv = r;
						}
					}
					if (std::abs(m[piv][i]) < 1e-9) {
						return false;
					}
					for (int j = 0; j < 4; ++j) {
						std::swap(m[i][j], m[piv][j]);
					}
					for (int r = 0; r < 3; ++r) {
						if (r != i) {
							const double f = m[r][i] / m[i][i];
							for (int j = i; j < 4; ++j) {
								m[r][j] -= f * m[i][j];
							}
						}
					}
				}
				for (int i = 0; i < 3; ++i) {
					a_out[i] = static_cast<float>(m[i][3] / m[i][i]);
				}
				return true;
			};
			float pl[3] = { 0.0f, 0.0f, 0.0f };
			std::size_t used = pts.size();
			bool ok = pts.size() >= 5 && fit(pts, pl);
			if (ok) {
				std::vector<P> keep;
				for (const auto& q : pts) {
					if (std::abs(q.z - (pl[0] + pl[1] * q.x + pl[2] * q.y)) <= 24.0f) {
						keep.push_back(q);
					}
				}
				float pl2[3];
				if (keep.size() >= 5 && fit(keep, pl2)) {
					std::copy(pl2, pl2 + 3, pl);
					used = keep.size();
				}
			}
			if (!ok) {
				SKSE::log::info("LayOnGround {:08X}: {} ground points, {} missed: left flat", ref->GetFormID(),
					pts.size(), missed);
				return;
			}
			// the plane's normal, at most 35 degrees from up
			const float maxSlope = std::tan(35.0f * kPi / 180.0f);
			float gx = pl[1];
			float gy = pl[2];
			const float g = std::sqrt(gx * gx + gy * gy);
			if (g > maxSlope) {
				gx *= maxSlope / g;
				gy *= maxSlope / g;
			}
			RE::NiPoint3 n{ -gx, -gy, 1.0f };
			n /= n.Length();
			// the rotation taking up to n (Rodrigues, about up x n), then the 3D's own rotation (the script's spin)
			const float cosA = n.z;
			const float sinA = std::sqrt(std::max(0.0f, 1.0f - cosA * cosA));
			RE::NiMatrix3 align;   // identity
			if (sinA > 1e-5f) {
				const float kx = -n.y / sinA;
				const float ky = n.x / sinA;
				const float v = 1.0f - cosA;
				align.entry[0][0] = cosA + kx * kx * v;
				align.entry[0][1] = kx * ky * v;
				align.entry[0][2] = ky * sinA;
				align.entry[1][0] = kx * ky * v;
				align.entry[1][1] = cosA + ky * ky * v;
				align.entry[1][2] = -kx * sinA;
				align.entry[2][0] = -ky * sinA;
				align.entry[2][1] = kx * sinA;
				align.entry[2][2] = cosA;
			}
			RE::NiMatrix3 rot;
			for (int i = 0; i < 3; ++i) {
				for (int j = 0; j < 3; ++j) {
					rot.entry[i][j] = align.entry[i][0] * root->local.rotate.entry[0][j] +
					                  align.entry[i][1] * root->local.rotate.entry[1][j] +
					                  align.entry[i][2] * root->local.rotate.entry[2][j];
				}
			}
			const float z = pl[0] + a_lift;
			root->local.rotate = rot;
			root->local.translate.z += z - c.z;   // the root hangs from the cell's node (no rotation, no scale)
			ref->data.location.z = z;
			RE::NiUpdateData ud;
			root->Update(ud);
			SKSE::log::info("LayOnGround {:08X}: {} ground points ({} used, {} missed), centre z {:.1f} -> {:.1f}, "
			                "slope {:.1f} degrees (normal {:.3f} {:.3f} {:.3f})",
				ref->GetFormID(), pts.size(), used, missed, c.z, z, std::acos(n.z) * 180.0f / kPi, n.x, n.y, n.z);
		});
		return true;
	}

	// 1.46.0: which of tools/14's throw clips fits the player right now: code + 100 (left hand) + 10 * the nearest hip turn
	// (third person: the hips against the crosshair, from the thigh joints) + the nearest place of the first-person Spine2
	// against its camera. 0 with no table, so the caller throws without an animation.
	std::int32_t ThrowVariant(RE::StaticFunctionTag*, RE::Actor* a_actor, bool a_left)
	{
		const auto& c = g_cfg;
		if (!a_actor || !c.throwCode || c.throwHips.empty() || c.throwViews.empty()) {
			return 0;
		}
		constexpr float deg = 180.0f / 3.14159265f;
		const auto wrap = [](float a) { while (a > 180.0f) { a -= 360.0f; } while (a < -180.0f) { a += 360.0f; } return a; };
		auto* cam = RE::PlayerCamera::GetSingleton();
		const bool firstPerson = cam && cam->IsInFirstPerson();
		float aim = a_actor->GetAngleZ() * deg;            // clockwise from north
		if (cam && cam->cameraRoot && a_actor->IsPlayerRef()) {
			const auto f = cam->cameraRoot->world.rotate.GetVectorY();
			if (f.x * f.x + f.y * f.y > 1.0e-4f) {
				aim = std::atan2(f.x, f.y) * deg;
			}
		}
		float hips = 0.0f;
		auto* third = a_actor->Get3D(false);
		auto* l = third ? third->GetObjectByName("NPC L Thigh [LThg]") : nullptr;
		auto* r = third ? third->GetObjectByName("NPC R Thigh [RThg]") : nullptr;
		if (l && r) {
			const auto d = r->world.translate - l->world.translate;    // the hips' right
			hips = wrap(aim - std::atan2(-d.y, d.x) * deg);            // + = turned left of the crosshair
		}
		int hi = 0;
		for (int i = 1; i < static_cast<int>(c.throwHips.size()); ++i) {
			if (std::abs(wrap(hips - c.throwHips[i])) < std::abs(wrap(hips - c.throwHips[hi]))) {
				hi = i;
			}
		}
		int vi = 0;
		RE::NiPoint3 at;
		float turn = 0.0f;
		auto* first = a_actor->Get3D(true);
		auto* sp = first ? first->GetObjectByName("NPC Spine2 [Spn2]") : nullptr;
		auto* eye = first ? first->GetObjectByName("Camera1st [Cam1]") : nullptr;
		if (sp && eye) {
			const auto inv = eye->world.rotate.Transpose();
			at = inv * (sp->world.translate - eye->world.translate);
			const auto f = (inv * sp->world.rotate).GetVectorY();
			turn = std::atan2(-f.x, f.y) * deg;
			float best = 1.0e9f;
			for (int i = 0; i < static_cast<int>(c.throwViews.size()); ++i) {
				const auto& v = c.throwViews[i];
				const float d = (at - RE::NiPoint3(v[0], v[1], v[2])).Length() + 0.35f * std::abs(wrap(turn - v[3]));
				if (d < best) {
					best = d;
					vi = i;
				}
			}
		}
		const std::int32_t code = c.throwCode + (a_left ? 100 : 0) + 10 * hi + vi;
		SKSE::log::info("throw: {} hand, {} person, hips {:.0f} -> {:.0f}, first-person Spine2 ({:.1f} {:.1f} {:.1f}) turned {:.0f} -> view {}: clip {}",
			a_left ? "left" : "right", firstPerson ? "first" : "third", hips, c.throwHips[hi], at.x, at.y, at.z, turn, vi, code);
		return code;
	}

	bool Register(RE::BSScript::IVirtualMachine* a_vm)
	{
		a_vm->RegisterFunction("CameraAim", "ZP_Aim", CameraAim);
		a_vm->RegisterFunction("ThrowVariant", "ZP_Aim", ThrowVariant);
		a_vm->RegisterFunction("GroundBelow", "ZP_Aim", GroundBelow);
		a_vm->RegisterFunction("LayOnGround", "ZP_Aim", LayOnGround);
		SKSE::log::info("Papyrus: ZP_Aim.CameraAim, ZP_Aim.GroundBelow, ZP_Aim.LayOnGround, ZP_Aim.ThrowVariant registered");
		return true;
	}
}

// 1.15.0 poison Stamina immunity (curator 2026-11-20; perk from the JSON, Second Wind since 1.15.1): every Stamina change a
// value-modifier effect makes goes through ValueModifierEffect::ModifyActorValue (vfunc 0x20: start, each update and
// the restore at the finish). For the player holding the perk, an effect whose base effect is resisted by PoisonResist
// never changes Stamina, its rate or its rate multiplier - skipped whole, so a duration poison's finish restores nothing
// either. Dual (Value + second AV) and Peak (Ravage) effects have their own vtables with their own copy of the slot.
namespace PoisonStamina
{
	std::mutex                       g_seenLock;
	std::set<const RE::ActiveEffect*> g_seen;   // logged once per active effect

	bool Skip(RE::ValueModifierEffect* a_this, RE::Actor* a_actor, RE::ActorValue a_av)
	{
		auto* perk = g_cfg.poisonImmunePerk;
		if (!perk || !a_actor || !a_actor->IsPlayerRef()) {
			return false;
		}
		if (a_av != RE::ActorValue::kStamina && a_av != RE::ActorValue::kStaminaRate && a_av != RE::ActorValue::kStaminaRateMult) {
			return false;
		}
		auto* base = a_this->effect ? a_this->effect->baseEffect : nullptr;
		if (!base || base->data.resistVariable != RE::ActorValue::kPoisonResist || !a_actor->HasPerk(perk)) {
			return false;
		}
		bool first = false;
		{
			std::scoped_lock l{ g_seenLock };
			if (g_seen.size() > 256) {
				g_seen.clear();
			}
			first = g_seen.insert(a_this).second;
		}
		if (first) {
			SKSE::log::info("Poison immunity: poison effect '{}' ({:08X}, from {}) kept off the player's Stamina", base->GetName(),
				base->GetFormID(), a_this->spell ? a_this->spell->GetName() : "?");
		}
		return true;
	}

	template <std::size_t N>
	struct Hook
	{
		static void thunk(RE::ValueModifierEffect* a_this, RE::Actor* a_actor, float a_value, RE::ActorValue a_av)
		{
			if (Skip(a_this, a_actor, a_av)) {
				return;
			}
			// 1.45.0: an ally's spell takes no Health off another ally. Only plain damage: an effect flagged Recover gives its value
			// back when it ends (a drain) or takes it back (a fortify running out), and skipping one half would leave the other
			if (g_cfg.allyNoDamage && a_actor && a_av == RE::ActorValue::kHealth && a_value < 0.0f && !a_actor->IsPlayerRef()) {
				auto* base = a_this->effect ? a_this->effect->baseEffect : nullptr;
				using EF = RE::EffectSetting::EffectSettingData::Flag;
				if (base && base->data.flags.any(EF::kDetrimental) && base->data.flags.none(EF::kRecover)) {
					const auto caster = a_this->GetCasterActor();
					if (AllyOnAlly(caster.get(), a_actor)) {
						AllyHitLog(caster.get(), a_actor, -a_value, base->GetName());
						return;
					}
				}
			}
			// 1.33.1: every value the staff's spells (casts, cloak auras, the blizzard's hazard) take off an enemy is scaled by the
			// player's Elementalism here, at the hit: CastSpellImmediate's effectiveness never reaches a projectile's hit effects
			if (!g_cfg.bladestaffScaledSet.empty() && a_actor && a_value < 0.0f && a_this->spell && !a_actor->IsPlayerRef() &&
				g_cfg.bladestaffScaledSet.contains(a_this->spell)) {
				auto caster = a_this->GetCasterActor();
				auto* player = Player();
				if (player && caster && caster.get() == player) {
					float skill = 0.0f;
					const float eff = EffectivenessFor(player, a_this->spell, skill);
					const float was = a_value;
					a_value *= eff;
					bool first = false;
					{
						std::scoped_lock l{ g_seenLock };
						if (g_seen.size() > 256) {
							g_seen.clear();
						}
						first = g_seen.insert(a_this).second;
					}
					if (first) {
						SKSE::log::info("Bladestaff scale: {} on {}: {} {:.1f} -> {:.1f} (effectiveness {:.2f}, Elementalism {:.0f})", a_this->spell->GetName(),
							a_actor->GetName(), static_cast<int>(a_av), was, a_value, eff, skill);
					}
				}
			}
			// 1.20.0: reflect (Irlanda's Ward of Judgement): a hostile Health loss on a perk holder is dealt to its caster
			if (g_cfg.reflectPerk && a_actor && a_av == RE::ActorValue::kHealth && a_value < 0.0f && a_actor->HasPerk(g_cfg.reflectPerk)) {
				auto* base = a_this->effect ? a_this->effect->baseEffect : nullptr;
				if (base && base->IsHostile()) {
					auto caster = a_this->GetCasterActor();
					auto* by = caster ? caster.get() : nullptr;
					if (by && by != a_actor && !by->IsDead()) {
						by->AsActorValueOwner()->DamageActorValue(RE::ActorValue::kHealth, -a_value);
						return;
					}
				}
			}
			func(a_this, a_actor, a_value, a_av);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	void Install()
	{
		REL::Relocation<std::uintptr_t> v{ RE::VTABLE_ValueModifierEffect[0] };
		REL::Relocation<std::uintptr_t> d{ RE::VTABLE_DualValueModifierEffect[0] };
		REL::Relocation<std::uintptr_t> p{ RE::VTABLE_PeakValueModifierEffect[0] };
		Hook<0>::func = v.write_vfunc(0x20, Hook<0>::thunk);
		Hook<1>::func = d.write_vfunc(0x20, Hook<1>::thunk);
		Hook<2>::func = p.write_vfunc(0x20, Hook<2>::thunk);
		SKSE::log::info("ValueModifierEffect / DualValueModifierEffect / PeakValueModifierEffect::ModifyActorValue hooked (the poison Stamina rule)");
	}
}

namespace CritCap
{
	// HitData::Populate's crit roll (ID 44016, 1.7.104) computes the chance as: ID 26441 (CritChance AV x weapon mult x
	// condition) -> HandleEntryPoint(1 CalculateMyCriticalHitChance, attacker, weapon, target, &chance) ->
	// HandleEntryPoint(0x11 ModEnemyCriticalHitChance, target, weapon, attacker, &chance) -> x10, compared with rand() % 1000.
	// The second entry-point call (+0x2CB, a 5-byte call to ID 23526) is replaced by this thunk, which forwards the same five
	// arguments and then clamps the chance. One call site, five fixed arguments: a detour of the variadic HandleEntryPoint
	// itself would lose stack arguments of other entry points.
	using EntryPoint_t = void (*)(std::uint32_t, RE::Actor*, void*, RE::Actor*, float*);
	EntryPoint_t g_entryPoint{ nullptr };
	constexpr std::uintptr_t CALL_OFFSET = 0x2CB;

	void Thunk(std::uint32_t a_entry, RE::Actor* a_target, void* a_weapon, RE::Actor* a_attacker, float* a_chance)
	{
		g_entryPoint(a_entry, a_target, a_weapon, a_attacker, a_chance);
		if (!a_chance || g_cfg.critCap <= 0.0f || *a_chance <= g_cfg.critCap) {
			return;
		}
		if (a_attacker == Player()) {
			for (auto* g : g_cfg.critCapExemptGlobals) {
				if (g && g->value >= 1.0f) {
					return;
				}
			}
		}
		*a_chance = g_cfg.critCap;
	}

	void Install()
	{
		const auto site = REL::ID(44016).address() + CALL_OFFSET;
		const auto* bytes = reinterpret_cast<const std::uint8_t*>(site);
		if (bytes[0] != 0xE8) {
			SKSE::log::error("Crit cap: ID 44016 +0x{:X} is not a call ({:02X}); cap NOT installed", CALL_OFFSET, bytes[0]);
			return;
		}
		const auto target = site + 5 + static_cast<std::int32_t>(*reinterpret_cast<const std::uint32_t*>(site + 1));
		if (target != REL::ID(23526).address()) {
			SKSE::log::error("Crit cap: the call at ID 44016 +0x{:X} goes to +0x{:X}, not HandleEntryPoint (ID 23526); cap NOT installed",
				CALL_OFFSET, target - REL::Module::get().base());
			return;
		}
		EnsureTrampoline();
		auto& tr = SKSE::GetTrampoline();
		g_entryPoint = reinterpret_cast<EntryPoint_t>(tr.write_call<5>(site, Thunk));
		SKSE::log::info("Crit cap: ModEnemyCriticalHitChance call in the crit roll (ID 44016 +0x{:X}) hooked", CALL_OFFSET);
	}
}

SKSE_PLUGIN_LOAD(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse);
	SKSE::log::info("ZenProphecyRage loading, runtime {}", REL::Module::get().version().string());
	SKSE::GetPapyrusInterface()->Register(AimNatives::Register);
	// the player's graph events (power attack direction): PlayerCharacter's IAnimationGraphManagerHolder vtable, slot 1
	REL::Relocation<std::uintptr_t> graphVtbl{ RE::VTABLE_PlayerCharacter[3] };
	NotifyPlayerGraph::func = graphVtbl.write_vfunc(0x1, NotifyPlayerGraph::thunk);
	PoisonStamina::Install();
	CritCap::Install();
	SKSE::GetMessagingInterface()->RegisterListener(OnMessage);
	return true;
}
