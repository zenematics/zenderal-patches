#include "pch.h"

// Enderal's chargen presets and playable races use the vanilla face head parts (MaleHeadNord, ...:
// Character Assets\MaleHead.nif), while the list's beards are fitted to High Poly Head. High Poly Head.esm
// ships a twin of each vanilla face part, 00KLH_<name>: same texture set, races and flags, only the mesh and
// .tri paths differ.
//
// Repointing the shared vanilla records instead (Zenderal - High Poly Default Heads, 2026-10-25) hard-froze
// the game: NPCs with baked facegen keep their 898-vertex face mesh but take the head part's .tri morphs,
// HPH's are 3598-vertex. 1.0 swapped the player's face every frame from PlayerCharacter::Update, which does
// not tick while the race menu pauses the game: the swap landed the moment the menu closed, over Enderal's
// presets, whose slider values are tuned on the vanilla head (beta reports, 2026-10-27).
//
// 1.1 acts only inside the RaceSex menu (its AdvanceMovie, every frame while it is open), so HPH is the menu's
// default and nothing is forced afterwards:
//   - race/sex changed (or the menu opened on a new game) with a vanilla face -> the HPH twin with all 19
//     sliders at 0. Picking a race makes the engine apply one of its presets (the face goes onto the NPC
//     record and the sliders take the preset's values; log, 2026-10-27), and those values only look right
//     on the vanilla head, so the default becomes HPH's neutral face;
//   - a preset picked (the sliders now equal one of the race's preset NPCs) while wearing a twin this put
//     on -> back to the vanilla face, so the preset looks as SureAI tuned it;
//   - anything else (a head picked by hand, sliders moved, NPCs, every record) is left alone.
//
// 1.2 (2026-12-11, curator): the curator's female RaceMenu presets are the female defaults. When the character
// becomes a female of a race named in [FemalePresets] (race/sex changed, or the menu opening on a new game), the
// neutral HPH face is skipped and, FemalePresetDelayMs later, RaceMenu's own in-menu Load Preset runs on that file:
// presetEditor.onLoadFile, the function the file dialog calls, which loads the .jslot through skee (head parts,
// every slider incl. sculpt, tints, body morphs, overlays) and 0.5 s later re-reads every slider and the hair colour
// into the menu. The delay waits out RaceMenu's own slider rebuild, which runs 0.5 s after a race change
// (RaceMenu.as SetSliders -> InitializeSliders) and on the first opening loads its saved tints (racemenu.psc).
//
// 1.3 (2026-12-11, curator's recording): after character creation the face was a darker, more saturated orange than the
// neck and body until the race menu was opened again. The player's face colour is a render target the game draws from
// the player's tint layers (UpdatePlayerTints, ID 52396, what Papyrus Game.UpdateTintMaskColors calls; FaceGen
// RegenerateHead 26838 draws a new one when the head is rebuilt). The face shader blends the skin with it, so an empty
// target gives exactly that darker, more saturated face. This build tests that:
//   - RedrawFaceTint=1 redraws the face tint 2 s after the race menu closes and after every loading screen / game load;
//   - TintTrace=1 logs the tint layers, the body skin colour and the face node at those moments and every change for
//     10 minutes after, so a wrong layer (data) can be told from a stale drawing (render).
// The tint list is read at PlayerCharacter+0xB20 (1.7.104's own code: `add rcx, 0xB20` before GetTintList 40410);
// CommonLib's GetTintList still uses the pre-1.7.99 offset.
//
// 1.4 (2026-12-27, curator's screenshot): the upper lash line hung across the eye, and another eye part cured it only for
// a moment. The female presets carry eye and mouth SCULPTS made for the High Poly head; RaceMenu keys a sculpt by the
// part's .tri, so when the player went on to a vanilla head the eye sculpt stayed (the head's own did not apply) and
// RaceMenu put it back after every change. EraseStraySculpt: a face still on the preset's sculpt that leaves the High
// Poly heads by the head slider or one of the race's presets gets RaceMenu's own `skee erase sculpt`. A .jslot the
// player loads (head and sliders change together, to no race preset's values) brings its own sculpt and is left alone.
//
// 1.5 (2026-12-29, curator: "the default presets initially load as the ones I want instead of loading in after the
// standard ones"): 1.2's route showed the standard face for at least half a second whatever the delay, because RaceMenu's
// Load Preset only writes the data and rebuilds the face from a fixed 500 ms timer (RaceMenu.as requestSliderUpdate ->
// CharGen.ReloadSliders). With FemalePresetDelayMs=0 that timer also landed on RaceMenu's own post-race-change tint save,
// and most loads lost the preset's makeup and skin tone (log, 2026-12-29).
// The game itself changes race in two steps: ChangeRace sets the NPC record, then RaceSexMenu::AdvanceMovie, once the head
// parts are in memory, runs LoadSliders (52409: the race's first preset goes onto the player) and right after it
// UpdatePlayer (52391: DoReset3D, the only rebuild). 1.5 wraps that LoadSliders call, so the female preset is on the record
// before the face is built and the standard one is never drawn. The Preset slider's call (52382) is wrapped too: the first
// preset of the race is the curator's, the others stay SureAI's.
// skee's data-only CharGen.LoadPreset does the loading. A second LoadSliders then gives the menu's bars the new values, as
// RaceMenu does; it also snaps every tint to a colour of the race's own list, so the preset's layers are put back after it.
//
// 1.6 (2026-12-29): the same for males, [MalePresets]. A new game opens the menu on a male, through a third LoadSliders call
// (ProcessMessage, 52345) that runs once the head parts are loaded, after this plugin's first look at the menu; it is wrapped
// too and used once per new game. Two of the male presets wear the vanilla head: their sculpt belongs to it and is kept.

SKSEPluginInfo(
	.Version = REL::Version{ 1, 6, 0, 0 },
	.Name = "ZenHighPolyPlayerHead"sv,
	.Author = "Zenderal"sv,
	.StructCompatibility = SKSE::StructCompatibility::Independent,
	.RuntimeCompatibility = SKSE::VersionIndependence::AddressLibrary)

