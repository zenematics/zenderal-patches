#include "pch.h"

#include <detours/detours.h>

// Bottled Shaders' Unified Water (a Community Shaders feature) replaces distant LOD water with its own tiles. When a
// terrain LOD chunk attaches, it looks the chunk up in its cache with WaterCache::GetLODCoords, which divides the
// chunk's base cell by the LOD level: it assumes chunks start at multiples of their size, as Tamriel's do. Vyn's LOD
// grid starts at cell -69, -55 (lodsettings\vyn.lod), so every chunk got the tiles of a different, 0-aligned chunk
// that only partly overlaps it. Those tiles hang under the wrong node and vanish with it as the camera turns, and
// where chunks of different LOD levels meet, cells get water twice or not at all (ZenWaterTrace, 2026-10-28).
//
// This runs after Unified Water's own attach hook (Detours chains onto it). For a chunk whose base cell is not a
// multiple of its LOD level, it throws away the tiles Unified Water made and builds them again, the way Unified Water
// does, from Unified Water's own disk cache (<worldspace>_cache.wc, the per-cell LOD4 entries), for the chunk's real
// cells. Aligned chunks (every Tamriel chunk) are left alone. Nothing is written to disk.
//
// 1.5.0: a coarse chunk stays attached for the quarters no finer chunk has taken over yet. Its water used to be a child
// of the terrain chunk and was hidden with that quarter; Unified Water moves it under its own root, and its visibility
// hook only handles LOD4, so the coarse tiles stayed under the finer chunks' water and fought with the real water near
// the player (trace 2026-10-29: LOD16 tiles drawn over loaded cells). Tiles of chunks built here now stay inside one
// quarter, and a quarter's tiles are hidden while any finer chunk is attached in it.
//
// 1.5.3: a finer chunk counts as cover only once it has water of its own. The game attaches some Vyn chunks without a
// water node (LOD4 at cell -17,-11 on the south-west coast, 2026-12-09): 1.5.0 still hid the coarse tiles of that
// quarter, and the hole showed the seabed as a flat sand-coloured square over the sea (curator's recording). Such a
// chunk now gets a plain node of this DLL's own under Unified Water's root with its tiles, removed again on detach.

SKSEPluginInfo(
	.Version = REL::Version{ 1, 6, 1, 0 },
	.Name = "ZenUnifiedWaterGrid"sv,
	.Author = "Zenderal"sv,
	.StructCompatibility = SKSE::StructCompatibility::Independent,
	.RuntimeCompatibility = SKSE::VersionIndependence::AddressLibrary)

namespace
{
	// Unified Water's on-disk layout (WaterCache.h): a 32-byte header, then 32-byte instructions
	struct CacheHeader
	{
		std::uint32_t label;
		std::int32_t  width, height, minX, minY, maxX, maxY, dataCount;
	};
	static_assert(sizeof(CacheHeader) == 32);

	struct CacheInstruction
	{
		std::uint32_t lodLevel;
		std::uint32_t pad;
		std::uint64_t form;  // runtime FormID in the low 32 bits on disk
		std::int32_t  x, y;
		std::uint32_t size;
		float         waterHeight;
	};
	static_assert(sizeof(CacheInstruction) == 32);

	struct CellWater
	{
		RE::FormID formID;
		float      height;
	};

	struct WorldCache
	{
		std::filesystem::file_time_type             stamp{};
		bool                                        loaded = false;
		std::unordered_map<std::uint64_t, CellWater> cells;  // key = (x, y)
	};

	using Attach_t = void (*)(RE::BGSTerrainBlock*);
	Attach_t g_attach = nullptr;
	Attach_t g_detach = nullptr;

	// every attached terrain chunk, for hiding a coarse chunk's quarters that finer chunks cover
	struct Attached
	{
		const RE::TESWorldSpace* ws;
		int                      lod, bx, by;
		RE::NiPointer<RE::NiNode> builtWater;  // set when this DLL built the chunk's tiles; held so it can't dangle
		RE::NiPointer<RE::NiNode> ownNode;     // 1.5.3: the node this DLL made for a chunk the game left without one
		bool                      cover = false;  // 1.5.3: has water of its own (or no water cells): may hide coarse tiles
	};
	std::unordered_map<RE::BGSTerrainBlock*, Attached> g_attached;
	std::recursive_mutex                               g_lock;          // 1.6.0: the hooks and the worldspace sync share g_attached
	bool                                               g_tileDepth = false;  // 1.6.0: [Tiles] Depth in ZenUnifiedWaterGrid.ini

	RE::NiPointer<RE::BSTriShape>              g_mesh;
	std::unordered_map<std::string, WorldCache> g_caches;
	int                                        g_rebuilt = 0;
	constexpr int                              kMaxTileCells = 32;  // no cap (1.2.0 test reverted: one change at a time)

	std::uint64_t Key(std::int32_t a_x, std::int32_t a_y)
	{
		return (static_cast<std::uint64_t>(static_cast<std::uint32_t>(a_x)) << 32) | static_cast<std::uint32_t>(a_y);
	}

	int Mod(int a_v, int a_m)
	{
		const int r = a_v % a_m;
		return r < 0 ? r + a_m : r;
	}

