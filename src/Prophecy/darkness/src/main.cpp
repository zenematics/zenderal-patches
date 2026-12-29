#include "pch.h"

#include <atomic>
#include <chrono>
#include <map>
#include <thread>

#include <nlohmann/json.hpp>

// Prophecy's Shadow tree, Darkness (curator 2026-10-28). With Gather Shadows (the tree's root), Darkness fills while
// the player stands in darkness: the engine's light level on the player (GetLightLevel, the value behind the sneak
// eye), one point every N seconds by how dark it is - Gather Shadows' own thresholds 60/40/20. Shade Veil fills it
// faster while its effect is on (sneaking). In light (above the last threshold) it drains one point every DrainEvery
// seconds. The count is written to the ZP_Darkness global (saved with the game, so a load keeps it) and into the
// magnitude of the Darkness ability's effect ("You have <mag> Darkness." in Active Effects).
//
// The Shadow talents' spells cost Darkness instead of Mana: their Mana cost is 0 for the player (SpellItem::AdjustCost),
// a cast without enough Darkness is refused (ActorMagicCaster::CheckCast) with a notification, and a cast spends its
// cost (TESSpellCastEvent). Nightfall and (since 2026-11-15, curator) Nightblade cost the full meter. Nightblade's
// dash hits spend the Darkness (Fraction of it: all of it since 2026-11-15, half before) for extra damage (1.1.0; the
// plugin removes its Mana drain). Draining Shroud's absorb ticks on enemies build Darkness (1.3.0:
// one point per TicksPerPoint ticks, light does not drain it meanwhile). Without Gather Shadows the spells cost Mana.
// Log: My Games/Skyrim Special Edition/SKSE/ZenProphecyDarkness.log

SKSEPluginInfo(
	.Version = REL::Version{ 1, 3, 0, 0 },
	.Name = "ZenProphecyDarkness"sv,
	.Author = "Zenderal"sv,
	.StructCompatibility = SKSE::StructCompatibility::Independent,
	.RuntimeCompatibility = SKSE::VersionIndependence::AddressLibrary)

namespace
{
	using Clock = std::chrono::steady_clock;
	constexpr auto kConfigPath = "Data/SKSE/Plugins/ZenProphecyDarkness.json"sv;

	struct Config
	{
		RE::TESGlobal*     darknessGlobal{ nullptr };
		RE::EffectSetting* darknessEffect{ nullptr };
		RE::EffectSetting* veilEffect{ nullptr };
		RE::BGSPerk*       root{ nullptr };
		int                max{ 10 };
		std::vector<std::pair<double, double>> fill;   // (light level at most, seconds per point), darkest first
		double             veilMult{ 2.0 };
		double             drainEvery{ 4.0 };
		std::map<RE::FormID, int> costs;              // spell -> Darkness (the full meter: max)
		std::set<RE::FormID>      freeFollowUps;      // 1.3.1: spells whose script then casts the others (Nightfall)
		std::vector<RE::SpellItem*> retiredSpells;    // 1.5.0: taken off the player at every load (Nightblade's spell)
		std::map<RE::FormID, std::string> names;
		std::string        refusal{ "Not enough Darkness." };
		// Nightblade (1.1.0): each hit of Triumvirate's proc spends Fraction of the Darkness for PerPoint damage a point
		// (off since 2026-11-15: no damageSpell in the JSON). 1.4.0: a kill by the player of the enemy last dashed to,
		// within nightbladeWindow seconds, refunds nightbladeRefund Darkness (curator: "you regain some darkness if you
		// successfully kill the enemy you dash to").
		RE::FormID         nightbladeProc{ 0 };
		RE::SpellItem*     nightbladeDamage{ nullptr };
		double             nightbladeFraction{ 0.5 };
		double             nightbladePerPoint{ 15.0 };
		int                nightbladeRefund{ 0 };
		// 1.8.0 (2026-12-27): Shadow Clone - the player's weapon hit on the dashed-to enemy within cloneWindow s of a crouched
		// dash sends the mod event ZP_ShadowCloneHit (sender = the enemy) to the Shadow Clone ability's script (0 = off)
		double             cloneWindow{ 0.0 };
		bool               cloneSneakOnly{ true };
		double             nightbladeWindow{ 8.0 };
		bool               nightbladeFullOnly{ false };   // 1.4.2: a dash needs a full meter (the proc's effects are gated the same)
		RE::BGSArtObject*  dashArt{ nullptr };            // 1.5.1: the buff's art on the player for dashArtSeconds on each dash
		float              dashArtSeconds{ 2.0f };
		RE::BGSSoundDescriptorForm* dashSound{ nullptr }; // 1.5.1: the buff's release sound at the player on each dash
		// Draining Shroud (1.3.0): each absorb tick of its cloak proc on an enemy is a step towards a point of Darkness
		RE::FormID         shroudProc{ 0 };
		int                shroudTicksPerPoint{ 4 };
		// Set of the Veilwalker (1.6.0, 2026-11-19): with setPieces of it worn (Prophecy's ZP_SetCount_Shadow, written by
		// Enderal's _00E_ArmorSetScript) Darkness gathers setGatherMult as fast, in the dark and from Draining Shroud
		RE::TESGlobal*     setCount{ nullptr };
		int                setPieces{ 4 };
		double             setGatherMult{ 1.5 };
		// the meter: Oxygen Meter 2's movie, our own copy of its menu (setLocation's arguments, two colours)
		double             meterX{ 50.0 }, meterY{ 21.0 }, meterRot{ 0.0 }, meterXScale{ 50.0 }, meterYScale{ 50.0 };
		double             meterBar{ 0x2A1A5E }, meterFlash{ 0x6B48C8 };
		bool               meterFollowsCastingBar{ true };
		double             meterXOffset{ 0.0 }, meterYOffset{ 0.0 };
		double             meterWidth{ 0.0 };
		bool               ready{ false };
	} g_cfg;