namespace
{
	constexpr auto kIniPath = "Data/SKSE/Plugins/ZenHighPolyPlayerHead.ini";
	constexpr auto kPrefix = "00KLH_"sv;

	bool g_enabled{ true };
	bool g_log{ true };

	std::unordered_map<RE::BGSHeadPart*, RE::BGSHeadPart*> g_twins;     // vanilla face part -> HPH twin
	std::unordered_map<RE::BGSHeadPart*, RE::BGSHeadPart*> g_vanillas;  // HPH twin -> vanilla face part

	// Menu state, reset whenever the RaceSex menu opens.
	bool                  g_menuFresh{ true };
	RE::TESRace*          g_lastRace{ nullptr };
	int                   g_lastSex{ -1 };
	std::array<float, 23> g_lastLook{};
	RE::BGSHeadPart*      g_ourTwin{ nullptr };  // the twin this put on, while the player still wears it
	RE::BGSHeadPart*      g_lastFace{ nullptr };
	bool                  g_newGame{ false };    // kNewGame until a save is loaded

	// Default presets, male and female: race -> RaceMenu preset name (SKSE\Plugins\CharGen\Presets\<name>.jslot).
	constexpr auto kPresetDir = "Data\\SKSE\\Plugins\\CharGen\\Presets\\";  // as RaceMenu's file dialog names it
	constexpr auto kPresetEditor = "_root.RaceSexMenuBaseInstance.RaceSexPanelsInstance.presetEditor";
	std::array<std::unordered_map<RE::TESRace*, std::string>, 2> g_presets;  // by RE::SEX
	float                                                        g_presetDelay{ 1.0f };

	struct PendingPreset
	{
		std::string                           name;
		RE::TESRace*                          race{ nullptr };
		int                                   sex{ -1 };
		std::chrono::steady_clock::time_point due;
	};
	std::optional<PendingPreset> g_pending;

	// 1.4: the sculpt our preset brought, until the player leaves its High Poly head.
	enum class PresetSculpt
	{
		kNone,
		kLoading,  // preset sent, its High Poly face not seen yet
		kWorn,
	};
	PresetSculpt g_presetSculpt{ PresetSculpt::kNone };
	bool         g_eraseSculpt{ true };

	// 1.5: the preset goes in inside the game's own race change (RaceMenuLoadSliders below).
	bool g_buildHook{ false };     // the call sites are hooked; false = 1.2's delayed route
	bool g_justBuilt{ false };     // a preset went in since the last look at the menu
	bool g_newGameBuild{ false };  // 1.6: the menu has not been built yet on this new game

	void BuildTwins()
	{
		auto* data = RE::TESDataHandler::GetSingleton();
		if (!data) {
			return;
		}
		std::unordered_map<std::string, RE::BGSHeadPart*> byName;
		std::vector<RE::BGSHeadPart*>                     hph;
		for (auto* part : data->GetFormArray<RE::BGSHeadPart>()) {
			if (!part || part->type != RE::BGSHeadPart::HeadPartType::kFace) {
				continue;
			}
			const std::string_view id{ part->GetFormEditorID() };
			if (id.starts_with(kPrefix)) {
				hph.push_back(part);
			} else if (!id.empty()) {
				byName.emplace(std::string{ id }, part);
			}
		}
		for (auto* twin : hph) {
			const std::string_view id{ twin->GetFormEditorID() };
			const auto             it = byName.find(std::string{ id.substr(kPrefix.size()) });
			if (it == byName.end()) {
				continue;
			}
			auto* vanilla = it->second;
			// Enderal's FemaleHeadNord has no texture set where HPH names SkinHeadFemaleNord; the head keeps
			// the look Enderal gave it.
			if (twin->textureSet != vanilla->textureSet) {
				SKSE::log::info("{}: texture set {:08X} -> {:08X} (Enderal's {})", id,
					twin->textureSet ? twin->textureSet->GetFormID() : 0, vanilla->textureSet ? vanilla->textureSet->GetFormID() : 0,
					vanilla->GetFormEditorID());
				twin->textureSet = vanilla->textureSet;
			}
			g_twins.emplace(vanilla, twin);
			g_vanillas.emplace(twin, vanilla);
		}
		SKSE::log::info("{} vanilla face parts have a High Poly Head twin", g_twins.size());
	}

	// The face part the player is wearing: an explicit one on the NPC record, else the race's default.
	RE::BGSHeadPart* CurrentFace(RE::TESNPC* a_npc)
	{
		if (auto* face = a_npc->GetCurrentHeadPartByType(RE::BGSHeadPart::HeadPartType::kFace)) {
			return face;
		}
		auto* race = a_npc->GetRace();
		const auto sex = a_npc->GetSex();
		if (!race || sex > RE::SEX::kFemale || !race->faceRelatedData[sex] || !race->faceRelatedData[sex]->headParts) {
			return nullptr;
		}
		for (auto* part : *race->faceRelatedData[sex]->headParts) {
			if (part && part->type == RE::BGSHeadPart::HeadPartType::kFace) {
				return part;
			}
		}
		return nullptr;
	}

	// The 19 sliders and 4 nose/eyes/mouth picks; no face data = every slider at its default.
	std::array<float, 23> Look(const RE::TESNPC* a_npc)
	{
		std::array<float, 23> look{};
		if (const auto* face = a_npc->faceData) {
			for (std::size_t i = 0; i < RE::TESNPC::FaceData::Morphs::kTotal; ++i) {
				look[i] = face->morphs[i];
			}
			for (std::size_t i = 0; i < RE::TESNPC::FaceData::Parts::kTotal; ++i) {
				look[RE::TESNPC::FaceData::Morphs::kTotal + i] = static_cast<float>(face->parts[i]);
			}
		}
		return look;
	}

