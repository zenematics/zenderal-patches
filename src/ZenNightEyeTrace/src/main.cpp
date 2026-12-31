#include "pch.h"

#include <Windows.h>
#include <TlHelp32.h>

// Testing tool, not part of the list. Bottled Shaders 2.0.0 (CommunityShaders.dll, TimeDateStamp 0x6B14DE7B) says
// "Night Eye is inactive" while the player has NightEyeEffect 06B10C (console HasMagicEffect = 1, 2026-12-08).
// Its check (disassembled): a per-frame update, skipped while Main Menu / Loading Menu / MapMenu / StatsMenu is open
// (its state flags +0x266..0x269), queues an SKSE task every 0.1 s (pending byte +0x142) that walks the player's
// active effects (game VisitEffects, ID 34540) and sets +0x141 when an effect's base is on its list (+0xF8) or has the
// Night Eye archetype. This logs, once a second on the main thread, what that check sees and what we see:
//   - Bottled: enabled (+0x50), active (+0x141), pending (+0x142), elapsed/queryElapsed (+0x174/+0x178), and (1.1.0) the post pass's gates: activation +0x170,
//     lastDrawnFrame +0x17C, worldPostProcessedFrame +0x180, worldPostProcessSeen +0x184, shaders +0x188/+0x190,
//     inputTexture +0x198, parameters +0x1C8, inputFormat +0x1FC, reloadShaders +0x200, shaderCompileFailed +0x201;
//     its list's FormIDs,
//     its four menu flags; and our own IsMenuOpen for the same four menus.
//   - Player: every active effect's base FormID, archetype, flags (inactive 0x8000 / dispelled 0x40000), time.
// One line a second while anything differs from the last line, else every 10 s. Reads only (1.2.0 repaired kFRAMEBUFFER.texture; off since 1.3.0, see kRepair).
// Offsets are for that one build: on any other TimeDateStamp it logs that and stops.
// Log: My Games/Skyrim Special Edition/SKSE/ZenNightEyeTrace.log

SKSEPluginInfo(
	.Version = REL::Version{ 1, 0, 0, 0 },
	.Name = "ZenNightEyeTrace"sv,
	.Author = "Zenderal"sv,
	.StructCompatibility = SKSE::StructCompatibility::Independent,
	.RuntimeCompatibility = SKSE::VersionIndependence::AddressLibrary)

namespace
{
	constexpr std::uint32_t  kStamp = 0x6B14DE7B;
	constexpr std::uintptr_t kNightEye = 0x26E0480;  // static NightEye feature object (holds its vtable 0x157B6B8)
	constexpr std::uintptr_t kState = 0x2775430;     // static state object read at +0x266..0x269
	constexpr std::uintptr_t kNightEyeVtable = 0x157B6B8;

	std::uintptr_t    g_base{ 0 };
	std::atomic<bool> g_busy{ false };
	std::string       g_last;
	std::int64_t      g_lastAt{ 0 };
	int               g_lines{ 0 };

