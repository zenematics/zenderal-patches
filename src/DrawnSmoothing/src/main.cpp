#include "pch.h"

#include <Windows.h>

#include "PoseFilter.h"

// Starts, stops and turns with a weapon drawn snap from one clip to the next. This eases the player's third-person pose
// through them, over whatever animations the list plays. It adds no footwork and no lean (True Directional Movement leans).
//
// Hook: BShkbAnimationGraph (AE ID 63581) takes the pose the behaviour graph just generated (generatorOutputs[0], track 2),
// runs foot IK on it and hands it to the skeleton; with a ragdoll in the world the driver reads the same output. Its three
// per-frame callers are patched, so the easing happens BEFORE foot IK and applies on both paths. Read from the 1.7.104 exe;
// every site is checked at load, and on any mismatch nothing is hooked.

SKSEPluginInfo(
	.Version = REL::Version{ 0, 1, 0, 0 },
	.Name = "ZenDrawnSmoothing"sv,
	.Author = "Zenderal"sv,
	.StructCompatibility = SKSE::StructCompatibility::Independent,
	.RuntimeCompatibility = SKSE::VersionIndependence::AddressLibrary)

namespace
{
	constexpr auto kIni = L"Data/SKSE/Plugins/ZenDrawnSmoothing.ini";

	struct Settings
	{
		bool  enabled{ true };
		float upper{ 0.07f };
		float torso{ 0.08f };
		float legs{ 0.045f };
		float hold{ 0.08f };
		float fade{ 0.35f };
		float startStop{ 1.0f };
		float turn{ 0.8f };
		bool  trace{ false };
	};
	Settings           g_set;       // main thread
	std::atomic<bool>  g_dirty{ true };  // half-lives need rebuilding

	// Shared with the animation job: written by PlayerUpdate, read by the pose hook.
	std::atomic<float> g_strength{ 0.0f };
	std::atomic<float> g_dt{ 0.0f };
	std::atomic<float> g_upper{ 0.07f }, g_torso{ 0.08f }, g_legs{ 0.045f };
	std::atomic<RE::NiAVObject*> g_root3P{ nullptr };  // compared only, never dereferenced
	std::atomic<float> g_lag{ 0.0f };
	std::atomic<std::uint32_t> g_frames{ 0 };

	float ReadFloat(const wchar_t* a_section, const wchar_t* a_key, float a_default, float a_min, float a_max)
	{
		wchar_t buf[64]{};
		GetPrivateProfileStringW(a_section, a_key, L"", buf, 64, std::filesystem::absolute(kIni).c_str());
		wchar_t*    end = nullptr;
		const float v = std::wcstof(buf, &end);
		return end != buf && std::isfinite(v) ? std::clamp(v, a_min, a_max) : a_default;
	}

	void LoadSettings()
	{
		const Settings d;
		g_set.enabled = ReadFloat(L"General", L"Enabled", 1.0f, 0.0f, 1.0f) != 0.0f;
		g_set.trace = ReadFloat(L"General", L"Trace", 0.0f, 0.0f, 1.0f) != 0.0f;
		g_set.upper = ReadFloat(L"Smoothing", L"Arms", d.upper, 0.0f, 0.3f);
		g_set.torso = ReadFloat(L"Smoothing", L"Torso", d.torso, 0.0f, 0.3f);
		g_set.legs = ReadFloat(L"Smoothing", L"Legs", d.legs, 0.0f, 0.3f);
		g_set.hold = ReadFloat(L"Smoothing", L"Hold", d.hold, 0.0f, 1.0f);
		g_set.fade = ReadFloat(L"Smoothing", L"Fade", d.fade, 0.05f, 2.0f);
		g_set.startStop = ReadFloat(L"Smoothing", L"StartStop", d.startStop, 0.0f, 1.0f);
		g_set.turn = ReadFloat(L"Smoothing", L"Turn", d.turn, 0.0f, 1.0f);
		g_upper = g_set.upper;
		g_torso = g_set.torso;
		g_legs = g_set.legs;
		g_dirty = true;
		SKSE::log::info("settings: Enabled={} Arms={} Torso={} Legs={} Hold={} Fade={} StartStop={} Turn={} Trace={}", g_set.enabled,
			g_set.upper, g_set.torso, g_set.legs, g_set.hold, g_set.fade, g_set.startStop, g_set.turn, g_set.trace);
	}