	RE::NiNode* WaterLODRoot()
	{
		// the global Unified Water parents its tiles to (gWaterLOD, UnifiedWater.cpp)
		static auto** root = reinterpret_cast<RE::NiNode**>(REL::RelocationID(516171, 402322).address());
		return root ? *root : nullptr;
	}

	const WorldCache* GetCache(const RE::TESWorldSpace* a_ws)
	{
		if (!a_ws || a_ws->editorID.empty()) {
			return nullptr;
		}
		const std::string name = a_ws->editorID.c_str();
		const std::filesystem::path path = std::filesystem::path("Data/SKSE/Plugins/CommunityShaders/UnifiedWaterCache") / (name + "_cache.wc");
		std::error_code ec;
		const auto stamp = std::filesystem::last_write_time(path, ec);
		auto& cache = g_caches[name];
		if (ec) {
			cache.loaded = false;
			return nullptr;
		}
		if (cache.loaded && cache.stamp == stamp) {
			return &cache;
		}
		// (re)read: first use, or Unified Water rebuilt the cache this session
		cache = {};
		std::ifstream in(path, std::ios::binary);
		CacheHeader   hdr{};
		if (!in.read(reinterpret_cast<char*>(&hdr), sizeof(hdr)) || hdr.label != 'HCTW' || hdr.dataCount < 0) {
			SKSE::log::error("{}: unreadable cache header ({})", name, path.string());
			return nullptr;
		}
		std::vector<CacheInstruction> ins(static_cast<std::size_t>(hdr.dataCount));
		if (!in.read(reinterpret_cast<char*>(ins.data()), static_cast<std::streamsize>(ins.size() * sizeof(CacheInstruction)))) {
			SKSE::log::error("{}: cache shorter than its {} instructions", name, hdr.dataCount);
			return nullptr;
		}
		for (const auto& i : ins) {
			if (i.lodLevel == 4 && i.size == 1) {  // LOD4 is never merged: one entry per water cell
				cache.cells[Key(i.x, i.y)] = { static_cast<RE::FormID>(i.form & 0xFFFFFFFF), i.waterHeight };
			}
		}
		cache.stamp = stamp;
		cache.loaded = true;
		SKSE::log::info("{}: read {} water cells from Unified Water's cache (bounds {},{} to {},{})", name, cache.cells.size(),
			hdr.minX, hdr.minY, hdr.maxX, hdr.maxY);
		return &cache;
	}

	struct Tile
	{
		std::int32_t      x, y, size;
		float             height;
		RE::TESWaterForm* form;
	};

	// Unified Water's GenerateInstructions merge, on the chunk's real cells: greedy squares of equal height and form
	std::vector<Tile> BuildTiles(const WorldCache& a_cache, std::int32_t a_bx, std::int32_t a_by, std::int32_t a_lod)
	{
		std::vector<Tile> out;
		std::vector<bool> done(static_cast<std::size_t>(a_lod * a_lod), false);
		const auto        at = [&](int lx, int ly) -> const CellWater* {
            const auto it = a_cache.cells.find(Key(a_bx + lx, a_by + ly));
            return it == a_cache.cells.end() ? nullptr : &it->second;
		};
		for (int ly = 0; ly < a_lod; ++ly) {
			for (int lx = 0; lx < a_lod; ++lx) {
				if (done[ly * a_lod + lx]) {
					continue;
				}
				done[ly * a_lod + lx] = true;
				const auto* c = at(lx, ly);
				if (!c) {
					continue;
				}
				auto* form = RE::TESForm::LookupByID<RE::TESWaterForm>(c->formID);
				if (!form || form->GetFormType() != RE::FormType::Water) {
					continue;
				}
				int size = 1;
				if (a_lod > 4) {  // LOD4 tiles stay single cells: they are hidden one by one as real cells load
					// kMaxTileCells: 1.2.0 tried 4 (the water mesh is one 4-vertex quad and the shader biases depth per vertex);
				// 1.3.0 sets it back to 32, no cap, to test the reflection/normals release alone.
				// 1.5.0: never across a quarter of the chunk, so a quarter a finer chunk covers can be hidden whole
				const int q = a_lod / 2;
				const int maxSize = std::min({ q - lx % q, q - ly % q, kMaxTileCells });
					for (int cand = 2; cand <= maxSize; ++cand) {
						bool ok = true;
						for (int d = 0; d < cand && ok; ++d) {
							for (const auto [qx, qy] : { std::pair{ lx + d, ly + cand - 1 }, std::pair{ lx + cand - 1, ly + d } }) {
								const auto* q = at(qx, qy);
								if (done[qy * a_lod + qx] || !q || q->height != c->height || q->formID != c->formID) {
									ok = false;
									break;
								}
							}
						}
						if (!ok) {
							break;
						}
						size = cand;
					}
				}
				for (int yy = ly; yy < ly + size; ++yy) {
					for (int xx = lx; xx < lx + size; ++xx) {
						done[yy * a_lod + xx] = true;
					}
				}
				out.push_back({ a_bx + lx, a_by + ly, size, c->height, form });
			}
		}
		return out;
	}

	// Bottled Shaders' helpers (UnifiedWater.cpp at 15b72841 = Bottled Shaders 1.0.27), copied as they are
	void QueueDeferredRelease(RE::NiPointer<RE::NiRefObject>& a_object)
	{
		static REL::Relocation<void(RE::NiPointer<RE::NiRefObject>*)> func{ REL::RelocationID(69180, 70544) };
		func(&a_object);
	}

