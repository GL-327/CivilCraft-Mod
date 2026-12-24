package com.civilcraft.bedrock;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class PlatformTest {
	@Test
	void geysersBrandMeansBedrock() {
		assertTrue(Platform.decide("Geyser", null));
		assertTrue(Platform.decide("geyser", null));
		assertTrue(Platform.decide("Geyser (Fabric) 2.9", null));
	}

	@Test
	void otherBrandsAndNoBrandMeanJava() {
		assertFalse(Platform.decide("vanilla", null));
		assertFalse(Platform.decide("fabric", null));
		assertFalse(Platform.decide("", null));
		assertFalse(Platform.decide(null, null));
	}

	@Test
	void anAdminsWordBeatsTheBrand() {
		assertTrue(Platform.decide("vanilla", "bedrock"));
		assertTrue(Platform.decide(null, "Bedrock"));
		assertFalse(Platform.decide("Geyser", "java"));
	}

	@Test
	void autoOrAnythingElseLeavesItToTheBrand() {
		assertTrue(Platform.decide("Geyser", "auto"));
		assertFalse(Platform.decide("vanilla", "auto"));
		assertTrue(Platform.decide("Geyser", "nonsense"));
	}
}
