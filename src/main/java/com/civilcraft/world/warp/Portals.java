package com.civilcraft.world.warp;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerChunkEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;

/**
 * Where the End portals are. They have no point of interest to ask, so each chunk is read as it loads: a section that holds
 * portal frames or portal is looked through once and the middle of what it holds is kept, one place for each chunk.
 */
public final class Portals {
	private static final Map<Identifier, Map<Long, BlockPos>> FOUND = new ConcurrentHashMap<>();

	private Portals() {
	}

	public static void init() {
		ServerChunkEvents.CHUNK_LOAD.register((level, chunk, generated) -> scan(level, chunk));
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> FOUND.clear());
	}

	/** The End portals found so far in a world, one position for each chunk that holds any. */
	static List<BlockPos> endPortals(ServerLevel level) {
		Map<Long, BlockPos> found = FOUND.get(level.dimension().identifier());
		return found == null ? List.of() : new ArrayList<>(found.values());
	}

	private static void scan(ServerLevel level, LevelChunk chunk) {
		if (level.dimension() == Level.NETHER) {
			return;
		}
		long x = 0, y = 0, z = 0, count = 0;
		LevelChunkSection[] sections = chunk.getSections();
		for (int i = 0; i < sections.length; i++) {
			LevelChunkSection section = sections[i];
			if (section.hasOnlyAir() || !section.maybeHas(state -> state.is(Blocks.END_PORTAL_FRAME) || state.is(Blocks.END_PORTAL))) {
				continue;
			}
			int baseY = level.getSectionYFromSectionIndex(i) << 4;
			for (int lx = 0; lx < 16; lx++) {
				for (int ly = 0; ly < 16; ly++) {
					for (int lz = 0; lz < 16; lz++) {
						var state = section.getBlockState(lx, ly, lz);
						if (state.is(Blocks.END_PORTAL_FRAME) || state.is(Blocks.END_PORTAL)) {
							x += chunk.getPos().getMinBlockX() + lx;
							y += baseY + ly;
							z += chunk.getPos().getMinBlockZ() + lz;
							count++;
						}
					}
				}
			}
		}
		Map<Long, BlockPos> found = FOUND.computeIfAbsent(level.dimension().identifier(), key -> new ConcurrentHashMap<>());
		if (count == 0) {
			found.remove(chunk.getPos().pack());
		} else {
			found.put(chunk.getPos().pack(), new BlockPos((int) (x / count), (int) (y / count), (int) (z / count)));
		}
	}
}
