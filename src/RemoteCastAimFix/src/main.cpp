#include "pch.h"
#include "TrueDirectionalMovementAPI.h"

// Hit Where You Aim (Tossapon, GPL-3) hooks the call in the projectile setup (ID 44222 +0x78A) to the projectile's
// initialisation (ID 44184). For every projectile whose shooter is the player it saves the angle before that
// initialisation and writes it back after (its ProjectileInitHook: "TDM overrides the data here"). A RemoteCast
// that blames the player turns its projectile toward the target during that initialisation. Holy Templar's
// _LIP_LightshaftSkyboltActivatorScript (Prophecy's Smite and Wrath of the Heavens) fires 9 such beams from a
// marker above the target at scattered markers, so with HWYA they kept the spawner marker's own angle and
// missed (curator 2026-10-30: "the ones from smite are being misplaced by Hit Where You Aim").
//
// This plugin hooks the same call after HWYA (kPostLoad, so HWYA's hook is in place) and chains to it, except
// for a spell projectile that starts away from the player: no weapon or ammo source, and more than 64 units
// from every player magic node and the head. Those get only the game's initialisation, as before HWYA.
//
// 1.0.0 hooked the launch-angle call (ID 44200 +0x201, HWYA's PlayerProjectileCalculateLaunchAngleHook)
// instead: in game it logged no remote launches (the game only runs that call for auto-aimed launches), and
// the beams stayed misplaced.
//
// 1.2.0 (curator 2027-01-01: "locking on isn't working for channeled spells"):
//  - A beam or flame that stays alive is turned to its shooter's aim every frame: the game's BeamProjectile update
//    (ID 43749) and FlameProjectile update (ID 43894) each call the yaw setter (ID 44173) and the pitch setter
//    (ID 44174). HWYA 1.1.2 replaces those calls and always aims at the crosshair; it knows nothing of True
//    Directional Movement's target lock (upstream added that in 1.4). TDM itself aims a beam only once, at launch, and
//    never a flame or cone. While TDM's lock is on, this plugin gives those setters the angles from the casting hand to
//    the locked target and skips HWYA. A channeled beam, flame or cone also launches at the target.
//  - HWYA installs its ProjectileInitHook at kPostPostLoad, after 1.1.0's kPostLoad, so HWYA was the outer hook and
//    wrote its angle back over the remote casts too. All hooks now go in at kInputLoaded, outside HWYA's.

SKSEPluginInfo(
	.Version = REL::Version{ 1, 2, 0, 0 },
	.Name = "ZenRemoteCastAim"sv,
	.Author = "Zenderal"sv,
	.StructCompatibility = SKSE::StructCompatibility::Independent,
	.RuntimeCompatibility = SKSE::VersionIndependence::AddressLibrary)

namespace
{
	constexpr float kNodeRadius = 64.0f;  // an own spell starts at a player magic node (traced 0.0 units off)
	int             g_logged{ 0 };        // remote projectiles logged so far (first 30)

	bool NearPlayer(RE::PlayerCharacter* a_player, const RE::NiPoint3& a_pos)
	{
		for (auto src : { RE::MagicSystem::CastingSource::kLeftHand, RE::MagicSystem::CastingSource::kRightHand,
				 RE::MagicSystem::CastingSource::kOther, RE::MagicSystem::CastingSource::kInstant }) {
			auto* caster = a_player->GetMagicCaster(src);
			auto* node = caster ? caster->GetMagicNode() : nullptr;
			if (node && node->world.translate.GetDistance(a_pos) < kNodeRadius) {
				return true;
			}
		}
		for (bool firstPerson : { false, true }) {
			auto* root = a_player->Get3D(firstPerson);
			auto* head = root ? root->GetObjectByName("NPC Head [Head]"sv) : nullptr;
			if (head && head->world.translate.GetDistance(a_pos) < kNodeRadius) {
				return true;
			}
		}
		return false;
	}

	// a spell projectile the player is blamed for that does not start at the player
	bool RemoteSpell(RE::Projectile* a_proj, RE::PlayerCharacter* a_player)
	{
		auto& data = a_proj->GetProjectileRuntimeData();
		if (data.shooter.native_handle() != 0x100000 || !data.spell || data.ammoSource || data.weaponSource) {
			return false;
		}
		return !NearPlayer(a_player, a_proj->GetPosition());
	}

