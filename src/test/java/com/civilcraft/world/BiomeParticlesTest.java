package com.civilcraft.world;

import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;
import java.util.stream.Stream;
import net.minecraft.SharedConstants;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.Bootstrap;
import org.junit.jupiter.api.Test;

/**
 * A biome or a world that names a particle the game does not have stops every world from loading. Every particle named in the
 * mod's biomes and world types is checked against the game's own registry.
 */
class BiomeParticlesTest {
	private static final Path DATA = Path.of("src/main/resources/data/civilcraft");

	@Test
	void everyParticleABiomeNamesIsOneTheGameHas() throws IOException {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
		Set<String> real = BuiltInRegistries.PARTICLE_TYPE.keySet().stream().map(Object::toString).collect(Collectors.toSet());
		assertTrue(real.contains("minecraft:white_ash") && real.size() > 50, "the registry was read");
		List<String> wrong = new ArrayList<>();
		int seen = 0;
		for (Path root : List.of(DATA.resolve("worldgen"), DATA.resolve("dimension_type"))) {
			try (Stream<Path> files = Files.walk(root)) {
				for (Path file : files.filter(path -> path.toString().endsWith(".json")).toList()) {
					List<String> named = new ArrayList<>();
					particles(JsonParser.parseString(Files.readString(file, StandardCharsets.UTF_8)), named);
					seen += named.size();
					for (String id : named) {
						if (!real.contains(id.contains(":") ? id : "minecraft:" + id)) {
							wrong.add(DATA.relativize(file) + " names " + id);
						}
					}
				}
			}
		}
		assertTrue(seen > 100, "the biomes were read: " + seen);
		assertTrue(wrong.isEmpty(), "particles the game does not have:\n" + String.join("\n", wrong));
	}

	/** Every {@code "particle": {"type": ...}} anywhere in the file. */
	private static void particles(JsonElement element, List<String> into) {
		if (element.isJsonArray()) {
			element.getAsJsonArray().forEach(each -> particles(each, into));
		} else if (element.isJsonObject()) {
			JsonObject object = element.getAsJsonObject();
			JsonElement particle = object.get("particle");
			if (particle != null && particle.isJsonObject() && particle.getAsJsonObject().has("type")) {
				into.add(particle.getAsJsonObject().get("type").getAsString());
			}
			object.entrySet().forEach(entry -> particles(entry.getValue(), into));
		}
	}
}
