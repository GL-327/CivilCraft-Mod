package com.civilcraft.world.labs;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import org.jspecify.annotations.Nullable;

/**
 * Turns the {@code marks} of the Capitol's doorway hall into the {@link DoorMarkers} the labs use. The hall marks single cells: the
 * eight places on the ring ({@code ring_slot_a} to {@code h}), the two ends of the coolant line and of the cable, and the desk. The labs
 * want whole pieces, so the ring is drawn round the slots, the leaves are laid in its opening and both lines are walked from end to end.
 * The generator has no marks in the hall. Its bed and power point are given by {@code generator_bed} and {@code power_point} when the
 * hall has them and otherwise stand beside the desk.
 */
public final class HallMarks {
	static final String SLOT = "ring_slot_";
	static final String MOUNT = "ring_mount";
	static final int LAYERS = 2;
	/** Where the bed's middle stands from the desk when the hall does not mark it. */
	private static final int[] BED_FROM_DESK = {5, -1, 2};
	private static final int[] POWER_FROM_BED = {-2, 1, 0};

	private HallMarks() {
	}

	/** Whether a {@code marks} block is a doorway hall's. */
	public static boolean describes(@Nullable JsonObject marks) {
		return marks != null && marks.has(MOUNT) && marks.has(SLOT + "a") && marks.has("desk") && marks.has("coolant_line_start")
			&& marks.has("cable_run_start");
	}

	/** Reads the marks. Throws {@link IllegalArgumentException} with the reason when one is missing or the ring is not flat on one axis. */
	public static DoorMarkers parse(JsonObject marks) {
		List<int[]> slots = new ArrayList<>();
		for (int n = 0; n < DoorMarkers.SEGMENTS; n++) {
			slots.add(cell(marks, SLOT + (char) ('a' + n)));
		}
		boolean alongZ = slots.stream().allMatch(slot -> slot[2] == slots.getFirst()[2]);
		boolean alongX = slots.stream().allMatch(slot -> slot[0] == slots.getFirst()[0]);
		if (alongZ == alongX) {
			throw new IllegalArgumentException("the ring slots must lie flat on one axis");
		}
		char axis = alongZ ? 'z' : 'x';
		int fixed = alongZ ? slots.getFirst()[2] : slots.getFirst()[0];
		int[] low = {Integer.MAX_VALUE, Integer.MAX_VALUE};
		int[] high = {Integer.MIN_VALUE, Integer.MIN_VALUE};
		for (int[] slot : slots) {
			int u = alongZ ? slot[0] : slot[2];
			low[0] = Math.min(low[0], u);
			high[0] = Math.max(high[0], u);
			low[1] = Math.min(low[1], slot[1]);
			high[1] = Math.max(high[1], slot[1]);
		}
		if ((low[0] + high[0]) % 2 != 0 || (low[1] + high[1]) % 2 != 0) {
			throw new IllegalArgumentException("the ring slots have no middle cell");
		}
		int cu = (low[0] + high[0]) / 2;
		int cv = (low[1] + high[1]) / 2;
		int radius = Math.max(high[0] - low[0], high[1] - low[1]) / 2;
		if (radius < 3) {
			throw new IllegalArgumentException("the ring is too small to fit its leaves");
		}
		int[] centre = on(axis, fixed, cu, cv);
		List<DoorMarkers.Segment> segments = new ArrayList<>();
		for (int n = 0; n < DoorMarkers.SEGMENTS; n++) {
			segments.add(new DoorMarkers.Segment(n + 1, DoorMarkers.State.MISSING, new ArrayList<>()));
		}
		for (int layer = 0; layer < LAYERS; layer++) {
			for (int du = -radius - 1; du <= radius + 1; du++) {
				for (int dv = -radius - 1; dv <= radius + 1; dv++) {
					double d = Math.hypot(du, dv);
					if (d < radius - 0.4 || d > radius + 0.6) {
						continue;
					}
					segments.get(nearest(slots, axis, cu + du, cv + dv)).cells().add(on(axis, fixed + layer, cu + du, cv + dv));
				}
			}
		}
		List<List<int[]>> leaves = new ArrayList<>();
		leaves.add(line(axis, fixed, cu - 1, cv + 2, 1, 0));
		leaves.add(line(axis, fixed, cu + 2, cv - 1, 0, 1));
		leaves.add(line(axis, fixed, cu - 1, cv - 2, 1, 0));
		leaves.add(line(axis, fixed, cu - 2, cv - 1, 0, 1));
		int[] desk = cell(marks, "desk");
		int[] bed = marks.has("generator_bed") ? cell(marks, "generator_bed") : new int[] {desk[0] + BED_FROM_DESK[0], desk[1] + BED_FROM_DESK[1], desk[2] + BED_FROM_DESK[2]};
		int[] power = marks.has("power_point") ? cell(marks, "power_point") : new int[] {bed[0] + POWER_FROM_BED[0], bed[1] + POWER_FROM_BED[1], bed[2] + POWER_FROM_BED[2]};
		return new DoorMarkers(freeze(segments), List.copyOf(leaves), walk(cell(marks, "coolant_line_start"), cell(marks, "coolant_line_end")),
			List.of(cell(marks, "coolant_tank")), walk(cell(marks, "cable_run_start"), cell(marks, "cable_run_end")), desk, facing(marks, desk, centre),
			square(bed), power, centre, axis, 2 * radius + 1);
	}