	bool SlidersAtDefault(const RE::TESNPC* a_npc)
	{
		const auto* face = a_npc->faceData;
		if (!face) {
			return true;
		}
		for (const auto morph : face->morphs) {
			if (std::fabs(morph) > 0.001f) {
				return false;
			}
		}
		return true;
	}

	// A preset NPC of the player's race and sex whose sliders the player now has. Presets with no slider
	// values look the same on either head and never count.
	RE::TESNPC* MatchingPreset(RE::TESNPC* a_npc, const std::array<float, 23>& a_look)
	{
		auto*      race = a_npc->GetRace();
		const auto sex = a_npc->GetSex();
		if (!race || sex > RE::SEX::kFemale || !race->faceRelatedData[sex] || !race->faceRelatedData[sex]->presetNPCs) {
			return nullptr;
		}
		for (auto* preset : *race->faceRelatedData[sex]->presetNPCs) {
			if (!preset || SlidersAtDefault(preset)) {
				continue;
			}
			const auto look = Look(preset);
			if (std::ranges::equal(look, a_look, [](float x, float y) { return std::fabs(x - y) < 0.001f; })) {
				return preset;
			}
		}
		return nullptr;
	}

	void SetFace(RE::PlayerCharacter* a_player, RE::TESNPC* a_npc, RE::BGSHeadPart* a_from, RE::BGSHeadPart* a_to, bool a_neutral, std::string_view a_why)
	{
		a_npc->ChangeHeadPart(a_to);
		if (a_neutral && a_npc->faceData) {
			for (auto& morph : a_npc->faceData->morphs) {
				morph = 0.0f;
			}
		}
		if (a_player->Get3D(false)) {
			if (a_neutral) {
				// The slider values only reach the head when it is rebuilt.
				a_player->DoReset3D(false);
			} else {
				a_player->ChangeHeadPart(a_from, a_to);
			}
		}
		if (g_log) {
			auto* race = a_npc->GetRace();
			SKSE::log::info("Player head {} -> {} (race {}){}: {}", a_from->GetFormEditorID(), a_to->GetFormEditorID(),
				race ? race->GetFormEditorID() : "?", a_neutral ? ", sliders reset to 0" : "", a_why);
		}
	}

	const char* SexName(int a_sex)
	{
		return a_sex == static_cast<int>(RE::SEX::kFemale) ? "Female" : "Male";
	}

	const std::string* PresetFor(RE::TESRace* a_race, int a_sex)
	{
		if (!a_race || a_sex < 0 || a_sex >= static_cast<int>(g_presets.size())) {
			return nullptr;
		}
		const auto it = g_presets[a_sex].find(a_race);
		return it == g_presets[a_sex].end() ? nullptr : &it->second;
	}

	bool PresetFileExists(const std::string& a_name)
	{
		std::error_code ec;
		return std::filesystem::exists(std::filesystem::path{ "Data/SKSE/Plugins/CharGen/Presets" } / (a_name + ".jslot"), ec);
	}

	// RaceMenu's own Load Preset: the file dialog's accept handler, PresetEditor.onLoadFile({directoryPath, input}).
	// It loads through skee and tells RaceMenu, which re-reads the sliders and hair colour 0.5 s later.
	bool LoadThroughMenu(RE::RaceSexMenu* a_menu, const std::string& a_name)
	{
		auto* movie = a_menu ? a_menu->uiMovie.get() : nullptr;
		if (!movie) {
			return false;
		}
		RE::GFxValue editor;
		if (!movie->GetVariable(&editor, kPresetEditor) || !editor.IsObject()) {
			return false;
		}
		RE::GFxValue event;
		RE::GFxValue dir;
		RE::GFxValue file;
		movie->CreateObject(&event);
		movie->CreateString(&dir, kPresetDir);
		movie->CreateString(&file, (a_name + ".jslot").c_str());
		event.SetMember("directoryPath", dir);
		event.SetMember("input", file);
		return editor.Invoke("onLoadFile", nullptr, &event, 1);
	}

	// Fallback without the menu's movie: CharGen.LoadPreset, RaceMenu's "load a preset onto the player" (its own hair
	// colour form and tint save). The sliders in the menu are not re-read then.
	bool LoadThroughPapyrus(const std::string& a_name)
	{
		auto* vm = RE::BSScript::Internal::VirtualMachine::GetSingleton();
		if (!vm) {
			return false;
		}
		RE::BSTSmartPointer<RE::BSScript::IStackCallbackFunctor> callback;
		auto* args = RE::MakeFunctionArguments(RE::BSFixedString{ a_name.c_str() });  // not freed: ownership unclear, a few bytes
		return vm->DispatchStaticCall("CharGen", "LoadPreset", args, callback);
	}

	// A preset on the vanilla head has nothing to erase when the player leaves it.
	PresetSculpt SculptOfPreset()
	{
		auto* player = RE::PlayerCharacter::GetSingleton();
		auto* npc = player ? player->GetActorBase() : nullptr;
		return npc && g_vanillas.contains(CurrentFace(npc)) ? PresetSculpt::kLoading : PresetSculpt::kNone;
	}

	void TickPendingPreset(RE::RaceSexMenu* a_menu, RE::TESRace* a_race, int a_sex)
	{
		if (!g_pending) {
			return;
		}
		if (a_race != g_pending->race || a_sex != g_pending->sex) {
			if (g_log) {
				SKSE::log::info("Preset '{}' dropped: race or sex changed before it loaded", g_pending->name);
			}
			g_pending.reset();
			return;
		}
		if (std::chrono::steady_clock::now() < g_pending->due) {
			return;
		}
		const auto pending = std::move(*g_pending);
		g_pending.reset();
		if (!PresetFileExists(pending.name)) {
			SKSE::log::warn("Preset '{}' not found in SKSE/Plugins/CharGen/Presets: left as the engine set it", pending.name);
			return;
		}
		if (LoadThroughMenu(a_menu, pending.name)) {
			SKSE::log::info("Preset '{}' ({}) loaded through RaceMenu's Load Preset", pending.name, a_race->GetFormEditorID());
			g_presetSculpt = SculptOfPreset();
		} else if (LoadThroughPapyrus(pending.name)) {
			SKSE::log::warn("Preset '{}' ({}): RaceMenu's preset editor not found, sent to CharGen.LoadPreset instead (menu sliders not re-read)",
				pending.name, a_race->GetFormEditorID());
			g_presetSculpt = SculptOfPreset();
		} else {
			SKSE::log::warn("Preset '{}': neither RaceMenu's preset editor nor the Papyrus VM answered", pending.name);
		}
	}

