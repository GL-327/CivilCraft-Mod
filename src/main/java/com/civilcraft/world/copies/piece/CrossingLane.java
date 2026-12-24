package com.civilcraft.world.copies.piece;

import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import java.util.Arrays;
import net.minecraft.world.phys.Vec3;

/**
 * The room the column of E12 takes up on its way. A board forty four long does not go round a corner on a line, its two ends swing out over the
 * edge. Every block one of them can brush against is in here, so that the rock is cut back to it and nobody builds in it.
 */
final class CrossingLane {
	private static final double FROM = -430, TO = CrossingRoad.LONG + 67, SIDE = 3.6, STEP = 1;
	/** Pieces of him: from which place on him to which, forward, how high they begin and end and half their thickness with a hand's breadth to spare. */
	private static final double[][] PARTS = {{-16, 15, 1.7, 24, 2.7}, {-17, 15, 24, 41, 1.6}, {-20, -16, 12, 38, 1.6}, {15, 26, 3.4, 41, 1.8}, {ElephantCastle.TAIL_END - 0.3, ElephantCastle.HEAD_END + 0.3, 41, 79, ElephantCastle.SIDE + 0.35}};
	/** For a column of blocks the heights between which one of them goes by, a pair for every storey of the road. */
	private static final Long2ObjectOpenHashMap<float[]> ROOM = new Long2ObjectOpenHashMap<>(180000);
	/** The northernmost and the southernmost side of a castle that goes by, for each ramp and each column from west to east. */
	private static final double[][] INNER = new double[6][], OUTER = new double[6][];
	static final double NONE = 1e9;

	static {
		for (int ramp = 0; ramp < 6; ramp++) {
			INNER[ramp] = new double[CrossingWall.EAST - CrossingWall.WEST + 1];
			OUTER[ramp] = new double[CrossingWall.EAST - CrossingWall.WEST + 1];
			Arrays.fill(INNER[ramp], NONE);
			Arrays.fill(OUTER[ramp], -NONE);
		}
		for (double s = FROM; s < TO; s += STEP) {
			double heading = CrossingRoad.heading(s), slope = Math.atan2(CrossingRoad.high(s + 8) - CrossingRoad.high(s - 8), 16);
			for (int side = -1; side <= 1; side += 2) {
				Vec3 ground = CrossingRoad.at(s, side * SIDE);
				for (double[] part : PARTS) {
					double bands = Math.ceil((part[3] - part[2]) / 7), tall = (part[3] - part[2]) / bands;
					int along = (int) Math.ceil((part[1] - part[0]) / 3), across = (int) Math.ceil(part[4] * 2 / 0.9);
					for (int band = 0; band < bands; band++) {
						double h = part[2] + (band + 0.5) * tall;
						for (int i = 0; i <= along; i++) {
							double a = part[0] + (part[1] - part[0]) * i / along;
							for (int j = 0; j <= across; j++) {
								Vec3 at = Elephant.place(heading, slope, a, h, -part[4] + 2 * part[4] * j / across);
								int x = (int) Math.floor(ground.x + at.x), z = (int) Math.floor(ground.z + at.z);
								mark(x, z, (float) (ground.y + at.y - tall / 2), (float) (ground.y + at.y + tall / 2));
								int ramp = CrossingRoad.ramp(s), column = x - CrossingWall.WEST;
								if (h > 48 && h < 62 && ramp >= 0 && column >= 0 && column < INNER[ramp].length) {
									INNER[ramp][column] = Math.min(INNER[ramp][column], ground.z + at.z);
									OUTER[ramp][column] = Math.max(OUTER[ramp][column], ground.z + at.z);
								}
							}
						}
					}
				}
			}
		}
	}

	private CrossingLane() {
	}

	private static long key(int x, int z) {
		return (long) x << 32 | z & 0xFFFFFFFFL;
	}

	private static void mark(int x, int z, float low, float high) {
		long key = key(x, z);
		float[] room = ROOM.get(key);
		if (room == null) {
			ROOM.put(key, new float[] {low, high});
			return;
		}
		for (int i = 0; i < room.length; i += 2) {
			// The storeys of the road are further from each other than this, the pieces of one elephant are not.
			if (low < room[i + 1] + 12 && high > room[i] - 12) {
				room[i] = Math.min(room[i], low);
				room[i + 1] = Math.max(room[i + 1], high);
				return;
			}
		}
		room = Arrays.copyOf(room, room.length + 2);
		room[room.length - 2] = low;
		room[room.length - 1] = high;
		ROOM.put(key, room);
	}

	/** Whether one of them goes through a block. */
	static boolean passes(int x, int y, int z) {
		float[] room = ROOM.get(key(x, z));
		if (room != null) {
			for (int i = 0; i < room.length; i += 2) {
				if (y + 1 > room[i] && y < room[i + 1]) {
					return true;
				}
			}
		}
		return false;
	}

	/** Whether a box of blocks is out of their way, both corners counted. */
	static boolean free(int x0, int y0, int z0, int x1, int y1, int z1) {
		for (int x = Math.min(x0, x1); x <= Math.max(x0, x1); x++) {
			for (int z = Math.min(z0, z1); z <= Math.max(z0, z1); z++) {
				float[] room = ROOM.get(key(x, z));
				for (int i = 0; room != null && i < room.length; i += 2) {
					if (Math.max(y0, y1) + 1 > room[i] && Math.min(y0, y1) < room[i + 1]) {
						return false;
					}
				}
			}
		}
		return true;
	}

	/** The northernmost block they brush against in a column from west to east, for every height from {@code low} on. */
	static double[] north(int px, int low, int high) {
		double[] all = new double[high - low];
		Arrays.fill(all, NONE);
		for (int z = -340; z < 90; z++) {
			float[] room = ROOM.get(key(px, z));
			for (int i = 0; room != null && i < room.length; i += 2) {
				for (int y = Math.max(low, (int) Math.floor(room[i])); y < Math.min(high, Math.ceil(room[i + 1])); y++) {
					all[y - low] = Math.min(all[y - low], z);
				}
			}
		}
		return all;
	}

	/** Where the side of a castle is that is nearest to the rock on a ramp, taken over some blocks to both sides, or {@link #NONE}. */
	static double inner(int ramp, int px, int wide) {
		double best = NONE;
		for (int x = px - wide; x <= px + wide; x++) {
			int i = x - CrossingWall.WEST;
			best = i < 0 || i >= INNER[ramp].length ? best : Math.min(best, INNER[ramp][i]);
		}
		return best;
	}
}
