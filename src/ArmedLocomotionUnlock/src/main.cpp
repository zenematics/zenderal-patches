// Unlocks Motion Matching Locomotion's own "Enable locomotion with weapons drawn" (MISLocomotion.ini, [Features]
// ArmedLocomotion) on Enderal's 1.7.104. Core 0.9.65 accepts that setting only on 1.5.97 with MIS.ini's
// EnableExperimentalFeatures on. Two branches in its settings loader are removed in memory; his files stay as shipped
// and his other experimental features stay off. Code changes are allowed by the author (sticky post, 4 Dec 2026).
//
// No CommonLib: one SKSE message and one memory patch. The exact 0.9.65 build is checked first; any other build is left alone.

#include <Windows.h>
#include <objbase.h>
#include <shlobj.h>

#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>

namespace
{
	struct PluginVersionData
	{
		std::uint32_t dataVersion;
		std::uint32_t pluginVersion;
		char          name[256];
		char          author[256];
		char          supportEmail[252];
		std::uint32_t versionIndependenceEx;
		std::uint32_t versionIndependence;
		std::uint32_t compatibleVersions[16];
		std::uint32_t seVersionRequired;
	};
	static_assert(sizeof(PluginVersionData) == 0x350);

	constexpr std::uint32_t Exe(std::uint32_t a_major, std::uint32_t a_minor, std::uint32_t a_build)
	{
		return a_major << 24 | a_minor << 16 | a_build << 4;
	}

	struct Message
	{
		const char*   sender;
		std::uint32_t type;
		std::uint32_t dataLen;
		void*         data;
	};

	struct Messaging
	{
		std::uint32_t version;
		bool (*RegisterListener)(std::uint32_t a_handle, const char* a_sender, void (*a_callback)(Message*));
		bool (*Dispatch)(std::uint32_t, std::uint32_t, void*, std::uint32_t, const char*);
		void* (*GetEventDispatcher)(std::uint32_t);
	};

	struct SkseInterface
	{
		std::uint32_t skseVersion;
		std::uint32_t runtimeVersion;
		std::uint32_t editorVersion;
		std::uint32_t isEditor;
		void* (*QueryInterface)(std::uint32_t a_id);
		std::uint32_t (*GetPluginHandle)();
	};

	void Log(const char* a_text)
	{
		PWSTR docs = nullptr;
		if (SUCCEEDED(SHGetKnownFolderPath(FOLDERID_Documents, 0, nullptr, &docs))) {
			const std::wstring path = std::wstring(docs) + L"\\My Games\\Skyrim Special Edition\\SKSE\\ZenArmedLocomotionUnlock.log";
			FILE*              f = nullptr;
			if (_wfopen_s(&f, path.c_str(), L"w") == 0 && f) {
				std::fprintf(f, "ZenArmedLocomotionUnlock 0.1.0: %s\n", a_text);
				std::fclose(f);
			}
		}
		CoTaskMemFree(docs);
	}

	constexpr std::uint32_t kStamp = 0x6B1A4555;
	constexpr std::uint32_t kImageSize = 0x3FF000;
	// LoadConfiguration: `test r15b,r15b / je locked` (experimental features) ... `cmp version / jne locked`
	constexpr std::uint32_t kExperimental = 0x7FB55;
	constexpr std::uint32_t kVersion = 0x7FB80;
	constexpr std::uint8_t  kExperimentalBytes[]{ 0x74, 0x43 };
	constexpr std::uint8_t  kVersionBytes[]{ 0x75, 0x18 };

	bool Nop(std::uint8_t* a_at)
	{
		DWORD old = 0;
		if (!VirtualProtect(a_at, 2, PAGE_EXECUTE_READWRITE, &old)) {
			return false;
		}
		a_at[0] = a_at[1] = 0x90;
		VirtualProtect(a_at, 2, old, &old);
		FlushInstructionCache(GetCurrentProcess(), a_at, 2);
		return true;
	}

	// kPostLoad: every plugin is loaded, and his loader only runs at kDataLoaded.
	void OnMessage(Message* a_msg)
	{
		if (!a_msg || a_msg->type != 0) {
			return;
		}
		auto* base = reinterpret_cast<std::uint8_t*>(GetModuleHandleW(L"MISLocomotion.dll"));
		if (!base) {
			Log("MISLocomotion.dll is not loaded; nothing to do");
			return;
		}
		const auto* nt = reinterpret_cast<const IMAGE_NT_HEADERS64*>(base + reinterpret_cast<const IMAGE_DOS_HEADER*>(base)->e_lfanew);
		if (nt->FileHeader.TimeDateStamp != kStamp || nt->OptionalHeader.SizeOfImage != kImageSize) {
			Log("MISLocomotion.dll is not the 0.9.65 build this was made for; left alone");
			return;
		}
		if (std::memcmp(base + kExperimental, kExperimentalBytes, 2) != 0 || std::memcmp(base + kVersion, kVersionBytes, 2) != 0) {
			Log("unexpected code in MISLocomotion.dll; left alone");
			return;
		}
		Log(Nop(base + kExperimental) && Nop(base + kVersion) ? "ArmedLocomotion unlocked" : "could not write to MISLocomotion.dll");
	}
}

extern "C" __declspec(dllexport) constinit PluginVersionData SKSEPlugin_Version{ 1, 1 << 16, "ZenArmedLocomotionUnlock", "Zenderal", "", 0, 0,
	{ Exe(1, 7, 104), 0 }, 0 };

extern "C" __declspec(dllexport) bool SKSEPlugin_Load(const SkseInterface* a_skse)
{
	const auto handle = a_skse->GetPluginHandle();
	auto*      messaging = static_cast<Messaging*>(a_skse->QueryInterface(5));
	return messaging && messaging->RegisterListener(handle, "SKSE", OnMessage);
}