	// RaceMenu's console command: clears the actor's sculpt and rebuilds the face from the sliders.
	void EraseSculpt(std::string a_why)
	{
		SKSE::GetTaskInterface()->AddTask([why = std::move(a_why)]() {
			auto* player = RE::PlayerCharacter::GetSingleton();
			auto* factory = RE::IFormFactory::GetConcreteFormFactoryByType<RE::Script>();
			auto* script = player && factory ? factory->Create() : nullptr;
			if (!script) {
				return;
			}
			script->SetCommand("skee erase sculpt"sv);
			script->CompileAndRun(player);
			delete script;
			SKSE::log::info("Preset sculpt erased: {}", why);
		});
	}

	void EraseStraySculpt(RE::TESNPC* a_npc, RE::BGSHeadPart* a_face, const std::array<float, 23>& a_look, bool a_lookChanged)
	{
		if (!g_eraseSculpt || g_presetSculpt == PresetSculpt::kNone || !a_face) {
			return;
		}
		if (g_vanillas.contains(a_face)) {
			g_presetSculpt = PresetSculpt::kWorn;
			return;
		}
		if (g_presetSculpt != PresetSculpt::kWorn) {
			return;
		}
		g_presetSculpt = PresetSculpt::kNone;
		if (a_lookChanged && !MatchingPreset(a_npc, a_look)) {
			SKSE::log::info("Left the preset's head for {} with new sliders: a loaded preset, sculpt kept", a_face->GetFormEditorID());
			return;
		}
		EraseSculpt(fmt::format("the preset's High Poly head became {}", a_face->GetFormEditorID()));
	}

	void CheckInMenu(RE::RaceSexMenu* a_menu)
	{
		const bool justBuilt = std::exchange(g_justBuilt, false);
		auto* player = RE::PlayerCharacter::GetSingleton();
		auto* npc = player ? player->GetActorBase() : nullptr;
		if (!npc || g_twins.empty()) {
			return;
		}
		auto*      face = CurrentFace(npc);
		auto*      race = npc->GetRace();
		const auto sex = static_cast<int>(npc->GetSex());
		const auto look = Look(npc);
		const bool raceChanged = race != g_lastRace || sex != g_lastSex;
		const bool lookChanged = look != g_lastLook;
		if (g_log && (g_menuFresh || raceChanged || face != g_lastFace)) {
			auto* explicitFace = npc->GetHeadPartByType(RE::BGSHeadPart::HeadPartType::kFace);
			auto* preset = MatchingPreset(npc, look);
			SKSE::log::info("Race menu: face {} ({}), race {}, sex {}, sliders {}{}", face ? face->GetFormEditorID() : "none",
				face && face == explicitFace ? "on the NPC record" : "race default", race ? race->GetFormEditorID() : "?", sex,
				SlidersAtDefault(npc) ? "at default" : "set", preset ? fmt::format(" = preset {}", preset->GetFormEditorID()) : "");
		}
		const bool fresh = std::exchange(g_menuFresh, false);
		// Only the first time the menu opens on a new game: Enderal opens it again later in the same game, and that
		// must not reset the face the player has just made.
		const bool firstOnNewGame = fresh && std::exchange(g_newGame, false);
		g_lastRace = race;
		g_lastSex = sex;
		g_lastLook = look;
		g_lastFace = face;
		if (g_ourTwin && face != g_ourTwin) {
			g_ourTwin = nullptr;  // the player picked another head
		}

		// Opening the menu on an existing character (showracemenu) must not undo its sculpted face.
		const bool becameNew = firstOnNewGame || (!fresh && raceChanged);
		if (becameNew) {
			g_pending.reset();
			if (!justBuilt) {
				g_presetSculpt = PresetSculpt::kNone;
			}
			// A race with a preset gets the preset, which brings its own head, not the neutral twin.
			if (const auto* preset = PresetFor(race, sex)) {
				g_ourTwin = nullptr;
				// It goes in when the game builds the new face: this frame, or once its head parts are loaded.
				if (g_buildHook && (justBuilt || !fresh)) {
					return;
				}
				// Menu opening: the build is still to come and clears this; it only fires if that never happens.
				const auto delay = g_buildHook ? std::max(g_presetDelay, 5.0f) : g_presetDelay;
				g_pending = PendingPreset{ *preset, race, sex, std::chrono::steady_clock::now() + std::chrono::duration_cast<std::chrono::steady_clock::duration>(std::chrono::duration<float>(delay)) };
				if (g_log) {
					SKSE::log::info("Race menu: {} {} ({}): preset '{}' {} {:.1f} s", SexName(sex), race->GetFormEditorID(),
						fresh ? "menu opened on a new game" : "race or sex changed", *preset, g_buildHook ? "at the face build, or in" : "in", delay);
				}
				return;
			}
		}
		EraseStraySculpt(npc, face, look, lookChanged);
		TickPendingPreset(a_menu, race, sex);
		if (!face) {
			return;
		}

		if (becameNew) {
			const auto it = g_twins.find(face);
			if (it == g_twins.end()) {
				return;
			}
			auto* twin = it->second;
			if (twin->validRaces && race && !twin->validRaces->HasForm(race)) {
				if (g_log) {
					SKSE::log::info("{} not valid for race {}", twin->GetFormEditorID(), race->GetFormEditorID());
				}
				return;
			}
			SetFace(player, npc, face, twin, true, fresh ? "menu opened on a new game" : "race or sex changed");
			g_ourTwin = twin;
			g_lastFace = twin;
			g_lastLook = Look(npc);
			return;
		}

		if (lookChanged && face == g_ourTwin) {
			if (auto* preset = MatchingPreset(npc, look)) {
				const auto it = g_vanillas.find(face);
				if (it != g_vanillas.end()) {
					SetFace(player, npc, face, it->second, false, preset->GetFormEditorID());
					g_ourTwin = nullptr;
					g_lastFace = it->second;
				}
			}
		}
	}