	TDM_API::IVTDM1* g_tdm{ nullptr };
	RE::ObjectRefHandle g_lastLogged{};   // last projectile whose lock-on aim was logged
	int             g_lockLogged{ 0 };    // lock-on aims logged so far (first 40)

	// TDM's locked target's torso (its default target point), else the middle of its body
	bool LockPoint(RE::NiPoint3& a_out)
	{
		if (!g_tdm || !g_tdm->GetTargetLockState()) {
			return false;
		}
		const auto target = g_tdm->GetCurrentTarget().get();
		auto*      root = target ? target->Get3D(false) : nullptr;
		if (!root) {
			return false;
		}
		const auto* race = target->GetRace();
		const auto* parts = race ? race->bodyPartData : nullptr;
		const auto* torso = parts ? parts->parts[RE::BGSBodyPartDefs::LIMB_ENUM::kTorso] : nullptr;
		if (const auto* node = torso ? root->GetObjectByName(torso->targetName) : nullptr) {
			a_out = node->world.translate;
		} else {
			a_out = target->GetPosition();
			a_out.z += target->GetHeight() * 0.5f;
		}
		return true;
	}

	// the angles from the casting hand to the locked target, for a projectile the player casts from their own body
	bool LockAngles(RE::Projectile* a_proj, float& a_pitch, float& a_yaw)
	{
		auto& data = a_proj->GetProjectileRuntimeData();
		auto* player = RE::PlayerCharacter::GetSingleton();
		if (!player || data.shooter.native_handle() != 0x100000 || !data.spell) {
			return false;
		}
		RE::NiPoint3 target;
		if (!LockPoint(target) || !NearPlayer(player, a_proj->GetPosition())) {
			return false;
		}
		auto*      caster = player->GetMagicCaster(data.castingSource);
		auto*      node = caster ? caster->GetMagicNode() : nullptr;
		const auto dir = target - (node ? node->world.translate : a_proj->GetPosition());
		const auto flat = std::sqrt(dir.x * dir.x + dir.y * dir.y);
		if (flat < 1.0f) {
			return false;
		}
		a_pitch = -std::atan2(dir.z, flat);  // down is positive
		a_yaw = std::atan2(dir.x, dir.y);
		if (a_yaw < 0.0f) {
			a_yaw += RE::NI_TWO_PI;
		}
		return true;
	}

	void LogLock(RE::Projectile* a_proj, const char* a_kind, float a_pitch, float a_yaw)
	{
		const auto handle = a_proj->GetHandle();
		if (g_lockLogged >= 40 || handle == g_lastLogged) {
			return;
		}
		g_lastLogged = handle;
		++g_lockLogged;
		const auto* spell = a_proj->GetProjectileRuntimeData().spell;
		SKSE::log::info("lock-on {}: {:08X} ({}) aimed at the target, pitch {:.3f} yaw {:.3f} (was {:.3f} / {:.3f})", a_kind,
			spell->GetFormID(), spell->GetName(), a_pitch, a_yaw, a_proj->data.angle.x, a_proj->data.angle.z);
	}

	// one of the four angle-setter calls in the beam and flame updates
	template <int N, bool Yaw>
	struct ChannelAngle
	{
		using func_t = void(RE::Projectile*, float);

		static void thunk(RE::Projectile* a_proj, float a_angle)
		{
			float pitch = 0.0f, yaw = 0.0f;
			if (a_proj && LockAngles(a_proj, pitch, yaw)) {
				static REL::Relocation<func_t> vanilla{ REL::ID(Yaw ? 44173 : 44174) };
				if constexpr (Yaw) {
					LogLock(a_proj, N == 0 ? "beam" : "flame", pitch, yaw);
				}
				vanilla(a_proj, Yaw ? yaw : pitch);
				return;
			}
			next(a_proj, a_angle);
		}
		static inline REL::Relocation<func_t> next;

		static void Install(std::uint64_t a_id, std::ptrdiff_t a_offset)
		{
			const auto site = REL::ID(a_id).address() + a_offset;
			const auto* code = reinterpret_cast<const std::uint8_t*>(site);
			if (code[0] != 0xE8) {
				SKSE::log::error("angle setter call not found at ID {} +{:X} (byte {:02X}); not hooked", a_id, a_offset, code[0]);
				return;
			}
			const auto current = site + 5 + *reinterpret_cast<const std::int32_t*>(site + 1);
			next = SKSE::GetTrampoline().write_call<5>(site, thunk);
			SKSE::log::info("angle setter call ID {} +{:X} hooked; it led to {}", a_id, a_offset,
				current == REL::ID(Yaw ? 44173 : 44174).address() ? "the game's function" : "another hook (HWYA)");
		}
	};