	// a_firstNew: the array's size before the tile's AddWater. Entries from that index on were created by it and are
	// always removed (1.5.1, Bottled Shaders 1.0.27's fix): such an entry points at the tile's material, so a
	// transient reference from another thread must not keep it listed past the tile. Older entries go only when the
	// array holds their last reference, as TESWaterSystem::RemoveWater does.
	template <class Entry>
	void RemoveOrphanedEntry(RE::BSTArray<RE::NiPointer<Entry>>& a_entries, const Entry* a_entry, std::uint32_t a_firstNew)
	{
		if (!a_entry) {
			return;
		}
		const auto it = std::ranges::find_if(a_entries, [&](const auto& a_candidate) { return a_candidate.get() == a_entry; });
		if (it == a_entries.end()) {
			return;
		}
		if (static_cast<std::uint32_t>(it - a_entries.begin()) < a_firstNew && a_entry->GetRefCount() != 1) {
			return;
		}
		RE::NiPointer<RE::NiRefObject> released{ it->get() };
		QueueDeferredRelease(released);
		a_entries.erase(it);
	}

	void DropChildren(RE::NiNode* a_water, bool a_unregister)
	{
		auto* ws = RE::TESWaterSystem::GetSingleton();
		auto  count = a_water->GetChildren().size();
		while (count > 0) {
			const auto child = a_water->GetChildren()[count - 1];
			if (child && a_unregister && ws) {
				ws->RemoveWater(child.get());
			}
			a_water->DetachChildAt(static_cast<std::uint32_t>(--count));
		}
	}

	void DropOwnNode(Attached& a_entry);
	void DropChildren(RE::NiNode* a_water, bool a_unregister);

	// 1.5.4: a water node for a chunk the game attached without one: a clone of another chunk's (game-made) water
	// node, its children dropped and its multibound box moved onto this chunk's cells
	RE::NiPointer<RE::NiNode> CloneWaterNode(RE::BGSTerrainBlock* a_block, int a_lod)
	{
		RE::BSMultiBoundNode* donor = nullptr;
		RE::BGSTerrainBlock*  donorBlock = nullptr;
		for (auto& [blk, e] : g_attached) {
			if (blk == a_block || e.ownNode || !e.builtWater) {
				continue;
			}
			auto* mbn = e.builtWater->AsMultiBoundNode();
			if (!mbn) {
				continue;
			}
			const auto& mb = mbn->GetRuntimeData().multiBound;
			if (mb && mb->data && mb->data->GetRTTI() && std::string_view(mb->data->GetRTTI()->GetName()) == "BSMultiBoundAABB"sv) {
				donor = mbn;
				donorBlock = blk;
				break;
			}
		}
		if (!donor || !donorBlock->node) {
			return {};
		}
		RE::NiCloningProcess cloning;
		auto*                obj = donor->CreateClone(cloning);
		auto*                clone = obj ? static_cast<RE::NiAVObject*>(obj)->AsMultiBoundNode() : nullptr;
		if (!clone) {
			return {};
		}
		RE::NiPointer<RE::NiNode> out(clone);
		DropChildren(clone, false);  // copies of the donor's tiles, never registered
		const auto& mb = clone->GetRuntimeData().multiBound;
		if (!mb || !mb->data || mb->data.get() == donor->GetRuntimeData().multiBound->data.get()) {
			return {};  // the box must be the clone's own
		}
		auto*       box = static_cast<RE::BSMultiBoundAABB*>(mb->data.get());
		const auto* dbox = static_cast<RE::BSMultiBoundAABB*>(donor->GetRuntimeData().multiBound->data.get());
		// is the donor's box in world space or the node's own? whichever its centre sits closer to
		const int   dlod = static_cast<int>(donorBlock->node->GetLODLevel());
		const auto  dT = donor->local.translate;
		const float dh = dlod * 2048.0f;
		const float errWorld = std::abs(dbox->center.x - (dT.x + dh)) + std::abs(dbox->center.y - (dT.y + dh));
		const float errLocal = std::abs(dbox->center.x - dh) + std::abs(dbox->center.y - dh);
		const auto  T = a_block->chunk->local.translate;
		const float h = a_lod * 2048.0f;
		const bool  world = errWorld < errLocal;
		box->center.x = (world ? T.x : 0.0f) + h;
		box->center.y = (world ? T.y : 0.0f) + h;
		box->size.x = h;
		box->size.y = h;
		clone->local.translate = T;
		SKSE::log::info("own water node from LOD{} chunk at cell {},{}'s (box in {} space)", dlod, donorBlock->node->baseCellX,
			donorBlock->node->baseCellY, world ? "world" : "node");
		return out;
	}

