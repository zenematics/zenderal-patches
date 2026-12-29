#include "pch.h"

// Bug: the player's voice line plays twice before the NPC answers (Discord, 2026-12-12).
//
// DBVO 2 catches the dialogue menu's TopicClicked call and holds it back until the player's line has been
// spoken; the engine does not know a topic was picked yet. If the NPC's previous line ends inside that time,
// the engine calls ShowDialogueList as usual. dialoguemenu.swf is in state TOPIC_CLICKED, takes that for "the
// answer is over" and brings the same list back. DBVO then releases the click, but nothing hides the list
// again, so the next press picks the topic a second time and the line is spoken again. (DBVO swallows a press
// DURING the line; the one after it is a normal click.)
//
// So on every dialogue menu tick while DBVO holds a click for this movie, a list that came back is put away
// again: the menu returns to TOPIC_CLICKED, exactly as the click had left it. After the release the engine
// shows the list itself when the NPC's answer ends.
//
// DBVO.dll 2.0.2.2 (TimeDateStamp 0x6AB06DCE), read with capstone 2026-12-29:
//   0x4F2A0   TopicClicked handler: flag set -> "swallowed re-entrant click"; else sets it at 0x5009B
//   0x51890   FireResponse: flag true -> false, then calls the engine's own TopicClicked handler
//   0x1645A0  the flag (bool)
//   0x1645C8  the GFxMovieView the held click came from
// Any other DBVO build: nothing is hooked, and the log says so.

SKSEPluginInfo(
	.Version = REL::Version{ 1, 0, 0, 0 },
	.Name = "ZenDBVOTopicListGuard"sv,
	.Author = "Zenderal"sv,
	.StructCompatibility = SKSE::StructCompatibility::Independent,
	.RuntimeCompatibility = SKSE::VersionIndependence::AddressLibrary)

namespace
{
	constexpr std::uint32_t  kDbvoTimeDateStamp = 0x6AB06DCE;
	constexpr std::uintptr_t kHoldingRva = 0x1645A0;
	constexpr std::uintptr_t kHeldMovieRva = 0x1645C8;

	// The two instructions that name those addresses: lea rcx, [flag] and mov [heldMovie], rax.
	constexpr std::uintptr_t              kFlagCodeRva = 0x4F2FE;
	constexpr std::array<std::uint8_t, 7> kFlagCode{ 0x48, 0x8D, 0x0D, 0x9B, 0x52, 0x11, 0x00 };
	constexpr std::uintptr_t              kMovieCodeRva = 0x50075;
	constexpr std::array<std::uint8_t, 7> kMovieCode{ 0x48, 0x89, 0x05, 0x4C, 0x45, 0x11, 0x00 };

	// DialogueMenu.as: SHOW_GREETING 0, TOPIC_LIST_SHOWN 1, TOPIC_CLICKED 2, TRANSITIONING 3
	constexpr double kTopicListShown = 1.0;
	constexpr double kTopicClicked = 2.0;
	constexpr double kTransitioning = 3.0;

	const volatile bool*                 g_holding{ nullptr };
	const RE::GFxMovieView* const volatile* g_heldMovie{ nullptr };

	void PutListAway(RE::GFxMovieView* a_movie)
	{
		if (!a_movie || !*g_holding || *g_heldMovie != a_movie) {
			return;
		}
		RE::GFxValue state;
		if (!a_movie->GetVariable(&state, "_root.DialogueMenu_mc.eMenuState") || !state.IsNumber()) {
			return;
		}
		const auto was = state.GetNumber();
		if (was != kTopicListShown && was != kTransitioning) {
			return;
		}

		a_movie->SetVariable("_root.DialogueMenu_mc.eMenuState", RE::GFxValue{ kTopicClicked });
		const RE::GFxValue label{ "topicClicked" };
		a_movie->Invoke("_root.DialogueMenu_mc.TopicListHolder.gotoAndPlay", nullptr, &label, 1);
		a_movie->SetVariable("_root.DialogueMenu_mc.TopicListHolder.TextCopy_mc._visible", RE::GFxValue{ true });

		// Vel'dun's menu fades the whole list in on show and, with bHideTopics, out on click. Stop the fade-in
		// that just started and leave the list as a finished click does.
		RE::GFxValue hide;
		const bool   hideTopics = a_movie->GetVariable(&hide, "_global.DialogueMenu.HIDE_TOPICS") && hide.IsString() && hide.GetString() == "true"sv;
		a_movie->SetVariable("_root.DialogueMenu_mc.onEnterFrame", RE::GFxValue{});
		a_movie->SetVariable("_root.DialogueMenu_mc.TopicListHolder._alpha", RE::GFxValue{ hideTopics ? 0.0 : 100.0 });

		SKSE::log::info("topic list came back (state {}) while the player's line was playing; put away again (HIDE_TOPICS {})", was, hideTopics);
	}

	struct AdvanceMovie
	{
		static void thunk(RE::DialogueMenu* a_this, float a_interval, std::uint32_t a_currentTime)
		{
			PutListAway(a_this->uiMovie.get());  // shown since the last tick
			func(a_this, a_interval, a_currentTime);
			PutListAway(a_this->uiMovie.get());  // shown by this tick, before it is drawn
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	bool FindDbvo()
	{
		const auto module = ::GetModuleHandleW(L"DBVO.dll");
		if (!module) {
			SKSE::log::warn("DBVO.dll is not loaded; nothing to do");
			return false;
		}
		const auto base = reinterpret_cast<std::uintptr_t>(module);
		const auto dos = reinterpret_cast<const IMAGE_DOS_HEADER*>(base);
		const auto nt = reinterpret_cast<const IMAGE_NT_HEADERS64*>(base + dos->e_lfanew);
		const auto stamp = nt->FileHeader.TimeDateStamp;
		if (stamp != kDbvoTimeDateStamp || nt->OptionalHeader.SizeOfImage <= kHeldMovieRva ||
			std::memcmp(reinterpret_cast<const void*>(base + kFlagCodeRva), kFlagCode.data(), kFlagCode.size()) != 0 ||
			std::memcmp(reinterpret_cast<const void*>(base + kMovieCodeRva), kMovieCode.data(), kMovieCode.size()) != 0) {
			SKSE::log::warn("DBVO.dll is not the 2.0.2.2 build this was made for (TimeDateStamp {:08X}); doing nothing", stamp);
			return false;
		}
		g_holding = reinterpret_cast<const volatile bool*>(base + kHoldingRva);
		g_heldMovie = reinterpret_cast<const RE::GFxMovieView* const volatile*>(base + kHeldMovieRva);
		SKSE::log::info("DBVO.dll 2.0.2.2 found at {:X}", base);
		return true;
	}
}

SKSEPluginLoad(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse);
	SKSE::log::info("ZenDBVOTopicListGuard 1.0.0 loading, runtime {}", REL::Module::get().version().string());

	SKSE::GetMessagingInterface()->RegisterListener([](SKSE::MessagingInterface::Message* a_msg) {
		if (a_msg->type == SKSE::MessagingInterface::kDataLoaded && FindDbvo()) {
			REL::Relocation<std::uintptr_t> vtbl{ RE::VTABLE_DialogueMenu[0] };
			AdvanceMovie::func = vtbl.write_vfunc(0x5, AdvanceMovie::thunk);
			SKSE::log::info("DialogueMenu::AdvanceMovie hooked");
		}
	});
	return true;
}