	private static List<DoorMarkers.Segment> freeze(List<DoorMarkers.Segment> segments) {
		return segments.stream().map(segment -> new DoorMarkers.Segment(segment.number(), segment.state(), List.copyOf(segment.cells()))).toList();
	}

	/** The slot a ring cell is nearest to. The ring is shared out by the slots so that every segment holds the cells round its own. */
	private static int nearest(List<int[]> slots, char axis, int u, int v) {
		int best = 0;
		double bestDistance = Double.MAX_VALUE;
		for (int n = 0; n < slots.size(); n++) {
			int[] slot = slots.get(n);
			double d = Math.hypot(u - (axis == 'z' ? slot[0] : slot[2]), v - slot[1]);
			if (d < bestDistance) {
				bestDistance = d;
				best = n;
			}
		}
		return best;
	}

	/** Three cells starting at ({@code u}, {@code v}) and stepping by ({@code du}, {@code dv}). */
	private static List<int[]> line(char axis, int fixed, int u, int v, int du, int dv) {
		List<int[]> cells = new ArrayList<>();
		for (int i = 0; i < 3; i++) {
			cells.add(on(axis, fixed, u + i * du, v + i * dv));
		}
		return List.copyOf(cells);
	}

	private static int[] on(char axis, int fixed, int u, int v) {
		return axis == 'z' ? new int[] {u, v, fixed} : new int[] {fixed, v, u};
	}

	/** Every cell from {@code from} to {@code to}, the longer way across the ground first and then the shorter. */
	static List<int[]> walk(int[] from, int[] to) {
		int dx = to[0] - from[0];
		int dz = to[2] - from[2];
		Set<List<Integer>> seen = new LinkedHashSet<>();
		int x = from[0];
		int z = from[2];
		seen.add(List.of(x, z));
		boolean xFirst = Math.abs(dx) >= Math.abs(dz);
		for (int leg = 0; leg < 2; leg++) {
			boolean alongX = (leg == 0) == xFirst;
			int steps = Math.abs(alongX ? dx : dz);
			int sign = Integer.signum(alongX ? dx : dz);
			for (int i = 0; i < steps; i++) {
				if (alongX) {
					x += sign;
				} else {
					z += sign;
				}
				seen.add(List.of(x, z));
			}
		}
		List<int[]> cells = new ArrayList<>();
		for (List<Integer> each : seen) {
			cells.add(new int[] {each.get(0), from[1], each.get(1)});
		}
		return List.copyOf(cells);
	}

	/** Nine cells round a middle cell, in the order a {@code generator_bed} box is read. */
	private static List<int[]> square(int[] middle) {
		List<int[]> cells = new ArrayList<>();
		for (int x = -1; x <= 1; x++) {
			for (int z = -1; z <= 1; z++) {
				cells.add(new int[] {middle[0] + x, middle[1], middle[2] + z});
			}
		}
		return List.copyOf(cells);
	}

	/** The way the desk faces: as marked, or towards the ring along the longer way across the ground. */
	private static String facing(JsonObject marks, int[] desk, int[] centre) {
		JsonArray mark = marks.getAsJsonArray("desk");
		if (mark.size() > 3) {
			return mark.get(3).getAsString();
		}
		int dx = centre[0] - desk[0];
		int dz = centre[2] - desk[2];
		if (Math.abs(dx) > Math.abs(dz)) {
			return dx > 0 ? "east" : "west";
		}
		return dz > 0 ? "south" : "north";
	}

	private static int[] cell(JsonObject marks, String key) {
		JsonElement element = marks.get(key);
		if (element == null || !element.isJsonArray() || element.getAsJsonArray().size() < 3) {
			throw new IllegalArgumentException(key + " is missing from the hall's marks");
		}
		JsonArray a = element.getAsJsonArray();
		return new int[] {a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt()};
	}
}
