#include "pch.h"

// Zenderal Framebuffer Texture Fix.
// In the Zenderal list the game's kFRAMEBUFFER render target has its RTV (and SRV) but a NULL texture pointer.
// Bottled Shaders' Night Eye and Camera FX take their scene target from that slot only when the RTV views the slot's
// texture (CameraFX::GetSceneTarget / ViewsResource), so both silently drew nothing: Night Eye was detected and active
// but the screen never changed (2026-12-08, traced with ZenNightEyeTrace 1.1.0-1.2.0). Twice a second this points a
// missing or mismatched texture at the resource the RTV views (AddRef'd: the slot then holds its own reference). It
// changes nothing else, and nothing when the slot is already consistent. Logs each repair.
// Log: My Games/Skyrim Special Edition/SKSE/ZenFramebufferTextureFix.log

SKSEPluginInfo(
	.Version = REL::Version{ 1, 0, 0, 0 },
	.Name = "ZenFramebufferTextureFix"sv,
	.Author = "Zenderal"sv,
	.StructCompatibility = SKSE::StructCompatibility::Independent,
	.RuntimeCompatibility = SKSE::VersionIndependence::AddressLibrary)

namespace
{
	int g_repairs{ 0 };

	void Check()
	{
		auto* renderer = RE::BSGraphics::Renderer::GetSingleton();
		if (!renderer) {
			return;
		}
		auto& slot = renderer->GetRuntimeData().renderTargets[RE::RENDER_TARGETS::kFRAMEBUFFER];
		auto* rtv = slot.RTV;
		if (!rtv) {
			return;
		}
		REX::W32::ID3D11Resource* viewed = nullptr;
		rtv->GetResource(&viewed);
		if (!viewed) {
			return;
		}
		auto* texture = static_cast<REX::W32::ID3D11Texture2D*>(viewed);
		if (static_cast<REX::W32::ID3D11Resource*>(slot.texture) != viewed) {
			REX::W32::D3D11_TEXTURE2D_DESC d{};
			texture->GetDesc(&d);
			const auto old = reinterpret_cast<std::uintptr_t>(slot.texture);
			viewed->AddRef();  // the slot's own reference
			slot.texture = texture;
			if (g_repairs++ < 50) {
				SKSE::log::info("kFRAMEBUFFER texture {:X} -> {:X} (the RTV's resource, {}x{} format {})", old,
					reinterpret_cast<std::uintptr_t>(texture), d.width, d.height, static_cast<int>(d.format));
			}
		}
		viewed->Release();  // GetResource's reference
	}

	void Loop()
	{
		for (;;) {
			Check();
			std::this_thread::sleep_for(std::chrono::milliseconds(500));
		}
	}
}

SKSE_PLUGIN_LOAD(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse);
	SKSE::log::info("ZenFramebufferTextureFix 1.0.0 loading, runtime {}", REL::Module::get().version().string());
	SKSE::GetMessagingInterface()->RegisterListener([](SKSE::MessagingInterface::Message* a_msg) {
		if (a_msg->type == SKSE::MessagingInterface::kDataLoaded) {
			std::thread(Loop).detach();
		}
	});
	return true;
}
