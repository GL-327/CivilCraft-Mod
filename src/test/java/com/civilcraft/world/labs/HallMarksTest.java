package com.civilcraft.world.labs;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

/** The doorway hall's single-cell marks make a whole doorway of the shape the labs build, standing in the empty places the hall left for it. */
class HallMarksTest {
	private static JsonObject spec() throws IOException {
		return JsonParser.parseString(Files.readString(Path.of("structures", "capitol_doorway_hall.json"), StandardCharsets.UTF_8)).getAsJsonObject();
	}

	private static DoorMarkers parse() throws IOException {
		return HallMarks.parse(spec().getAsJsonObject("marks"));
	}

	private static String key(int[] cell) {
		return cell[0] + "," + cell[1] + "," + cell[2];
	}

	/** The cells the spec writes a block into, as the ops give them. A cell no op names is air. */
	private static Set<String> solid(JsonObject spec) {
		Set<String> solid = new HashSet<>();
		for (JsonElement each : spec.getAsJsonArray("ops")) {
			JsonObject op = each.getAsJsonObject();
			if (op.get("op").getAsString().equals("set")) {
				JsonArray p = op.getAsJsonArray("pos");
				solid.add(p.get(0).getAsInt() + "," + p.get(1).getAsInt() + "," + p.get(2).getAsInt());
				continue;
			}
			JsonArray b = op.getAsJsonArray("box");
			for (int x = Math.min(b.get(0).getAsInt(), b.get(3).getAsInt()); x <= Math.max(b.get(0).getAsInt(), b.get(3).getAsInt()); x++) {
				for (int y = Math.min(b.get(1).getAsInt(), b.get(4).getAsInt()); y <= Math.max(b.get(1).getAsInt(), b.get(4).getAsInt()); y++) {
					for (int z = Math.min(b.get(2).getAsInt(), b.get(5).getAsInt()); z <= Math.max(b.get(2).getAsInt(), b.get(5).getAsInt()); z++) {
						solid.add(x + "," + y + "," + z);
					}
				}
			}
		}
		return solid;
	}

	@Test
	void onlyAHallsMarksAreTakenForADoorway() throws IOException {
		assertTrue(HallMarks.describes(spec().getAsJsonObject("marks")));
		assertFalse(HallMarks.describes(null));
		assertFalse(HallMarks.describes(new JsonObject()));
	}

	@Test
	void theRingStandsOnItsMountWithEightSegmentsAllMissing() throws IOException {
		JsonObject marks = spec().getAsJsonObject("marks");
		DoorMarkers door = HallMarks.parse(marks);
		assertEquals(DoorMarkers.SEGMENTS, door.segments().size());
		assertEquals(DoorMarkers.LEAVES, door.leaves().size());
		assertEquals('z', door.axis());
		assertEquals(7, door.span());
		for (DoorMarkers.Segment segment : door.segments()) {
			assertEquals(DoorMarkers.State.MISSING, segment.state());
			assertFalse(segment.cells().isEmpty(), "segment " + segment.number() + " has no cells");
		}
		assertEquals(List.of(1, 2, 3, 4, 5, 6, 7, 8), door.toFit(false), "a hall doorway has to be rebuilt whole");
		JsonArray mount = marks.getAsJsonArray("ring_mount");
		assertEquals(mount.get(0).getAsInt(), door.centre()[0]);
		assertEquals(mount.get(1).getAsInt() + 3, door.centre()[1], "the ring stands three blocks over its mount");
		assertEquals(mount.get(2).getAsInt(), door.centre()[2]);
		assertArrayEquals(new int[] {door.centre()[0], door.centre()[1], door.centre()[2] + 1}, door.centreBehind());
	}

	@Test
	void everySlotLiesInTheSegmentNamedAfterIt() throws IOException {
		JsonObject marks = spec().getAsJsonObject("marks");
		DoorMarkers door = HallMarks.parse(marks);
		for (int n = 0; n < DoorMarkers.SEGMENTS; n++) {
			JsonArray slot = marks.getAsJsonArray("ring_slot_" + (char) ('a' + n));
			int[] cell = {slot.get(0).getAsInt(), slot.get(1).getAsInt(), slot.get(2).getAsInt()};
			assertTrue(door.segments().get(n).cells().stream().anyMatch(each -> key(each).equals(key(cell))), "slot " + (n + 1) + " is not in its segment");
		}
	}

	@Test
	void noPieceSharesACellAndLeavesFillTheOpeningInsideTheRing() throws IOException {
		DoorMarkers door = parse();
		Set<String> ring = new HashSet<>();
		door.segments().forEach(segment -> segment.cells().forEach(cell -> assertTrue(ring.add(key(cell)), "two segments on " + key(cell))));
		Set<String> leaves = new HashSet<>();
		for (List<int[]> leaf : door.leaves()) {
			assertEquals(3, leaf.size());
			for (int[] cell : leaf) {
				assertTrue(leaves.add(key(cell)), "two leaves on " + key(cell));
				assertFalse(ring.contains(key(cell)), "a leaf on the ring at " + key(cell));
				assertTrue(Math.hypot(cell[0] - door.centre()[0], cell[1] - door.centre()[1]) < 2.6, "a leaf outside the opening");
				assertEquals(door.centre()[2], cell[2]);
			}
		}
		assertEquals(12, leaves.size());
		assertFalse(ring.contains(key(door.centre())));
	}