	// UpdateWaterMeshSubVisibility's rule (UnifiedWater.cpp): a LOD4 tile over a loaded cell with water is hidden
	void CullOverLoadedCells(RE::NiNode* a_water)
	{
		auto* tes = RE::TES::GetSingleton();
		if (!tes || !tes->gridCells) {
			return;
		}
		const auto& grid = tes->gridCells;
		const int   len = static_cast<int>(grid->length);
		const int   offX = tes->currentGridX - (len >> 1);
		const int   offY = tes->currentGridY - (len >> 1);
		for (const auto& child : a_water->GetChildren()) {
			if (!child) {
				continue;
			}
			const int x = static_cast<int>(std::floor(child->world.translate.x / 4096.0f)) - offX;
			const int y = static_cast<int>(std::floor(child->world.translate.y / 4096.0f)) - offY;
			bool      cull = false;
			if (x >= 0 && y >= 0 && x < len && y < len) {
				if (const auto cell = grid->GetCell(x, y); cell && cell->cellState.any(RE::TESObjectCELL::CellState::kAttached, static_cast<RE::TESObjectCELL::CellState>(6))) {
					cull = cell->cellFlags.any(RE::TESObjectCELL::Flag::kHasWater);
				}
			}
			child->SetAppCulled(cull);
		}
	}

	// 1.6.1: the worldspace whose LOD is on screen. A child worldspace that uses its parent's LOD data (the Sun Temple,
	// CapitalCityUpperTemple, shows Vyn's) counts as that parent; Akropolis uses only Vyn's map data and stays itself.
	// 1.6.0 compared the raw worldspace and hid all of Vyn's water in every such child.
	const RE::TESWorldSpace* LodWorld(const RE::TESWorldSpace* a_ws)
	{
		while (a_ws && a_ws->parentWorld && a_ws->parentUseFlags.any(RE::TESWorldSpace::ParentUseFlag::kUseLODData)) {
			a_ws = a_ws->parentWorld;
		}
		return a_ws;
	}

	// hide each built LOD8+ tile whose quarter of its chunk has a finer chunk attached (the quadtree shows a coarse
	// chunk's quarter only while no finer chunk is displayed there)
	void CullCoveredQuarters()
	{
		// a block that went away without a detach (worldspace change) must not count as cover
		const auto* tes = RE::TES::GetSingleton();
		const auto* current = LodWorld(tes ? tes->GetRuntimeData2().worldSpace : nullptr);
		// 1.6.0: entries of another worldspace are kept (SyncWorldspace hides their water and shows it again on return)
		auto* root = WaterLODRoot();
		int   hidden = 0, total = 0;
		for (const auto& [block, a] : g_attached) {
			if (LodWorld(a.ws) != current) {
				continue;
			}
			if (!a.builtWater || a.lod <= 4 || a.builtWater->parent != root) {
				continue;
			}
			const int q = a.lod / 2;
			for (const auto& child : a.builtWater->GetChildren()) {
				if (!child) {
					continue;
				}
				const float half = child->local.scale * 2048.0f;
				const int   cx = static_cast<int>(std::floor((child->local.translate.x - half) / 4096.0f + 0.5f));
				const int   cy = static_cast<int>(std::floor((child->local.translate.y - half) / 4096.0f + 0.5f));
				const int   qx0 = a.bx + (cx / q) * q;
				const int   qy0 = a.by + (cy / q) * q;
				bool        covered = false;
				for (const auto& [other, b] : g_attached) {
					if (b.ws == a.ws && b.cover && b.lod < a.lod && b.bx < qx0 + q && qx0 < b.bx + b.lod && b.by < qy0 + q && qy0 < b.by + b.lod) {
						covered = true;
						break;
					}
				}
				child->SetAppCulled(covered);
				++total;
				hidden += covered ? 1 : 0;
			}
		}
		static int lastHidden = -1;
		if (hidden != lastHidden) {
			SKSE::log::info("coarse tiles hidden under finer chunks: {} of {}", hidden, total);
			lastHidden = hidden;
		}
	}

