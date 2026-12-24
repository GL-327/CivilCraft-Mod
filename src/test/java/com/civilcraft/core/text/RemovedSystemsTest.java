package com.civilcraft.core.text;

import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Pattern;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

/** Nothing a player reads may name a system that 2.0 took out: fidelity, the gate menu or the old numbered copies. */
class RemovedSystemsTest {
	private static final Pattern ID = Pattern.compile("[a-z0-9_:./\\-]+");
	private static final List<String> REMOVED = List.of("fidelity", "gate menu", "copy #", "copy no.");
	/** Files that still speak of the danger rings, which the code keeps although the 2.0 design drops them. */
	private static final Set<String> STILL_RINGS = Set.of("FastTravel.java");

	@Test
	void noPlayerTextNamesARemovedSystem() throws IOException {
		List<String> problems = new ArrayList<>();
		for (Path file : sources()) {
			boolean rings = STILL_RINGS.contains(file.getFileName().toString());
			for (String literal : StyleTest.literals(Files.readString(file))) {
				String text = literal.toLowerCase(Locale.ROOT);
				if (ID.matcher(text).matches()) {
					continue;
				}
				for (String word : REMOVED) {
					if (text.contains(word)) {
						problems.add(file + " says \"" + word + "\": " + literal);
					}
				}
				if (!rings && text.contains("danger ring")) {
					problems.add(file + " says \"danger ring\": " + literal);
				}
			}
		}
		assertTrue(problems.isEmpty(), String.join("\n", problems));
	}

	@Test
	void theTextFilesAreCleanToo() throws IOException {
		List<String> problems = new ArrayList<>();
		try (Stream<Path> files = Files.walk(Path.of("src/main/resources/civilcraft"))) {
			for (Path file : files.filter(f -> f.toString().endsWith(".txt")).toList()) {
				String text = Files.readString(file).toLowerCase(Locale.ROOT);
				for (String word : List.of("fidelity", "gate menu", "danger ring")) {
					if (text.contains(word)) {
						problems.add(file + " says \"" + word + "\"");
					}
				}
			}
		}
		assertTrue(problems.isEmpty(), String.join("\n", problems));
	}

	private static List<Path> sources() throws IOException {
		try (Stream<Path> files = Files.walk(Path.of("src/main/java"))) {
			return files.filter(f -> f.toString().endsWith(".java")).toList();
		}
	}
}
