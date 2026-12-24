package com.civilcraft.world.copies.piece;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.TestItems;
import com.civilcraft.items.content.ItemContent;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Columns;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.state.BlockState;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** The land of F11 as a visitor finds it: the doorway on level ground, the streets, the quarry and the river, and the ways between them. */
class PyramidLandTest {
	private static final int MIN_Y = PyramidTest.MIN_Y, HEIGHT = PyramidTest.HEIGHT;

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

	static PyramidLand land() {
		return new PyramidLand(PyramidTest.SEED, 0, PyramidLand.SOUTH, new Pyramid.Palette(Blk.of("white_concrete_powder"), Blk.of("calcite"), Blk.of("smooth_quartz"), Blk.of("smooth_quartz_stairs"), Blk.of("sandstone"),
			Blk.of("red_terracotta"), Blk.of("red_concrete"), Blk.of("mud_bricks"), Blk.of("iron_chain[axis=x]"), Blk.of("iron_chain[axis=z]"), Blk.of("oak_fence")));
	}

	@Test
	void theDoorwayStandsOnLevelGroundAndEveryKindOfLandIsNear() {
		PyramidLand land = land();
		for (int dx = -14; dx <= 14; dx++) {
			for (int dz = -2; dz <= 15; dz++) {
				assertEquals(PyramidLand.BASE, land.surface(dx, PyramidLand.SOUTH + dz), dx + " " + dz);
			}
		}
		int low = 999, high = -999;
		Set<Integer> biomes = new HashSet<>();
		for (int x = -1200; x <= 1200; x += 9) {
			for (int z = -300; z <= 1600; z += 9) {
				int y = land.surface(x, z);
				low = Math.min(low, y);
				high = Math.max(high, y);
				biomes.add(land.biome(x, z));
			}
		}
		System.out.println("land from " + low + " to " + high + " biomes " + biomes);
		assertEquals(5, biomes.size());
		assertTrue(low < PyramidLand.BASE - PyramidLand.DEEP && low >= 28 && high <= PyramidLand.BASE + Pyramid.TOP, low + " to " + high);
	}

	/** What a land says about its height is what it lays, or structures would stand in the air. */
	@Test
	void theGroundIsWhereItIsSaidToBe() {
		PyramidLand land = land();
		Random random = new Random(3);
		int wrong = 0, asked = 0;
		for (int i = 0; i < 4000; i++) {
			int x = random.nextInt(2400) - 1200, z = random.nextInt(2400) - 600;
			if (SetPiece.anyCovers(land.pieces(), x, z) || land.river(x, z) < PyramidLand.WATER) {
				continue;
			}
			BlockState[] column = Columns.one(land, x, z, MIN_Y, HEIGHT);
			int top = HEIGHT - 1;
			while (top > 0 && !column[top].canOcclude() && !column[top].is(Blk.of("farmland").getBlock())) {
				top--;
			}
			asked++;
			wrong += Math.abs(top + MIN_Y - land.surface(x, z)) > 1 ? 1 : 0;
		}
		assertTrue(asked > 2000 && wrong < asked / 100, wrong + " of " + asked);
	}

	@Test
	void everyColumnIsTheSameWhicheverChunkAsksForItFirst() {
		PyramidLand one = land(), other = land();
		Random random = new Random(6);
		List<int[]> spots = new ArrayList<>();
		for (int i = 0; i < 3000; i++) {
			spots.add(new int[] {random.nextInt(1000) - 500, random.nextInt(480) + 560});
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

	@Test
	void theStreetsTheQuarryAndTheRiverCanBeWalkedFromTheDoorway() {
		PyramidLand land = land();
		Stride walk = new Stride(land, -372, 548, 452, 905, MIN_Y, HEIGHT);
		assertTrue(walk.walk(new BlockPos(0, PyramidLand.BASE + 1, PyramidLand.SOUTH)));
		List<String> shut = new ArrayList<>();
		for (WorkTown.Lot lot : land.town.lots()) {
			int[][] spots = switch (lot.kind()) {
				case "hall" -> new int[][] {{5, 5}, {5, 20}, {5, 50}, {5, lot.deep() - 9}};
				case "house" -> new int[][] {{7, 2}, {6, 10}, {8, 12}, {7, 13}};
				case "great" -> new int[][] {{lot.wide() / 2, 3}, {lot.wide() / 2, 36}, {lot.wide() / 2, 44}, {12, 47}, {lot.wide() - 13, 47}};
				default -> new int[][] {{lot.wide() / 2, 3}, {lot.wide() / 2, lot.deep() / 2}};
			};
			for (int[] spot : spots) {
				if (!walk.near(land.town.at(lot, spot[0], spot[1], 1), 2)) {
					shut.add(lot.kind() + " " + lot.number() + " at " + spot[0] + " " + spot[1]);
				}
			}
			if (lot.kind().equals("house") && !walk.near(land.town.at(lot, 6, 13, 6), 2)) {
				shut.add("the roof of house " + lot.number());
			}
		}
		assertEquals(List.of(), shut);
		for (int bench = 0; bench < Quarry.CLIFF / Quarry.BENCH; bench++) {
			int u = Quarry.WAY_FROM + bench * Quarry.BENCH * Quarry.WAY_RUN + 1;
			assertTrue(walk.near(land.quarry.at(u, Quarry.WAY, Quarry.way(u) + 1), 1), "the way up the quarry at bench " + bench);
		}
		assertTrue(walk.near(land.quarry.at(Quarry.STONE_U + 30, Quarry.STONE_V + 5, 5), 2), "the top of the great stone");
		assertTrue(walk.near(land.quarry.at(Quarry.STONE_U + 30, Quarry.STONE_V - 2, -4), 1), "the trench round it");
		assertTrue(walk.near(new BlockPos(0, PyramidLand.BASE, PyramidLand.RIVER - PyramidLand.WATER - 9), 3), "the river");
		assertTrue(walk.near(new BlockPos(440, PyramidLand.BASE + 1, 556), 4), "the way to the foot of the ramp");
		// The wild cliffs have ledges somebody can only jump down from. The streets and the quarry have none.
		assertEquals(List.of(), walk.lost().stream().filter(at -> land.biome(at.getX(), at.getZ()) == PyramidLand.STREETS || land.pieces().getLast().covers(at.getX(), at.getZ())).toList(), "places with no way back");
	}
}