	void Rebuild(RE::BGSTerrainBlock* a_block)
	{
		auto*                     node = a_block->node;
		RE::NiNode*               water = a_block->water;
		const bool                makeOwn = !water;  // 1.5.3: the game gave this chunk no water node: build one of ours
		RE::NiPointer<RE::NiNode> own;
		if (!node || !a_block->chunk || !g_mesh || !node->manager) {
			SKSE::log::info("skip: block without {}{}{}{}", node ? "" : "node ", water ? "" : "water-node ", a_block->chunk ? "" : "chunk ",
				node ? std::format("(LOD{} chunk at cell {},{})", static_cast<int>(node->GetLODLevel()), node->baseCellX, node->baseCellY) : ""s);
			return;
		}
		const int lod = static_cast<int>(node->GetLODLevel());
		if (lod < 4 || lod > 32) {
			return;
		}
		const int bx = node->baseCellX;
		const int by = node->baseCellY;
		if (Mod(bx, lod) == 0 && Mod(by, lod) == 0) {
			SKSE::log::info("skip: LOD{} chunk at cell {},{} is aligned", lod, bx, by);
			return;  // Unified Water's lookup is right for aligned chunks
		}
		const auto* cache = GetCache(node->manager->worldSpace);
		if (!cache) {
			return;
		}
		auto* root = WaterLODRoot();
		if (!root) {
			return;
		}
		const auto tiles = BuildTiles(*cache, bx, by, lod);
		if (makeOwn) {
			if (lod >= 32) {
				return;  // LOD32 -5,9 is Enderal's world-map mesh, not terrain: no water is right (1.3.1); 1.5.3 crashed on it
			}
			if (tiles.empty()) {
				g_attached[a_block].cover = true;  // no water cells here: nothing for a coarse tile to show either
				return;
			}
			// 1.5.4: the game's AddWater reads the tile's parent as a BSMultiBoundNode with a multibound (1.5.3's plain
			// NiNode: null read at SkyrimSE+52BEFF, ID 32179, crash 2026-12-09). Clone a water node another chunk has
			// and move its box onto this chunk; with none to copy, build nothing (the coarse tiles then stay shown).
			own = CloneWaterNode(a_block, lod);
			if (!own) {
				SKSE::log::info("LOD{} chunk at cell {},{}: no water node and none to copy yet; coarse tiles stay", lod, bx, by);
				return;
			}
			water = own.get();
		}
		const bool owned = makeOwn || a_block->waterAttached;  // Unified Water took the node (it is under the LOD water root)
		if (tiles.empty()) {
			if (owned) {
				DropChildren(water, false);  // its tiles were for another chunk; this one has no water
			}
			SKSE::log::info("LOD{} chunk at cell {},{}: no water cells{}", lod, bx, by, owned ? " (dropped Unified Water's tiles)" : "");
			g_attached[a_block].cover = true;
			return;
		}

		RE::NiPointer<RE::NiNode> keep(water);
		if (makeOwn) {
			// fresh node, nothing to drop
		} else if (owned) {
			DropChildren(water, false);  // Unified Water already took its tiles out of the water system
		} else {
			// Unified Water found nothing for the wrong chunk and left the node on the terrain chunk: take it the same way
			a_block->chunk->DetachChild2(water);
			water->local.translate = a_block->chunk->local.translate;
			DropChildren(water, true);
		}

		std::vector<RE::BSTriShape*> built;
		built.reserve(tiles.size());
		float lo = FLT_MAX, hi = -FLT_MAX;
		for (const auto& t : tiles) {
			RE::NiCloningProcess cloning;
			auto*                clone = g_mesh->CreateClone(cloning);
			auto*                shape = clone ? static_cast<RE::NiAVObject*>(clone)->AsTriShape() : nullptr;
			if (!shape) {
				continue;
			}
			shape->local.scale = static_cast<float>(t.size);
			shape->local.translate = { (t.x - bx) * 4096.0f + t.size * 2048.0f, (t.y - by) * 4096.0f + t.size * 2048.0f, t.height };
			water->AttachChild(shape, true);
			built.push_back(shape);
			lo = std::min(lo, t.height);
			hi = std::max(hi, t.height);
		}

		auto* ws = RE::TESWaterSystem::GetSingleton();
		{
			RE::BSSpinLockGuard guard(ws->lock);
			ws->waterObjects.reserve(ws->waterObjects.size() + static_cast<std::uint32_t>(built.size()));
		}
		for (std::size_t i = 0; i < built.size(); ++i) {
			auto*       shape = built[i];
			const auto& t = tiles[i];
			{
				// Bottled Shaders' own registration (UnifiedWater.cpp, 1.0.27): AddWater under the water system's
				// lock, then take the object back off the list and release the reflection and normals entries it left
				// behind. Those keep raw pointers to the tile's material; 1.1.0 left them (upstream's older code), and
				// every Vyn tile is built here, so tiles drew from stale reflection/normals state.
				RE::BSSpinLockGuard guard(ws->lock);
				const auto          firstNewReflection = ws->waterReflections.size();
				const auto          firstNewNormals = ws->waterNormals.size();
				ws->AddWater(shape, t.form, t.height, nullptr, true, false);
				if (!ws->waterObjects.empty() && ws->waterObjects.back()->shape.get() == shape) {
					const auto reflections = ws->waterObjects.back()->reflections.get();
					const auto normals = ws->waterObjects.back()->normals.get();
					ws->waterObjects.pop_back();
					RemoveOrphanedEntry(ws->waterReflections, reflections, firstNewReflection);
					RemoveOrphanedEntry(ws->waterNormals, normals, firstNewNormals);
				}
			}
			if (const auto prop = shape->GetGeometryRuntimeData().shaderProperty.get(); prop && prop->GetRTTI() &&
				std::string_view(prop->GetRTTI()->GetName()) == "BSWaterShaderProperty"sv) {
				auto*                                                              wsp = static_cast<RE::BSWaterShaderProperty*>(prop);
				// 1.4.0: Unified Water's 0b10000100 without bit 0x4 (Depth by the usual naming), set before the tile is
				// first drawn. With it, whole tiles read ~zero water thickness from the depth buffer and drew only the
				// seabed behind them, coming and going with the view (verified in game 2026-10-28: patches gone without
				// it). Why the depth read fails is not known. Cost: no depth-based shallows on distant LOD water.
				// 1.6.0: [Tiles] Depth=1 builds them with the flag again (test switch: soft shallows on distant water).
				REX::EnumSet<RE::BSWaterShaderProperty::WaterFlag, std::uint32_t> flags =
					static_cast<RE::BSWaterShaderProperty::WaterFlag>(g_tileDepth ? 0b10000100 : 0b10000000);
				flags.set(RE::BSWaterShaderProperty::WaterFlag::kUseCubemapReflections, RE::BSWaterShaderProperty::WaterFlag::kUseReflections);
				if (t.form->flags.any(RE::TESWaterForm::Flag::kEnableFlowmap)) {
					flags.set(RE::BSWaterShaderProperty::WaterFlag::kEnableFlowmap);
				}
				if (t.form->flags.any(RE::TESWaterForm::Flag::kBlendNormals)) {
					flags.set(RE::BSWaterShaderProperty::WaterFlag::kBlendNormals);
				}
				wsp->waterFlags = flags;
			}
		}

		// the node's multibound (from the .btr) covers this chunk at one height; stretch it over lake heights too
		if (auto* mbn = water->AsMultiBoundNode(); mbn && !built.empty()) {
			auto& mb = mbn->GetRuntimeData().multiBound;
			if (mb && mb->data && mb->data->GetRTTI() && std::string_view(mb->data->GetRTTI()->GetName()) == "BSMultiBoundAABB"sv) {
				auto*       box = static_cast<RE::BSMultiBoundAABB*>(mb->data.get());
				const float bLo = box->center.z - std::abs(box->size.z);
				const float bHi = box->center.z + std::abs(box->size.z);
				if (lo < bLo || hi > bHi) {
					const float nLo = std::min(lo, bLo), nHi = std::max(hi, bHi);
					box->center.z = (nLo + nHi) * 0.5f;
					box->size.z = (nHi - nLo) * 0.5f;
				}
			}
		}

		if (makeOwn) {
			root->AttachChild(water, true);  // ours alone: the game's waterAttached stays as it was
		} else if (!owned) {
			root->AttachChild(water, true);
			a_block->waterAttached = true;
		}
		water->SetAppCulled(false);  // 1.6.0: SyncWorldspace may have hidden this node while another worldspace was current
		RE::NiUpdateData update;
		water->Update(update);
		if (lod == 4) {
			CullOverLoadedCells(water);
		}
		ws->Enable();

		g_attached[a_block].builtWater = RE::NiPointer<RE::NiNode>(water);
		g_attached[a_block].ownNode = own;
		g_attached[a_block].cover = true;
		++g_rebuilt;
		if (makeOwn) {
			static std::set<std::tuple<int, int, int>> told;
			if (told.insert({ lod, bx, by }).second) {
				SKSE::log::info("LOD{} chunk at cell {},{}: the game gave it no water node; {} tiles built on a node of our own", lod, bx, by, built.size());
			}
		} else {
			SKSE::log::info("LOD{} chunk at cell {},{}: {} tiles rebuilt on the real grid ({}), {} attaches so far", lod, bx, by, built.size(),
				owned ? "replaced Unified Water's" : "Unified Water had none", g_rebuilt);
		}
	}

