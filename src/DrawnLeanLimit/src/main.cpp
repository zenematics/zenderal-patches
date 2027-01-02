#include "pch.h"

#include <Windows.h>

#include "Lean.h"

// Motion Matching Locomotion 0.9.65 puts the drawn weapon's own sprint lean on top of its clips' lean: the run-to-sprint
// transition leans 23-33 degrees in its clip and 46-76 in game. This caps the hip-to-neck angle.
//
// Same hook as DrawnSmoothing: the three per-frame callers of AE ID 63581, which takes the pose the graph just generated.
// Motion Matching writes its pose at 63566+0x26 and 63568+0x33C, each just before the call patched here (+0x35, +0x34B).

SKSEPluginInfo(
	.Version = REL::Version{ 0, 1, 0, 0 },
	.Name = "ZenDrawnLeanLimit"sv,
	.Author = "Zenderal"sv,
	.StructCompatibility = SKSE::StructCompatibility::Independent,
	.RuntimeCompatibility = SKSE::VersionIndependence::AddressLibrary)

namespace
{
	constexpr auto kIni = L"Data/SKSE/Plugins/ZenDrawnLeanLimit.ini";

	std::atomic<bool>  g_enabled{ true }, g_trace{ false };
	std::atomic<float> g_start{ 25.0f }, g_max{ 40.0f };
	// Written by PlayerUpdate, read by the pose hook.
	std::atomic<float>           g_weight{ 0.0f };
	std::atomic<RE::NiAVObject*> g_root3P{ nullptr };  // compared only, never dereferenced
	std::atomic<float>           g_before{ 0.0f }, g_after{ 0.0f };
	std::atomic<std::uint32_t>   g_limited{ 0 };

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
		g_enabled = ReadFloat(L"General", L"Enabled", 1.0f, 0.0f, 1.0f) != 0.0f;
		g_trace = ReadFloat(L"General", L"Trace", 0.0f, 0.0f, 1.0f) != 0.0f;
		const float start = ReadFloat(L"Lean", L"StartAt", 25.0f, 0.0f, 80.0f);
		g_start = start;
		g_max = std::max(start + 1.0f, ReadFloat(L"Lean", L"Max", 40.0f, 5.0f, 90.0f));
		SKSE::log::info("settings: Enabled={} StartAt={} Max={} Trace={}", g_enabled.load(), g_start.load(), g_max.load(), g_trace.load());
	}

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

	zen::Spine  g_spine;
	const void* g_skeleton{ nullptr };
	zen::Qs     g_own[3]{};  // what this plugin wrote last
	bool        g_wrote{ false };

	zen::Spine FindSpine(const RE::hkaSkeleton* a_skeleton)
	{
		const auto parents = a_skeleton->parentIndices.size();
		const auto bones = std::min<std::int32_t>(a_skeleton->bones.size(), parents);
		const auto find = [&](std::string_view a_name) {
			for (std::int32_t i = 0; i < bones; ++i) {
				const char* n = a_skeleton->bones[i].name.c_str();
				if (n && a_name == n) {
					return i;
				}
			}
			return -1;
		};
		zen::Spine s;
		int        up[zen::Spine::kMaxChain];
		int        n = 0;
		for (int b = find("NPC Neck [Neck]"sv); b >= 0; b = a_skeleton->parentIndices[b]) {
			if (n == zen::Spine::kMaxChain || b >= bones) {
				return {};
			}
			up[n++] = b;
		}
		const int com = find("NPC COM [COM ]"sv), s0 = find("NPC Spine [Spn0]"sv), s1 = find("NPC Spine1 [Spn1]"sv),
				  s2 = find("NPC Spine2 [Spn2]"sv);
		s.count = n;
		for (int i = 0; i < n; ++i) {
			const int b = s.chain[i] = up[n - 1 - i];
			if (b == com) s.base = i;
			if (b == s0) s.bend[0] = i;
			if (b == s1) s.bend[1] = i;
			if (b == s2) s.bend[2] = i;
		}
		return s;
	}

	void LimitPose(RE::BShkbAnimationGraph* a_graph)
	{
		const float weight = g_weight;
		if (weight <= 0.0f || !a_graph || a_graph->holder != RE::PlayerCharacter::GetSingleton()) {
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
		if (g_skeleton != skeleton) {
			g_skeleton = skeleton;
			g_spine = FindSpine(skeleton);
			g_wrote = false;
			SKSE::log::info("skeleton: {} bones, spine {}", skeleton->bones.size(), g_spine.Valid() ? "found" : "NOT found, doing nothing");
		}
		if (!g_spine.Valid()) {
			return;
		}
		for (int i = 0; i < g_spine.count; ++i) {
			if (g_spine.chain[i] >= header.numData) {
				return;
			}
		}
		auto* pose = reinterpret_cast<zen::Qs*>(reinterpret_cast<std::byte*>(output->tracks) + header.dataOffset);
		// The graph skipped a frame: this is still our own result, so limiting it again would be wrong.
		if (g_wrote) {
			bool same = true;
			for (int k = 0; k < 3; ++k) {
				same = same && std::memcmp(&g_own[k], &pose[g_spine.chain[g_spine.bend[k]]], sizeof(zen::Qs)) == 0;
			}
			if (same) {
				return;
			}
		}
		const auto r = zen::Limit(pose, g_spine, g_start, g_max, weight);
		g_wrote = r.before - r.after > 0.01f;
		if (g_wrote) {
			for (int k = 0; k < 3; ++k) {
				g_own[k] = pose[g_spine.chain[g_spine.bend[k]]];
			}
			++g_limited;
		}
		g_before = r.before;
		g_after = r.after;
	}

	template <int N>
	struct FinishPose
	{
		static void thunk(RE::BShkbAnimationGraph* a_graph, std::uint16_t a_numBones)
		{
			LimitPose(a_graph);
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
		const auto target = REL::ID(kFinishPose).address();
		for (const auto& [id, offset] : kSites) {
			const auto site = REL::ID(id).address() + offset;
			if (*reinterpret_cast<std::uint8_t*>(site) != 0xE8) {
				SKSE::log::error("no call at {}+0x{:X}; nothing hooked", id, offset);
				return false;
			}
			if (site + 5 + *reinterpret_cast<std::int32_t*>(site + 1) != target) {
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

	// ---- when --------------------------------------------------------------------------------------------------------

	bool GraphBool(RE::PlayerCharacter* a_player, const RE::BSFixedString& a_name)
	{
		bool v = false;
		return a_player->GetGraphVariableBool(a_name, v) && v;
	}

	// Attacks, dodges, sneaking and the rest keep their own posture.
	bool Allowed(RE::PlayerCharacter* a_player)
	{
		static const RE::BSFixedString kDriven{ "bAnimationDriven" }, kDodge{ "bIsDodging" }, kBlock{ "IsBlocking" },
			kStagger{ "IsStaggering" };
		const auto* cam = RE::PlayerCamera::GetSingleton();
		const auto* state = a_player->AsActorState();
		return g_enabled && cam && !cam->IsInFirstPerson() && state->GetWeaponState() == RE::WEAPON_STATE::kDrawn &&
		       state->GetAttackState() == RE::ATTACK_STATE_ENUM::kNone && state->GetKnockState() == RE::KNOCK_STATE_ENUM::kNormal &&
		       !state->IsStaggered() && !state->IsSneaking() && !state->IsSwimming() && !a_player->IsOnMount() && !a_player->IsInKillMove() &&
		       !a_player->IsInRagdollState() && !GraphBool(a_player, kDriven) && !GraphBool(a_player, kDodge) && !GraphBool(a_player, kBlock) &&
		       !GraphBool(a_player, kStagger);
	}

	struct PlayerUpdate
	{
		static void thunk(RE::PlayerCharacter* a_this, float a_delta)
		{
			PollSettings();
			g_root3P = a_this->Get3D(false);
			if (a_delta > 0.0f) {
				const float w = g_weight, step = a_delta / 0.15f;
				g_weight = Allowed(a_this) ? std::min(1.0f, w + step) : std::max(0.0f, w - step);
				static float since = 0.0f;
				since += a_delta;
				if (g_trace && since > 0.25f && g_before - g_after > 1.0f && g_weight > 0.0f) {
					since = 0.0f;
					SKSE::log::info("lean {:.0f} -> {:.0f}, sprint {}, weight {:.2f}, poses {}", g_before.load(), g_after.load(),
						a_this->AsActorState()->IsSprinting(), g_weight.load(), g_limited.load());
				}
			}
			func(a_this, a_delta);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};
}

SKSE_PLUGIN_LOAD(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse);
	SKSE::log::info("ZenDrawnLeanLimit 0.1.0 loading, runtime {}", REL::Module::get().version().string());
	SKSE::GetMessagingInterface()->RegisterListener([](SKSE::MessagingInterface::Message* a_msg) {
		if (a_msg->type == SKSE::MessagingInterface::kPostPostLoad) {
			if (InstallPoseHook()) {
				REL::Relocation<std::uintptr_t> vtbl{ RE::VTABLE_PlayerCharacter[0] };
				PlayerUpdate::func = vtbl.write_vfunc(REL::Module::IsVR() ? 0xAF : 0xAD, PlayerUpdate::thunk);
				SKSE::log::info("pose and player update hooked");
			}
		} else if (a_msg->type == SKSE::MessagingInterface::kPreLoadGame || a_msg->type == SKSE::MessagingInterface::kNewGame) {
			g_root3P = nullptr;
			g_weight = 0.0f;
		}
	});
	return true;
}
