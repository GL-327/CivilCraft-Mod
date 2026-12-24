package com.civilcraft.world.labs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

/** Every spec that holds a doorway can be read, and every piece of the doorway lies inside it without two pieces on one cell. */
class DoorMarkersTest {
	private static List<Path> withMarkers() throws IOException {
		try (Stream<Path> files = Files.list(Path.of("structures"))) {
			return files.filter(path -> path.toString().endsWith(".json")).filter(path -> read(path).has("markers")).sorted().toList();
		}
	}

	private static JsonObject read(Path path) {
		try {
			return JsonParser.parseString(Files.readString(path, StandardCharsets.UTF_8)).getAsJsonObject();
		} catch (IOException e) {
			throw new IllegalStateException(e);
		}
	}

	@Test
	void theLabsAndTheRingHallHoldADoorway() throws IOException {
		List<String> names = withMarkers().stream().map(path -> path.getFileName().toString()).toList();
		for (String expected : List.of("lab_wreck_a.json", "lab_wreck_b.json", "lab_wreck_c.json", "lab_city_ringhall.json")) {
			assertTrue(names.contains(expected), expected + " has no markers");
		}
	}

	@Test
	void everyPieceIsInsideAndNoneOverlap() throws IOException {
		for (Path path : withMarkers()) {
			JsonObject spec = read(path);
			DoorMarkers door = DoorMarkers.parse(spec.getAsJsonObject("markers"));
			int[] size = {spec.getAsJsonArray("size").get(0).getAsInt(), spec.getAsJsonArray("size").get(1).getAsInt(), spec.getAsJsonArray("size").get(2).getAsInt()};
			for (int[] cell : door.allCells()) {
				for (int axis = 0; axis < 3; axis++) {
					assertTrue(cell[axis] >= 0 && cell[axis] < size[axis], path.getFileName() + " has a cell outside it");
				}
			}
			Set<String> ring = new HashSet<>();
			door.segments().forEach(segment -> segment.cells().forEach(cell -> assertTrue(ring.add(key(cell)), path.getFileName() + " has two segments on one cell")));
			door.leaves().forEach(leaf -> leaf.forEach(cell -> assertFalse(ring.contains(key(cell)), path.getFileName() + " has a leaf on the ring")));
			assertEquals(DoorMarkers.SEGMENTS, door.segments().size());
			assertEquals(DoorMarkers.LEAVES, door.leaves().size());
			assertFalse(door.toFit(false).isEmpty(), path.getFileName() + " has nothing to rebuild");
			assertEquals(DoorMarkers.SEGMENTS, door.toFit(true).size());
		}
	}

	@Test
	void theFirstWreckNeedsItsMissingAndBrokenSegments() throws IOException {
		DoorMarkers door = DoorMarkers.parse(read(Path.of("structures/lab_wreck_a.json")).getAsJsonObject("markers"));
		assertEquals(List.of(1, 2, 7, 8), door.toFit(false));
		assertEquals('z', door.axis());
	}

	private static String key(int[] cell) {
		return cell[0] + "," + cell[1] + "," + cell[2];
	}
}
