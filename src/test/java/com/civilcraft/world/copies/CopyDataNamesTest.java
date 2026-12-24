package com.civilcraft.world.copies;

import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.serialization.JsonOps;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.stream.Stream;
import net.minecraft.SharedConstants;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.Bootstrap;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/**
 * The copies' biomes, dimension types and structure specs name particles, sounds and blocks in their files. One wrong particle in
 * a biome stops every world loading, and nothing else reads these files before the game does.
 */
class CopyDataNamesTest {
	private static final Path DATA = Path.of("src/main/resources/data/civilcraft");
	private static final Path SPECS = Path.of("structures");
	private static final Path MODELS = Path.of("src/main/resources/assets/civilcraft/models/block");
	private static final Path SOUNDS = Path.of("src/main/resources/assets/civilcraft/sounds.json");

	@BeforeAll
	static void bootstrap() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
	}

	@Test
	void biomesAndSkiesNameRealParticlesAndSounds() throws IOException {
		JsonObject ours = JsonParser.parseString(Files.readString(SOUNDS, StandardCharsets.UTF_8)).getAsJsonObject();
		List<String> wrong = new ArrayList<>();
		int checked = 0;
		for (Path root : List.of(DATA.resolve("worldgen/biome/copies"), DATA.resolve("dimension_type/copies"))) {
			for (Path file : jsonFiles(root)) {
				List<String[]> names = new ArrayList<>();
				walk(JsonParser.parseString(Files.readString(file, StandardCharsets.UTF_8)), null, names);
				for (String[] name : names) {
					checked++;
					Identifier id = Identifier.tryParse(name[1]);
					boolean found = id != null && switch (name[0]) {
						case "particle" -> BuiltInRegistries.PARTICLE_TYPE.containsKey(id);
						default -> BuiltInRegistries.SOUND_EVENT.containsKey(id) || id.getNamespace().equals("civilcraft") && ours.has(id.getPath());
					};
					if (!found) {
						wrong.add(root.relativize(file) + ": no " + name[0] + " " + name[1]);
					} else if (name.length > 2) {
						JsonElement options = JsonParser.parseString(name[2]);
						ParticleTypes.CODEC.parse(JsonOps.INSTANCE, options).ifError(error -> wrong.add(root.relativize(file) + ": " + error.message()));
					}
				}
			}
		}
		assertTrue(checked >= 200, "too few names found: " + checked);
		assertTrue(wrong.isEmpty(), () -> String.join("\n", wrong));
	}

	@Test
	void structureSpecsNameRealBlocks() throws IOException {
		List<String> wrong = new ArrayList<>();
		int checked = 0;
		for (Path file : jsonFiles(SPECS)) {
			JsonObject spec = JsonParser.parseString(Files.readString(file, StandardCharsets.UTF_8)).getAsJsonObject();
			if (!spec.has("palette")) {
				continue;
			}
			for (Map.Entry<String, JsonElement> entry : spec.getAsJsonObject("palette").entrySet()) {
				checked++;
				String problem = blockProblem(entry.getValue().getAsString());
				if (problem != null) {
					wrong.add(file.getFileName() + ", " + entry.getKey() + ": " + entry.getValue().getAsString() + " (" + problem + ")");
				}
			}
		}
		assertTrue(checked >= 2000, "too few blocks found: " + checked);
		assertTrue(wrong.isEmpty(), () -> wrong.size() + " blocks do not exist:\n" + String.join("\n", wrong));
	}

	/** Collects every particle {@code type} and every {@code sound} under the json, as {kind, id}. */
	private static void walk(JsonElement element, String key, List<String[]> names) {
		if (element.isJsonObject()) {
			JsonObject object = element.getAsJsonObject();
			for (Map.Entry<String, JsonElement> entry : object.entrySet()) {
				if (entry.getKey().equals("particle") && entry.getValue().isJsonObject() && entry.getValue().getAsJsonObject().has("type")) {
					JsonObject options = entry.getValue().getAsJsonObject();
					names.add(new String[] {"particle", options.get("type").getAsString(), options.toString()});
				} else if (entry.getKey().equals("particle") && entry.getValue().isJsonPrimitive()) {
					names.add(new String[] {"particle", entry.getValue().getAsString()});
				} else {
					walk(entry.getValue(), entry.getKey(), names);
				}
			}
		} else if (element.isJsonArray()) {
			element.getAsJsonArray().forEach(each -> walk(each, key, names));
		} else if (element.isJsonPrimitive() && element.getAsJsonPrimitive().isString() && ("sound".equals(key) || "sound_id".equals(key))) {
			names.add(new String[] {"sound", element.getAsString()});
		}
	}

	private static String blockProblem(String name) {
		if (name.startsWith("civilcraft:")) {
			String base = name.substring("civilcraft:".length()).split("\\[", 2)[0];
			return Files.exists(MODELS.resolve(base + ".json")) ? null : "no model " + base + ".json";
		}
		try {
			BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK, name, false);
			return null;
		} catch (CommandSyntaxException error) {
			return error.getMessage();
		}
	}

	private static List<Path> jsonFiles(Path root) throws IOException {
		try (Stream<Path> walk = Files.walk(root)) {
			return walk.filter(path -> path.toString().endsWith(".json")).sorted().toList();
		}
	}
}