	// RaceSexMenu::AdvanceMovie (IMenu vfunc 0x05): every frame while the race menu is open.
	struct RaceMenuAdvance
	{
		static void thunk(RE::RaceSexMenu* a_this, float a_interval, std::uint32_t a_currentTime)
		{
			func(a_this, a_interval, a_currentTime);
			CheckInMenu(a_this);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	// ---- 1.3: face tint trace and redraw ----

	bool                       g_redrawTint{ true };
	bool                       g_tintTrace{ true };
	std::atomic<std::int64_t>  g_traceUntil{ 0 };  // steady-clock seconds; the 1 s tick logs changes until then
	std::string                g_lastTints;        // main thread only (SKSE tasks)

	std::int64_t NowSeconds()
	{
		return std::chrono::duration_cast<std::chrono::seconds>(std::chrono::steady_clock::now().time_since_epoch()).count();
	}

	// The player's tint layers. Offsets from 1.7.104's own code (the list at +0xB20, the overlay pointer at +0xB38,
	// which only the constructor writes); any other runtime gets no trace.
	RE::BSTArray<RE::TintMask*>* PlayerTints(RE::PlayerCharacter* a_player, RE::BSTArray<RE::TintMask*>** a_overlay)
	{
		if (!a_player || REL::Module::get().version() != REL::Version{ 1, 7, 104, 0 }) {
			return nullptr;
		}
		auto* base = reinterpret_cast<std::uint8_t*>(a_player);
		auto* list = reinterpret_cast<RE::BSTArray<RE::TintMask*>*>(base + 0xB20);
		if (a_overlay) {
			*a_overlay = *reinterpret_cast<RE::BSTArray<RE::TintMask*>**>(base + 0xB38);
		}
		return list->size() <= 256 ? list : nullptr;
	}

	// ---- 1.5: the preset goes in before the game builds the face ----

	// skee's CharGen.LoadPreset(path, result, isJson): writes the preset onto the player (head parts, sliders, sculpt, tints,
	// overlays, transforms, body morphs) and hands back the hair colour. No rebuild, no menu refresh.
	bool LoadPresetData(RE::RaceSexMenu* a_menu, const std::string& a_name, std::optional<std::uint32_t>& a_hair)
	{
		auto*        movie = a_menu ? a_menu->uiMovie.get() : nullptr;
		RE::GFxValue charGen;
		if (!movie || !movie->GetVariable(&charGen, "_global") || !charGen.IsObject()) {
			return false;
		}
		for (const auto* name : { "skse", "plugins", "CharGen" }) {
			RE::GFxValue next;
			if (!charGen.GetMember(name, &next) || !next.IsObject()) {
				return false;
			}
			charGen = next;
		}
		std::array<RE::GFxValue, 3> args;
		movie->CreateString(&args[0], (std::string{ kPresetDir } + a_name + ".jslot").c_str());
		movie->CreateObject(&args[1]);
		args[2].SetBoolean(true);
		RE::GFxValue failed;  // skee returns its load error
		if (!charGen.Invoke("LoadPreset", &failed, args.data(), args.size()) || !failed.IsBool() || failed.GetBool()) {
			return false;
		}
		RE::GFxValue hair;
		if (args[1].GetMember("hairColor", &hair) && hair.IsNumber()) {
			a_hair = static_cast<std::uint32_t>(hair.GetNumber());
		}
		return true;
	}

	// RaceMenu's own hair colour record, as racemenu.psc uses it: SaveHair then keeps it as a custom colour.
	void SetPresetHair(RE::TESNPC* a_npc, std::uint32_t a_rgb)
	{
		auto* data = RE::TESDataHandler::GetSingleton();
		auto* form = data ? data->LookupForm<RE::BGSColorForm>(0x801, "RaceMenu.esp") : nullptr;
		if (!form) {
			SKSE::log::warn("RaceMenu.esp 000801 (hair colour) not found: hair colour left as it was");
			return;
		}
		form->color.red = static_cast<std::uint8_t>(a_rgb >> 16);
		form->color.green = static_cast<std::uint8_t>(a_rgb >> 8);
		form->color.blue = static_cast<std::uint8_t>(a_rgb);
		a_npc->SetHairColor(form);
	}

	struct RaceMenuLoadSliders
	{
		enum class Site
		{
			kOpened,  // the menu opened
			kChanged,  // race or sex changed
			kPicked,  // a preset picked on the Preset slider
		};

		// RaceSexMenu::LoadSliders (52409). a_from = the NPC whose face goes onto the player; null = the race's first preset.
		template <Site SITE>
		static void thunk(RE::RaceSexMenu* a_menu, RE::TESNPC* a_from, bool a_resetTints)
		{
			func(a_menu, a_from, a_resetTints);
			// Opened on an existing character, or opened again later in the new game: the face is the player's own.
			if (SITE == Site::kOpened && !std::exchange(g_newGameBuild, false)) {
				return;
			}
			auto* player = RE::PlayerCharacter::GetSingleton();
			auto* npc = player ? player->GetActorBase() : nullptr;
			auto* race = npc ? npc->GetRace() : nullptr;
			const auto* name = npc ? PresetFor(race, static_cast<int>(npc->GetSex())) : nullptr;
			if (!name || (SITE == Site::kPicked && a_from != FirstPreset(npc))) {
				return;
			}
			Build(a_menu, player, npc, race, *name, SITE == Site::kOpened ? "menu opened on a new game" : SITE == Site::kChanged ? "race or sex changed" : "first preset picked");
		}

		static RE::TESNPC* FirstPreset(RE::TESNPC* a_npc)
		{
			const auto* chargen = a_npc->GetRace()->faceRelatedData[a_npc->GetSex()];
			return chargen && chargen->presetNPCs && !chargen->presetNPCs->empty() ? (*chargen->presetNPCs)[0] : nullptr;
		}

		static void Build(RE::RaceSexMenu* a_menu, RE::PlayerCharacter* a_player, RE::TESNPC* a_npc, RE::TESRace* a_race, const std::string& a_name, std::string_view a_why)
		{
			const auto                   start = std::chrono::steady_clock::now();
			std::optional<std::uint32_t> hair;
			if (!PresetFileExists(a_name)) {
				SKSE::log::warn("Preset '{}' not found in SKSE/Plugins/CharGen/Presets: left as the engine set it", a_name);
				return;
			}
			if (!LoadPresetData(a_menu, a_name, hair)) {
				SKSE::log::warn("Preset '{}': RaceMenu's CharGen.LoadPreset failed or was not found: left as the engine set it", a_name);
				return;
			}

			struct Layer
			{
				RE::Color         color;
				float             alpha{ 0.0f };
				RE::BSFixedString texture;
			};
			std::vector<Layer> layers;
			if (const auto* tints = PlayerTints(a_player, nullptr)) {
				for (const auto* mask : *tints) {
					layers.push_back(mask ? Layer{ mask->color, mask->alpha, mask->texture ? mask->texture->textureName : RE::BSFixedString{} } : Layer{});
				}
			}
			const std::vector<RE::BGSHeadPart*> parts{ a_npc->headParts, a_npc->headParts + (a_npc->headParts ? a_npc->numHeadParts : 0) };
			const auto                          sliders = a_npc->faceData ? std::optional{ *a_npc->faceData } : std::nullopt;
			const auto                          weight = a_npc->weight;

			func(a_menu, a_npc, false);  // the menu's bars take the preset's values

			// That call writes each bar's value back onto the player, rounded to what the bar can hold.
			std::string restored;
			for (auto* part : parts) {
				const std::span now{ a_npc->headParts, static_cast<std::size_t>(a_npc->headParts ? a_npc->numHeadParts : 0) };
				if (part && std::ranges::find(now, part) == now.end()) {
					a_npc->ChangeHeadPart(part);
					restored += fmt::format(" {}", part->GetFormEditorID());
				}
			}
			if (sliders && a_npc->faceData) {
				*a_npc->faceData = *sliders;
			}
			a_npc->weight = weight;
			std::size_t    worn = 0;
			RE::TintMask*  skin = nullptr;
			if (auto* tints = PlayerTints(a_player, nullptr); tints && tints->size() == layers.size()) {
				for (std::uint32_t i = 0; i < tints->size(); ++i) {
					auto*       mask = (*tints)[i];
					const auto& layer = layers[i];
					if (!mask) {
						continue;
					}
					mask->color = layer.color;
					mask->alpha = layer.alpha;
					if (layer.alpha > 0.0f) {
						++worn;
						if (mask->texture && !layer.texture.empty()) {
							mask->texture->textureName = layer.texture;
						}
					}
					if (!skin && mask->type == RE::TintMask::Type::kSkinTone) {
						skin = mask;
					}
				}
			} else {
				SKSE::log::warn("Preset '{}': the tint list changed size, makeup not put back", a_name);
			}
			if (skin) {
				// TESNPC::SetSkinFromTint (24710), called as the game does at the end of LoadSliders; CommonLib's lacks the fifth argument.
				using func_t = void (*)(RE::TESNPC*, RE::NiColorA*, RE::TintMask*, bool, bool);
				static REL::Relocation<func_t> setSkinFromTint{ REL::ID(24710) };
				RE::NiColorA                   result{};
				setSkinFromTint(a_npc, &result, skin, true, false);
			}
			if (hair) {
				SetPresetHair(a_npc, *hair);
			}
			static REL::Relocation<std::uint32_t (*)()> updatePlayerTints{ REL::ID(52396) };
			updatePlayerTints();

			g_pending.reset();
			g_ourTwin = nullptr;
			g_justBuilt = true;
			g_presetSculpt = SculptOfPreset();
			SKSE::log::info("{} preset '{}' ({}) put on before the face is built, {}: {} ms, {} makeup layers on, body skin {:02X}{:02X}{:02X}, hair {}{}{}",
				SexName(static_cast<int>(a_npc->GetSex())), a_name, a_race->GetFormEditorID(), a_why,
				std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - start).count(), worn,
				a_npc->bodyTintColor.red, a_npc->bodyTintColor.green, a_npc->bodyTintColor.blue, hair ? fmt::format("{:06X}", *hair & 0xFFFFFF) : "unset",
				restored.empty() ? "" : ", head parts put back:", restored);
		}

		static inline REL::Relocation<void (*)(RE::RaceSexMenu*, RE::TESNPC*, bool)> func;

		// ProcessMessage (52345) + 0x6E5: menu opened. AdvanceMovie (52346) + 0x13F: race or sex changed. 52382 + 0xB1: a preset
		// picked. Offsets from 1.7.104; a call that is not the game's own LoadSliders (another version, another plugin's hook)
		// leaves all three alone.
		static bool Install()
		{
			if (REL::Module::get().version() != REL::Version{ 1, 7, 104, 0 }) {
				return false;
			}
			const auto           target = REL::ID(52409).address();
			const std::array     sites{ REL::ID(52345).address() + 0x6E5, REL::ID(52346).address() + 0x13F, REL::ID(52382).address() + 0xB1 };
			for (const auto site : sites) {
				std::int32_t rel{};
				std::memcpy(&rel, reinterpret_cast<const void*>(site + 1), sizeof(rel));
				if (*reinterpret_cast<const std::uint8_t*>(site) != 0xE8 || site + 5 + rel != target) {
					SKSE::log::warn("LoadSliders call at {:X} is not the game's own", site - REL::Module::get().base());
					return false;
				}
			}
			func = target;
			auto& trampoline = SKSE::GetTrampoline();
			trampoline.write_call<5>(sites[0], thunk<Site::kOpened>);
			trampoline.write_call<5>(sites[1], thunk<Site::kChanged>);
			trampoline.write_call<5>(sites[2], thunk<Site::kPicked>);
			return true;
		}
	};