	// Lets the ini be tuned with the game running.
	void PollSettings()
	{
		static std::filesystem::file_time_type last{};
		static ULONGLONG                       next = 0;
		const auto                             now = GetTickCount64();
		if (now < next) {
			return;
		}
		next = now + 1000;
		std::error_code ec;
		const auto      t = std::filesystem::last_write_time(kIni, ec);
		if (!ec && t != last) {
			last = t;
			LoadSettings();
		}
	}

	// ---- pose side --------------------------------------------------------------------------------------------------

	zen::PoseFilter    g_filter;
	std::vector<float> g_halfLife;
	const void*        g_skeleton{ nullptr };

	float HalfLifeFor(std::string_view a_bone)
	{
		const auto has = [&](std::string_view s) { return a_bone.find(s) != std::string_view::npos; };
		if (!a_bone.starts_with("NPC "sv) || has("Root"sv)) {
			return 0.0f;  // root, weapon and shield nodes, camera, anim objects
		}
		if (has("COM"sv) || has("Pelvis"sv) || has("Thigh"sv) || has("Calf"sv) || has("Foot"sv) || has("Toe"sv)) {
			return g_legs;
		}
		if (has("Spine"sv) || has("Neck"sv) || has("Head"sv)) {
			return g_torso;
		}
		if (has("Clavicle"sv) || has("UpperArm"sv) || has("Upperarm"sv) || has("Forearm"sv) || has("Hand"sv)) {
			return g_upper;
		}
		return 0.0f;
	}

	void SmoothPose(RE::BShkbAnimationGraph* a_graph)
	{
		if (!a_graph || a_graph->holder != RE::PlayerCharacter::GetSingleton()) {
			return;
		}
		auto* root = g_root3P.load();
		if (!root || static_cast<void*>(a_graph->rootNode) != static_cast<void*>(root)) {
			return;  // the first-person graph, or the 3D is being swapped
		}
		auto* output = a_graph->generatorOutputs[0];
		auto* setup = a_graph->characterInstance.setup.get();
		auto* skeleton = setup ? setup->animationSkeleton.get() : nullptr;
		if (!output || !output->tracks || output->tracks->masterHeader.numTracks <= 2 || !skeleton) {
			return;
		}
		const auto& header = output->tracks->trackHeaders[2];
		if (header.onFraction <= 0.0f || header.elementSizeBytes != sizeof(zen::Qs) || header.numData <= 0 ||
			header.numData > skeleton->bones.size()) {
			return;
		}
		const auto count = static_cast<std::size_t>(header.numData);
		auto*      pose = reinterpret_cast<zen::Qs*>(reinterpret_cast<std::byte*>(output->tracks) + header.dataOffset);

		if (g_dirty.exchange(false) || g_skeleton != skeleton || g_halfLife.size() != count) {
			g_halfLife.resize(count);
			for (std::size_t i = 0; i < count; ++i) {
				const char* name = skeleton->bones[static_cast<std::int32_t>(i)].name.c_str();
				g_halfLife[i] = name ? HalfLifeFor(name) : 0.0f;
			}
			if (g_skeleton != skeleton) {
				g_filter.Reset();
				SKSE::log::info("skeleton: {} bones, {} eased", count, std::ranges::count_if(g_halfLife, [](float h) { return h > 0.0f; }));
			}
			g_skeleton = skeleton;
		}
		// The graph skipped a frame: this is still our own result, so easing it again would be wrong.
		const auto& st = g_filter.State();
		if (st.size() == count && std::memcmp(st.data(), pose, count * sizeof(zen::Qs)) == 0) {
			return;
		}
		g_lag = g_filter.Apply(pose, g_halfLife.data(), count, g_strength, g_dt);
		++g_frames;
	}

