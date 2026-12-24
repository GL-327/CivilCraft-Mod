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
import java.util.List;
import java.util.Map;
import java.util.Random;
import net.minecraft.SharedConstants;
import net.minecraft.core.BlockPos;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.level.block.state.BlockState;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** The circle of A11 The Longest Day: its size, that it fits a copy's world, that its columns come out the same in any order and that it can be walked. */
class StoneCircleTest {
	private static final int BASE = 100;
	private static final int MIN_Y = -64;
	private static final int HEIGHT = 384;

	@BeforeAll
	static void boot() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
	}

	private static StoneCircle.Palette palette() {
		return new StoneCircle.Palette(Blk.of("stone"), Blk.of("calcite"), Blk.of("grass_block"));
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

	@Test
	void theCircleIsAsBigAsTheDesignAndFitsTheWorld() {
		SetPiece circle = StoneCircle.circle(0, 0, BASE, palette());
		Box box = circle.bounds();
		assertTrue(box.sizeX() >= 2900 && box.sizeX() <= 2920, "the bank, the avenue 2,400 long and the bank again: " + box.sizeX());
		assertEquals(500, StoneCircle.BANK_OUT * 2, "the bank is 500 across");
		// The two ramps up to the lintels start 28 blocks outside the bank, one on each side.
		assertEquals(500 + 2 * 28 + 2, box.sizeZ(), "the bank and the feet of the ramps");
		assertTrue(box.minY() > MIN_Y && box.maxY() < MIN_Y + HEIGHT, "it fits in a copy of today's height");
		assertEquals(BASE + StoneCircle.APEX + 3, box.maxY(), "the bridge to the apex is the highest it reaches");
		for (String zone : List.of("subject", "thin", "post")) {
			BlockPos at = circle.zone(zone);
			assertNotNull(at, zone);
			assertTrue(box.covers(at.getX(), at.getZ()) && at.getY() >= box.minY() && at.getY() <= box.maxY(), zone + " is inside it");
		}
		assertEquals(30, StoneCircle.STONES);
		assertEquals(320, StoneCircle.R * 2, "the ring is 320 across");
	}

	@Test
	void everyColumnIsTheSameWhicheverChunkAsksForItFirst() {
		SetPiece first = StoneCircle.circle(812_334_551L, BASE, palette()), again = StoneCircle.circle(812_334_551L, BASE, palette());
		assertEquals(first.x, again.x);
		assertEquals(first.z, again.z);
		assertTrue(first.x >= 700, "the avenue runs away from the way in");
		List<int[]> spots = new ArrayList<>();
		Random random = new Random(5);
		for (int i = 0; i < 1200; i++) {
			spots.add(new int[] {first.x + random.nextInt(560) - 280, first.z + random.nextInt(560) - 280});
		}
		for (int i = 0; i < 300; i++) {
			spots.add(new int[] {first.x + 250 + random.nextInt(2500), first.z + random.nextInt(60) - 30});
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
	void theRingBridgesAndRampsCanBeWalked() {
		SetPiece circle = StoneCircle.circle(0, 0, BASE, palette());
		Land land = land(circle);
		// Between two uprights on the east axis the ground is open, and the lintel ring is solid overhead.
		BlockState[] gap = Columns.one(land, StoneCircle.R - 6, 0, MIN_Y, HEIGHT);
		assertTrue(gap[BASE + 20 - MIN_Y].isAir(), "open between the uprights");
		assertFalse(gap[BASE + StoneCircle.TOP - MIN_Y].isAir(), "the lintels close the ring in the air");
		// The ramp on the north axis climbs half a block at a time: the top of each column is no more than one half step above the last.
		int last = -1;
		for (int z = -272; z <= -StoneCircle.R; z++) {
			BlockState[] column = Columns.one(land, 0, z, MIN_Y, HEIGHT);
			int top = BASE;
			for (int y = BASE + StoneCircle.TOP + 2; y >= BASE; y--) {
				if (!column[y - MIN_Y].isAir()) {
					top = y;
					break;
				}
			}
			assertTrue(last < 0 || top - last <= 1, "no step the walker cannot take at " + z);
			assertTrue(last < 0 || top >= last, "the ramp only climbs at " + z);
			last = top;
		}
		assertEquals(BASE + StoneCircle.TOP, last, "it ends level with the lintel ring");
	}
}