	std::string TintState()
	{
		auto* player = RE::PlayerCharacter::GetSingleton();
		auto* npc = player ? player->GetActorBase() : nullptr;
		if (!npc) {
			return "no player";
		}
		RE::BSTArray<RE::TintMask*>* overlay{ nullptr };
		auto*                        tints = PlayerTints(player, &overlay);
		auto*                        root = player->Get3D(false);
		auto*                        faceNode = root ? root->GetObjectByName("BSFaceGenNiNodeSkinned"sv) : nullptr;
		const auto&                  skin = npc->bodyTintColor;
		auto*                        details = npc->headRelatedData ? npc->headRelatedData->faceDetails : nullptr;
		auto*                        face = npc->GetCurrentHeadPartByType(RE::BGSHeadPart::HeadPartType::kFace);
		std::string                  out = fmt::format("race {}, face {}, body skin {:02X}{:02X}{:02X}, face texture set {:08X}, face node {}, overlay list {}, {} layers",
            npc->GetRace() ? npc->GetRace()->GetFormEditorID() : "?", face ? face->GetFormEditorID() : "none", skin.red, skin.green, skin.blue,
            details ? details->GetFormID() : 0, fmt::ptr(faceNode), overlay ? fmt::format("{} entries", overlay->size()) : "none",
            tints ? std::to_string(tints->size()) : "?");
		if (tints) {
			for (std::uint32_t i = 0; i < tints->size(); ++i) {
				const auto* mask = (*tints)[i];
				if (!mask) {
					out += fmt::format("\n    [{}] null", i);
					continue;
				}
				out += fmt::format("\n    [{}] type {} {:02X}{:02X}{:02X} alpha {:.3f} {}", i, mask->type.underlying(), mask->color.red, mask->color.green,
					mask->color.blue, mask->alpha, mask->texture ? mask->texture->textureName.c_str() : "(no texture)");
			}
		}
		return out;
	}

