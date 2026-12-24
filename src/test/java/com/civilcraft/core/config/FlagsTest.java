package com.civilcraft.core.config;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class FlagsTest {
	@Test
	void everyBooleanSettingIsAFlagAndNothingElseIs() {
		Config config = new Config();
		assertTrue(Flags.names(config).contains("xpRebase"));
		assertTrue(Flags.names(config).contains("circuitBreaker"));
		assertFalse(Flags.names(config).contains("skillXpMultiplier"));
		assertEquals(Flags.names(config).stream().sorted().toList(), Flags.names(config));
	}

	@Test
	void aFlagReadsAndChangesTheSetting() {
		Config config = new Config();
		assertEquals(Boolean.TRUE, Flags.get(config, "circuitBreaker"));
		assertTrue(Flags.set(config, "circuitBreaker", false));
		assertFalse(config.circuitBreaker);
		assertEquals(Boolean.FALSE, Flags.get(config, "circuitBreaker"));
	}

	@Test
	void anUnknownFlagIsRefusedAndReadsAsNothing() {
		Config config = new Config();
		assertNull(Flags.get(config, "noSuchThing"));
		assertFalse(Flags.set(config, "noSuchThing", true));
	}

	@Test
	void theVersionNamesTheModAndItsCommit() {
		String version = Flags.version();
		assertNotNull(version);
		assertTrue(version.contains("("));
	}
}
