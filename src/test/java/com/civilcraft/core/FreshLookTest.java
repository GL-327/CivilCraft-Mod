package com.civilcraft.core;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.stream.Stream;
import net.minecraft.SharedConstants;
import net.minecraft.server.packs.PackType;
import org.junit.jupiter.api.Test;

/** The second pack is only for the base game: nothing in it may be broken, since a player who meets a purple block blames the server. */
class FreshLookTest {
	private static final Path LOOK = Path.of("look");

	private static List<Path> files(String ending) throws IOException {
		try (Stream<Path> all = Files.walk(LOOK)) {
			return all.filter(path -> path.toString().endsWith(ending)).toList();
		}
	}

	@Test
	void itRidesInTheJar() {
		assertNotNull(FreshLook.class.getResource("/civilcraft-look.zip"));
	}

	@Test
	void itIsMadeForThisVersionOfTheGame() throws IOException {
		SharedConstants.tryDetectVersion();
		JsonObject pack = JsonParser.parseString(Files.readString(LOOK.resolve("pack.mcmeta"))).getAsJsonObject().getAsJsonObject("pack");
		int now = SharedConstants.getCurrentVersion().packVersion(PackType.CLIENT_RESOURCES).major();
		assertTrue(pack.get("min_format").getAsInt() <= now && pack.get("max_format").getAsInt() >= now, "the game asks for " + now);
	}

	@Test
	void itTouchesTheBaseGameOnly() throws IOException {
		try (Stream<Path> spaces = Files.list(LOOK.resolve("assets"))) {
			assertEquals(List.of("minecraft"), spaces.map(path -> path.getFileName().toString()).toList());
		}
	}

	/** The game's own pictures are left alone. Things may be solid in the hand, menus and the stat line may be ours. */
	@Test
	void noPictureOfTheGameIsReplaced() throws IOException {
		List<String> replaced = new ArrayList<>();
		for (Path root : List.of(LOOK, Path.of("src/main/resources"))) {
			try (Stream<Path> all = Files.walk(root.resolve("assets/minecraft"))) {
				all.filter(Files::isRegularFile).map(path -> root.relativize(path).toString().replace('\\', '/'))
					.filter(path -> path.contains("/textures/") || path.contains("/blockstates/") || path.contains("/models/"))
					.filter(path -> !path.contains("/textures/gui/") && game(path)).forEach(replaced::add);
			}
		}
		assertTrue(replaced.isEmpty(), () -> replaced.size() + " of the game's own are replaced: " + replaced.stream().limit(12).toList());
	}

	private static boolean game(String path) {
		return SharedConstants.class.getResource("/" + path) != null;
	}

	@Test
	void everyModelAndPictureNamedInItIsThere() throws IOException {
		List<String> missing = new ArrayList<>();
		for (Path file : files(".json")) {
			String where = LOOK.relativize(file).toString().replace('\\', '/');
			JsonElement json = JsonParser.parseString(Files.readString(file));
			if (where.contains("/models/")) {
				JsonObject model = json.getAsJsonObject();
				if (model.has("parent")) {
					check(missing, where, "models", model.get("parent").getAsString(), ".json");
				}
				if (model.has("textures")) {
					model.getAsJsonObject("textures").asMap().values().stream()
						.map(value -> value.isJsonObject() ? value.getAsJsonObject().get("sprite").getAsString() : value.getAsString())
						.filter(name -> !name.startsWith("#")).forEach(name -> check(missing, where, "textures", name, ".png"));
				}
			} else {
				models(json, name -> check(missing, where, "models", name, ".json"));
			}
		}
		assertTrue(missing.isEmpty(), () -> missing.size() + " broken links: " + missing.stream().limit(12).toList());
	}

	private static void models(JsonElement json, java.util.function.Consumer<String> found) {
		if (json.isJsonArray()) {
			json.getAsJsonArray().forEach(part -> models(part, found));
		} else if (json.isJsonObject()) {
			json.getAsJsonObject().asMap().forEach((key, value) -> {
				if (key.equals("model") && value.isJsonPrimitive()) {
					found.accept(value.getAsString());
				} else {
					models(value, found);
				}
			});
		}
	}

	private static void check(List<String> missing, String where, String kind, String name, String ending) {
		String path = "assets/minecraft/" + kind + "/" + name.replace("minecraft:", "") + ending;
		boolean builtin = name.contains("builtin/");
		if (!builtin && !Files.exists(LOOK.resolve(path)) && FreshLookTest.class.getResource("/" + path) == null) {
			missing.add(where + " names " + name);
		}
	}
}
