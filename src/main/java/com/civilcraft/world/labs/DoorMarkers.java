package com.civilcraft.world.labs;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.util.ArrayList;
import java.util.List;

/**
 * The {@code markers} block of a spec that holds a doorway, in spec cells: the eight ring segments and how each was left, the four
 * aperture leaves, the coolant line and its tank, the cable from the desk, the desk, the generator bed and the power point. A
 * doorway is built from these wherever the spec stands, so the same markers serve a lab, a lab city's ring hall and the Capitol.
 */
public record DoorMarkers(List<Segment> segments, List<List<int[]>> leaves, List<int[]> coolant, List<int[]> tank, List<int[]> cable,
	int[] desk, String deskFacing, List<int[]> generatorBed, int[] powerPoint, int[] centre, char axis, int span) {

	public static final int SEGMENTS = 8;
	public static final int LEAVES = 4;

	/** How one segment was left in the wreck. */
	public enum State {
		MISSING,
		BROKEN,
		STANDING
	}

	/** One of the eight pieces of the ring, numbered clockwise from the top. */
	public record Segment(int number, State state, List<int[]> cells) {
	}

	/** Reads a markers block. Throws {@link IllegalArgumentException} with the reason when a piece is missing or malformed. */
	public static DoorMarkers parse(JsonObject markers) {
		List<Segment> segments = new ArrayList<>();
		for (int n = 1; n <= SEGMENTS; n++) {
			JsonObject segment = object(markers, "ring_segment_" + n);
			State state = switch (segment.has("state") ? segment.get("state").getAsString() : "missing") {
				case "missing" -> State.MISSING;
				case "broken" -> State.BROKEN;
				case "standing" -> State.STANDING;
				default -> throw new IllegalArgumentException("ring_segment_" + n + " has an unknown state");
			};
			segments.add(new Segment(n, state, cells(segment.get("cells"), "ring_segment_" + n)));
		}
		List<List<int[]>> leaves = new ArrayList<>();
		for (int n = 1; n <= LEAVES; n++) {
			leaves.add(cells(markers.get("aperture_leaf_" + n), "aperture_leaf_" + n));
		}
		JsonObject ring = object(markers, "ring");
		String axis = ring.has("axis") ? ring.get("axis").getAsString() : "z";
		if (!axis.equals("x") && !axis.equals("z")) {
			throw new IllegalArgumentException("the ring axis must be x or z");
		}
		JsonObject desk = object(markers, "desk");
		return new DoorMarkers(List.copyOf(segments), List.copyOf(leaves), cells(markers.get("coolant_line"), "coolant_line"),
			box(markers.get("coolant_tank"), "coolant_tank"), cells(markers.get("cable"), "cable"), triple(desk.get("pos"), "desk"),
			desk.has("facing") ? desk.get("facing").getAsString() : "north", box(markers.get("generator_bed"), "generator_bed"),
			triple(markers.get("power_point"), "power_point"), triple(ring.get("centre"), "ring centre"), axis.charAt(0),
			ring.has("span") ? ring.get("span").getAsInt() : 7);
	}

	/** The cell one layer behind the centre along the ring's axis: the film hangs between the two. */
	public int[] centreBehind() {
		return axis == 'x' ? new int[] {centre[0] + 1, centre[1], centre[2]} : new int[] {centre[0], centre[1], centre[2] + 1};
	}

	/** Segments a player has to put in: the missing and the broken ones. A doorway that starts from nothing needs all eight. */
	public List<Integer> toFit(boolean fromNothing) {
		List<Integer> numbers = new ArrayList<>();
		for (Segment segment : segments) {
			if (fromNothing || segment.state() != State.STANDING) {
				numbers.add(segment.number());
			}
		}
		return numbers;
	}

	/** Every cell of every piece, for checks. */
	public List<int[]> allCells() {
		List<int[]> all = new ArrayList<>();
		segments.forEach(segment -> all.addAll(segment.cells()));
		leaves.forEach(all::addAll);
		all.addAll(coolant);
		all.addAll(tank);
		all.addAll(cable);
		all.addAll(generatorBed);
		all.add(desk);
		all.add(powerPoint);
		all.add(centre);
		return all;
	}

	private static JsonObject object(JsonObject markers, String key) {
		if (!markers.has(key) || !markers.get(key).isJsonObject()) {
			throw new IllegalArgumentException(key + " is missing");
		}
		return markers.getAsJsonObject(key);
	}

	private static List<int[]> cells(JsonElement element, String label) {
		if (element == null || !element.isJsonArray() || element.getAsJsonArray().isEmpty()) {
			throw new IllegalArgumentException(label + " needs a list of cells");
		}
		List<int[]> cells = new ArrayList<>();
		for (JsonElement each : element.getAsJsonArray()) {
			cells.add(triple(each, label));
		}
		return List.copyOf(cells);
	}

	/** A box of six numbers as every cell in it. */
	private static List<int[]> box(JsonElement element, String label) {
		if (element == null || !element.isJsonArray() || element.getAsJsonArray().size() != 6) {
			throw new IllegalArgumentException(label + " needs six numbers");
		}
		JsonArray b = element.getAsJsonArray();
		List<int[]> cells = new ArrayList<>();
		for (int x = Math.min(b.get(0).getAsInt(), b.get(3).getAsInt()); x <= Math.max(b.get(0).getAsInt(), b.get(3).getAsInt()); x++) {
			for (int y = Math.min(b.get(1).getAsInt(), b.get(4).getAsInt()); y <= Math.max(b.get(1).getAsInt(), b.get(4).getAsInt()); y++) {
				for (int z = Math.min(b.get(2).getAsInt(), b.get(5).getAsInt()); z <= Math.max(b.get(2).getAsInt(), b.get(5).getAsInt()); z++) {
					cells.add(new int[] {x, y, z});
				}
			}
		}
		return List.copyOf(cells);
	}

	private static int[] triple(JsonElement element, String label) {
		if (element == null || !element.isJsonArray() || element.getAsJsonArray().size() != 3) {
			throw new IllegalArgumentException(label + " needs three numbers");
		}
		JsonArray a = element.getAsJsonArray();
		return new int[] {a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt()};
	}
}
