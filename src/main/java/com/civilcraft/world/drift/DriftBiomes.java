package com.civilcraft.world.drift;

import com.civilcraft.core.Ids;
import java.util.ArrayList;
import java.util.List;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.biome.Biome;

/**
 * The seven drift biomes. Nothing places them any more: new chunks come out as plain vanilla terrain. They stay registered
 * (see {@code data/civilcraft/worldgen/biome/drift}) because chunks saved earlier name them, and they stay on the overworld's
 * list of biomes so a chunk saved half made can still be finished with its own trees and grass.
 */
public final class DriftBiomes {
	public static final List<String> NAMES = List.of("off_tone_meadow", "overexposed_taiga", "misfiled_savanna", "repeat_rain_fen",
		"substituted_forest", "placeholder_plain", "underexposed_ground");

	private static volatile List<Holder<Biome>> holders = List.of();

	private DriftBiomes() {
	}

	public static void init() {
		ServerLifecycleEvents.SERVER_STARTING.register(server -> {
			var registry = server.registryAccess().lookupOrThrow(Registries.BIOME);
			List<Holder<Biome>> found = new ArrayList<>();
			for (String name : NAMES) {
				registry.get(ResourceKey.create(Registries.BIOME, Ids.of("drift/" + name))).ifPresent(found::add);
			}
			holders = found.size() == NAMES.size() ? List.copyOf(found) : List.of();
		});
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> holders = List.of());
	}

	/** The drift biomes in {@link #NAMES} order, or an empty list before the server has started or if any failed to load. */
	public static List<Holder<Biome>> holders() {
		return holders;
	}
}