	// 1.5.3: take a node of ours (a chunk the game attached without water) back off Unified Water's root
	void DropOwnNode(Attached& a_entry)
	{
		if (!a_entry.ownNode) {
			return;
		}
		if (auto* parent = a_entry.ownNode->parent) {
			parent->DetachChild2(a_entry.ownNode.get());
		}
		DropChildren(a_entry.ownNode.get(), false);  // its tiles were taken off the water system's list when built
		a_entry.ownNode.reset();
		a_entry.builtWater.reset();
	}

	// 1.5.5: only Vyn. Its LOD grid origin (-69, -55, lodsettingsyn.lod) is the misalignment this DLL was built for.
	// From 1.5.2 (the first build whose hook actually ran under Bottled Shaders 1.0.27) it also rebuilt the meditation
	// worldspace Akropolis (cells from -2, -1, no LOD files): sand-coloured sheets floating among the ruins that
	// vanished up close (curator 2026-12-09). Its 2026-11-09 fix was verified while this DLL's hook had failed.
	bool IsVyn(const RE::BGSTerrainBlock* a_block)
	{
		const auto* node = a_block->node;
		const auto* ws = node && node->manager ? node->manager->worldSpace : nullptr;
		const bool  vyn = ws && ws->editorID == "Vyn";
		if (!vyn) {
			static std::unordered_set<const RE::TESWorldSpace*> logged;
			static std::mutex                                   lock;
			const std::scoped_lock                              guard(lock);
			if (logged.insert(ws).second) {
				SKSE::log::info("{}: not Vyn, left to Unified Water", ws ? ws->editorID.c_str() : "(no worldspace)");
			}
		}
		return vyn;
	}

	void AttachHook(RE::BGSTerrainBlock* a_block)
	{
		const bool wasAttached = a_block && a_block->attached;
		// 1.1.0 handed blocks without a water pointer their chunk's WATER node by name, for LOD32 -5,9. Removed in
		// 1.3.1: that file is Enderal's world-map mesh ("map" plane at z 100000, "background" at 97000), not terrain,
		// so the game leaving it without water is right.
		auto* waterBefore = a_block ? a_block->water : nullptr;
		g_attach(a_block);  // Unified Water's hook, then the game's own attach
		const std::scoped_lock guard(g_lock);
		if (a_block && !wasAttached && a_block->attached && !a_block->water && a_block->node) {
			// diagnostic (1.0.2): which attaches come out with no water node, and whether they had one going in
			SKSE::log::info("attach without water node: LOD{} chunk at cell {},{} (had one before the call: {}, chunk {})",
				static_cast<int>(a_block->node->GetLODLevel()), a_block->node->baseCellX, a_block->node->baseCellY,
				waterBefore != nullptr, a_block->chunk != nullptr);
		}
		if (a_block && !wasAttached && a_block->attached && !IsVyn(a_block)) {
			return;  // 1.5.5: other worldspaces stay Unified Water's own
		}
		if (a_block && !wasAttached && a_block->attached) {
			if (const auto* node = a_block->node) {
				if (const auto it = g_attached.find(a_block); it != g_attached.end()) {
					DropOwnNode(it->second);  // went away without our detach hook seeing it
				}
				g_attached[a_block] = { node->manager ? node->manager->worldSpace : nullptr, static_cast<int>(node->GetLODLevel()),
					node->baseCellX, node->baseCellY, nullptr, nullptr, false };
			}
			Rebuild(a_block);
			CullCoveredQuarters();
		}
	}

