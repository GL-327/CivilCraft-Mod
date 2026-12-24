package com.civilcraft.core;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

/** A server gametest only runs when its class is in the test mod's list. One that is left out passes by never being asked. */
class GameTestsListedTest {
	private static final Path ROOT = Path.of("src/gametest");

	@Test
	void everyServerTestIsInTheList() throws IOException {
		String list = Files.readString(ROOT.resolve("resources/fabric.mod.json"));
		Path java = ROOT.resolve("java");
		try (Stream<Path> files = Files.walk(java)) {
			List<String> tests = files.filter(file -> file.toString().endsWith(".java") && read(file).contains("@GameTest"))
				.map(file -> java.relativize(file).toString().replace('\\', '.').replace('/', '.').replaceAll("\\.java$", "")).toList();
			assertTrue(tests.size() > 5, "found only " + tests);
			assertEquals(List.of(), tests.stream().filter(name -> !list.contains('"' + name + '"')).toList(), "tests that never run");
		}
	}

	private static String read(Path file) {
		try {
			return Files.readString(file);
		} catch (IOException e) {
			throw new java.io.UncheckedIOException(e);
		}
	}
}