	// state - touched only on the game's main thread (the tick task, cast events and the cast hooks all run there)
	int               g_dark = 0;
	double            g_fillTimer = 0.0;   // seconds of darkness (weighted by the fill rate) towards the next point
	double            g_drainTimer = 0.0;
	Clock::time_point g_lastTick{};
	Clock::time_point g_lastRefusal{};
	Clock::time_point g_lastLightLog{};   // 1.0.1: the light level every LightLogEvery s, to tune the fill steps
	constexpr double  kLightLogEvery = 5.0;
	Clock::time_point g_quietUntil{};   // after Nightfall (freeFollowUps): its script casts the Shadow buffs, free
	constexpr double  kQuietAfterFull = 3.0;
	std::atomic<bool> g_running{ false };
	RE::SCRIPT_FUNCTION::Condition_t* g_lightLevel{ nullptr };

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
			SKSE::log::error("{} missing - Darkness is off", kConfigPath);
			return;
		}
		nlohmann::json j;
		try {
			j = nlohmann::json::parse(in);
		} catch (const std::exception& e) {
			SKSE::log::error("{}: {} - Darkness is off", kConfigPath, e.what());
			return;
		}
		const auto plugin = j["plugin"].get<std::string>();
		auto& c = g_cfg;
		c.darknessGlobal = Lookup<RE::TESGlobal>(plugin, j["darknessGlobal"], "ZP_Darkness global");
		c.darknessEffect = Lookup<RE::EffectSetting>(plugin, j["darknessEffect"], "Darkness effect");
		c.veilEffect = Lookup<RE::EffectSetting>(plugin, j["veilEffect"], "Shade Veil effect");
		c.root = Lookup<RE::BGSPerk>(plugin, j["perks"]["root"], "Gather Shadows perk");
		c.max = j["max"].get<int>();
		for (auto& f : j["fill"]) {
			c.fill.emplace_back(f["lightAtMost"].get<double>(), f["secondsPerPoint"].get<double>());
		}
		std::ranges::sort(c.fill);
		c.veilMult = j["veilMult"].get<double>();
		c.drainEvery = j["drainEvery"].get<double>();
		c.refusal = j.value("refusal", c.refusal);
		for (auto& s : j["spells"]) {
			const auto name = s["name"].get<std::string>();
			if (auto* spell = Lookup<RE::SpellItem>(s["plugin"].get<std::string>(), s["id"], name)) {
				const int cost = s["cost"].is_string() ? c.max : s["cost"].get<int>();   // "full": the whole meter
				c.costs[spell->GetFormID()] = cost;
				c.names[spell->GetFormID()] = name;
				if (s.value("freeFollowUps", false)) {
					c.freeFollowUps.insert(spell->GetFormID());
				}
				SKSE::log::info("spell {}: {:08X}, {} Darkness", name, spell->GetFormID(), cost);
			}
		}
		if (j.contains("retiredSpells")) {
			for (auto& s : j["retiredSpells"]) {
				const auto name = s["name"].get<std::string>();
				if (auto* spell = Lookup<RE::SpellItem>(s["plugin"].get<std::string>(), s["id"], name)) {
					c.retiredSpells.push_back(spell);
					SKSE::log::info("retired spell {}: {:08X} - removed from the player at every load", name, spell->GetFormID());
				}
			}
		}
		if (j.contains("nightblade")) {
			auto& nb = j["nightblade"];
			if (auto* proc = Lookup<RE::SpellItem>(nb["procPlugin"].get<std::string>(), nb["procId"], "Nightblade proc")) {
				c.nightbladeProc = proc->GetFormID();
			}
			c.nightbladeFraction = nb.value("fraction", 1.0);   // 1.4.1: every dash spends this share, damage or not
			if (nb.contains("damageSpell")) {
				c.nightbladeDamage = Lookup<RE::SpellItem>(plugin, nb["damageSpell"], "Nightblade Darkness damage");
				c.nightbladePerPoint = nb["perPoint"].get<double>();
			}
			c.nightbladeRefund = nb.value("refund", 0);
			c.nightbladeWindow = nb.value("window", 8.0);
			c.cloneWindow = nb.value("cloneWindow", 0.0);   // 1.8.0
			c.cloneSneakOnly = nb.value("cloneSneakOnly", true);
			SKSE::log::info("Shadow Clone: {}", c.cloneWindow > 0.0 ? fmt::format("a weapon hit on the dashed-to enemy within {:.1f} s of a {}dash sends ZP_ShadowCloneHit", c.cloneWindow, c.cloneSneakOnly ? "crouched " : "") : "off");
			c.nightbladeFullOnly = nb.value("fullOnly", false);
			if (nb.contains("dashArt")) {
				c.dashArt = Lookup<RE::BGSArtObject>(nb["dashArtPlugin"].get<std::string>(), nb["dashArt"], "Nightblade dash art");
				c.dashArtSeconds = nb.value("dashArtSeconds", 2.0f);
			}
			if (nb.contains("dashSound")) {
				c.dashSound = Lookup<RE::BGSSoundDescriptorForm>(nb["dashSoundPlugin"].get<std::string>(), nb["dashSound"], "Nightblade dash sound");
			}
			SKSE::log::info("Nightblade: dash art {}, dash sound {}", c.dashArt ? "on" : "off", c.dashSound ? "on" : "off");
			SKSE::log::info("Nightblade: a dash {}spends {:.0f}% of the Darkness, dash damage {}, kill within {:.0f} s refunds {} Darkness",
				c.nightbladeFullOnly ? "needs a full meter and " : "", c.nightbladeFraction * 100.0,
				c.nightbladeDamage ? "on" : "off", c.nightbladeWindow, c.nightbladeRefund);
		}
		if (j.contains("shroud")) {
			auto& sh = j["shroud"];
			if (auto* proc = Lookup<RE::SpellItem>(sh["procPlugin"].get<std::string>(), sh["procId"], "Draining Shroud proc")) {
				c.shroudProc = proc->GetFormID();
			}
			c.shroudTicksPerPoint = std::max(1, sh["ticksPerPoint"].get<int>());
		}
		if (j.contains("set")) {
			auto& s = j["set"];
			c.setCount = Lookup<RE::TESGlobal>(plugin, s["global"], "Veilwalker set counter");
			c.setPieces = s["pieces"].get<int>();
			c.setGatherMult = s["gatherMult"].get<double>();
			SKSE::log::info("Veilwalker set: Darkness gathers x{} with {} pieces", c.setGatherMult, c.setPieces);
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
			c.meterYOffset = m.value("yOffset", 0.0);
			c.meterWidth = m.value("width", 0.0);
		}
		if (c.meterFollowsCastingBar) {
			FollowCastingBar();
		}
		c.meterX += c.meterXOffset;
		c.meterY += c.meterYOffset;
		if (c.meterWidth > 0.0) {
			c.meterXScale = c.meterWidth;
		}
		if (auto* cmd = RE::SCRIPT_FUNCTION::LocateScriptCommand("GetLightLevel"); cmd && cmd->conditionFunction) {
			g_lightLevel = cmd->conditionFunction;
		} else {
			SKSE::log::error("GetLightLevel's condition function not found - Darkness cannot fill");
		}
		c.ready = c.darknessGlobal && c.root && !c.fill.empty();
		SKSE::log::info("config loaded: max {}, {} fill steps, drain every {} s, {} spells{}", c.max, c.fill.size(),
			c.drainEvery, c.costs.size(), c.ready ? "" : " - NOT READY (global, root perk or fill steps missing)");
	}

	RE::PlayerCharacter* Player() { return RE::PlayerCharacter::GetSingleton(); }

	bool Has(RE::BGSPerk* a_perk) { return a_perk && Player() && Player()->HasPerk(a_perk); }

	bool Active() { return g_cfg.ready && Has(g_cfg.root); }

	int CostOf(const RE::MagicItem* a_spell)
	{
		if (!a_spell) {
			return -1;
		}
		auto it = g_cfg.costs.find(a_spell->GetFormID());
		return it == g_cfg.costs.end() ? -1 : it->second;
	}

	// ---------------------------------------------------------------- the meter (the Rage DLL's, in its own menu)
	constexpr auto kMeterMenu = "ZenProphecyDarknessMeter"sv;
	constexpr auto kMeterMovie = "oxygenMeter2"sv;
	bool g_meterRegistered = false;
	bool g_meterShown = false;
	Clock::time_point g_meterZeroSince{};
	constexpr double  kMeterHideDelay = 1.0;
	bool g_meterLaidOut = false;

	// Casting Bar 4.0's live CastingBar.ini: the centre slot's position and the spell widget's scale (see the Rage DLL)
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

	// 1.1.1: what the movie really holds, for "the meter doesn't show" (logged with the light level)
	std::string MeterState()
	{
		auto view = MeterView();
		if (!view) {
			return fmt::format("no view (registered {}, open {})", g_meterRegistered, RE::UI::GetSingleton()->IsMenuOpen(kMeterMenu));
		}
		auto num = [&](const char* a_path) {
			RE::GFxValue v;
			if (!view->GetVariable(&v, a_path)) {
				return std::string{ "?" };
			}
			if (v.IsNumber()) {
				return fmt::format("{:.1f}", v.GetNumber());
			}
			if (v.IsBool()) {
				return std::string{ v.GetBool() ? "true" : "false" };
			}
			return std::string{ v.IsUndefined() ? "undef" : "other" };
		};
		const auto r = view->GetVisibleFrameRect();
		return fmt::format("open {}, view visible {}, shown {}, main _x {} _y {} _visible {} _alpha {} _xscale {} _width {} _height {}, visible rect ({:.0f},{:.0f})-({:.0f},{:.0f})",
			RE::UI::GetSingleton()->IsMenuOpen(kMeterMenu), view->GetVisible(), g_meterShown, num("main._x"), num("main._y"),
			num("main._visible"), num("main._alpha"), num("main._xscale"), num("main._width"), num("main._height"),
			r.left, r.top, r.right, r.bottom);
	}

	class DarknessMeter : public RE::IMenu
	{
	public:
		DarknessMeter()
		{
			depthPriority = 0;
			menuFlags.set(RE::UI_MENU_FLAGS::kAlwaysOpen, RE::UI_MENU_FLAGS::kRequiresUpdate, RE::UI_MENU_FLAGS::kAllowSaving);
			inputContext = Context::kNone;
			if (!RE::BSScaleformManager::GetSingleton()->LoadMovieEx(this, kMeterMovie, [](RE::GFxMovieDef*) {})) {
				SKSE::log::error("could not load Interface/{}.swf (Oxygen Meter 2): no Darkness meter", kMeterMovie);
			}
		}

		static RE::IMenu* Create() { return new DarknessMeter(); }
	};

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

	// 1.1.2: something closes the always-open menu (seen 2026-10-29 at a save + message box in Dal'valstaag's vault);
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

	// never doFadeOut (see the Rage DLL: each one appended a fade that later hid a shown meter)
	void MeterUpdate(int a_dark, int a_max)
	{
		if (!MeterSetUp()) {
			return;
		}
		const double pct = a_max > 0 ? 100.0 * a_dark / a_max : 0.0;
		MeterCall("main.updateMeterPercent", { pct });
		if (a_dark > 0 && !g_meterShown) {
			MeterCall("main.doShow");
			g_meterShown = true;
		} else if (a_dark == 0) {
			g_meterZeroSince = Clock::now();
		}
	}

	// the global (saved with the game), the Darkness ability's magnitude (the Active Effects menu) and the meter
	void Publish()
	{
		MeterUpdate(g_dark, g_cfg.max);
		if (g_cfg.darknessGlobal) {
			g_cfg.darknessGlobal->value = static_cast<float>(g_dark);
		}
		if (!g_cfg.darknessEffect || !Player()) {
			return;
		}
		if (auto* list = Player()->AsMagicTarget()->GetActiveEffectList()) {
			for (auto* ae : *list) {
				if (ae && ae->GetBaseObject() == g_cfg.darknessEffect) {
					ae->magnitude = static_cast<float>(g_dark);
				}
			}
		}
	}

	void SetDarkness(int a_value, std::string_view a_why)
	{
		const int v = std::clamp(a_value, 0, g_cfg.max);
		if (v == g_dark) {
			return;
		}
		SKSE::log::info("Darkness {} -> {} ({})", g_dark, v, a_why);
		const bool filled = v == g_cfg.max && g_dark < g_cfg.max;
		g_dark = v;
		Publish();
		if (filled) {
			MeterCall("main.doFlash");
		}
	}

	// ---------------------------------------------------------------- casting
	// the spells' Mana cost: 0 for the player while Darkness pays (SpellItem vtable, AdjustCost 0x63 - where the engine
	// applies the caster's own cost changes)
	struct AdjustCost
	{
		static void thunk(RE::SpellItem* a_this, float& a_cost, RE::Actor* a_actor)
		{
			func(a_this, a_cost, a_actor);
			if (a_actor && a_actor->IsPlayerRef() && CostOf(a_this) >= 0 && Active()) {
				a_cost = 0.0f;
			}
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

	// a cast without enough Darkness is refused (ActorMagicCaster vtable, CheckCast 0x0A)
	struct CheckCast
	{
		static bool thunk(RE::ActorMagicCaster* a_this, RE::MagicItem* a_spell, bool a_dualCast, float* a_effectStrength,
			RE::MagicSystem::CannotCastReason* a_reason, bool a_useBaseValueForCost)
		{
			const int cost = CostOf(a_spell);
			auto* caster = a_this ? a_this->GetCasterAsActor() : nullptr;
			// hands and voice only: a script's Cast (Nightfall's buffs) goes through the instant caster and is free
			const bool scripted = a_this && a_this->GetCastingSource() == RE::MagicSystem::CastingSource::kInstant;
			if (cost > 0 && !scripted && caster && caster->IsPlayerRef() && Active() && g_dark < cost) {
				if (a_reason) {
					*a_reason = RE::MagicSystem::CannotCastReason::kCustomReasonNoStart;
				}
				const auto now = Clock::now();
				if (Seconds(now - g_lastRefusal) > 1.5) {
					g_lastRefusal = now;
					RE::SendHUDMessage::ShowHUDMessage(g_cfg.refusal.c_str());
					SKSE::log::info("{} refused: {} Darkness, needs {}", g_cfg.names[a_spell->GetFormID()], g_dark, cost);
				}
				return false;
			}
			return func(a_this, a_spell, a_dualCast, a_effectStrength, a_reason, a_useBaseValueForCost);
		}
		static inline REL::Relocation<decltype(thunk)> func;
	};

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
			if (!a_event || !a_event->object || a_event->object.get() != Player() || !Active()) {
				return RE::BSEventNotifyControl::kContinue;
			}
			auto it = g_cfg.costs.find(a_event->spell);
			if (it == g_cfg.costs.end()) {
				return RE::BSEventNotifyControl::kContinue;
			}
			const auto now = Clock::now();
			if (now < g_quietUntil) {
				SKSE::log::info("{} cast by Nightfall: free", g_cfg.names[a_event->spell]);
				return RE::BSEventNotifyControl::kContinue;
			}
			if (g_cfg.freeFollowUps.count(a_event->spell)) {   // 1.3.1: was every full-cost spell - Nightblade is one now
				g_quietUntil = now + std::chrono::duration_cast<Clock::duration>(std::chrono::duration<double>(kQuietAfterFull));
			}
			SetDarkness(g_dark - it->second, g_cfg.names[a_event->spell]);
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	// ---------------------------------------------------------------- Nightblade
	// 1.5.1 (curator: "I still want the effects and sounds to play on dash"): the 60 s buff's Rift art and release
	// sound, which left with the spell, on the player at each dash (the proc's own Blink arts and hit sounds still play)
	void DashFx()
	{
		auto* player = Player();
		if (!player) {
			return;
		}
		if (g_cfg.dashArt) {
			player->ApplyArtObject(g_cfg.dashArt, g_cfg.dashArtSeconds, nullptr, false, false, nullptr, false);
		}
		if (g_cfg.dashSound) {
			RE::BSSoundHandle handle;
			if (RE::BSAudioManager::GetSingleton()->GetSoundHandle(handle, g_cfg.dashSound) && handle.IsValid()) {
				if (auto* root = player->Get3D()) {
					handle.SetObjectToFollow(root);
				}
				handle.Play();
			}
		}
	}

	// The proc's own hit events (one per effect that lands) - one spend per target per DedupeWindow
	std::map<RE::FormID, Clock::time_point> g_nightbladeHits;
	constexpr double kNightbladeDedupe = 0.5;
	// 1.4.0: the enemy last dashed to and when (the kill refund)
	RE::FormID        g_dashTarget{ 0 };
	Clock::time_point g_dashAt{};
	// 1.8.0: the Shadow Clone's dash (a real, spent dash), whether it was crouched, and whether its hit was sent
	RE::FormID        g_cloneTarget{ 0 };
	Clock::time_point g_cloneDashAt{};
	bool              g_cloneSneak{ false };
	bool              g_cloneSent{ true };
	Clock::time_point g_lastSneakAt{};   // the tick's last sight of the player sneaking (a power attack may stand them up)

	// Draining Shroud: its cloak re-applies the absorb about once a second per enemy - one tick per target per window
	std::map<RE::FormID, Clock::time_point> g_shroudHits;
	constexpr double  kShroudDedupe = 0.9;
	constexpr double  kShroudHoldsDrain = 1.5;   // light does not drain Darkness this long after a tick
	double            g_shroudTicks = 0.0;   // 1.6.0: a double, the Veilwalker set counts a tick as setGatherMult
	Clock::time_point g_lastShroudTick{};

	double SetGather()
	{
		const auto* g = g_cfg.setCount;
		return g && g->value >= static_cast<float>(g_cfg.setPieces) ? g_cfg.setGatherMult : 1.0;
	}

	void ShroudTick(RE::Actor* a_target)
	{
		const auto now = Clock::now();
		auto& last = g_shroudHits[a_target->GetFormID()];
		if (Seconds(now - last) < kShroudDedupe) {
			return;
		}
		last = now;
		g_lastShroudTick = now;
		g_shroudTicks += SetGather();
		if (g_shroudTicks >= g_cfg.shroudTicksPerPoint) {
			g_shroudTicks = 0.0;
			if (g_dark < g_cfg.max) {
				SetDarkness(g_dark + 1, fmt::format("Draining Shroud on {:08X}", a_target->GetFormID()));
			}
		}
	}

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
			auto& c = g_cfg;
			if (!a_event || !a_event->source || !a_event->cause || a_event->cause.get() != Player() || !a_event->target ||
				!Active()) {
				return RE::BSEventNotifyControl::kContinue;
			}
			auto* target = a_event->target->As<RE::Actor>();
			if (!target) {
				return RE::BSEventNotifyControl::kContinue;
			}
			// 1.8.0: the Shadow Clone's trigger - the player's weapon blow on the enemy the (crouched) dash reached
			if (c.cloneWindow > 0.0 && !g_cloneSent && g_cloneTarget && target->GetFormID() == g_cloneTarget) {
				const double since = Seconds(Clock::now() - g_cloneDashAt);
				auto* src = RE::TESForm::LookupByID(a_event->source);
				const bool weapon = src && src->Is(RE::FormType::Weapon);
				const bool bash = a_event->flags.any(RE::TESHitEvent::Flag::kBashAttack);
				const bool blocked = a_event->flags.any(RE::TESHitEvent::Flag::kHitBlocked);
				if (since > c.cloneWindow) {
					g_cloneSent = true;
					SKSE::log::info("Shadow Clone: hit on {:08X} {:.1f} s after the dash - past the window", target->GetFormID(), since);
				} else if (weapon && !bash && !blocked) {
					g_cloneSent = true;
					SKSE::ModCallbackEvent ev{ "ZP_ShadowCloneHit", "", target->IsDead() ? 1.0f : 0.0f, target };
					SKSE::GetModCallbackEventSource()->SendEvent(&ev);
					SKSE::log::info("Shadow Clone: {} hit on {:08X} {:.1f} s after the dash{} - ZP_ShadowCloneHit sent",
						src->GetName(), target->GetFormID(), since, target->IsDead() ? ", dead" : "");
				}
			}
			if (target->IsDead()) {
				return RE::BSEventNotifyControl::kContinue;
			}
			if (c.shroudProc && a_event->source == c.shroudProc) {
				ShroudTick(target);
				return RE::BSEventNotifyControl::kContinue;
			}
			if (!c.nightbladeProc || a_event->source != c.nightbladeProc) {
				return RE::BSEventNotifyControl::kContinue;
			}
			const auto now = Clock::now();
			if (c.nightbladeRefund > 0) {   // 1.4.0: remember who the dash reached
				g_dashTarget = target->GetFormID();
				g_dashAt = now;
			}
			auto& last = g_nightbladeHits[target->GetFormID()];
			if (Seconds(now - last) < kNightbladeDedupe) {
				return RE::BSEventNotifyControl::kContinue;
			}
			last = now;
			// 1.5.2: the proc is cast on the animation event PowerAttack_Start_End, which first-person light-attack
			// clips carry too; the effects refuse (IsPowerAttacking condition) and so does the spend
			if (auto* pl = Player(); pl && !pl->IsPowerAttacking()) {
				SKSE::log::info("Nightblade: proc on {:08X} outside a power attack - no dash, nothing spent", target->GetFormID());
				return RE::BSEventNotifyControl::kContinue;
			}
			// 1.4.2: below a full meter the proc's effects do not apply (GetGlobalValue conditions), so nothing is spent
			if (c.nightbladeFullOnly && g_dark < c.max) {
				SKSE::log::info("Nightblade: proc on {:08X} with {} Darkness - no dash, nothing spent", target->GetFormID(), g_dark);
				return RE::BSEventNotifyControl::kContinue;
			}
			// 1.4.1 (curator: "1 dash costs all Darkness"): the spend happens on every dash, damage or not
			const int spend = static_cast<int>(std::ceil(g_dark * c.nightbladeFraction));
			if (spend <= 0) {
				SKSE::log::info("Nightblade: dash on {:08X} with 0 Darkness - nothing to spend", target->GetFormID());
				return RE::BSEventNotifyControl::kContinue;
			}
			SetDarkness(g_dark - spend, "Nightblade");
			DashFx();   // 1.5.1
			if (c.cloneWindow > 0.0) {   // 1.8.0: a real dash - the Shadow Clone waits for the blow
				auto* pl = Player();
				const bool sneak = pl && (pl->IsSneaking() || Seconds(now - g_lastSneakAt) < 1.5);
				g_cloneTarget = target->GetFormID();
				g_cloneDashAt = now;
				g_cloneSneak = sneak;
				g_cloneSent = c.cloneSneakOnly && !sneak;   // not crouched: nothing to send
				SKSE::log::info("Shadow Clone: dash on {:08X} {}", target->GetFormID(), g_cloneSent ? "not crouched - no shadow" : "crouched - waiting for the blow");
			}
			if (!c.nightbladeDamage) {
				SKSE::log::info("Nightblade: dash on {:08X} spent {} Darkness", target->GetFormID(), spend);
				return RE::BSEventNotifyControl::kContinue;
			}
			const float damage = static_cast<float>(spend * c.nightbladePerPoint);
			Player()->GetMagicCaster(RE::MagicSystem::CastingSource::kInstant)
				->CastSpellImmediate(c.nightbladeDamage, false, target, 1.0f, false, damage, Player());
			SKSE::log::info("Nightblade: {} Darkness -> {:.0f} damage on {:08X}", spend, damage, target->GetFormID());
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	// 1.4.0: the dashed-to enemy dies by the player's hand within the window - Darkness back
	// 1.7.0 (2026-12-26): Papyrus adds Darkness through the mod event "ZP_DarknessAdd" (numArg = points, negative takes):
	// Shadow Clone's refund when the clones find the enemy already dead (ZP_ShadowCloneEffect)
	class ModEventSink : public RE::BSTEventSink<SKSE::ModCallbackEvent>
	{
	public:
		static ModEventSink* Get()
		{
			static ModEventSink sink;
			return &sink;
		}

		RE::BSEventNotifyControl ProcessEvent(const SKSE::ModCallbackEvent* a_event, RE::BSTEventSource<SKSE::ModCallbackEvent>*) override
		{
			if (!a_event || !a_event->eventName.c_str() || std::string_view(a_event->eventName.c_str()) != "ZP_DarknessAdd") {
				return RE::BSEventNotifyControl::kContinue;
			}
			const float arg = a_event->numArg;
			const int add = static_cast<int>(arg + (arg >= 0.0f ? 0.5f : -0.5f));
			if (add == 0 || !Active()) {
				return RE::BSEventNotifyControl::kContinue;
			}
			const int before = g_dark;
			SKSE::GetTaskInterface()->AddTask([add, before] {
				SetDarkness(std::clamp(g_dark + add, 0, g_cfg.max), "ZP_DarknessAdd");
				SKSE::log::info("ZP_DarknessAdd {:+d}: Darkness {} -> {}", add, before, g_dark);
			});
			return RE::BSEventNotifyControl::kContinue;
		}
	};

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
			auto& c = g_cfg;
			if (!a_event || !a_event->actorDying || c.nightbladeRefund <= 0 || !g_dashTarget || !Active()) {
				return RE::BSEventNotifyControl::kContinue;
			}
			if (a_event->actorDying->GetFormID() != g_dashTarget) {
				return RE::BSEventNotifyControl::kContinue;
			}
			const auto now = Clock::now();
			const double since = Seconds(now - g_dashAt);
			const bool byPlayer = a_event->actorKiller && a_event->actorKiller.get() == Player();
			g_dashTarget = 0;   // one refund per dash, whichever way it died
			if (since > c.nightbladeWindow || !byPlayer) {
				SKSE::log::info("Nightblade: dashed-to {:08X} died {:.1f} s after the dash, killer {} - no refund",
					a_event->actorDying->GetFormID(), since, byPlayer ? "player" : "other");
				return RE::BSEventNotifyControl::kContinue;
			}
			const int before = g_dark;
			SetDarkness(std::min(c.max, g_dark + c.nightbladeRefund), "Nightblade kill");
			SKSE::log::info("Nightblade: killed {:08X} {:.1f} s after the dash - Darkness {} -> {}",
				a_event->actorDying->GetFormID(), since, before, g_dark);
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	// ---------------------------------------------------------------- the player's own spell light (1.2.0)
	// A readied spell's hand glow (ActorMagicCaster::light) counts in the engine's light level, so Psychosis held
	// ready kept Darkness from filling in a dark room (player report 2026-10-29). The light level is cached on the
	// process: ID 39946 (called from ID 40447 +0x541 and ID 41381 +0x1C7) sums the lights on the actor (each NiLight's
	// diffuse x fade, +0x11C/+0x134 in the sum at 0x150F930) into middleHigh +0x3A8 at most every interval, stamping
	// middleHigh +0x3B0 and clearing middleLow +0x328 (force flag). For the player it runs twice: first with the hand
	// lights' fade 0 (that cache value is ours), then with the stamp and flag put back so the real update runs as
	// before - sneak detection still sees the glow.
	float g_lightNoCast = -1.0f;   // the player's cached light level without the hand lights, < 0 = none yet

	struct LightUpdate
	{
		using func_t = std::uint64_t(void*, RE::Actor*, std::uint64_t, std::uint64_t);

		static std::uint64_t thunk(void* a_process, RE::Actor* a_actor, std::uint64_t a_r8, std::uint64_t a_r9)
		{
			auto* player = Player();
			auto** procs = static_cast<std::uint8_t**>(a_process);
			if (!player || a_actor != player || !a_process || !procs[1] || !procs[2]) {
				return next(a_process, a_actor, a_r8, a_r9);
			}
			std::array<RE::NiLight*, 4> lights{};
			std::array<float, 4>        fades{};
			bool                        any = false;
			std::size_t                 i = 0;
			for (auto src : { RE::MagicSystem::CastingSource::kLeftHand, RE::MagicSystem::CastingSource::kRightHand,
					 RE::MagicSystem::CastingSource::kOther, RE::MagicSystem::CastingSource::kInstant }) {
				auto* caster = skyrim_cast<RE::ActorMagicCaster*>(player->GetMagicCaster(src));
				auto* light = caster && caster->light ? caster->light->light.get() : nullptr;
				if (light && light->GetLightRuntimeData().fade > 0.0f) {
					lights[i] = light;
					fades[i] = light->GetLightRuntimeData().fade;
					any = true;
				}
				++i;
			}
			auto* mh = procs[2];
			auto& cached = *reinterpret_cast<float*>(mh + 0x3A8);
			if (!any) {
				const auto r = next(a_process, a_actor, a_r8, a_r9);
				g_lightNoCast = cached;
				return r;
			}
			auto&      stamp = *reinterpret_cast<float*>(mh + 0x3B0);
			auto&      force = *(procs[1] + 0x328);
			const auto stamp0 = stamp;
			const auto force0 = force;
			for (std::size_t k = 0; k < lights.size(); ++k) {
				if (lights[k]) {
					lights[k]->GetLightRuntimeData().fade = 0.0f;
				}
			}
			const auto before = cached;
			next(a_process, a_actor, a_r8, a_r9);
			const bool updated = stamp != stamp0 || cached != before;
			if (updated) {
				g_lightNoCast = cached;
			}
			for (std::size_t k = 0; k < lights.size(); ++k) {
				if (lights[k]) {
					lights[k]->GetLightRuntimeData().fade = fades[k];
				}
			}
			stamp = stamp0;
			force = force0;
			return next(a_process, a_actor, a_r8, a_r9);
		}
		static inline REL::Relocation<func_t> next;
	};

	void InstallLightUpdate()
	{
		SKSE::AllocTrampoline(28);
		auto& tramp = SKSE::GetTrampoline();
		const auto vanilla = REL::ID(39946).address();
		std::uintptr_t prev = 0;
		for (auto [id, off] : { std::pair{ 40447, 0x541 }, std::pair{ 41381, 0x1C7 } }) {
			const auto site = REL::ID(id).address() + off;
			const auto* code = reinterpret_cast<const std::uint8_t*>(site);
			const auto target = code[0] == 0xE8 ? site + 5 + *reinterpret_cast<const std::int32_t*>(site + 1) : 0;
			if (target != vanilla) {
				SKSE::log::error("light-level update call not found at ID {} +{:X}; the hand-light exclusion is off", id, off);
				continue;
			}
			prev = tramp.write_call<5>(site, LightUpdate::thunk);
		}
		if (prev) {
			LightUpdate::next = prev;
			SKSE::log::info("light-level update hooked: the player's hand-cast spell lights no longer count for Darkness");
		}
	}

	// ---------------------------------------------------------------- filling
	// GetLightLevel's condition function post-processes the cached value (ID 37775); swapping our cache value in
	// for the call gives the same scale without the hand lights.
	double LightLevel()
	{
		double level = 1000.0;
		if (!g_lightLevel) {
			return level;
		}
		auto* player = Player();
		auto* proc = player ? player->GetActorRuntimeData().currentProcess : nullptr;
		auto* mh = proc ? reinterpret_cast<std::uint8_t**>(proc)[2] : nullptr;
		if (mh && g_lightNoCast >= 0.0f) {
			auto&      cached = *reinterpret_cast<float*>(mh + 0x3A8);
			const auto real = cached;
			cached = g_lightNoCast;
			g_lightLevel(player, nullptr, nullptr, level);
			cached = real;
		} else {
			g_lightLevel(player, nullptr, nullptr, level);
		}
		return level;
	}

	// every 250 ms on the main thread
	void Tick()
	{
		auto* player = Player();
		if (player && player->IsSneaking()) {
			g_lastSneakAt = Clock::now();   // 1.8.0
		}
		const bool paused = RE::UI::GetSingleton()->GameIsPaused();
		MeterKeepOpen();
		if (auto view = MeterView()) {
			MeterSetUp();
			if (g_dark > 0 && !g_meterShown) {
				MeterUpdate(g_dark, g_cfg.max);   // after a reopen's layout hid it
			}
			if (g_meterShown && g_dark == 0 && Seconds(Clock::now() - g_meterZeroSince) >= kMeterHideDelay) {
				MeterCall("main.doHide");
				g_meterShown = false;
			}
			view->SetVisible(!paused && !HudHidden());   // hidden with the HUD too (1.6.1, Ultimate Immersion Toggle)
		}
		const auto now = Clock::now();
		const double dt = std::min(Seconds(now - g_lastTick), 1.0);
		g_lastTick = now;
		if (!g_cfg.ready || !player || !player->Is3DLoaded() || paused || !Has(g_cfg.root)) {
			return;
		}
		const double light = LightLevel();
		if (Seconds(now - g_lastLightLog) >= kLightLogEvery) {
			g_lastLightLog = now;
			SKSE::log::info("light {:.0f}, Darkness {}; meter: {}", light, g_dark, MeterState());
		}
		const auto step = std::ranges::find_if(g_cfg.fill, [&](auto& f) { return light <= f.first; });
		if (step != g_cfg.fill.end()) {
			g_drainTimer = 0.0;
			const bool veil = g_cfg.veilEffect && player->AsMagicTarget()->HasMagicEffect(g_cfg.veilEffect);
			g_fillTimer += dt * (veil ? g_cfg.veilMult : 1.0) * SetGather();
			if (g_fillTimer >= step->second) {
				g_fillTimer = 0.0;
				if (g_dark < g_cfg.max) {
					SetDarkness(g_dark + 1, fmt::format("light {:.0f}{}", light, veil ? ", Shade Veil" : ""));
				}
			}
		} else if (Seconds(now - g_lastShroudTick) < kShroudHoldsDrain) {
			g_fillTimer = 0.0;
			g_drainTimer = 0.0;   // Draining Shroud is feeding the meter
		} else {
			g_fillTimer = 0.0;
			g_drainTimer += dt;
			if (g_drainTimer >= g_cfg.drainEvery) {
				g_drainTimer = 0.0;
				if (g_dark > 0) {
					SetDarkness(g_dark - 1, fmt::format("light {:.0f}", light));
				}
			}
		}
	}

	void StartTicker()
	{
		if (g_running.exchange(true)) {
			return;
		}
		g_lastTick = Clock::now();
		std::thread([] {
			while (g_running) {
				std::this_thread::sleep_for(250ms);
				SKSE::GetTaskInterface()->AddTask([] { Tick(); });
			}
		}).detach();
	}

	void OnMessage(SKSE::MessagingInterface::Message* a_msg)
	{
		switch (a_msg->type) {
		case SKSE::MessagingInterface::kDataLoaded:
			LoadConfig();
			RE::ScriptEventSourceHolder::GetSingleton()->AddEventSink<RE::TESSpellCastEvent>(CastSink::Get());
			RE::ScriptEventSourceHolder::GetSingleton()->AddEventSink<RE::TESHitEvent>(HitSink::Get());
			RE::ScriptEventSourceHolder::GetSingleton()->AddEventSink<RE::TESDeathEvent>(DeathSink::Get());
			SKSE::GetModCallbackEventSource()->AddEventSink(ModEventSink::Get());   // 1.7.0
			if (std::filesystem::exists("Data/Interface/oxygenMeter2.swf")) {
				RE::UI::GetSingleton()->Register(kMeterMenu, DarknessMeter::Create);
				g_meterRegistered = true;
			} else {
				SKSE::log::warn("Interface/oxygenMeter2.swf not found (Oxygen Meter 2 not installed): no Darkness meter");
			}
			StartTicker();
			break;
		case SKSE::MessagingInterface::kPostLoadGame:
		case SKSE::MessagingInterface::kNewGame:
			MeterOpen();
			// the global is saved with the game: a load keeps the Darkness it had
			SKSE::GetTaskInterface()->AddTask([new_game = a_msg->type == SKSE::MessagingInterface::kNewGame] {
				g_dark = (!new_game && g_cfg.darknessGlobal) ? std::clamp(static_cast<int>(g_cfg.darknessGlobal->value), 0, g_cfg.max) : 0;
				g_fillTimer = g_drainTimer = 0.0;
				SKSE::log::info("Darkness {} after {}", g_dark, new_game ? "a new game" : "a load");
				Publish();
				// 1.5.0: spells a talent used to grant (Nightblade's, now a passive) come off the player
				if (auto* player = Player()) {
					for (auto* spell : g_cfg.retiredSpells) {
						if (player->HasSpell(spell)) {
							player->RemoveSpell(spell);
							SKSE::log::info("retired spell {:08X} '{}' removed from the player", spell->GetFormID(), spell->GetName());
						}
					}
				}
			});
			break;
		default:
			break;
		}
	}
}

SKSE_PLUGIN_LOAD(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse);
	SKSE::log::info("ZenProphecyDarkness 1.8.0 loading, runtime {}", REL::Module::get().version().string());
	REL::Relocation<std::uintptr_t> spellVtbl{ RE::VTABLE_SpellItem[0] };
	AdjustCost::func = spellVtbl.write_vfunc(0x63, AdjustCost::thunk);
	REL::Relocation<std::uintptr_t> casterVtbl{ RE::VTABLE_ActorMagicCaster[0] };
	CheckCast::func = casterVtbl.write_vfunc(0x0A, CheckCast::thunk);
	InstallLightUpdate();
	SKSE::GetMessagingInterface()->RegisterListener(OnMessage);
	return true;
}
