package com.civilcraft.world.copies.piece;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.TestItems;
import com.civilcraft.items.content.ItemContent;
import com.civilcraft.world.copies.Archers;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Columns;
import com.civilcraft.world.copies.land.Land;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Half;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/**
 * The first pit of E11: its size and how many kneel in it, that it comes out the same in any order, that the heads are where
 * {@link ClayArmy.Pit#heads} says and that all of it can be walked: the stair, the lanes, the tops of the walls, the ledges, the arches,
 * the trial trenches and the gate at the far end.
 */
class ClayArmyTest {
	static final int BASE = 60;
	static final int MIN_Y = -64;
	static final int HEIGHT = 384;
	static final long SEED = 4242;

	/** The corners the crew left are drawn with this copy's own blocks, and one that is asked for before those exist is never asked for again. */
	@BeforeAll
	static void boot() {
		TestItems.bootstrap();
		TestItems.reset();
		ItemContent.registerAll();
	}

	@AfterAll
	static void clear() {
		TestItems.reset();
	}

	static ClayArmy.Pit pit() {
		return new ClayArmy.Pit(SEED, 0, 0, BASE, new ClayArmy.Palette(Blk.of("end_stone"), Blk.of("terracotta"), Blk.of("packed_mud"), Blk.of("clay"), Blk.of("mud_bricks")));
	}

