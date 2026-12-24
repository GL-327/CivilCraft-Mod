package com.civilcraft.core.config;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class ConfigTest {
	@Test
	void aReloadWithoutAFileKeepsTheRunningValues(@TempDir Path folder) throws Exception {
		Path file = folder.resolve("civilcraft.json");
		try {
			// A start without a file begins from the defaults and writes them out.
			assertTrue(Config.load(file, true));
			assertTrue(Files.exists(file));
			assertEquals("SAT 19:00", Config.get().greatHuntStart);
			Config.get().greatHuntStart = "SUN 18:30";
			Files.delete(file);
			// A reload after the file was deleted by mistake must not reset every setting.
			assertTrue(Config.load(file, false));
			assertEquals("SUN 18:30", Config.get().greatHuntStart);
			assertTrue(Files.readString(file).contains("SUN 18:30"));
			// A reload of a broken file keeps the old values and leaves the file where it is.
			Files.writeString(file, "{ not json");
			assertFalse(Config.load(file, false));
			assertEquals("SUN 18:30", Config.get().greatHuntStart);
			assertTrue(Files.exists(file));
		} finally {
			// The config is shared by every test: put the defaults back.
			Config.load(folder.resolve("fresh.json"), true);
		}
		assertEquals("SAT 19:00", Config.get().greatHuntStart);
	}
}