	void DetachHook(RE::BGSTerrainBlock* a_block)
	{
		g_detach(a_block);  // Unified Water's hook (parks the water node, drops its tiles), then the game's own
		const std::scoped_lock guard(g_lock);
		if (const auto it = a_block ? g_attached.find(a_block) : g_attached.end(); it != g_attached.end()) {
			DropOwnNode(it->second);
			g_attached.erase(it);
			CullCoveredQuarters();
		}
	}

	// 1.6.0: the meditation worldspace Akropolis showed grey sheets floating among the ruins (curator's recording
	// 2026-12-26). Its cells sit on Vyn's cells -2..2, -1..2, and Vyn's cache has lake and river tiles there at heights
	// 500, 1280 and 2500: Vyn's water nodes stay under Unified Water's LOD water root when the worldspace changes (no
	// Detach reaches this DLL: nothing was logged while the player was there), and Unified Water hides that root only in
	// interiors. So every water node this DLL built is hidden while another worldspace is current and shown again when
	// its own is. 1.5.5's guess (this DLL rebuilding Akropolis) was wrong: no Akropolis chunk ever attaches.
	void SyncWorldspace()
	{
		const auto* tes = RE::TES::GetSingleton();
		const auto* current = LodWorld(tes ? tes->GetRuntimeData2().worldSpace : nullptr);
		if (!current) {
			return;  // interior: Unified Water hides the whole root itself
		}
		const std::scoped_lock guard(g_lock);
		static const RE::TESWorldSpace* last = nullptr;
		int                             hidden = 0, shown = 0, tiles = 0;
		for (auto& [block, a] : g_attached) {
			if (!a.builtWater) {
				continue;
			}
			const bool cull = LodWorld(a.ws) != current;
			if (a.builtWater->GetAppCulled() != cull) {
				a.builtWater->SetAppCulled(cull);
				(cull ? hidden : shown) += 1;
				tiles += static_cast<int>(a.builtWater->GetChildren().size());
			}
		}
		if (current != last || hidden || shown) {
			int nodes = 0, visible = 0;
			if (auto* root = WaterLODRoot()) {
				for (const auto& child : root->GetChildren()) {
					if (const auto* n = child ? child->AsNode() : nullptr) {
						++nodes;
						visible += (!n->GetAppCulled() && !n->GetChildren().empty()) ? 1 : 0;
					}
				}
			}
			SKSE::log::info("worldspace {}: hid {} water nodes of other worldspaces, showed {} again ({} tiles); LOD water root has {} nodes, {} visible with tiles",
				current->editorID.c_str(), hidden, shown, tiles, nodes, visible);
			last = current;
		}
	}

	class CellLoadSink : public RE::BSTEventSink<RE::TESCellFullyLoadedEvent>
	{
	public:
		RE::BSEventNotifyControl ProcessEvent(const RE::TESCellFullyLoadedEvent*, RE::BSTEventSource<RE::TESCellFullyLoadedEvent>*) override
		{
			SKSE::GetTaskInterface()->AddTask([] { SyncWorldspace(); });
			return RE::BSEventNotifyControl::kContinue;
		}
	};

	void ReadIni()
	{
		g_tileDepth = GetPrivateProfileIntW(L"Tiles", L"Depth", 0, L".\\Data\\SKSE\\Plugins\\ZenUnifiedWaterGrid.ini") != 0;
		SKSE::log::info("[Tiles] Depth = {} (distant water tiles built {} the Depth flag)", g_tileDepth ? 1 : 0, g_tileDepth ? "with" : "without");
	}

	bool LoadMesh()
	{
		// the same mesh and load arguments Unified Water uses (UnifiedWater::DataLoaded)
		auto args = RE::BSModelDB::DBTraits::ArgsType();
		args.unk8 = false;
		args.unkA = false;
		args.postProcess = false;
		RE::NiPointer<RE::NiNode> nif;
		if (RE::BSModelDB::Demand("meshes\\water\\watermesh.nif", nif, args) != RE::BSResource::ErrorCode::kNone || !nif ||
			nif->GetChildren().empty() || !nif->GetChildren().front() || !nif->GetChildren().front()->AsNode()) {
			return false;
		}
		auto* inner = nif->GetChildren().front()->AsNode();
		if (inner->GetChildren().empty() || !inner->GetChildren().front()) {
			return false;
		}
		g_mesh = RE::NiPointer<RE::BSTriShape>(inner->GetChildren().front()->AsTriShape());
		return g_mesh != nullptr;
	}

