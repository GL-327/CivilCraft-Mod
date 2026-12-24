package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.land.Noise;
import com.civilcraft.world.structure.StructureSpec;
import java.util.ArrayList;
import java.util.List;

/**
 * What stands round the great hall of D11 The Library: the reading rooms behind its doors with a garden court between every two of them,
 * the long quay on the north side with the sea in front of it, and the harbour town on both sides of the road to the front door. Every
 * building is a drawn structure. This only says which one stands where.
 *
 * <p>{@code ix} counts blocks east of the middle of the hall and {@code iz} south of it, as in {@link GreatLibrary}.
 */
public final class LibraryTown {
	/** Doors along each side of the hall. The middle one on the south side is the front door and has no room. */
	public static final int DOORS = 15;
	/** Blocks a reading room is wide along the wall and deep away from it. */
	public static final int ROOM_WIDE = 64, ROOM_DEEP = 40;
	/** The last row of the quay before the water, counted south from the middle of the hall. */
	public static final int QUAY_EDGE = -134;
	/** How far east and west of the middle the quay runs. */
	public static final int QUAY_HALF = 1040;
	/** The first row of the town south of the hall, its plots and the streets between them. */
	public static final int TOWN_FROM = 112, PLOT = 48, STREET = 8, ROWS = 4, COLUMNS = 4;
	/** From the middle of the road to the first plot on either side of it. */
	public static final int ROAD_SIDE = 20;
	/**
	 * How deep a ship lies, and how deep it is from its far rail to the end of its gangplank. The two lowest courses of its spec are
	 * empty, so that nothing is built under it down to the bottom of the sea.
	 */
	public static final int SHIP_SINK = 7, SHIP_DEEP = 28;
	/** How far down the steps to the water are cut. */
	private static final int STAIRS_SINK = 4;
	private static final int PITCH = PLOT + STREET;
	private static final String[] ROOMS = {"library_room_1", "library_room_2", "library_room_3", "library_room_4", "library_room_5", "library_room_6",
		"library_room_7", "library_room_8"};
	private static final String[] COURTS = {"library_court_1", "library_court_2", "library_court_3", "library_court_4", "library_court_5"};
	private static final String[] PLOTS = {"library_town_01", "library_town_02", "library_town_03", "library_town_04", "library_town_05", "library_town_06",
		"library_town_07", "library_town_08", "library_town_09", "library_town_10", "library_town_11", "library_town_12", "library_town_13", "library_town_14"};
	private static final String[] ASHORE = {"library_quay_crane", "library_quay_shed", "library_quay_stairs", "library_quay_market"};

	private LibraryTown() {
	}

	/** The middle column of door j on either side of the hall. */
	public static int door(int j) {
		int guess = (int) Math.floor((j + 0.5) * 2000.0 / DOORS) - 1000;
		for (int ix = guess - 2; ix <= guess + 2; ix++) {
			if (GreatLibrary.doorMid(ix) == 0) {
				return ix;
			}
		}
		throw new IllegalStateException("no door " + j);
	}

	/** Whether a column is in a street or on a plot of the town. */
	public static boolean town(int ix, int iz) {
		return iz >= 100 && iz < TOWN_FROM + ROWS * PITCH && Math.abs(ix + 0.5) < ROAD_SIDE + COLUMNS * PITCH;
	}

	/** Whether a column is on the quay, the walk in front of the reading rooms on the sea side. */
	public static boolean quay(int ix, int iz) {
		return iz >= QUAY_EDGE && iz <= -61 && Math.abs(ix + 0.5) <= QUAY_HALF;
	}

	/** Everything that stands round a hall whose middle is at {@code x, z}. All but the lighthouse stand on the flags of the quay and of the streets. */
	public static List<Copy.Stand> stands(int x, int z, long seed) {
		List<Copy.Stand> all = new ArrayList<>();
		for (int j = 0; j < DOORS; j++) {
			// Neighbours differ, and so do the two rooms across the hall from one another.
			all.add(new Copy.Stand(ROOMS[j * 3 % ROOMS.length], x + door(j), z - 60 - ROOM_DEEP / 2, 0, 0, true));
			if (j != DOORS / 2) {
				all.add(new Copy.Stand(ROOMS[(j * 3 + 4) % ROOMS.length], x + door(j) + 1, z + 60 + ROOM_DEEP / 2, 2, 0, true));
			}
			if (j + 1 < DOORS) {
				int middle = (door(j) + door(j + 1)) / 2;
				all.add(new Copy.Stand(COURTS[j * 2 % COURTS.length], x + middle, z - 60 - ROOM_DEEP / 2, 0, 0, true));
				all.add(new Copy.Stand(COURTS[(j * 2 + 3) % COURTS.length], x + middle, z + 60 + ROOM_DEEP / 2, 2, 0, true));
			}
		}
		for (int side = -1; side <= 1; side += 2) {
			for (int column = 0; column < COLUMNS; column++) {
				for (int row = 0; row < ROWS; row++) {
					int from = side > 0 ? ROAD_SIDE + column * PITCH : -ROAD_SIDE - column * PITCH - PLOT;
					int plot = Math.floorMod(column * 5 + row * 3 + (side > 0 ? 7 : 0), PLOTS.length);
					all.add(new Copy.Stand(PLOTS[plot], x + from + PLOT / 2, z + TOWN_FROM + row * PITCH + PLOT / 2,
						(int) (Noise.unit(Noise.hash(seed, side * (column + 1), row, 61)) * 4), 0, true));
				}
			}
		}
		// Along the water: something to look at in front of every other room, and a ship at every fourth.
		for (int j = 0; j < DOORS; j++) {
			String spec = ASHORE[j % ASHORE.length];
			all.add(new Copy.Stand(spec, x + door(j) + (j % 2 == 0 ? 34 : -34), z + QUAY_EDGE + deep(spec) / 2, 0, spec.endsWith("stairs") ? STAIRS_SINK : 0, true));
			if (j % 4 == 1) {
				all.add(new Copy.Stand(j % 8 == 1 ? "library_ship_1" : "library_ship_2", x + door(j) + 66, z + QUAY_EDGE - SHIP_DEEP / 2, 0, SHIP_SINK, true));
			}
		}
		all.add(new Copy.Stand("library_lighthouse", x + door(DOORS - 1) + 30, z + QUAY_EDGE - 90, 0, 0));
		return List.copyOf(all);
	}

	private static int deep(String spec) {
		StructureSpec found = StructureSpec.load(spec);
		return found == null ? 0 : found.sizeZ();
	}
}
