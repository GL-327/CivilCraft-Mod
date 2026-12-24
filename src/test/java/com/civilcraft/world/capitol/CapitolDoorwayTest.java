package com.civilcraft.world.capitol;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.world.labs.DoorMarkers;
import com.civilcraft.world.labs.HallMarks;
import com.civilcraft.world.structure.Placer;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Map;
import org.junit.jupiter.api.Test;

/** The doorway the Capitol sets up is built from the hall's marks at the place the hall was laid, and only dials the Leaflet. */
class CapitolDoorwayTest {
	private static JsonObject read(String id) {
		try {
			return JsonParser.parseString(Files.readString(Path.of("structures", id + ".json"), StandardCharsets.UTF_8)).getAsJsonObject();
		} catch (IOException e) {
			throw new IllegalStateException(e);
		}
	}

	private static CapitolSite.Layout layout() {
		return CapitolSite.parse(CapitolDoorwayTest::read);
	}

	/** Where a cell of the hall's spec stands in the site frame when the hall is laid as the layout lays it, as the labs work it out. */
	private static int[] inSite(CapitolSite.Placement at, JsonObject spec, int[] cell) {
		JsonArray size = spec.getAsJsonArray("size");
		int[] turned = Placer.turn(size.get(0).getAsInt(), size.get(2).getAsInt(), at.turns(), cell[0], cell[2]);
		return new int[] {at.dx() + turned[0], cell[1], at.dz() + turned[1]};
	}

	@Test
	void theHallIsLaidOnceAndTheDoorwayTakesItsPlace() {
		CapitolSite.Placement at = layout().hallPlacement();
		assertNotNull(at);
		assertEquals(0, at.turns());
		assertEquals("1.5", layout().doorway().copy());
	}

	@Test
	void theSiteFrameAndTheLabsTurnACellTheSameWay() {
		for (int turns = 0; turns < 4; turns++) {
			assertArrayEquals(Placer.turn(34, 32, turns, 5, 24), CapitolSite.turn(34, 32, turns, 5, 24));
		}
	}

	@Test
	void everyMarkTheHallHandsOverIsWhereTheLabsWouldPutItsPiece() {
		JsonObject spec = read(CapitolSite.DOORWAY_HALL);
		CapitolSite.Layout layout = layout();
		CapitolSite.Placement at = layout.hallPlacement();
		JsonObject marks = spec.getAsJsonObject("marks");
		Map<String, CapitolSite.Spot> handed = layout.doorway().marks();
		assertEquals(marks.keySet(), handed.keySet());
		for (String name : marks.keySet()) {
			JsonArray a = marks.getAsJsonArray(name);
			int[] site = inSite(at, spec, new int[] {a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt()});
			CapitolSite.Spot spot = handed.get(name);
			assertArrayEquals(site, new int[] {spot.x(), spot.y(), spot.z()}, name);
		}
	}

	@Test
	void theDoorwayBuiltFromTheMarksHasItsDeskAndRingWhereTheHallMarksThem() {
		JsonObject spec = read(CapitolSite.DOORWAY_HALL);
		CapitolSite.Layout layout = layout();
		CapitolSite.Placement at = layout.hallPlacement();
		DoorMarkers door = HallMarks.parse(spec.getAsJsonObject("marks"));
		Map<String, CapitolSite.Spot> handed = layout.doorway().marks();
		assertArrayEquals(spotOf(handed.get("desk")), inSite(at, spec, door.desk()), "the desk");
		int[] mount = spotOf(handed.get("ring_mount"));
		int[] centre = inSite(at, spec, door.centre());
		assertEquals(mount[0], centre[0]);
		assertEquals(mount[1] + 3, centre[1]);
		assertEquals(mount[2], centre[2]);
		for (char c = 'a'; c <= 'h'; c++) {
			int[] slot = spotOf(handed.get("ring_slot_" + c));
			boolean found = false;
			for (DoorMarkers.Segment segment : door.segments()) {
				for (int[] cell : segment.cells()) {
					found |= java.util.Arrays.equals(inSite(at, spec, cell), slot);
				}
			}
			assertTrue(found, "slot " + c + " is on no segment");
		}
		assertArrayEquals(spotOf(handed.get("coolant_line_start")), inSite(at, spec, door.coolant().getFirst()));
		assertArrayEquals(spotOf(handed.get("cable_run_end")), inSite(at, spec, door.cable().getLast()));
	}

	private static int[] spotOf(CapitolSite.Spot spot) {
		return new int[] {spot.x(), spot.y(), spot.z()};
	}
}