	// Main thread: logs the state when it changed (or always, a_force).
	void TraceTints(std::string_view a_why, bool a_force)
	{
		if (!g_tintTrace) {
			return;
		}
		auto state = TintState();
		if (!a_force && state == g_lastTints) {
			return;
		}
		SKSE::log::info("Tints ({}): {}", a_why, state);
		g_lastTints = std::move(state);
	}

	void StartTrace(std::string a_why)
	{
		if (!g_tintTrace) {
			return;
		}
		g_traceUntil = NowSeconds() + 600;
		SKSE::GetTaskInterface()->AddTask([why = std::move(a_why)]() { TraceTints(why, true); });
	}

	// UpdatePlayerTints (52396): draws the player's tint layers into the face's tint target. No arguments (SKSE's
	// typedef UInt32(*)() at the same RVA, 0x96BE70 on 1.7.104).
	void ScheduleRedraw(std::string a_why)
	{
		if (!g_redrawTint) {
			return;
		}
		std::thread([why = std::move(a_why)]() {
			std::this_thread::sleep_for(2s);
			SKSE::GetTaskInterface()->AddTask([why]() {
				auto* ui = RE::UI::GetSingleton();
				if (ui && (ui->IsMenuOpen(RE::RaceSexMenu::MENU_NAME) || ui->IsMenuOpen(RE::LoadingMenu::MENU_NAME))) {
					SKSE::log::info("Face tint redraw ({}) skipped: race menu or loading screen open", why);
					return;
				}
				TraceTints(fmt::format("before the face tint redraw, {}", why), false);
				static REL::Relocation<std::uint32_t (*)()> updatePlayerTints{ REL::ID(52396) };
				const auto                                  result = updatePlayerTints();
				SKSE::log::info("Face tint redrawn ({}): UpdatePlayerTints returned {}", why, result);
			});
		}).detach();
	}

	void StartTraceTicker()
	{
		if (!g_tintTrace) {
			return;
		}
		std::thread([]() {
			for (;;) {
				std::this_thread::sleep_for(1s);
				if (NowSeconds() < g_traceUntil) {
					SKSE::GetTaskInterface()->AddTask([]() { TraceTints("changed", false); });
				}
			}
		}).detach();
	}

	class MenuSink final : public RE::BSTEventSink<RE::MenuOpenCloseEvent>
	{
	public:
		RE::BSEventNotifyControl ProcessEvent(const RE::MenuOpenCloseEvent* a_event, RE::BSTEventSource<RE::MenuOpenCloseEvent>*) override
		{
			if (a_event && !a_event->opening && a_event->menuName == RE::RaceSexMenu::MENU_NAME) {
				StartTrace("race menu closed");
				ScheduleRedraw("race menu closed");
			} else if (a_event && !a_event->opening && a_event->menuName == RE::LoadingMenu::MENU_NAME) {
				StartTrace("loading screen ended");
				ScheduleRedraw("loading screen ended");
			}
			if (a_event && a_event->opening && a_event->menuName == RE::RaceSexMenu::MENU_NAME) {
				StartTrace("race menu opened");
				g_menuFresh = true;
				g_lastRace = nullptr;
				g_lastSex = -1;
				g_ourTwin = nullptr;
				g_lastFace = nullptr;
				g_presetSculpt = PresetSculpt::kNone;
				g_pending.reset();
			} else if (a_event && !a_event->opening && a_event->menuName == RE::RaceSexMenu::MENU_NAME && g_pending) {
				SKSE::log::info("Preset '{}' dropped: the race menu closed before it loaded", g_pending->name);
				g_pending.reset();
			}
			return RE::BSEventNotifyControl::kContinue;
		}
	};
	MenuSink g_menuSink;

