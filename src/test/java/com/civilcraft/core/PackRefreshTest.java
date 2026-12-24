package com.civilcraft.core;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class PackRefreshTest {
	@TempDir
	Path folder;

	@Test
	void theHashIsTheSha1OfTheFile() throws IOException {
		Path file = folder.resolve("pack.zip");
		Files.writeString(file, "abc");
		assertEquals("a9993e364706816aba3e25717850c26c9cd0d89d", PackRefresh.sha1(file));
	}

	@Test
	void theReplyNamesTheSizeTheHashAndTheId() throws IOException {
		Path file = folder.resolve("pack.zip");
		Files.write(file, new byte[2_097_152]);
		String text = PackRefresh.describe(file, "abc-123");
		assertEquals(true, text.contains("2.0 MB"));
		assertEquals(true, text.contains("resource-pack-id=abc-123"));
		assertEquals(true, text.contains("resource-pack-sha1="));
	}
}
