package com.civilcraft.core.player;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class ProfilesBackupTest {
	@TempDir
	Path root;

	@BeforeEach
	void start() throws IOException {
		Profiles.start(root);
		Files.createDirectories(root.resolve("players"));
		Files.writeString(root.resolve("players").resolve("a.json"), "{\"a\":1}");
		Files.writeString(root.resolve("players").resolve("b.json"), "{\"b\":2}");
	}

	@AfterEach
	void stop() {
		Profiles.stop();
	}

	@Test
	void theBackupHoldsEveryProfileAndLeavesNoPartialFolder() throws IOException {
		assertTrue(Profiles.backup("test-run"));
		Path copy = root.resolve("players-test-run");
		assertEquals("{\"a\":1}", Files.readString(copy.resolve("a.json")));
		assertEquals("{\"b\":2}", Files.readString(copy.resolve("b.json")));
		assertFalse(Files.exists(root.resolve("players-test-run.partial")));
	}

	@Test
	void aHalfWrittenFolderFromACrashIsThrownAwayAndRedone() throws IOException {
		Path partial = root.resolve("players-test-run.partial");
		Files.createDirectories(partial);
		Files.writeString(partial.resolve("a.json"), "torn");
		assertTrue(Profiles.backup("test-run"));
		assertEquals("{\"a\":1}", Files.readString(root.resolve("players-test-run").resolve("a.json")));
		assertTrue(Files.exists(root.resolve("players-test-run").resolve("b.json")));
		assertFalse(Files.exists(partial));
	}

	@Test
	void aFinishedBackupIsNeverWrittenTwice() throws IOException {
		assertTrue(Profiles.backup("test-run"));
		Files.writeString(root.resolve("players").resolve("a.json"), "{\"a\":99}");
		assertTrue(Profiles.backup("test-run"));
		assertEquals("{\"a\":1}", Files.readString(root.resolve("players-test-run").resolve("a.json")));
	}
}
