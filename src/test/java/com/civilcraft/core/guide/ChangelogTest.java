package com.civilcraft.core.guide;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import org.junit.jupiter.api.Test;

class ChangelogTest {
	private static final List<Changelog.Entry> ALL = List.of(
		new Changelog.Entry("2.2", List.of("c")), new Changelog.Entry("2.1", List.of("b")),
		new Changelog.Entry("2.0", List.of("a")), new Changelog.Entry("1.9", List.of("z")));

	@Test
	void aPlayerWhoSawTheNewestHasNothingToRead() {
		assertTrue(Changelog.unseen(ALL, "2.2").isEmpty());
	}

	@Test
	void aPlayerOneVersionBehindReadsOnlyTheNewOne() {
		assertEquals(List.of("2.2"), Changelog.unseen(ALL, "2.1").stream().map(Changelog.Entry::id).toList());
	}

	@Test
	void noMoreThanThreeVersionsAreShown() {
		assertEquals(List.of("2.2", "2.1", "2.0"), Changelog.unseen(ALL, "1.0").stream().map(Changelog.Entry::id).toList());
	}

	@Test
	void aPlayerWithNoRecordReadsOnlyTheNewestVersion() {
		assertEquals(List.of("2.2"), Changelog.unseen(ALL, null).stream().map(Changelog.Entry::id).toList());
	}

	@Test
	void theShippedChangelogFollowsTheWritingRules() throws IOException {
		String text = Files.readString(Path.of("src/main/resources/civilcraft/changelog.json"));
		assertFalse(text.contains("\u2014"));
		assertFalse(text.contains("\u2013"));
		assertTrue(text.contains("\"id\": \"2.0.0\""));
	}

	@Test
	void theShippedChangelogReads() {
		List<Changelog.Entry> shipped = Changelog.read();
		assertEquals("2.0.0", shipped.get(0).id());
		assertEquals(4, shipped.get(0).lines().size());
	}
}