	static Land land(SetPiece piece) {
		return new Land(1) {
			private final BlockState stone = Blk.of("sandstone"), grass = Blk.of("grass_block");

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
				c.fill(c.minY, BASE - 1, stone);
				c.set(BASE, grass);
			}

			@Override
			public List<SetPiece> pieces() {
				return List.of(piece);
			}
		};
	}

	@Test
	void thePitIsAsBigAsTheDesignAndHoldsTensOfThousands() {
		ClayArmy.Pit pit = pit();
		SetPiece piece = ClayArmy.pit(pit);
		Box box = piece.bounds();
		assertTrue(box.sizeZ() >= 3000 && box.sizeX() >= 400, box.sizeX() + " by " + box.sizeZ());
		assertTrue(box.minY() > MIN_Y && box.maxY() < MIN_Y + HEIGHT);
		assertEquals(11, ClayArmy.CORRIDORS);
		assertEquals(400, ClayArmy.WALL + ClayArmy.CORRIDORS * ClayArmy.PERIOD);
		for (String zone : List.of("subject", "arrival", "far")) {
			BlockPos at = piece.zone(zone);
			assertNotNull(at, zone);
			assertTrue(box.covers(at.getX(), at.getZ()), zone);
		}
		assertEquals(new BlockPos(0, BASE + 1, 0), piece.zone("arrival"));
		int whole = 0, buried = 0, headless = 0, felt = 0, still = 0;
		for (int corridor = -ClayArmy.BURIED; corridor < ClayArmy.CORRIDORS; corridor++) {
			for (int file = 0; file < ClayArmy.FILES; file++) {
				for (int rank = 0; rank < ClayArmy.LENGTH / ClayArmy.STEP; rank++) {
					switch (pit.figure(corridor, file, rank)) {
						case WHOLE -> {
							whole++;
							buried += corridor < 0 ? 1 : 0;
							still += pit.still(rank * ClayArmy.STEP + 4, ClayArmy.WALL + corridor * ClayArmy.PERIOD + file * ClayArmy.STEP + 4) ? 1 : 0;
						}
						case HEADLESS -> headless++;
						case FELT -> felt++;
						default -> {
						}
					}
				}
			}
		}
		System.out.println("figures " + whole + " of them buried " + buried + ", headless " + headless + ", only felt " + felt + ", still " + still);
		assertTrue(whole > 18000, "tens of thousands: " + whole);
		assertTrue(whole / still > 180 && whole / still < 360, "one in a few hundred does not turn: " + whole / still);
	}

	@Test
	void everyColumnIsTheSameWhicheverChunkAsksForItFirst() {
		Land one = land(ClayArmy.pit(pit())), other = land(ClayArmy.pit(pit()));
		Random random = new Random(5);
		List<int[]> spots = new ArrayList<>();
		for (int i = 0; i < 1500; i++) {
			spots.add(new int[] {random.nextInt(640) - 380, 40 - random.nextInt(3160)});
		}
		Map<Long, BlockState[]> forward = new HashMap<>();
		for (int[] spot : spots) {
			forward.put(BlockPos.asLong(spot[0], 0, spot[1]), Columns.one(one, spot[0], spot[1], MIN_Y, HEIGHT));
		}
		Collections.shuffle(spots, new Random(9));
		for (int[] spot : spots) {
			assertArrayEquals(forward.get(BlockPos.asLong(spot[0], 0, spot[1])), Columns.one(other, spot[0], spot[1], MIN_Y, HEIGHT), "column " + spot[0] + " " + spot[1]);
		}
	}

	/** The heads a client turns are worked out and not looked for, so what is worked out has to be what stands there. */
	@Test
	void theHeadsAreWhereTheyAreSaidToBe() {
		ClayArmy.Pit pit = pit();
		Land land = land(ClayArmy.pit(pit));
		for (int[] middle : new int[][] {{0, -60}, {-150, -600}, {-300, -340}, {90, -2900}}) {
			Set<BlockPos> said = new HashSet<>(), seen = new HashSet<>();
			pit.heads(middle[0], middle[1], 48, said::add);
			for (int x = middle[0] - 48; x <= middle[0] + 48; x++) {
				for (int z = middle[1] - 48; z <= middle[1] + 48; z++) {
					BlockState[] column = Columns.one(land, x, z, MIN_Y, HEIGHT);
					for (int y = 0; y < HEIGHT; y++) {
						if (Archers.isHead(column[y])) {
							BlockPos head = new BlockPos(x, y + MIN_Y, z);
							seen.add(head);
							assertTrue(said.contains(head) || Math.abs(x - middle[0]) > 42 || Math.abs(z - middle[1]) > 42, "nobody said there is a head at " + head);
						}
					}
				}
			}
			for (BlockPos head : said) {
				assertTrue(seen.contains(head) || Math.abs(head.getX() - middle[0]) > 42 || Math.abs(head.getZ() - middle[1]) > 42, "no head at " + head);
			}
			assertTrue(said.size() > 60, middle[0] + " " + middle[1] + ": " + said.size());
		}
	}

	/** Nobody hangs in the air and nobody is walled in: under every figure there is ground. */
	@Test
	void everyFigureKneelsOnSomething() {
		Land land = land(ClayArmy.pit(pit()));
		for (int z = -2990; z < 0; z += 7) {
			for (int x = -290; x < 130; x += 3) {
				BlockState[] column = Columns.one(land, x, z, MIN_Y, HEIGHT);
				for (int y = 1; y < HEIGHT; y++) {
					if (Archers.is(column[y]) && column[y].equals(Archers.cell(0, 1, 0, ClayArmy.FACING))) {
						assertFalse(column[y - 2].isAir(), "nothing under him at " + x + " " + (y + MIN_Y) + " " + z);
						assertTrue(Archers.isHead(column[y + 4]) || column[y + 4].isAir(), "his head at " + x + " " + z);
					}
				}
			}
		}
	}

	// walking

	static final class Voxels {
		final int x0, x1, z0, z1, y0, y1, sx, sz, sy;
		final BlockState[] states;

		Voxels(Land land, int x0, int x1, int z0, int z1, int y0, int y1) {
			this.x0 = x0;
			this.x1 = x1;
			this.z0 = z0;
			this.z1 = z1;
			this.y0 = y0;
			this.y1 = y1;
			sx = x1 - x0 + 1;
			sz = z1 - z0 + 1;
			sy = y1 - y0 + 1;
			states = new BlockState[sx * sz * sy];
			for (int x = x0; x <= x1; x++) {
				for (int z = z0; z <= z1; z++) {
					BlockState[] column = Columns.one(land, x, z, MIN_Y, HEIGHT);
					for (int y = y0; y <= y1; y++) {
						states[index(x, y, z)] = column[y - MIN_Y];
					}
				}
			}
		}

		int index(int x, int y, int z) {
			return ((x - x0) * sz + (z - z0)) * sy + (y - y0);
		}

		boolean in(int x, int y, int z) {
			return x >= x0 && x <= x1 && z >= z0 && z <= z1 && y >= y0 && y <= y1;
		}

		BlockState at(int x, int y, int z) {
			return in(x, y, z) ? states[index(x, y, z)] : Blocks.AIR.defaultBlockState();
		}
	}

	private static final Map<BlockState, boolean[]> KINDS = new IdentityHashMap<>();

	/** Whether a block can be stood in, and whether it can be stood on with a step of a block or less. */
	static boolean[] kind(BlockState state) {
		return KINDS.computeIfAbsent(state, s -> {
			if (s.getBlock() instanceof net.minecraft.world.level.block.DoorBlock) {
				return new boolean[] {true, false};
			}
			boolean fluid = !s.getFluidState().isEmpty();
			var shape = s.getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO);
			double top = shape.isEmpty() ? 0 : shape.max(net.minecraft.core.Direction.Axis.Y);
			return new boolean[] {!fluid && (shape.isEmpty() || top < 0.2), !fluid && top >= 0.4 && top <= 1.0};
		});
	}

	static boolean free(Voxels v, int x, int y, int z) {
		return kind(v.at(x, y, z))[0];
	}

	static boolean stand(Voxels v, int x, int y, int z) {
		return free(v, x, y, z) && free(v, x, y + 1, z) && kind(v.at(x, y - 1, z))[1] && !Archers.is(v.at(x, y - 1, z));
	}

	static boolean[] reach(Voxels v, int sx, int sy, int sz) {
		boolean[] seen = new boolean[v.states.length];
		ArrayDeque<int[]> queue = new ArrayDeque<>();
		queue.add(new int[] {sx, sy, sz});
		seen[v.index(sx, sy, sz)] = true;
		int[][] steps = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
		while (!queue.isEmpty()) {
			int[] at = queue.poll();
			for (int[] s : steps) {
				int nx = at[0] + s[0], nz = at[2] + s[1];
				for (int dy : new int[] {0, 1, -1, -2, -3}) {
					int ny = at[1] + dy;
					if (!v.in(nx, ny, nz) || !stand(v, nx, ny, nz)) {
						continue;
					}
					if (dy == 1 && !free(v, at[0], at[1] + 2, at[2])) {
						continue;
					}
					if (dy < 0 && !(free(v, nx, at[1], nz) && free(v, nx, at[1] + 1, nz))) {
						continue;
					}
					int i = v.index(nx, ny, nz);
					if (!seen[i]) {
						seen[i] = true;
						queue.add(new int[] {nx, ny, nz});
					}
					break;
				}
			}
		}
		return seen;
	}

	static boolean near(Voxels v, boolean[] seen, BlockPos at, int radius) {
		for (int dx = -radius; dx <= radius; dx++) {
			for (int dz = -radius; dz <= radius; dz++) {
				for (int dy = -1; dy <= 1; dy++) {
					if (v.in(at.getX() + dx, at.getY() + dy, at.getZ() + dz) && seen[v.index(at.getX() + dx, at.getY() + dy, at.getZ() + dz)]) {
						return true;
					}
				}
			}
		}
		return false;
	}

	/** Whether everywhere somebody could walk down into can be walked out of again. */
	static void noTraps(Voxels v, boolean[] seen, BlockPos start, String where) {
		// Walk back: from every place reached, the start has to be reachable. Going the other way over the same steps answers it at once.
		boolean[] home = new boolean[seen.length];
		ArrayDeque<int[]> queue = new ArrayDeque<>();
		queue.add(new int[] {start.getX(), start.getY(), start.getZ()});
		home[v.index(start.getX(), start.getY(), start.getZ())] = true;
		int[][] steps = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
		while (!queue.isEmpty()) {
			int[] at = queue.poll();
			for (int[] s : steps) {
				for (int dy = -1; dy <= 3; dy++) {
					int px = at[0] + s[0], py = at[1] + dy, pz = at[2] + s[1];
					if (!v.in(px, py, pz) || !seen[v.index(px, py, pz)] || home[v.index(px, py, pz)]) {
						continue;
					}
					boolean step = dy == -1 ? free(v, px, py + 2, pz) : dy == 0 || free(v, at[0], py, at[2]) && free(v, at[0], py + 1, at[2]);
					if (step) {
						home[v.index(px, py, pz)] = true;
						queue.add(new int[] {px, py, pz});
					}
				}
			}
		}
		int lost = 0;
		String first = "";
		for (int x = v.x0; x <= v.x1; x++) {
			for (int z = v.z0; z <= v.z1; z++) {
				for (int y = v.y0; y <= v.y1; y++) {
					int i = v.index(x, y, z);
					if (seen[i] && !home[i]) {
						lost++;
						if (first.isEmpty()) {
							first = x + " " + y + " " + z;
						}
					}
				}
			}
		}
		assertEquals(0, lost, where + ": places with no way back, the first at " + first);
	}

	/** Whether every stair ends level with what it climbs to, so nobody has to hop off the top of it. The beams that lie about do not count. */
	static void stairsEndLevel(Voxels v, boolean[] seen, String where) {
		int hops = 0;
		String first = "";
		for (int x = v.x0; x <= v.x1; x++) {
			for (int z = v.z0; z <= v.z1; z++) {
				for (int y = v.y0 + 1; y < v.y1; y++) {
					if (!seen[v.index(x, y, z)] || !(v.at(x, y - 1, z).getBlock() instanceof StairBlock) || v.at(x, y - 1, z).getValue(StairBlock.HALF) == Half.TOP) {
						continue;
					}
					Direction up = v.at(x, y - 1, z).getValue(StairBlock.FACING);
					int nx = x + up.getStepX(), nz = z + up.getStepZ();
					if (v.in(nx, y + 1, nz) && seen[v.index(nx, y + 1, nz)] && !(v.at(nx, y, nz).getBlock() instanceof StairBlock || v.at(nx, y, nz).getBlock() instanceof RotatedPillarBlock)) {
						hops++;
						if (first.isEmpty()) {
							first = x + " " + y + " " + z;
						}
					}
				}
			}
		}
		assertEquals(0, hops, where + ": stairs that end a hop too low, the first at " + first);
	}

	@Test
	void theFrontOfThePitCanBeWalkedFromTheDoorway() {
		ClayArmy.Pit pit = pit();
		SetPiece piece = ClayArmy.pit(pit);
		Land land = land(piece);
		Voxels v = new Voxels(land, pit.west - 124, pit.west + ClayArmy.WIDTH + 12, pit.south - 760, pit.south + 20, BASE - ClayArmy.DEPTH - 3, BASE + 14);
		BlockPos arrival = piece.zone("arrival");
		assertTrue(stand(v, arrival.getX(), arrival.getY(), arrival.getZ()));
		boolean[] seen = reach(v, arrival.getX(), arrival.getY(), arrival.getZ());
		assertTrue(near(v, seen, piece.zone("subject"), 0), "the small one on his square of felt");
		for (int rank = 0; rank < ClayArmy.SLOPE; rank++) {
			for (int across : new int[] {40, 201, 360}) {
				assertTrue(near(v, seen, pit.at(rank * ClayArmy.STEP + 1, across, ClayArmy.step(rank) + 1), 1), "among rank " + rank + " on the slope, " + across + " blocks across");
			}
		}
		for (int corridor = 0; corridor < ClayArmy.CORRIDORS; corridor++) {
			int lane = ClayArmy.WALL + corridor * ClayArmy.PERIOD + ClayArmy.LANE / 2;
			for (int u : new int[] {156, 200, 300, 420, 545, 600}) {
				assertTrue(near(v, seen, pit.at(u, lane, 1), 2), "the lane of corridor " + corridor + " at " + u);
			}
			if (corridor > 0) {
				assertTrue(near(v, seen, pit.at(240, corridor * ClayArmy.PERIOD + 2, ClayArmy.RIDGE + 1), 1), "the top of the wall west of corridor " + corridor);
				assertTrue(near(v, seen, pit.at(580, corridor * ClayArmy.PERIOD + 2, ClayArmy.RIDGE + 1), 1), "and on over the crossing");
			}
		}
		assertTrue(near(v, seen, pit.at(260, 1, ClayArmy.LEDGE + 1), 1), "the ledge on the west side");
		assertTrue(near(v, seen, pit.at(260, 398, ClayArmy.LEDGE + 1), 1), "the ledge on the east side");
		assertTrue(near(v, seen, pit.at(350, -1, ClayArmy.DEPTH + 1), 2), "up the stair in the side to the rim");
		assertTrue(near(v, seen, pit.at(350, -2 * ClayArmy.PERIOD + ClayArmy.WALL + 16, 6), 2), "down a trial trench to the ranks nobody dug out");
		noTraps(v, seen, arrival, "the front");
		stairsEndLevel(v, seen, "the front");
	}

	@Test
	void theFarEndHasAGateToWhereTheOtherOneStands() {
		ClayArmy.Pit pit = pit();
		SetPiece piece = ClayArmy.pit(pit);
		Voxels v = new Voxels(land(piece), pit.west - 4, pit.west + ClayArmy.WIDTH + 3, pit.south - ClayArmy.LENGTH - 6, pit.south - 2700, BASE - ClayArmy.DEPTH - 3, BASE + 14);
		BlockPos far = piece.zone("far");
		assertTrue(stand(v, far.getX(), far.getY(), far.getZ()), "the square before the gate");
		boolean[] seen = reach(v, far.getX(), far.getY(), far.getZ());
		assertTrue(near(v, seen, pit.at(ClayArmy.LENGTH + 4, ClayArmy.MIDDLE, 1), 0), "through the gate");
		for (int corridor = 0; corridor < ClayArmy.CORRIDORS; corridor++) {
			assertTrue(near(v, seen, pit.at(2800, ClayArmy.WALL + corridor * ClayArmy.PERIOD + ClayArmy.LANE / 2, 1), 2), "the lane of corridor " + corridor);
		}
		assertTrue(near(v, seen, pit.at(2990, 30, ClayArmy.LEDGE + 1), 12) || near(v, seen, pit.at(2998, 30, ClayArmy.LEDGE + 1), 1), "the ledge along the end");
		stairsEndLevel(v, seen, "the far end");
	}
}
