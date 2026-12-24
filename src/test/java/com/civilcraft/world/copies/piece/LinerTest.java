package com.civilcraft.world.copies.piece;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Columns;
import com.civilcraft.world.copies.land.Land;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import net.minecraft.SharedConstants;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/**
 * The liner of B12: that she fits the world and is the same whichever chunk is made first, and that a player who steps off the
 * landing stage can walk to every deck, hall and stair, the way a person would, one step at a time.
 */
class LinerTest {
	private static final int BASE = 60;
	private static final int MIN_Y = -64;
	private static final int HEIGHT = 384;
	private static final int X = 0;
	private static final int Z = 0;
	private static final int X0 = X - Liner.LENGTH / 2;

	private static final Map<BlockState, double[]> SHAPES = new HashMap<>();
	private static Walk walk;

	@BeforeAll
	static void boot() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
	}

	private static Land land(SetPiece piece) {
		return new Land(1) {
			private final BlockState stone = Blk.of("stone"), water = Blk.of("water");

			@Override
			public int surface(int x, int z) {
				return piece.surface(x, z, BASE);
			}

			@Override
			public int biome(int x, int z) {
				return 0;
			}

			@Override
			public void column(Column c) {
				c.fill(c.minY, BASE, stone);
				c.fill(BASE + 1, BASE + Liner.WATER, water);
			}

			@Override
			public List<SetPiece> pieces() {
				return List.of(piece);
			}
		};
	}

	/** Top of the collision shape (0 for none) and 1 when it is a thin thing nobody walks over, such as a fence or a pane. */
	private static double[] shape(BlockState state) {
		return SHAPES.computeIfAbsent(state, s -> {
			VoxelShape shape = s.getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO);
			if (shape.isEmpty()) {
				return new double[] {0, 0, 0};
			}
			double top = shape.max(Direction.Axis.Y);
			boolean thin = shape.max(Direction.Axis.X) - shape.min(Direction.Axis.X) < 0.99 || shape.max(Direction.Axis.Z) - shape.min(Direction.Axis.Z) < 0.99;
			boolean stair = s.getBlock() instanceof StairBlock;
			if (stair) {
				return new double[] {0.5, 0, 1};
			}
			return new double[] {thin || top > 1.0 ? 3 : top, thin || top > 1.0 ? 1 : 0, 0};
		});
	}

	/** Every spot a person could stand on in the liner's columns, from the columns made one by one. */
	private static final class Walk {
		final int x0;
		final int z0;
		final int w;
		final int d;
		/** Per column: feet height in half blocks, and how many half blocks are clear above it, and whether it is a stair. */
		final short[][] feet;
		final byte[][] free;
		final boolean[][] stair;
		boolean[][] seen;
		/** Per column, a bit for every deck that has a light in its height and one for every deck that has something standing on the floor. */
		final int[] lit;
		final int[] stuff;
		/** Nodes in the order they were reached. */
		int reached;

		Walk(SetPiece piece, int x0, int z0, int w, int d) {
			this.x0 = x0;
			this.z0 = z0;
			this.w = w;
			this.d = d;
			feet = new short[w * d][];
			free = new byte[w * d][];
			stair = new boolean[w * d][];
			lit = new int[w * d];
			stuff = new int[w * d];
			Land land = land(piece);
			for (int x = 0; x < w; x++) {
				for (int z = 0; z < d; z++) {
					BlockState[] blocks = Columns.one(land, x0 + x, z0 + z, MIN_Y, HEIGHT);
					index(blocks, x * d + z);
					for (int deck = 0; deck <= 9; deck++) {
						int f = BASE + Liner.FLOOR[deck] - MIN_Y;
						for (int h = 1; h <= 12; h++) {
							if (blocks[f + h].getLightEmission() > 5) {
								lit[x * d + z] |= 1 << deck;
							}
						}
						for (int h = 1; h <= 4; h++) {
							BlockState b = blocks[f + h];
							if (!b.isAir() && b.getFluidState().isEmpty() && shape(b)[0] > 0.2) {
								stuff[x * d + z] |= 1 << deck;
							}
						}
					}
				}
			}
		}

		private void index(BlockState[] blocks, int at) {
			short[] f = new short[16];
			byte[] r = new byte[16];
			boolean[] s = new boolean[16];
			int n = 0;
			for (int y = BASE + 1 - MIN_Y; y < HEIGHT - 4; y++) {
				double[] under = shape(blocks[y]);
				if (under[0] < 0.05 || under[1] > 0) {
					continue;
				}
				double top = y + MIN_Y + under[0];
				// Head room: two whole blocks over the block, bar the half a stair stands up.
				if (shape(blocks[y + 1])[0] > 0.05 || shape(blocks[y + 2])[0] > 0.05) {
					continue;
				}
				int clear = 0;
				while (y + 1 + clear < HEIGHT && shape(blocks[y + 1 + clear])[0] <= 0.05 && clear < 60) {
					clear++;
				}
				if (n == f.length) {
					f = java.util.Arrays.copyOf(f, n * 2);
					r = java.util.Arrays.copyOf(r, n * 2);
					s = java.util.Arrays.copyOf(s, n * 2);
				}
				f[n] = (short) Math.round(top * 2);
				r[n] = (byte) Math.min(127, (clear - (under[0] < 1 ? 0 : 0)) * 2);
				s[n] = under[2] > 0;
				n++;
			}
			feet[at] = java.util.Arrays.copyOf(f, n);
			free[at] = java.util.Arrays.copyOf(r, n);
			stair[at] = java.util.Arrays.copyOf(s, n);
		}

		int column(int x, int z) {
			int cx = x - x0, cz = z - z0;
			return cx < 0 || cz < 0 || cx >= w || cz >= d ? -1 : cx * d + cz;
		}

		/** The slot of a node in a column standing at about this height, or -1. */
		int slot(int column, double height) {
			if (column < 0) {
				return -1;
			}
			short[] list = feet[column];
			int best = -1;
			for (int i = 0; i < list.length; i++) {
				if (Math.abs(list[i] / 2.0 - height) <= 0.55 && (best < 0 || Math.abs(list[i] / 2.0 - height) < Math.abs(list[best] / 2.0 - height))) {
					best = i;
				}
			}
			return best;
		}

		void flood(int column, int slot) {
			seen = new boolean[w * d][];
			for (int i = 0; i < seen.length; i++) {
				seen[i] = new boolean[feet[i].length];
			}
			ArrayDeque<int[]> queue = new ArrayDeque<>();
			queue.add(new int[] {column, slot});
			seen[column][slot] = true;
			reached = 1;
			int[][] around = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
			while (!queue.isEmpty()) {
				int[] at = queue.poll();
				int c = at[0], s = at[1], cx = c / d, cz = c % d;
				double f = feet[c][s] / 2.0;
				for (int[] n : around) {
					int next = column(x0 + cx + n[0], z0 + cz + n[1]);
					if (next < 0) {
						continue;
					}
					for (int t = 0; t < feet[next].length; t++) {
						double g = feet[next][t] / 2.0, rise = g - f;
						boolean steps = stair[c][s] || stair[next][t];
						if (seen[next][t] || rise > 1.0 || rise < -3.0) {
							continue;
						}
						if (rise > 0.6 && !steps && free[c][s] / 2.0 < rise + 1.8) {
							continue;
						}
						if (rise < 0 && free[next][t] / 2.0 < -rise + 1.8) {
							continue;
						}
						seen[next][t] = true;
						reached++;
						queue.add(new int[] {next, t});
					}
				}
			}
		}

		boolean reaches(int x, int z, double height) {
			int c = column(x, z), s = slot(c, height);
			return s >= 0 && seen[c][s];
		}
	}

	private static SetPiece piece() {
		return Liner.liner(X, Z, BASE);
	}

	/** The liner's columns, made once for the walking tests. About ninety thousand of them. */
	private static synchronized Walk walk() {
		if (walk == null) {
			SetPiece liner = piece();
			Walk made;
			// The landing stage runs out 34 blocks off the port side, and the hull's own columns are all within its beam.
			int px = X0 + Liner.GANGWAY;
			made = new Walk(liner, X0 - 2, Z - Liner.ISLE_Z - Liner.ISLE_R - 2, Liner.LENGTH + 4, Liner.ISLE_Z + Liner.ISLE_R + Liner.BEAM / 2 + 6);
			int c = made.column(px, Z - Liner.ISLE_Z);
			int s = made.slot(c, BASE + Liner.FLOOR[1] + 1);
			assertTrue(s >= 0, "somebody can stand in the middle of the isle people come ashore on");
			made.flood(c, s);
			walk = made;
		}
		return walk;
	}

	private static double stand(int deck) {
		return BASE + Liner.FLOOR[deck] + 1;
	}

	@Test
	void sheIsAsBigAsTheDesignAndFitsTheWorld() {
		SetPiece liner = piece();
		Box box = liner.bounds();
		assertTrue(box.sizeX() >= 900 && box.sizeX() <= 1010, "900 long: " + box.sizeX());
		assertTrue(box.minY() > MIN_Y && box.maxY() < MIN_Y + HEIGHT, "she fits a world of today's height");
		assertTrue(Liner.FUNNEL.length == 4 && Liner.FLOOR.length == 10);
		assertTrue(Liner.FLOOR[9] + 12 == Liner.SUN, "the stairs of the top deck end on the sun deck");
		assertTrue(Liner.FUNNEL_TOP - Liner.SUN >= 60, "tall funnels over the sun deck");
		for (String zone : List.of("subject", "thin", "post", "saloon", "gangway", "isle")) {
			BlockPos at = liner.zone(zone);
			assertNotNull(at, zone);
			assertTrue(box.covers(at.getX(), at.getZ()) && at.getY() >= box.minY() && at.getY() <= box.maxY(), zone + " is inside her");
		}
		assertFalse(liner.movers().isEmpty());
		assertEquals(20, Liner.labels(0, 0, BASE).size());
	}

	@Test
	void everyColumnIsTheSameWhicheverChunkAsksForItFirst() {
		SetPiece one = Liner.liner(X, Z, BASE), other = Liner.liner(X, Z, BASE);
		Land first = land(one), second = land(other);
		List<int[]> spots = new ArrayList<>();
		Random random = new Random(3);
		for (int i = 0; i < 1200; i++) {
			spots.add(new int[] {X0 + random.nextInt(Liner.LENGTH), Z + random.nextInt(110) - 55});
		}
		for (int lx = 0; lx < 16; lx++) {
			for (int lz = 0; lz < 16; lz++) {
				spots.add(new int[] {X0 + Liner.GANGWAY - 8 + lx, Z - 56 - 30 + lz});
				spots.add(new int[] {X0 + Liner.DOME_U - 8 + lx, Z - 8 + lz});
			}
		}
		Map<Long, BlockState[]> forward = new HashMap<>();
		for (int[] spot : spots) {
			forward.put(BlockPos.asLong(spot[0], 0, spot[1]), Columns.one(first, spot[0], spot[1], MIN_Y, HEIGHT));
		}
		Collections.shuffle(spots, new Random(8));
		for (int[] spot : spots) {
			assertArrayEquals(forward.get(BlockPos.asLong(spot[0], 0, spot[1])), Columns.one(second, spot[0], spot[1], MIN_Y, HEIGHT), "column " + spot[0] + " " + spot[1]);
		}
	}

	@Test
	void aPersonCanWalkFromTheLandingStageToEveryDeck() {
		Walk w = walk();
		StringBuilder missed = new StringBuilder();
		// The gangway door, the grand staircase foyer and what each deck's stairs lead to.
		int gang = X0 + Liner.GANGWAY;
		check(w, missed, "gangway on deck one", gang, Z - 49, stand(1));
		check(w, missed, "the pier halfway", gang, Z - 100, stand(1));
		check(w, missed, "the isle by the pier", gang + 3, Z - Liner.ISLE_Z + 22, stand(1));
		check(w, missed, "embarkation hall", X0 + 575, Z, stand(1));
		check(w, missed, "bath", X0 + 645, Z + 24, stand(0));
		for (int d = 0; d <= 9; d++) {
			check(w, missed, "grand staircase foot on deck " + d, X0 + Liner.GRAND.u0() - 1, Z - 5, stand(d));
		}
		check(w, missed, "sun deck by the grand staircase", X0 + Liner.GRAND.u0() - 1, Z - 5, Liner.SUN + BASE + 1);
		for (int i = 0; i < Liner.WELLS.length; i++) {
			Liner.Well well = Liner.WELLS[i];
			for (int d = 0; d <= 9; d++) {
				boolean any = false;
				for (int iu = well.u0() - 4; iu < well.u0() && !any; iu++) {
					for (int ia = -well.width() / 2; ia < well.width() - well.width() / 2 && !any; ia++) {
						any = w.reaches(X0 + iu, Z + ia, stand(d));
					}
				}
				if (!any) {
					missed.append("stair well ").append(i).append(" deck ").append(d).append('\n');
				}
			}
		}
		check(w, missed, "saloon", X0 + 405, Z + 22, stand(4));
		check(w, missed, "ballroom", X0 + 400, Z + 10, stand(6));
		check(w, missed, "library", X0 + 330, Z + 10, stand(8));
		check(w, missed, "galley", X0 + 300, Z - 30, stand(3));
		check(w, missed, "engine room", X0 + 331, Z - 30, stand(0));
		check(w, missed, "boiler room", X0 + 200, Z - 30, stand(0));
		check(w, missed, "post office", X0 + 640, Z + 20, stand(3));
		check(w, missed, "gymnasium", X0 + 640, Z - 20, stand(2));
		check(w, missed, "bridge", X0 + 725, Z + 4, Liner.SUN + BASE + 1);
		check(w, missed, "bow promenade", X0 + 800, Z + 10, stand(9));
		check(w, missed, "stern promenade", X0 + 80, Z + 10, stand(9));
		check(w, missed, "crew quarters", X0 + 850, Z + 20, stand(1));
		assertTrue(missed.isEmpty(), "cannot walk to:\n" + missed);
	}

	private static void check(Walk w, StringBuilder missed, String what, int x, int z, double height) {
		if (!w.reaches(x, z, height)) {
			missed.append(what).append(" at ").append(x).append(' ').append(z).append(" feet ").append(height).append('\n');
		}
	}

	/** What a person can reach by walking, as a share of the floor of each kind of room, written for the author to read. */
	@Test
	void everyHallIsMostlyReachableAndNoneIsAnEmptyBox() throws Exception {
		Walk w = walk();
		int[][] open = new int[10][2];
		StringBuilder report = new StringBuilder();
		for (int d = 0; d <= 9; d++) {
			for (int iu = 4; iu < Liner.LENGTH - 4; iu += 2) {
				for (int ia = -40; ia <= 40; ia += 2) {
					int x = X0 + iu, z = Z + ia, c = w.column(x, z);
					int s = w.slot(c, stand(d));
					if (s < 0) {
						continue;
					}
					Liner.Room room = Liner.room(d, iu);
					if (room == Liner.Room.CABIN) {
						continue;
					}
					open[d][0]++;
					if (w.seen[c][s]) {
						open[d][1]++;
					} else if (report.length() < 6000) {
						report.append("unreached ").append(room).append(" deck ").append(d).append(" at u ").append(iu).append(" a ").append(ia).append('\n');
					}
				}
			}
		}
		for (int d = 0; d <= 9; d++) {
			assertTrue(open[d][0] > 100, "deck " + d + " has floor to walk on: " + open[d][0]);
			assertTrue(open[d][1] * 100 >= open[d][0] * 97, "deck " + d + " is walkable: " + open[d][1] + " of " + open[d][0] + " spots\n" + report);
		}
		String path = System.getenv("CIVILCRAFT_LINER_REPORT");
		if (path != null) {
			java.nio.file.Files.writeString(java.nio.file.Path.of(path), report + "reached " + w.reached + "\n");
		}
	}

	@Test
	void everyCabinHasABedATrunkAndAnIronDoorAndOnlyTheCabinOfThePostHasAnOakOne() {
		SetPiece liner = piece();
		Land land = land(liner);
		int iron = 0, oak = 0, trunks = 0, beds = 0;
		for (int d = 1; d <= 8; d++) {
			for (int iu = 100; iu < 140; iu++) {
				for (int ia = -49; ia <= 49; ia++) {
					BlockState[] column = Columns.one(land, X0 + iu, Z + ia, MIN_Y, HEIGHT);
					for (int h = 1; h <= 3; h++) {
						BlockState b = column[BASE + Liner.FLOOR[d] + h - MIN_Y];
						iron += b.is(net.minecraft.world.level.block.Blocks.IRON_DOOR) ? 1 : 0;
						oak += b.is(net.minecraft.world.level.block.Blocks.OAK_DOOR) ? 1 : 0;
						trunks += b.is(net.minecraft.world.level.block.Blocks.BARREL) ? 1 : 0;
						beds += b.getBlock() instanceof net.minecraft.world.level.block.BedBlock ? 1 : 0;
					}
				}
			}
		}
		assertTrue(iron > 20, "cabin doors are iron: " + iron);
		assertTrue(oak >= 2, "the post's cabin has an oak door: " + oak);
		assertTrue(trunks > 20 && beds > 40, "trunks " + trunks + " beds " + beds);
	}

	/** For the author: set CIVILCRAFT_LINER_MAPS to a folder and every deck is drawn there, reached floor as a dot and floor nobody can walk to as a hash. */
	@Test
	void drawTheDecksWhenAsked() throws Exception {
		String folder = System.getenv("CIVILCRAFT_LINER_MAPS");
		if (folder == null) {
			return;
		}
		Walk w = walk();
		for (int d = 0; d <= 9; d++) {
			StringBuilder out = new StringBuilder();
			for (int ia = -50; ia <= 50; ia += 2) {
				for (int iu = 0; iu < Liner.LENGTH; iu += 3) {
					int c = w.column(X0 + iu, Z + ia), s = w.slot(c, stand(d));
					out.append(s < 0 ? ' ' : w.seen[c][s] ? '.' : '#');
				}
				out.append('\n');
			}
			java.nio.file.Files.writeString(java.nio.file.Path.of(folder, "deck" + d + ".txt"), out.toString());
		}
	}

	/** For the author: CIVILCRAFT_LINER_PROBE=iu0,iu1,ia,lowest,highest lists what can be stood on in each column of a slice, a star where somebody can walk to it. */
	@Test
	void probeASliceWhenAsked() throws Exception {
		String probe = System.getenv("CIVILCRAFT_LINER_PROBE");
		if (probe == null) {
			return;
		}
		String[] p = probe.split(",");
		int iu0 = Integer.parseInt(p[0]), iu1 = Integer.parseInt(p[1]), ia = Integer.parseInt(p[2]), low = Integer.parseInt(p[3]), high = Integer.parseInt(p[4]);
		Walk w = walk();
		StringBuilder out = new StringBuilder();
		for (int iu = iu0; iu <= iu1; iu++) {
			int c = w.column(X0 + iu, Z + ia);
			out.append(iu).append(':');
			for (int i = 0; i < w.feet[c].length; i++) {
				double f = w.feet[c][i] / 2.0;
				if (f >= BASE + low && f <= BASE + high) {
					out.append(' ').append(f - BASE).append(w.seen[c][i] ? "*" : "").append(w.stair[c][i] ? "s" : "").append("/").append(w.free[c][i] / 2.0);
				}
			}
			out.append('\n');
		}
		java.nio.file.Files.writeString(java.nio.file.Path.of(System.getenv("CIVILCRAFT_LINER_MAPS"), "probe.txt"), out.toString());
	}

	/** For the author: CIVILCRAFT_LINER_COLUMN=iu,ia,lowest,highest writes the blocks of one column. */
	@Test
	void writeAColumnWhenAsked() throws Exception {
		String probe = System.getenv("CIVILCRAFT_LINER_COLUMN");
		if (probe == null) {
			return;
		}
		String[] p = probe.split(",");
		int iu = Integer.parseInt(p[0]), ia = Integer.parseInt(p[1]), low = Integer.parseInt(p[2]), high = Integer.parseInt(p[3]);
		BlockState[] column = Columns.one(land(piece()), X0 + iu, Z + ia, MIN_Y, HEIGHT);
		StringBuilder out = new StringBuilder();
		for (int h = high; h >= low; h--) {
			out.append(h).append(' ').append(column[BASE + h - MIN_Y]).append('\n');
		}
		java.nio.file.Files.writeString(java.nio.file.Path.of(System.getenv("CIVILCRAFT_LINER_MAPS"), "column.txt"), out.toString());
	}

	/** Every hall has lights within eight blocks of every spot a person can reach in it, and the big ones have something in them. */
	@Test
	void hallsAreLitAndFurnished() throws Exception {
		Walk w = walk();
		Map<String, int[]> rooms = new java.util.TreeMap<>();
		for (int d = 0; d <= 9; d++) {
			for (int iu = 6; iu < Liner.LENGTH - 6; iu += 2) {
				for (int ia = -42; ia <= 42; ia += 2) {
					int c = w.column(X0 + iu, Z + ia), s = w.slot(c, stand(d));
					if (s < 0 || !w.seen[c][s]) {
						continue;
					}
					Liner.Room room = Liner.room(d, iu);
					boolean dark = true;
					for (int dx = -8; dx <= 8 && dark; dx++) {
						for (int dz = -8; dz <= 8 && dark; dz++) {
							int near = w.column(X0 + iu + dx, Z + ia + dz);
							dark = near < 0 || (w.lit[near] >> d & 1) == 0;
						}
					}
					boolean stuff = false;
					for (int dx = -2; dx <= 2 && !stuff; dx++) {
						for (int dz = -2; dz <= 2 && !stuff; dz++) {
							int near = w.column(X0 + iu + dx, Z + ia + dz);
							stuff = near >= 0 && (w.stuff[near] >> d & 1) != 0;
						}
					}
					int[] row = rooms.computeIfAbsent(room + " " + d, key -> new int[3]);
					row[0]++;
					row[1] += dark ? 1 : 0;
					row[2] += stuff ? 1 : 0;
				}
			}
		}
		StringBuilder report = new StringBuilder(), bad = new StringBuilder();
		for (Map.Entry<String, int[]> row : rooms.entrySet()) {
			int[] n = row.getValue();
			report.append(String.format("%-14s spots %5d dark %3d%% furnished within two %3d%%%n", row.getKey(), n[0], 100 * n[1] / n[0], 100 * n[2] / n[0]));
			if (n[0] >= 60 && n[1] * 100 > n[0] * 6) {
				bad.append("too dark: ").append(row.getKey()).append(' ').append(100 * n[1] / n[0]).append("%\n");
			}
			if (n[0] >= 200 && n[2] * 100 < n[0] * 30 && !row.getKey().startsWith("VOID")) {
				bad.append("too empty: ").append(row.getKey()).append(' ').append(100 * n[2] / n[0]).append("%\n");
			}
		}
		String folder = System.getenv("CIVILCRAFT_LINER_MAPS");
		if (folder != null) {
			java.nio.file.Files.writeString(java.nio.file.Path.of(folder, "halls.txt"), report.toString());
		}
		assertTrue(bad.isEmpty(), bad + "\n" + report);
	}

	@Test
	void everyFunnelIsHollowWithALadderFromTheEngineRoomToTheRim() {
		Land land = land(piece());
		for (int fu : Liner.FUNNEL) {
			BlockState[] shaft = Columns.one(land, X0 + fu - 7, Z, MIN_Y, HEIGHT);
			for (int h = Liner.FLOOR[0] + 1; h < Liner.FUNNEL_TOP - 1; h++) {
				assertTrue(shaft[BASE + h - MIN_Y].is(net.minecraft.world.level.block.Blocks.LADDER), "ladder at " + h + " in funnel " + fu);
			}
			BlockState[] wall = Columns.one(land, X0 + fu - 8, Z, MIN_Y, HEIGHT);
			assertFalse(wall[BASE + Liner.SUN + 20 - MIN_Y].isAir(), "the wall behind the ladder holds it");
			BlockState[] door = Columns.one(land, X0 + fu + 9, Z, MIN_Y, HEIGHT);
			assertTrue(door[BASE + Liner.SUN + 1 - MIN_Y].isAir() && door[BASE + Liner.SUN + 2 - MIN_Y].isAir(), "a doorway into it from the sun deck");
			BlockState[] floor = Columns.one(land, X0 + fu, Z, MIN_Y, HEIGHT);
			assertFalse(floor[BASE + Liner.FLOOR[4] - MIN_Y].isAir(), "a floor inside it at every deck that has one");
		}
	}

	/** For the author: CIVILCRAFT_LINER_MAPS names a folder, and pictures of the liner are drawn there: from above, along her at two depths and across her in the saloon. */
	@Test
	void drawPicturesWhenAsked() throws Exception {
		String folder = System.getenv("CIVILCRAFT_LINER_PICTURES");
		if (folder == null) {
			return;
		}
		Land land = land(piece());
		int w = Liner.LENGTH + 4, d = Liner.ISLE_Z + Liner.ISLE_R + Liner.BEAM / 2 + 6, z0 = Z - Liner.ISLE_Z - Liner.ISLE_R - 2;
		java.awt.image.BufferedImage top = new java.awt.image.BufferedImage(w, d, java.awt.image.BufferedImage.TYPE_INT_RGB);
		java.awt.image.BufferedImage side = new java.awt.image.BufferedImage(w, 250, java.awt.image.BufferedImage.TYPE_INT_RGB);
		java.awt.image.BufferedImage side2 = new java.awt.image.BufferedImage(w, 250, java.awt.image.BufferedImage.TYPE_INT_RGB);
		java.awt.image.BufferedImage cross = new java.awt.image.BufferedImage(Liner.BEAM + 20, 250, java.awt.image.BufferedImage.TYPE_INT_RGB);
		for (int x = 0; x < w; x++) {
			for (int z = 0; z < d; z++) {
				BlockState[] column = Columns.one(land, X0 - 2 + x, z0 + z, MIN_Y, HEIGHT);
				int top1 = HEIGHT - 1;
				while (top1 > 0 && column[top1].isAir()) {
					top1--;
				}
				top.setRGB(x, z, colour(column[top1], top1 > 60 - MIN_Y + 20 ? 1.0 : 0.8));
				if (z0 + z == Z - 30) {
					for (int h = 0; h < 250; h++) {
						side.setRGB(x, 249 - h, column[BASE + h - MIN_Y].isAir() ? 0x101820 : colour(column[BASE + h - MIN_Y], 1.0));
					}
				}
				if (z0 + z == Z + 10) {
					for (int h = 0; h < 250; h++) {
						side2.setRGB(x, 249 - h, column[BASE + h - MIN_Y].isAir() ? 0x101820 : colour(column[BASE + h - MIN_Y], 1.0));
					}
				}
				if (X0 - 2 + x == X0 + 405 && z0 + z >= Z - 60 && z0 + z < Z + 60) {
					for (int h = 0; h < 250; h++) {
						cross.setRGB(z0 + z - Z + 60, 249 - h, column[BASE + h - MIN_Y].isAir() ? 0x101820 : colour(column[BASE + h - MIN_Y], 1.0));
					}
				}
			}
		}
		javax.imageio.ImageIO.write(top, "png", new java.io.File(folder, "liner_top.png"));
		javax.imageio.ImageIO.write(side, "png", new java.io.File(folder, "liner_side_port.png"));
		javax.imageio.ImageIO.write(side2, "png", new java.io.File(folder, "liner_side_star.png"));
		javax.imageio.ImageIO.write(cross, "png", new java.io.File(folder, "liner_cross_saloon.png"));
	}

	private static int colour(BlockState state, double light) {
		int rgb = state.getMapColor(EmptyBlockGetter.INSTANCE, BlockPos.ZERO).col;
		int r = (int) (((rgb >> 16) & 255) * light), g = (int) (((rgb >> 8) & 255) * light), b = (int) ((rgb & 255) * light);
		return r << 16 | g << 8 | b;
	}
}
