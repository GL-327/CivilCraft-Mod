package com.civilcraft.world.drift;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.civilcraft.core.config.Config;
import java.io.InputStream;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.TreeSet;
import org.junit.jupiter.api.Test;

/** New chunks come out as plain vanilla terrain: nothing hooks chunk generation, and the old drift biomes are only kept so saved chunks load. */
class DriftBiomesTest {
	private static String resource(String path) throws Exception {
		try (InputStream in = DriftBiomesTest.class.getClassLoader().getResourceAsStream(path)) {
			assertNotNull(in, path);
			return new String(in.readAllBytes(), StandardCharsets.UTF_8);
		}
	}

	@Test
	void noMixinReshapesOrRepaintsANewChunk() throws Exception {
		String mixins = resource("civilcraft.mixins.json");
		assertFalse(mixins.contains("DriftChunkStepsMixin"));
		assertThrows(ClassNotFoundException.class, () -> Class.forName("com.civilcraft.world.drift.MainDrift"));
		assertThrows(ClassNotFoundException.class, () -> Class.forName("com.civilcraft.world.drift.DriftChunk"));
	}

	@Test
	void thereIsNoSettingToTurnTheDriftBackOn() {
		assertFalse(Arrays.stream(Config.class.getDeclaredFields()).anyMatch(field -> field.getName().toLowerCase().contains("drift")));
	}

	@Test
	void theBiomeClassOnlyKeepsWhatSavedChunksNeed() {
		TreeSet<String> methods = new TreeSet<>();
		for (Method method : DriftBiomes.class.getDeclaredMethods()) {
			if (!method.isSynthetic() && !method.getName().startsWith("lambda$")) {
				methods.add(method.getName());
			}
		}
		assertEquals(new TreeSet<>(java.util.List.of("init", "holders")), methods);
	}

	@Test
	void allSevenBiomesStayRegisteredForChunksThatNameThem() throws Exception {
		assertEquals(7, DriftBiomes.NAMES.size());
		for (String name : DriftBiomes.NAMES) {
			resource("data/civilcraft/worldgen/biome/drift/" + name + ".json");
		}
	}
}
