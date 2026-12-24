package com.civilcraft.mobs.look;

import com.civilcraft.CivilCraft;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.world.entity.Pose;

/**
 * How a player shaped body is built: slim arms or broad ones, how tall it stands next to a player and how it holds itself. The art
 * tool writes one for every suit into {@code civilcraft/mob_builds.json} (tools/mob_builds.py).
 */
record MobBuild(boolean slim, double height, Pose pose) {
	static final MobBuild PLAIN = new MobBuild(false, 1, Pose.STANDING);
	private static final Map<String, MobBuild> ALL = load();

	static MobBuild of(String suit) {
		return ALL.getOrDefault(suit, PLAIN);
	}

	private static Map<String, MobBuild> load() {
		Map<String, MobBuild> builds = new HashMap<>();
		try (InputStream in = MobBuild.class.getResourceAsStream("/civilcraft/mob_builds.json")) {
			if (in == null) {
				return builds;
			}
			JsonObject json = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
			json.entrySet().forEach(entry -> {
				JsonObject build = entry.getValue().getAsJsonObject();
				builds.put(entry.getKey(), new MobBuild(build.get("slim").getAsBoolean(), build.get("height").getAsDouble(),
					build.has("pose") ? Pose.valueOf(build.get("pose").getAsString().toUpperCase(java.util.Locale.ROOT)) : Pose.STANDING));
			});
		} catch (IOException | RuntimeException e) {
			CivilCraft.LOGGER.error("Could not read how the mobs are built, so all of them stand like a player", e);
		}
		return builds;
	}
}