	template <int N>
	struct FinishPose
	{
		static void thunk(RE::BShkbAnimationGraph* a_graph, std::uint16_t a_numBones)
		{
			SmoothPose(a_graph);
			func(a_graph, a_numBones);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	constexpr std::uint64_t kFinishPose = 63581;
	constexpr std::array    kSites{ std::pair{ 63566ull, 0x35 }, std::pair{ 63568ull, 0x34B }, std::pair{ 63589ull, 0x8A } };

	bool InstallPoseHook()
	{
		if (!REL::Module::IsAE()) {
			return false;
		}
		// The call may already be redirected by another plugin; the opcode is what must be there.
		const auto target = REL::ID(kFinishPose).address();
		for (const auto& [id, offset] : kSites) {
			const auto site = REL::ID(id).address() + offset;
			if (*reinterpret_cast<std::uint8_t*>(site) != 0xE8) {
				SKSE::log::error("no call at {}+0x{:X}; nothing hooked", id, offset);
				return false;
			}
			const auto dest = site + 5 + *reinterpret_cast<std::int32_t*>(site + 1);
			if (dest != target) {
				SKSE::log::warn("{}+0x{:X} already redirected by another plugin; chaining", id, offset);
			}
		}
		SKSE::AllocTrampoline(64);
		auto& tr = SKSE::GetTrampoline();
		FinishPose<0>::func = tr.write_call<5>(REL::ID(kSites[0].first).address() + kSites[0].second, FinishPose<0>::thunk);
		FinishPose<1>::func = tr.write_call<5>(REL::ID(kSites[1].first).address() + kSites[1].second, FinishPose<1>::thunk);
		FinishPose<2>::func = tr.write_call<5>(REL::ID(kSites[2].first).address() + kSites[2].second, FinishPose<2>::thunk);
		return true;
	}

	// ---- movement side ----------------------------------------------------------------------------------------------

	zen::Envelope g_env;

	bool GraphBool(RE::PlayerCharacter* a_player, const RE::BSFixedString& a_name)
	{
		bool v = false;
		return a_player->GetGraphVariableBool(a_name, v) && v;
	}

	// Anything whose timing or reach matters plays untouched.
	const char* Suppressed(RE::PlayerCharacter* a_player)
	{
		static const RE::BSFixedString kDriven{ "bAnimationDriven" }, kDodge{ "bIsDodging" }, kJump{ "bInJumpState" },
			kBlock{ "IsBlocking" }, kStagger{ "IsStaggering" }, kCastR{ "IsCastingRight" }, kCastL{ "IsCastingLeft" },
			kCastD{ "IsCastingDual" };
		const auto* cam = RE::PlayerCamera::GetSingleton();
		if (!cam || cam->IsInFirstPerson()) {
			return "first person";
		}
		const auto* state = a_player->AsActorState();
		if (state->GetWeaponState() != RE::WEAPON_STATE::kDrawn) {
			return "not drawn";
		}
		if (state->GetAttackState() != RE::ATTACK_STATE_ENUM::kNone) {
			return "attack";
		}
		if (state->GetKnockState() != RE::KNOCK_STATE_ENUM::kNormal || state->IsStaggered() || GraphBool(a_player, kStagger)) {
			return "stagger";
		}
		if (state->IsSwimming() || a_player->IsOnMount() || a_player->IsInKillMove() || a_player->IsInRagdollState()) {
			return "other state";
		}
		if (GraphBool(a_player, kBlock)) {
			return "block";
		}
		if (GraphBool(a_player, kDodge) || GraphBool(a_player, kDriven)) {
			return "animation driven";
		}
		if (GraphBool(a_player, kJump)) {
			return "jump";
		}
		if (GraphBool(a_player, kCastR) || GraphBool(a_player, kCastL) || GraphBool(a_player, kCastD)) {
			return "cast";
		}
		return nullptr;
	}

	struct Motion
	{
		bool  valid{ false };
		bool  moving{ false };
		bool  sprint{ false };
		bool  sneak{ false };
		float direction{ 0.0f };  // graph variable, 0..1, wraps
		float yaw{ 0.0f };
	};
	Motion g_last;

	float Wrap(float a_x, float a_period)
	{
		return a_x - a_period * std::round(a_x / a_period);
	}

	void UpdateMotion(RE::PlayerCharacter* a_player, float a_dt)
	{
		static const RE::BSFixedString kSpeed{ "Speed" }, kDirection{ "Direction" };
		g_root3P = a_player->Get3D(false);
		g_dt = a_dt;
		if (a_dt <= 0.0f) {
			return;  // paused
		}
		const char* why = g_set.enabled ? Suppressed(a_player) : "disabled";

		Motion now;
		now.valid = true;
		float speed = 0.0f;
		a_player->GetGraphVariableFloat(kSpeed, speed);
		a_player->GetGraphVariableFloat(kDirection, now.direction);
		now.moving = speed > (g_last.moving ? 5.0f : 15.0f);
		now.sprint = a_player->AsActorState()->IsSprinting();
		now.sneak = a_player->AsActorState()->IsSneaking();
		now.yaw = a_player->GetAngleZ();

		const char* kick = nullptr;
		float       amount = 0.0f;
		if (!why && g_last.valid) {
			if (now.moving != g_last.moving) {
				kick = now.moving ? "start" : "stop";
				amount = g_set.startStop;
			} else if (now.sprint != g_last.sprint || now.sneak != g_last.sneak) {
				kick = "gait";
				amount = g_set.startStop;
			} else if (now.moving) {
				// turns/s of the strafe direction, and of the body (True Directional Movement turns the body instead)
				const float strafe = std::abs(Wrap(now.direction - g_last.direction, 1.0f)) * 360.0f / a_dt;
				const float body = std::abs(Wrap(now.yaw - g_last.yaw, 6.2831853f)) * 57.29578f / a_dt;
				const float rate = std::max(strafe, body);
				if (rate > 180.0f) {
					kick = "turn";
					amount = g_set.turn * std::min(1.0f, (rate - 180.0f) / 360.0f);
				}
			}
		}
		g_last = now;
		g_env.hold = g_set.hold;
		g_env.fade = g_set.fade;
		if (amount > 0.0f) {
			g_env.Kick(amount);
		}
		g_strength = g_env.Tick(a_dt, why != nullptr);

		if (g_set.trace) {
			static const char* lastWhy = nullptr;
			static float       quiet = 0.0f;
			quiet += a_dt;
			if (why != lastWhy) {
				SKSE::log::info("{}", why ? std::format("off: {}", why) : "on"s);
				lastWhy = why;
			}
			if (kick && quiet > 0.25f) {
				SKSE::log::info("{} {:.2f} (speed {:.0f} direction {:.2f}) strength {:.2f} largest lag {:.1f} deg, poses {}", kick, amount,
					speed, now.direction, g_env.Value(), g_lag.load(), g_frames.load());
				quiet = 0.0f;
			}
		}
	}

	struct PlayerUpdate
	{
		static void thunk(RE::PlayerCharacter* a_this, float a_delta)
		{
			PollSettings();
			UpdateMotion(a_this, a_delta);
			func(a_this, a_delta);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};
}

SKSE_PLUGIN_LOAD(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse);
	SKSE::log::info("ZenDrawnSmoothing 0.1.0 loading, runtime {}", REL::Module::get().version().string());
	SKSE::GetMessagingInterface()->RegisterListener([](SKSE::MessagingInterface::Message* a_msg) {
		// After every plugin has loaded, so a plugin that checks these calls sees the game's own code first.
		if (a_msg->type == SKSE::MessagingInterface::kPostPostLoad) {
			if (InstallPoseHook()) {
				REL::Relocation<std::uintptr_t> vtbl{ RE::VTABLE_PlayerCharacter[0] };
				PlayerUpdate::func = vtbl.write_vfunc(REL::Module::IsVR() ? 0xAF : 0xAD, PlayerUpdate::thunk);
				SKSE::log::info("pose and player update hooked");
			}
		} else if (a_msg->type == SKSE::MessagingInterface::kPreLoadGame || a_msg->type == SKSE::MessagingInterface::kNewGame) {
			g_root3P = nullptr;
			g_strength = 0.0f;
			g_last = {};
			g_env.Reset();
		}
	});
	return true;
}