	// GetPrivateProfileInt can't be used: a relative path is looked up in the Windows directory, and a
	// UTF-8 BOM glues itself to the first section header (ZenBlockReleaseFix 1.0.0). Parse it ourselves.
	bool IEquals(std::string_view a, std::string_view b)
	{
		return std::ranges::equal(a, b, [](char x, char y) { return std::tolower(static_cast<unsigned char>(x)) == std::tolower(static_cast<unsigned char>(y)); });
	}

	// Every key=value of one section, in file order.
	std::vector<std::pair<std::string, std::string>> ReadIniSection(const char* a_path, std::string_view a_section)
	{
		std::vector<std::pair<std::string, std::string>> entries;
		std::ifstream                                    file{ a_path };
		if (!file) {
			return entries;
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
			if (inSection && eq != std::string_view::npos) {
				entries.emplace_back(std::string{ trim(view.substr(0, eq)) }, std::string{ trim(view.substr(eq + 1)) });
			}
		}
		return entries;
	}

	std::uint32_t ReadIniInt(const char* a_path, std::string_view a_section, std::string_view a_key, std::uint32_t a_default)
	{
		for (const auto& [key, value] : ReadIniSection(a_path, a_section)) {
			if (!IEquals(key, a_key)) {
				continue;
			}
			std::uint32_t result{};
			if (std::from_chars(value.data(), value.data() + value.size(), result).ec == std::errc{}) {
				return result;
			}
			return a_default;
		}
		return a_default;
	}

	// [MalePresets] / [FemalePresets]: <race FormID in Skyrim.esm, or Plugin.esp|FormID>=<preset name>.
	void LoadPresets(int a_sex)
	{
		auto* data = RE::TESDataHandler::GetSingleton();
		if (!data) {
			return;
		}
		const auto section = fmt::format("{}Presets", SexName(a_sex));
		for (const auto& [key, name] : ReadIniSection(kIniPath, section)) {
			std::string plugin{ "Skyrim.esm" };
			std::string id{ key };
			if (const auto bar = key.find('|'); bar != std::string::npos) {
				plugin = key.substr(0, bar);
				id = key.substr(bar + 1);
			}
			RE::FormID local{};
			if (name.empty() || std::from_chars(id.data(), id.data() + id.size(), local, 16).ec != std::errc{}) {
				SKSE::log::warn("[{}] {}={}: not a race FormID and a preset name", section, key, name);
				continue;
			}
			auto* race = data->LookupForm<RE::TESRace>(local, plugin);
			if (!race) {
				SKSE::log::warn("[{}] {}: no race {:06X} in {}", section, key, local, plugin);
				continue;
			}
			g_presets[a_sex][race] = name;
			SKSE::log::info("{} default for {} ({}): preset '{}'{}", SexName(a_sex), race->GetFormEditorID(), race->GetFullName(), name,
				PresetFileExists(name) ? "" : " - FILE MISSING in SKSE/Plugins/CharGen/Presets");
		}
	}
}

SKSE_PLUGIN_LOAD(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse, { .trampoline = true, .trampolineSize = 64 });
	SKSE::log::info("ZenHighPolyPlayerHead 1.6.0 loading, runtime {}", REL::Module::get().version().string());
	g_enabled = ReadIniInt(kIniPath, "General"sv, "Enabled"sv, 1) != 0;
	g_log = ReadIniInt(kIniPath, "General"sv, "Log"sv, 1) != 0;
	g_presetDelay = static_cast<float>(ReadIniInt(kIniPath, "General"sv, "PresetDelayMs"sv, 1000)) / 1000.0f;
	g_redrawTint = ReadIniInt(kIniPath, "General"sv, "RedrawFaceTint"sv, 1) != 0;
	g_eraseSculpt = ReadIniInt(kIniPath, "General"sv, "EraseStraySculpt"sv, 1) != 0;
	g_tintTrace = ReadIniInt(kIniPath, "Debug"sv, "TintTrace"sv, 0) != 0;
	SKSE::log::info("Enabled={} Log={} PresetDelayMs={} RedrawFaceTint={} EraseStraySculpt={} TintTrace={}", g_enabled, g_log,
		static_cast<int>(g_presetDelay * 1000.0f), g_redrawTint, g_eraseSculpt, g_tintTrace);
	if (!g_enabled) {
		return true;
	}

	SKSE::GetMessagingInterface()->RegisterListener([](SKSE::MessagingInterface::Message* a_msg) {
		switch (a_msg->type) {
		case SKSE::MessagingInterface::kDataLoaded:
			BuildTwins();
			LoadPresets(static_cast<int>(RE::SEX::kMale));
			LoadPresets(static_cast<int>(RE::SEX::kFemale));
			RE::UI::GetSingleton()->AddEventSink<RE::MenuOpenCloseEvent>(&g_menuSink);
			StartTraceTicker();
			break;
		case SKSE::MessagingInterface::kNewGame:
			g_newGame = true;
			g_newGameBuild = true;
			break;
		case SKSE::MessagingInterface::kPostLoadGame:
			StartTrace("game loaded");
			ScheduleRedraw("game loaded");
			break;
		case SKSE::MessagingInterface::kPreLoadGame:
			g_newGame = false;
			g_newGameBuild = false;
			break;
		default:
			break;
		}
	});

	REL::Relocation<std::uintptr_t> vtbl{ RE::VTABLE_RaceSexMenu[0] };
	RaceMenuAdvance::func = vtbl.write_vfunc(0x05, RaceMenuAdvance::thunk);
	g_buildHook = RaceMenuLoadSliders::Install();
	SKSE::log::info("RaceSexMenu::AdvanceMovie hooked; default presets {}", g_buildHook ? "go in before the game builds the face" :
	                                                                                    "load after it (1.2 route)");
	return true;
}
