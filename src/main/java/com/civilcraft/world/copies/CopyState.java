package com.civilcraft.world.copies;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.data.JsonStore;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.stream.Stream;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.storage.LevelResource;

/** What the server remembers about the copies and the tunnels that lead to them. */
final class CopyState {
	static final JsonStore<CopyState> STORE = JsonStore.open("copies.json", CopyState.class, CopyState::new);

	static final class World {
		/** Which {@link CopySites#LAYOUT} its ground was made by. 0 in one that was made before that was written down, which is the first. */
		int layout;
		/** When its boss was last beaten, in milliseconds. 0 when it never was. */
		long bossDown;
		/** Whether somebody has repaired the way down. */
		boolean downRepaired;
		/** When each structure's guards were last sent out, by its key. */
		Map<String, Long> guarded = new HashMap<>();
		/** The boss's places seen to stand whole, by key and spot, so ground made before one stood there is mended once. */
		java.util.Set<String> rooms = new java.util.HashSet<>();
	}

	/** A tunnel in the wild of the server world. */
	static final class Wild {
		int x;
		int y;
		int z;
		boolean built;
		boolean repaired;
		String by = "";
	}

	/** By the copy's label. */
	Map<String, World> worlds = new LinkedHashMap<>();
	/** By the cell of the grid they stand in. */
	Map<String, Wild> wild = new LinkedHashMap<>();
	/** Set once the files of the old copies have been cleared away. */
	boolean rebuilt;
	/** Which names the records and the worlds' folders are under. 0 is the old numbers. See {@link Renames}. */
	int names;

	static World world(Copy copy) {
		return STORE.get().worlds.computeIfAbsent(copy.label, key -> new World());
	}

	/** The layout a copy's places are chosen by: the newest where no ground is made yet, or else the one its ground was made by. */
	static int layout(MinecraftServer server, Copy copy) {
		Path regions = server.getWorldPath(LevelResource.ROOT).resolve("dimensions").resolve(CivilCraft.MOD_ID).resolve(copy.path()).resolve("region");
		if (Files.isDirectory(regions)) {
			try (Stream<Path> files = Files.list(regions)) {
				if (files.anyMatch(file -> file.toString().endsWith(".mca"))) {
					World world = STORE.get().worlds.get(copy.label);
					return world == null ? 1 : Math.max(1, world.layout);
				}
			} catch (IOException error) {
				CivilCraft.LOGGER.warn("Could not look for the ground of copy {}", copy.label, error);
				return 1;
			}
		}
		return CopySites.LAYOUT;
	}

	static void changed() {
		STORE.markDirty();
	}
}