	std::int64_t NowMs()
	{
		static const auto start = std::chrono::steady_clock::now();
		return std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - start).count();
	}

	template <class T>
	T Read(std::uintptr_t a_addr)
	{
		return *reinterpret_cast<const T*>(a_addr);
	}

	class Visitor : public RE::MagicTarget::ForEachActiveEffectVisitor
	{
	public:
		RE::BSContainer::ForEachResult Accept(RE::ActiveEffect* a_effect) override
		{
			if (a_effect) {
				const auto* base = a_effect->GetBaseObject();
				const auto  flags = Read<std::uint32_t>(reinterpret_cast<std::uintptr_t>(a_effect) + 0x7C);
				const bool  eye = base && (base->GetFormID() == 0x06B10C ||
                                             base->GetArchetype() == RE::EffectArchetypes::ArchetypeID::kNightEye);
				if (eye || all) {
					text += std::format(" [{:08X} {} arch {} flags {:X} {:.0f}/{:.0f}s base@{:X}]",
						base ? base->GetFormID() : 0, base ? base->GetFullName() : "?",
						base ? static_cast<int>(base->GetArchetype()) : -1, flags, a_effect->elapsedSeconds,
						a_effect->duration, reinterpret_cast<std::uintptr_t>(base));
				}
				++count;
			}
			return RE::BSContainer::ForEachResult::kContinue;
		}
		bool        all{ false };
		int         count{ 0 };
		std::string text;
	};


	// 1.3.0: the repair is off (kRepair), so the slot stays as the list leaves it, and a hardware write watch (DR0 on
	// kFRAMEBUFFER.texture, DR1 on its RTV, 8 bytes each) set on every thread from SKSE load (re-set every 250 ms for
	// 90 s, then every 5 s, so threads made later are covered) logs who writes them: value before/after, module+RVA
	// (with the Address Library ID inside SkyrimSE.exe), and the stack. First 3 writes per writing instruction.
	constexpr bool kRepair = false;
	constexpr int  kFrames = 14;
	constexpr int  kMaxHits = 96;
	struct Hit
	{
		std::atomic<bool> ready{ false };
		int               node{ 0 };
		std::uint64_t     before{ 0 };
		std::uint64_t     after{ 0 };
		DWORD             tid{ 0 };
		void*             rip{ nullptr };
		USHORT            n{ 0 };
		void*             frames[kFrames]{};
	};
	std::array<std::uint64_t*, 2>              g_watched{};
	std::array<std::atomic<std::uint64_t>, 2> g_shadow{};
	std::array<Hit, kMaxHits>                 g_hits{};
	std::atomic<int>                          g_hitCount{ 0 };
	int                                       g_flushed{ 0 };
	std::array<std::atomic<std::uintptr_t>, 64> g_rips{};
	std::array<std::atomic<int>, 64>            g_ripCounts{};
	std::atomic<long long>                    g_totalWrites{ 0 };
	std::vector<REL::IDDB::mapping_t>         g_offsets;

	bool CountRip(std::uintptr_t a_rip)
	{
		for (int i = 0; i < 64; ++i) {
			auto cur = g_rips[i].load();
			if (cur == 0) {
				std::uintptr_t expected = 0;
				if (g_rips[i].compare_exchange_strong(expected, a_rip)) {
					cur = a_rip;
				} else {
					cur = expected;
				}
			}
			if (cur == a_rip) {
				return g_ripCounts[i].fetch_add(1) < 3;
			}
		}
		return false;
	}

	LONG CALLBACK WatchHandler(EXCEPTION_POINTERS* a_info)
	{
		if (a_info->ExceptionRecord->ExceptionCode != EXCEPTION_SINGLE_STEP) {
			return EXCEPTION_CONTINUE_SEARCH;
		}
		auto*      ctx = a_info->ContextRecord;
		const auto dr6 = ctx->Dr6;
		if (!(dr6 & 0x3)) {
			return EXCEPTION_CONTINUE_SEARCH;
		}
		for (int i = 0; i < 2; ++i) {
			if (!(dr6 & (1ull << i)) || !g_watched[i]) {
				continue;
			}
			g_totalWrites.fetch_add(1);
			const std::uint64_t after = *g_watched[i];
			const std::uint64_t before = g_shadow[i].exchange(after);
			if (!CountRip(ctx->Rip)) {
				continue;
			}
			const int slot = g_hitCount.fetch_add(1);
			if (slot >= kMaxHits) {
				continue;
			}
			auto& h = g_hits[slot];
			h.node = i;
			h.before = before;
			h.after = after;
			h.tid = GetCurrentThreadId();
			h.rip = reinterpret_cast<void*>(ctx->Rip);
			h.n = RtlCaptureStackBackTrace(0, kFrames, h.frames, nullptr);
			h.ready.store(true, std::memory_order_release);
		}
		ctx->Dr6 = 0;
		return EXCEPTION_CONTINUE_EXECUTION;
	}

	std::string Where(const void* a_addr)
	{
		HMODULE mod{ nullptr };
		if (!GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
				static_cast<LPCWSTR>(a_addr), &mod) || !mod) {
			return std::format("{}", a_addr);
		}
		char path[MAX_PATH]{};
		GetModuleFileNameA(mod, path, MAX_PATH);
		const char* name = std::strrchr(path, '\\');
		name = name ? name + 1 : path;
		const auto rva = reinterpret_cast<std::uintptr_t>(a_addr) - reinterpret_cast<std::uintptr_t>(mod);
		std::string out = std::format("{}+0x{:X}", name, rva);
		if (mod == GetModuleHandleW(nullptr) && !g_offsets.empty()) {
			auto it = std::ranges::upper_bound(g_offsets, rva, {}, &REL::IDDB::mapping_t::offset);
			if (it != g_offsets.begin()) {
				--it;
				out += std::format(" (ID {} +0x{:X})", it->id, rva - it->offset);
			}
		}
		return out;
	}

	void SetWatch()
	{
		std::thread([] {
			const DWORD helper = GetCurrentThreadId();
			const DWORD pid = GetCurrentProcessId();
			HANDLE      snap = CreateToolhelp32Snapshot(TH32CS_SNAPTHREAD, 0);
			if (snap == INVALID_HANDLE_VALUE) {
				return;
			}
			THREADENTRY32 te{};
			te.dwSize = sizeof(te);
			for (BOOL ok = Thread32First(snap, &te); ok; ok = Thread32Next(snap, &te)) {
				if (te.th32OwnerProcessID != pid || te.th32ThreadID == helper) {
					continue;
				}
				HANDLE th = OpenThread(THREAD_SUSPEND_RESUME | THREAD_GET_CONTEXT | THREAD_SET_CONTEXT, FALSE, te.th32ThreadID);
				if (!th) {
					continue;
				}
				if (SuspendThread(th) != static_cast<DWORD>(-1)) {
					CONTEXT ctx{};
					ctx.ContextFlags = CONTEXT_DEBUG_REGISTERS;
					if (GetThreadContext(th, &ctx) &&
						(ctx.Dr0 != reinterpret_cast<DWORD64>(g_watched[0]) || ctx.Dr1 != reinterpret_cast<DWORD64>(g_watched[1]))) {
						ctx.Dr7 &= ~0x00FF000Full;
						ctx.Dr0 = reinterpret_cast<DWORD64>(g_watched[0]);
						ctx.Dr1 = reinterpret_cast<DWORD64>(g_watched[1]);
						ctx.Dr7 |= 0x1ull | (0x1ull << 16) | (0x2ull << 18);  // L0, write, 8 bytes
						ctx.Dr7 |= 0x4ull | (0x1ull << 20) | (0x2ull << 22);  // L1, write, 8 bytes
						SetThreadContext(th, &ctx);
					}
					ResumeThread(th);
				}
				CloseHandle(th);
			}
			CloseHandle(snap);
		}).join();
	}

	void Flush()
	{
		const int count = std::min(g_hitCount.load(), kMaxHits);
		while (g_flushed < count && g_hits[g_flushed].ready.load(std::memory_order_acquire)) {
			const auto& h = g_hits[g_flushed++];
			std::string stack;
			for (int f = 0; f < h.n; ++f) {
				stack += std::format("\n      {}", Where(h.frames[f]));
			}
			SKSE::log::info("WRITE kFRAMEBUFFER.{} {:X} -> {:X} thread {} at {}{}", h.node ? "RTV" : "texture",
				h.before, h.after, h.tid, Where(h.rip), stack);
		}
	}

	void WatchLoop()
	{
		const auto start = std::chrono::steady_clock::now();
		long long  lastTotal = 0;
		for (;;) {
			SetWatch();
			Flush();
			const auto total = g_totalWrites.load();
			if (total != lastTotal) {
				SKSE::log::info("watch: {} writes so far; texture {:X} RTV {:X}", total, *g_watched[0], *g_watched[1]);
				lastTotal = total;
			}
			const bool early = std::chrono::steady_clock::now() - start < std::chrono::seconds(90);
			std::this_thread::sleep_for(std::chrono::milliseconds(early ? 250 : 5000));
		}
	}

	void StartWatch()
	{
		auto* renderer = RE::BSGraphics::Renderer::GetSingleton();
		if (!renderer) {
			SKSE::log::info("watch: renderer singleton null at load");
			return;
		}
		auto& slot = renderer->GetRuntimeData().renderTargets[RE::RENDER_TARGETS::kFRAMEBUFFER];
		g_watched[0] = reinterpret_cast<std::uint64_t*>(&slot.texture);
		g_watched[1] = reinterpret_cast<std::uint64_t*>(&slot.RTV);
		g_shadow[0] = *g_watched[0];
		g_shadow[1] = *g_watched[1];
		{
			REL::Offset2ID o2i;
			g_offsets.assign(o2i.begin(), o2i.end());
			std::ranges::sort(g_offsets, {}, &REL::IDDB::mapping_t::offset);
		}
		SKSE::log::info("watch: kFRAMEBUFFER slot at {:X}, texture {:X} RTV {:X} at load; {} Address Library IDs",
			reinterpret_cast<std::uintptr_t>(&slot), *g_watched[0], *g_watched[1], g_offsets.size());
		AddVectoredExceptionHandler(1, WatchHandler);
		std::thread(WatchLoop).detach();
	}

	// 1.2.0: Night Eye (and Camera FX) draw into the game's kFRAMEBUFFER slot only when its RTV views its texture
	// (Bottled CameraFX::GetSceneTarget, ViewsResource). 1.1.0 showed the pass running every frame with no input,
	// so this logs that slot, and (test only) repairs it: when the texture is missing or is not what the RTV views,
	// the slot's texture is pointed at the RTV's own resource (AddRef'd, the old pointer kept and never released).
	std::string g_fbLast;
	std::string Framebuffer()
	{
		auto* renderer = RE::BSGraphics::Renderer::GetSingleton();
		if (!renderer) {
			return "renderer null";
		}
		auto& slot = renderer->GetRuntimeData().renderTargets[RE::RENDER_TARGETS::kFRAMEBUFFER];
		REX::W32::ID3D11Resource* viewed = nullptr;
		if (slot.RTV) {
			slot.RTV->GetResource(&viewed);
		}
		std::string texDesc = "-", viewedDesc = "-", rtvDesc = "-";
		if (slot.texture) {
			REX::W32::D3D11_TEXTURE2D_DESC d{};
			slot.texture->GetDesc(&d);
			texDesc = std::format("{}x{} fmt {} samples {} array {}", d.width, d.height, static_cast<int>(d.format),
				d.sampleDesc.count, d.arraySize);
		}
		if (viewed) {
			REX::W32::D3D11_TEXTURE2D_DESC d{};
			static_cast<REX::W32::ID3D11Texture2D*>(viewed)->GetDesc(&d);
			viewedDesc = std::format("{}x{} fmt {} samples {} array {}", d.width, d.height, static_cast<int>(d.format),
				d.sampleDesc.count, d.arraySize);
		}
		if (slot.RTV) {
			REX::W32::D3D11_RENDER_TARGET_VIEW_DESC d{};
			slot.RTV->GetDesc(&d);
			rtvDesc = std::format("fmt {} dim {} mip {}", static_cast<int>(d.format), static_cast<int>(d.viewDimension),
				d.texture2D.mipSlice);
		}
		const bool match = viewed && viewed == static_cast<REX::W32::ID3D11Resource*>(slot.texture);
		auto text = std::format("kFRAMEBUFFER texture {:X} ({}) RTV {:X} ({}) views {:X} ({}) SRV {:X} match {}",
			reinterpret_cast<std::uintptr_t>(slot.texture), texDesc, reinterpret_cast<std::uintptr_t>(slot.RTV), rtvDesc,
			reinterpret_cast<std::uintptr_t>(viewed), viewedDesc, reinterpret_cast<std::uintptr_t>(slot.SRV), match);
		if (kRepair && viewed && !match) {
			viewed->AddRef();
			slot.texture = static_cast<REX::W32::ID3D11Texture2D*>(viewed);
			text += " -> REPAIRED: texture set to the RTV's resource";
		}
		if (viewed) {
			viewed->Release();
		}
		return text;
	}

	void Sample()
	{
		auto* player = RE::PlayerCharacter::GetSingleton();
		auto* ui = RE::UI::GetSingleton();
		if (!player || !ui) {
			return;
		}
		const auto ne = g_base + kNightEye;
		const auto st = g_base + kState;
		std::string list;
		const auto  begin = Read<RE::EffectSetting**>(ne + 0xF8);
		const auto  end = Read<RE::EffectSetting**>(ne + 0x100);
		for (auto it = begin; it && it != end && it - begin < 16; ++it) {
			list += std::format("{}{:08X}@{:X}", list.empty() ? "" : ",", *it ? (*it)->GetFormID() : 0,
				reinterpret_cast<std::uintptr_t>(*it));
		}
		Visitor v;
		if (auto* target = player->GetMagicTarget()) {
			target->VisitEffects(v);
		}
		const auto line = std::format(
			"Bottled: vtable {} enabled {} active {} pending {} timer {:.3f}/{:.3f} draw activation {:.3f} lastDrawn {} worldPP {} seen {} vs {} ps {} input {} params {} reload {} compileFailed {} fmt {} list [{}] flags {}{}{}{} | "
			"IsMenuOpen main {} loading {} map {} stats {} | cell {} | player effects {}:{}",
			Read<std::uintptr_t>(ne) == g_base + kNightEyeVtable ? "ok" : "MISMATCH", Read<std::uint8_t>(ne + 0x50),
			Read<std::uint8_t>(ne + 0x141), Read<std::uint8_t>(ne + 0x142), Read<float>(ne + 0x174),
			Read<float>(ne + 0x178), Read<float>(ne + 0x170), Read<std::uint32_t>(ne + 0x17C),
			Read<std::uint32_t>(ne + 0x180), Read<std::uint8_t>(ne + 0x184), Read<std::uintptr_t>(ne + 0x188) != 0,
			Read<std::uintptr_t>(ne + 0x190) != 0, Read<std::uintptr_t>(ne + 0x198) != 0,
			Read<std::uintptr_t>(ne + 0x1C8) != 0, Read<std::uint8_t>(ne + 0x200), Read<std::uint8_t>(ne + 0x201),
			Read<std::uint32_t>(ne + 0x1FC), list, Read<std::uint8_t>(st + 0x266), Read<std::uint8_t>(st + 0x267),
			Read<std::uint8_t>(st + 0x268), Read<std::uint8_t>(st + 0x269), ui->IsMenuOpen(RE::MainMenu::MENU_NAME),
			ui->IsMenuOpen(RE::LoadingMenu::MENU_NAME), ui->IsMenuOpen(RE::MapMenu::MENU_NAME),
			ui->IsMenuOpen(RE::StatsMenu::MENU_NAME), player->GetParentCell() != nullptr, v.count,
			v.text.empty() ? " (no Night Eye effect)" : v.text);
		// timer values change every frame; compare without them
		const auto key = line.substr(0, line.find(" timer")) + line.substr(line.find(" list"));
		if (const auto fb = Framebuffer(); fb != g_fbLast || fb.find("REPAIRED") != std::string::npos) {
			SKSE::log::info("{}", fb);
			g_fbLast = fb;
		}
		const auto now = NowMs();
		if (key != g_last || now - g_lastAt >= 10000 || Read<std::uint8_t>(ne + 0x141)) {
			if (g_lines++ < 20000) {
				SKSE::log::info("{}", line);
			}
			g_last = key;
			g_lastAt = now;
		}
	}

	void Loop()
	{
		for (;;) {
			std::this_thread::sleep_for(std::chrono::milliseconds(1000));
			if (g_busy.exchange(true)) {
				continue;
			}
			SKSE::GetTaskInterface()->AddTask([] {
				Sample();
				g_busy = false;
			});
		}
	}

	bool FindBottled()
	{
		const auto mod = reinterpret_cast<std::uintptr_t>(::GetModuleHandleW(L"CommunityShaders.dll"));
		if (!mod) {
			SKSE::log::info("CommunityShaders.dll is not loaded; nothing to trace");
			return false;
		}
		const auto dos = reinterpret_cast<const IMAGE_DOS_HEADER*>(mod);
		const auto nt = reinterpret_cast<const IMAGE_NT_HEADERS64*>(mod + dos->e_lfanew);
		if (nt->FileHeader.TimeDateStamp != kStamp) {
			SKSE::log::info("CommunityShaders.dll TimeDateStamp {:08X}, offsets are for {:08X}; not tracing",
				nt->FileHeader.TimeDateStamp, kStamp);
			return false;
		}
		g_base = mod;
		SKSE::log::info("CommunityShaders.dll at {:X}, build {:08X}", mod, kStamp);
		return true;
	}
}

SKSE_PLUGIN_LOAD(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse);
	SKSE::log::info("ZenNightEyeTrace 1.3.0 loading, runtime {}", REL::Module::get().version().string());
	StartWatch();
	SKSE::GetMessagingInterface()->RegisterListener([](SKSE::MessagingInterface::Message* a_msg) {
		if (a_msg->type == SKSE::MessagingInterface::kDataLoaded && FindBottled()) {
			std::thread(Loop).detach();
		}
	});
	return true;
}