	// Hook a function Unified Water has already detoured, so ours runs first and then calls Unified Water's.
	// 1.5.2: Detours first (as before), each function in its own transaction, logging the error code and the bytes.
	// Under Bottled Shaders 1.0.27 the joint commit failed (log 2026-11-09: "FAILED", code not logged) although both
	// thunks have the same prologue as in 1.0.22. If Detours fails, redirect the jump Unified Water's Detours wrote at
	// the function's start through an SKSE trampoline, and call its old destination: the same chain, nothing of
	// Bottled Shaders' code touched.
	bool Chain(std::string_view a_name, std::uintptr_t a_target, Attach_t& a_original, Attach_t a_hook)
	{
		const auto* b = reinterpret_cast<const std::uint8_t*>(a_target);
		SKSE::log::info("{} at {:X}: {:02X} {:02X} {:02X} {:02X} {:02X} {:02X} {:02X} {:02X}", a_name, a_target - REL::Module::get().base(),
			b[0], b[1], b[2], b[3], b[4], b[5], b[6], b[7]);
		a_original = reinterpret_cast<Attach_t>(a_target);
		DetourTransactionBegin();
		DetourUpdateThread(GetCurrentThread());
		const auto attachErr = DetourAttach(reinterpret_cast<PVOID*>(&a_original), reinterpret_cast<PVOID>(a_hook));
		const auto err = attachErr == NO_ERROR ? DetourTransactionCommit() : (DetourTransactionAbort(), attachErr);
		if (err == NO_ERROR) {
			SKSE::log::info("{}: hooked with Detours", a_name);
			return true;
		}
		SKSE::log::warn("{}: Detours failed (DetourAttach {}, result {}); redirecting Unified Water's jump instead", a_name, attachErr, err);

		std::uintptr_t old = 0;
		auto&          tramp = SKSE::GetTrampoline();
		if (b[0] == 0xE9) {
			old = a_target + 5 + *reinterpret_cast<const std::int32_t*>(b + 1);
			a_original = reinterpret_cast<Attach_t>(old);  // set before the jump moves: attaches run on other threads
			tramp.write_branch<5>(a_target, reinterpret_cast<std::uintptr_t>(a_hook));
		} else if (b[0] == 0xFF && b[1] == 0x25) {
			old = *reinterpret_cast<const std::uintptr_t*>(a_target + 6 + *reinterpret_cast<const std::int32_t*>(b + 2));
			a_original = reinterpret_cast<Attach_t>(old);
			tramp.write_branch<6>(a_target, reinterpret_cast<std::uintptr_t>(a_hook));
		} else {
			a_original = nullptr;
			return false;
		}
		SKSE::log::info("{}: jump redirected, Unified Water's entry at {:X}", a_name, old);
		return true;
	}

	void Install()
	{
		if (!GetModuleHandleW(L"CommunityShaders.dll")) {
			SKSE::log::info("CommunityShaders.dll not loaded; nothing to fix");
			return;
		}
		SKSE::AllocTrampoline(64);
		if (!LoadMesh()) {
			SKSE::log::error("could not load meshes\\water\\watermesh.nif; not installing");
			return;
		}
		ReadIni();
		const auto target = REL::RelocationID(30934, 31737).address();
		const auto* bytes = reinterpret_cast<const std::uint8_t*>(target);
		const bool  hooked = bytes[0] == 0xE9 || (bytes[0] == 0xFF && bytes[1] == 0x25);
		if (!hooked) {
			// without Unified Water's hook there is nothing to correct (Unified Water off, or its mesh failed)
			SKSE::log::info("BGSTerrainBlock::Attach is not hooked (first byte {:02X}): Unified Water inactive, not installing", bytes[0]);
			return;
		}
		const auto  detachTarget = REL::RelocationID(30936, 31739).address();
		const auto* detachBytes = reinterpret_cast<const std::uint8_t*>(detachTarget);
		const bool  detachHooked = detachBytes[0] == 0xE9 || (detachBytes[0] == 0xFF && detachBytes[1] == 0x25);
		if (!detachHooked) {
			SKSE::log::info("BGSTerrainBlock::Detach is not hooked (first byte {:02X}): Unified Water inactive, not installing", detachBytes[0]);
			return;
		}
		const bool attachOk = Chain("Attach", target, g_attach, &AttachHook);
		const bool detachOk = Chain("Detach", detachTarget, g_detach, &DetachHook);
		if (attachOk && !detachOk) {
			// without the detach hook, coarse tiles would stay hidden after their finer chunks go: still better than
			// no grid fix at all, but say so
			SKSE::log::warn("Detach not hooked: coarse-tile hiding may lag behind detaches");
		}
		SKSE::log::info("hooked BGSTerrainBlock::Attach and Detach after Unified Water: {}",
			attachOk && detachOk ? "ok"sv : (attachOk ? "Attach only"sv : "FAILED"sv));
		if (attachOk) {
			static CellLoadSink sink;
			if (auto* events = RE::ScriptEventSourceHolder::GetSingleton()) {
				events->AddEventSink<RE::TESCellFullyLoadedEvent>(&sink);
			}
		}
	}
}

SKSE_PLUGIN_LOAD(const SKSE::LoadInterface* a_skse)
{
	SKSE::Init(a_skse);
	SKSE::log::info("ZenUnifiedWaterGrid 1.6.1 loading, runtime {}", REL::Module::get().version().string());
	SKSE::GetMessagingInterface()->RegisterListener([](SKSE::MessagingInterface::Message* a_msg) {
		if (a_msg->type == SKSE::MessagingInterface::kDataLoaded) {
			Install();
		}
	});
	return true;
}