	@Test
	void everyCellOfTheRingAndItsLeavesIsEmptyInTheHallAndInsideIt() throws IOException {
		JsonObject spec = spec();
		Set<String> solid = solid(spec);
		DoorMarkers door = HallMarks.parse(spec.getAsJsonObject("marks"));
		JsonArray size = spec.getAsJsonArray("size");
		List<int[]> cells = new java.util.ArrayList<>(door.allCells());
		for (int[] cell : cells) {
			for (int axis = 0; axis < 3; axis++) {
				assertTrue(cell[axis] >= 0 && cell[axis] < size.get(axis).getAsInt(), key(cell) + " is outside the hall");
			}
		}
		door.segments().forEach(segment -> segment.cells().forEach(cell -> assertFalse(solid.contains(key(cell)), "ring cell " + key(cell) + " is built over")));
		door.leaves().forEach(leaf -> leaf.forEach(cell -> assertFalse(solid.contains(key(cell)), "leaf cell " + key(cell) + " is built over")));
		assertFalse(solid.contains(key(door.centre())));
		assertFalse(solid.contains(key(door.centreBehind())));
		assertFalse(solid.contains(key(door.desk())), "the desk's cell is built over");
	}

	@Test
	void theGeneratorStandsOnFreeFloorWithRoomAboveAndTheDeskFacesTheRing() throws IOException {
		JsonObject spec = spec();
		Set<String> solid = solid(spec);
		DoorMarkers door = HallMarks.parse(spec.getAsJsonObject("marks"));
		assertEquals(9, door.generatorBed().size());
		int[] middle = door.generatorBed().get(4);
		for (int[] bed : door.generatorBed()) {
			assertEquals(middle[1], bed[1], "the bed is flat");
			for (int up = 1; up <= 2; up++) {
				assertFalse(solid.contains(key(new int[] {bed[0], bed[1] + up, bed[2]})), "no room over the bed at " + key(bed));
			}
		}
		assertFalse(solid.contains(key(door.powerPoint())));
		assertEquals(middle[1] + 1, door.powerPoint()[1]);
		assertEquals("east", door.deskFacing());
	}

	@Test
	void theCoolantAndTheCableAreWalkedFromEndToEndWithoutBreak() throws IOException {
		JsonObject marks = spec().getAsJsonObject("marks");
		DoorMarkers door = HallMarks.parse(marks);
		for (String[] line : new String[][] {{"coolant_line_start", "coolant_line_end", "coolant_gap"}, {"cable_run_start", "cable_run_end", "cable_gap"}}) {
			List<int[]> cells = line[0].startsWith("coolant") ? door.coolant() : door.cable();
			assertArrayEquals(triple(marks, line[0]), cells.getFirst());
			assertArrayEquals(triple(marks, line[1]), cells.getLast());
			for (int i = 1; i < cells.size(); i++) {
				assertEquals(1, Math.abs(cells.get(i)[0] - cells.get(i - 1)[0]) + Math.abs(cells.get(i)[2] - cells.get(i - 1)[2]), "a break in the " + line[0]);
			}
			assertTrue(cells.stream().anyMatch(cell -> key(cell).equals(key(triple(marks, line[2])))), "the gap is not on the line");
		}
	}

	@Test
	void aHallThatMarksItsGeneratorIsTakenAtItsWord() throws IOException {
		JsonObject marks = spec().getAsJsonObject("marks");
		marks.add("generator_bed", JsonParser.parseString("[12, 0, 26]"));
		marks.add("power_point", JsonParser.parseString("[14, 1, 26]"));
		DoorMarkers door = HallMarks.parse(marks);
		assertArrayEquals(new int[] {12, 0, 26}, door.generatorBed().get(4));
		assertArrayEquals(new int[] {14, 1, 26}, door.powerPoint());
	}

	@Test
	void aRingThatIsNotFlatOrIsMissingAMarkIsRefused() throws IOException {
		JsonObject tilted = spec().getAsJsonObject("marks");
		tilted.add("ring_slot_c", JsonParser.parseString("[17, 7, 21]"));
		assertThrows(IllegalArgumentException.class, () -> HallMarks.parse(tilted));
		JsonObject bare = spec().getAsJsonObject("marks");
		bare.remove("cable_run_end");
		assertThrows(IllegalArgumentException.class, () -> HallMarks.parse(bare));
	}

	@Test
	void walkingTakesTheLongerLegFirstAndNeverRepeatsACell() {
		List<int[]> cells = HallMarks.walk(new int[] {27, 0, 9}, new int[] {22, 0, 20});
		assertEquals(5 + 11 + 1, cells.size());
		assertArrayEquals(new int[] {27, 0, 20}, cells.get(11));
		List<int[]> across = HallMarks.walk(new int[] {7, 0, 24}, new int[] {14, 0, 22});
		assertArrayEquals(new int[] {14, 0, 24}, across.get(7));
		assertEquals(1, HallMarks.walk(new int[] {3, 0, 3}, new int[] {3, 0, 3}).size());
	}

	private static int[] triple(JsonObject marks, String key) {
		JsonArray a = marks.getAsJsonArray(key);
		return new int[] {a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt()};
	}
}