	// a channeled beam, flame or cone (missiles are TDM's own job)
	bool Channeled(RE::Projectile* a_proj)
	{
		auto* spell = a_proj->GetProjectileRuntimeData().spell;
		return spell && spell->GetCastingType() == RE::MagicSystem::CastingType::kConcentration &&
		       (a_proj->Is(RE::FormType::ProjectileBeam) || a_proj->Is(RE::FormType::ProjectileFlame) || a_proj->Is(RE::FormType::ProjectileCone));
	}

	struct ProjectileInit
	{
		using func_t = void(RE::Projectile*);

		static void thunk(RE::Projectile* a_proj)
		{
			auto* player = RE::PlayerCharacter::GetSingleton();
			if (a_proj && player && RemoteSpell(a_proj, player)) {
				static REL::Relocation<func_t> vanilla{ REL::ID(44184) };
				const auto before = a_proj->data.angle;
				vanilla(a_proj);
				if (g_logged < 30) {
					++g_logged;
					const auto* base = a_proj->GetBaseObject();
					const auto  pos = a_proj->GetPosition();
					SKSE::log::info("remote spell projectile {:08X} ({}) at {:.0f},{:.0f},{:.0f}: game aim kept, angle x {:.3f} z {:.3f} (HWYA would have kept x {:.3f} z {:.3f})",
						base ? base->GetFormID() : 0, base ? base->GetName() : "", pos.x, pos.y, pos.z,
						a_proj->data.angle.x, a_proj->data.angle.z, before.x, before.z);
				}
				return;
			}
			// before the init, so its velocity follows; HWYA writes this same angle back afterwards
			float pitch = 0.0f, yaw = 0.0f;
			if (a_proj && Channeled(a_proj) && LockAngles(a_proj, pitch, yaw)) {
				if (a_proj->Is(RE::FormType::ProjectileCone)) {
					LogLock(a_proj, "cone", pitch, yaw);
				}
				a_proj->data.angle.x = pitch;
				a_proj->data.angle.z = yaw;
			}
			next(a_proj);
		}
		static inline REL::Relocation<func_t> next;
	};

	void Install()
	{
		SKSE::AllocTrampoline(5 * 14);
		// beam update ID 43749, flame update ID 43894: yaw setter, then pitch setter (disassembled, 1.7.104)
		ChannelAngle<0, true>::Install(43749, 0x1B6);
		ChannelAngle<0, false>::Install(43749, 0x1C9);
		ChannelAngle<1, true>::Install(43894, 0x133);
		ChannelAngle<1, false>::Install(43894, 0x146);

		const auto site = REL::ID(44222).address() + 0x78A;
		const auto* code = reinterpret_cast<const std::uint8_t*>(site);
		if (code[0] != 0xE8) {
			SKSE::log::error("projectile init call not found at {:X} (byte {:02X}); not hooked", site, code[0]);
			return;
		}
		const auto current = site + 5 + *reinterpret_cast<const std::int32_t*>(site + 1);
		const auto vanilla = REL::ID(44184).address();
		ProjectileInit::next = SKSE::GetTrampoline().write_call<5>(site, ProjectileInit::thunk);
		SKSE::log::info("projectile init call hooked; it led to {} ({:X})", current == vanilla ? "the game's function: HWYA not installed" : "another hook (HWYA)", current);
	}
}

SKSE_PLUGIN_LOAD(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse);
	SKSE::log::info("ZenRemoteCastAim 1.2.0 loading, runtime {}", REL::Module::get().version().string());
	SKSE::GetMessagingInterface()->RegisterListener([](SKSE::MessagingInterface::Message* a_msg) {
		if (a_msg->type == SKSE::MessagingInterface::kPostPostLoad) {
			if (GetModuleHandleA("TrueDirectionalMovement.dll")) {
				g_tdm = static_cast<TDM_API::IVTDM1*>(TDM_API::RequestPluginAPI(TDM_API::InterfaceVersion::V1));
			}
			SKSE::log::info("True Directional Movement API {}", g_tdm ? "acquired" : "not available: no lock-on aim");
		} else if (a_msg->type == SKSE::MessagingInterface::kInputLoaded) {
			Install();
		}
	});
	return true;
}
