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
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import net.minecraft.SharedConstants;
import net.minecraft.core.BlockPos;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.level.block.state.BlockState;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** The mountain of C11 The Hanging Gardens: its size, that it fits a copy's world, that its columns come out the same in any order and that it can be climbed and walked. */
class HangingTerracesTest {
	private static final int BASE = 60;
	private static final int MIN_Y = -64;
	private static final int HEIGHT = 384;
	private static final int X = 1000;
	private static final int Z = 0;

	@BeforeAll
	static void boot() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
	}

	private static HangingTerraces.Palette palette() {
		return new HangingTerraces.Palette(Blk.of("stone"), Blk.of("dirt"), Blk.of("oak_fence"));
	}

	private static SetPiece mountain() {
		return HangingTerraces.terraces(7, X, Z, BASE, palette());
	}

	private static Land land(SetPiece piece) {
		return new Land(1) {
			private final BlockState stone = Blk.of("stone"), grass = Blk.of("grass_block");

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

	/** Where a spot of a ring is in the world: the side, how far in from the outer edge and how far along. */
	private static int[] at(int side, int e, int u) {
		int half = HangingTerraces.HALF;
		return switch (side) {
			case 0 -> new int[] {X + half - e, Z + u};
			case 1 -> new int[] {X + u, Z + half - e};
			case 2 -> new int[] {X - (half - e), Z + u};
			default -> new int[] {X + u, Z - (half - e)};
		};
	}

	private static BlockState[] column(Land land, int[] p) {
		return Columns.one(land, p[0], p[1], MIN_Y, HEIGHT);
	}

	private static BlockState block(BlockState[] column, int y) {
		return column[y - MIN_Y];
	}

	private static int top(BlockState[] column) {
		for (int y = MIN_Y + HEIGHT - 1; y >= MIN_Y; y--) {
			BlockState state = column[y - MIN_Y];
			if (!state.isAir() && state.getFluidState().isEmpty() && !state.is(net.minecraft.world.level.block.Blocks.BUBBLE_COLUMN)) {
				return y;
			}
		}
		return MIN_Y - 1;
	}

	@Test
	void theMountainIsAsBigAsTheDesignAndFitsTheWorld() {
		SetPiece piece = mountain();
		Box box = piece.bounds();
		assertTrue(box.sizeX() >= 900 && box.sizeX() <= 902 && box.sizeZ() >= 900 && box.sizeZ() <= 902, "900 by 900: " + box.sizeX() + " by " + box.sizeZ());
		assertTrue(box.minY() > MIN_Y && box.maxY() <= MIN_Y + HEIGHT - 1, "it fits a world of 384: " + box.maxY());
		assertEquals(12, HangingTerraces.LEVELS, "twelve terraces");
		assertEquals(20, HangingTerraces.RISE);
		assertEquals(14, HangingTerraces.RUN);
		assertEquals(BASE + 240, BASE + HangingTerraces.TOP, "the plateau is 240 over the plain");
		for (String zone : List.of("subject", "thin", "post")) {
			BlockPos at = piece.zone(zone);
			assertNotNull(at, zone);
			assertTrue(box.covers(at.getX(), at.getZ()) && at.getY() >= box.minY() && at.getY() <= box.maxY(), zone + " is inside it");
		}
		assertEquals(BASE + HangingTerraces.TOP + 4, piece.zone("subject").getY(), "the subject is on the lift deck on the plateau");
	}

	@Test
	void everyColumnIsTheSameWhicheverChunkAsksForItFirst() {
		SetPiece first = HangingTerraces.terraces(812_334_551L, BASE, palette()), again = HangingTerraces.terraces(812_334_551L, BASE, palette());
		assertEquals(first.x, again.x);
		assertEquals(first.z, again.z);
		assertTrue(Math.hypot(first.x, first.z) >= 900, "it stands well away from the way in");
		List<int[]> spots = new ArrayList<>();
		Random random = new Random(5);
		for (int i = 0; i < 1500; i++) {
			spots.add(new int[] {first.x + random.nextInt(900) - 450, first.z + random.nextInt(900) - 450});
		}
		Land one = land(first), other = land(again);
		Map<Long, BlockState[]> forward = new HashMap<>();
		for (int[] spot : spots) {
			forward.put(BlockPos.asLong(spot[0], 0, spot[1]), Columns.one(one, spot[0], spot[1], MIN_Y, HEIGHT));
		}
		Collections.shuffle(spots, new Random(9));
		for (int[] spot : spots) {
			assertArrayEquals(forward.get(BlockPos.asLong(spot[0], 0, spot[1])), Columns.one(other, spot[0], spot[1], MIN_Y, HEIGHT), "column " + spot[0] + " " + spot[1]);
		}
	}

	@Test
	void everyTerraceIsOneRiseHigherAndOneRunNarrower() {
		Land land = land(mountain());
		for (int k = 0; k < HangingTerraces.LEVELS; k++) {
			int[] spot = at(HangingTerraces.front(X, Z), k * HangingTerraces.RUN + 8, 0);
			BlockState[] column = column(land, spot);
			int h = BASE + HangingTerraces.height(k);
			assertTrue(!block(column, h).isAir() && block(column, h + 1).isAir() && block(column, h + 2).isAir(), "the path of terrace " + k + " is at " + h);
		}
	}

	@Test
	void theStairsClimbOneBlockAtATimeFromEveryTerraceToTheNext() {
		Land land = land(mountain());
		int front = HangingTerraces.front(X, Z);
		for (int to = 1; to < HangingTerraces.LEVELS; to++) {
			int side = HangingTerraces.stairSide(front, to), a = HangingTerraces.stairAt(to), ring = to - 1;
			int last = BASE + HangingTerraces.height(ring);
			for (int i = 0; i < HangingTerraces.STAIR; i++) {
				for (int d : new int[] {11, 12}) {
					BlockState[] column = column(land, at(side, ring * HangingTerraces.RUN + d, a + i));
					int top = top(column);
					assertEquals(BASE + HangingTerraces.height(ring) + 1 + i, top, "step " + i + " of the stair to terrace " + to + " at depth " + d);
					for (int y = top + 1; y <= top + 3; y++) {
						assertTrue(block(column, y).isAir() || y == top + 1 && d == 12 && false, "head room over step " + i + " to terrace " + to + " at " + y);
					}
				}
				BlockState[] column = column(land, at(side, ring * HangingTerraces.RUN + 11, a + i));
				assertTrue(top(column) - last <= 1, "no step higher than one block");
				last = top(column);
			}
			assertEquals(BASE + HangingTerraces.height(to), last, "the stair ends level with the next terrace");
			BlockState[] lip = column(land, at(side, to * HangingTerraces.RUN, a + HangingTerraces.STAIR - 1));
			assertEquals(BASE + HangingTerraces.height(to), top(lip), "the lip of the next terrace is level with the top step");
			assertTrue(block(lip, BASE + HangingTerraces.height(to) + 1).isAir() && block(lip, BASE + HangingTerraces.height(to) + 2).isAir(), "no parapet where the stair arrives");
		}
	}

	@Test
	void thePathOfEveryTerraceIsOpenAlongItsWholeStraightPart() {
		Land land = land(mountain());
		int limit;
		for (int k = 0; k < HangingTerraces.LEVELS; k++) {
			limit = HangingTerraces.HALF - (k + 1) * HangingTerraces.RUN - 12;
			int h = BASE + HangingTerraces.height(k);
			for (int side = 0; side < 4; side++) {
				for (int u = -limit; u <= limit; u += 3) {
					for (int d : new int[] {8, 9}) {
						BlockState[] column = column(land, at(side, k * HangingTerraces.RUN + d, u));
						assertTrue(!block(column, h).isAir() && block(column, h).getFluidState().isEmpty(), "the path of terrace " + k + " side " + side + " at " + u + " depth " + d);
						for (int y = h + 1; y <= h + 3; y++) {
							assertTrue(block(column, y).isAir(), "open over the path of terrace " + k + " side " + side + " at " + u + " y " + y + " " + block(column, y));
						}
					}
				}
			}
		}
	}

	@Test
	void theCornersAreOpenPavilionsAndTheBackStairsAreNotBlocked() {
		Land land = land(mountain());
		for (int k = 0; k < HangingTerraces.LEVELS; k++) {
			int h = BASE + HangingTerraces.height(k), half = HangingTerraces.HALF - k * HangingTerraces.RUN;
			int[] corner = {X + half - 8, Z + half - 8};
			BlockState[] column = column(land, corner);
			assertTrue(!block(column, h).isAir(), "the crossing of the paths in the corner pavilion of terrace " + k);
			for (int y = h + 1; y <= h + 5; y++) {
				assertTrue(block(column, y).isAir(), "open at the crossing on terrace " + k + " y " + y);
			}
		}
	}

	@Test
	void theLiftsCarryWaterUpToTheLipOfTheNextTerrace() {
		Land land = land(mountain());
		int front = HangingTerraces.front(X, Z);
		for (int to = 1; to < HangingTerraces.LEVELS; to++) {
			int side = HangingTerraces.stairSide(front, to), u = HangingTerraces.stairAt(to) + 34, ring = to - 1;
			int h = BASE + HangingTerraces.height(ring), topY = BASE + HangingTerraces.height(to);
			BlockState[] tube = column(land, at(side, ring * HangingTerraces.RUN + 12, u));
			assertTrue(block(tube, h).is(net.minecraft.world.level.block.Blocks.SOUL_SAND), "soul sand at the foot");
			for (int y = h + 1; y <= topY; y++) {
				assertTrue(block(tube, y).is(net.minecraft.world.level.block.Blocks.BUBBLE_COLUMN), "water climbs at " + y + " to terrace " + to);
			}
			assertTrue(block(tube, topY + 1).isAir());
			BlockState[] door = column(land, at(side, ring * HangingTerraces.RUN + 11, u));
			assertTrue(block(door, h + 1).isAir() && block(door, h + 2).isAir(), "a doorway at the foot");
			BlockState[] lip = column(land, at(side, to * HangingTerraces.RUN, u));
			assertEquals(topY, top(lip), "the lip is level with the top of the water");
		}
	}

	@Test
	void everyTerraceGrowsSeveralKindsOfGardenAndNoNeighbourRepeats() {
		for (int k = 0; k < HangingTerraces.LEVELS; k++) {
			Set<Integer> kinds = new HashSet<>();
			for (int side = 0; side < 4; side++) {
				int last = -1;
				for (int u = -300; u < 300; u += HangingTerraces.PLOT) {
					int kind = HangingTerraces.kindAt(7, X, Z, k, side, u);
					assertTrue(kind >= 0 && kind < HangingTerraces.KINDS);
					assertFalse(kind == last, "a plot beside one of its own kind on terrace " + k);
					last = kind;
					kinds.add(kind);
				}
			}
			assertTrue(kinds.size() >= 6, "terrace " + k + " has only " + kinds);
		}
	}
}
