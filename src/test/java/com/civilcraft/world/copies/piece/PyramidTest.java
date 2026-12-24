package com.civilcraft.world.copies.piece;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.TestItems;
import com.civilcraft.items.content.ItemContent;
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
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.state.BlockState;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/**
 * The pyramid of F11: its size, that every column comes out the same in any order and that all of it can be walked. One ramp is walked from
 * its foot to its head and the other three are that one turned.
 */
class PyramidTest {
	static final int BASE = 40, MIN_Y = -64, HEIGHT = 384;
	static final long SEED = 4242;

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

	static Pyramid pyramid() {
		return new Pyramid(SEED, 0, 0, BASE, new Pyramid.Palette(Blk.of("white_concrete_powder"), Blk.of("calcite"), Blk.of("smooth_quartz"), Blk.of("smooth_quartz_stairs"), Blk.of("sandstone"), Blk.of("red_terracotta"),
			Blk.of("red_concrete"), Blk.of("mud_bricks"), Blk.of("iron_chain[axis=x]"), Blk.of("iron_chain[axis=z]"), Blk.of("oak_fence")));
	}

	static Land land(SetPiece piece) {
		return new Land(1) {
			private final BlockState stone = Blk.of("calcite"), sand = Blk.of("sandstone");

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
				c.set(BASE, sand);
			}

			@Override
			public List<SetPiece> pieces() {
				return List.of(piece);
			}
		};
	}

	@Test
	void itIsAThousandWideAndHalfBuilt() {
		Pyramid pyramid = pyramid();
		SetPiece piece = pyramid.piece();
		Box box = piece.bounds();
		assertTrue(box.sizeX() >= 1000 && box.sizeZ() >= 1000, box.sizeX() + " by " + box.sizeZ());
		assertTrue(box.minY() > MIN_Y && box.maxY() < MIN_Y + HEIGHT, box.minY() + " to " + box.maxY());
		assertEquals(230, Pyramid.TOP);
		assertEquals(30, Pyramid.WIDE);
		assertEquals(632, 2 * Pyramid.FIELD);
		for (String zone : List.of("subject", "thin", "post", "door")) {
			assertNotNull(piece.zone(zone), zone);
		}
		// White low down, rough stone over it and the field on top.
		Land land = land(piece);
		assertEquals(Blk.of("smooth_quartz").getBlock(), Columns.one(land, 200, 480, MIN_Y, HEIGHT)[BASE + 10 - MIN_Y].getBlock());
		assertEquals(Blk.of("sandstone").getBlock(), Columns.one(land, 200, 330, MIN_Y, HEIGHT)[BASE + 150 - MIN_Y].getBlock());
		assertTrue(Columns.one(land, 200, 300, MIN_Y, HEIGHT)[BASE + Pyramid.TOP - MIN_Y].canOcclude());
	}

	@Test
	void everyColumnIsTheSameWhicheverChunkAsksForItFirst() {
		Land one = land(pyramid().piece()), other = land(pyramid().piece());
		Random random = new Random(5);
		List<int[]> spots = new ArrayList<>();
		for (int i = 0; i < 4000; i++) {
			spots.add(new int[] {random.nextInt(1100) - 550, random.nextInt(1100) - 550});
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

	/** In at the masons' door, along the street, up the gallery to the level, out on the field, down the shafts and out of the finished door. */
	@Test
	void everythingInsideCanBeWalked() {
		Pyramid pyramid = pyramid();
		SetPiece piece = pyramid.piece();
		Stride walk = new Stride(land(piece), -60, -540, 60, 540, MIN_Y, HEIGHT);
		assertTrue(walk.walk(pyramid.at(0, 1, 530)));
		Object[][] places = {{"the street", 0, 1, 440, 1}, {"the hall", 0, 1, 40, 2}, {"the foot of the wet shaft", -14, 1, 286, 1}, {"the foot of the dry shaft", 14, 0, 286, 1}, {"the landing", 0, 97, -176, 2},
			{"the top of the gallery", 0, 187, 17, 2}, {"the chamber of the level", 3, 187, 42, 3}, {"the box", -11, 187, 42, 1}, {"the second chamber", 0, 97, 0, 2}, {"the chamber nobody finished", -4, -37, 20, 2},
			{"its unfinished half", -10, -32, 52, 5}, {"the finished door", 0, 25, -472, 2}, {"the long passage", 0, -37, -200, 2}, {"the first low room", 0, 214, 42, 3}, {"the second low room", 0, 222, 42, 3},
			{"the open room", 10, 227, 45, 3}, {"the stone in the ring", 0, 231, 0, 1}, {"the floor of the ring", -7, 228, 0, 1}, {"the south of the field", 0, 231, 300, 2}, {"the north of the field", 0, 231, -300, 2},
			{"the keeper's floor", 0, 231, PyramidTop.FLOOR_B, 3}, {"the desert before the finished door", 0, 1, -520, 2}};
		for (Object[] place : places) {
			assertTrue(walk.near(pyramid.at((int) place[1], (int) place[2], (int) place[3]), (int) place[4]), "nobody gets to " + place[0]);
		}
		for (String zone : List.of("subject", "thin", "door")) {
			assertTrue(walk.near(piece.zone(zone), 2), zone);
		}
		for (int store = 0; store < PyramidInside.STORES; store++) {
			BlockPos door = pyramid.inside().storeDoor(store);
			assertTrue(walk.near(door.offset(-PyramidInside.storeSide(store) * 2, 0, 0), 1), "the door of store " + store);
			BlockPos[] box = pyramid.inside().storeBox(store);
			assertTrue(!walk.near(new BlockPos((box[0].getX() + box[1].getX()) / 2, box[0].getY() + 1, (box[0].getZ() + box[1].getZ()) / 2), 1), "store " + store + " is not shut");
		}
		assertEquals(List.of(), walk.lost(), "places with no way back");
	}

	/** Up a ramp from the desert to the field, past every sledge, along every course above the casing and down the masons' loose bricks. */
	@Test
	void aRampAndItsCoursesCanBeWalked() {
		Pyramid pyramid = pyramid();
		SetPiece piece = pyramid.piece();
		Stride walk = new Stride(land(piece), 290, -545, 545, 545, MIN_Y, HEIGHT);
		assertTrue(walk.walk(pyramid.at(520, 1, -520)));
		for (int along = 6; along < Pyramid.TURN; along += 12) {
			for (double in : new double[] {Pyramid.GOING, 16}) {
				double half = Math.min(2 * Pyramid.CORNER, Math.floor(along * 2.0 / Pyramid.SLOPE)), px = Pyramid.HALF - half * 0.4 + Pyramid.WIDE - in;
				assertTrue(walk.near(pyramid.at((int) px, (int) (half / 2) + 1, along - Pyramid.HALF), 2), "ramp 0, " + along + " along and " + in + " in");
			}
		}
		assertTrue(walk.near(piece.zone("post"), 2), "the camp at the corner");
		for (int course = 22; course < Pyramid.COURSES; course++) {
			int in = course * Pyramid.RUN + 1, at = Pyramid.HALF - in - 1;
			assertTrue(walk.near(pyramid.at(at, course * Pyramid.RISE + 1, 110), 1) || pyramid.way(at + 0.5, 110.5) != null, "course " + course);
			assertTrue(walk.near(pyramid.at(at, course * Pyramid.RISE + 1, -30), 1) || pyramid.way(at + 0.5, -29.5) != null, "course " + course);
		}
		assertEquals(List.of(), walk.lost(), "places with no way back");
	}

	/** Everything a sledge stands on is level, and there are as many as were promised. */
	@Test
	void theSledgesStandOnTheRamps() {
		Pyramid pyramid = pyramid();
		Land land = land(pyramid.piece());
		int stones = 0;
		for (int k = 0; k < Pyramid.SLEDGES; k++) {
			double along = Pyramid.FIRST_SLEDGE - k * Pyramid.SLEDGES_APART;
			if (along > Pyramid.TURN || along < 40 || Pyramid.corner(along)) {
				continue;
			}
			double half = Math.min(2 * Pyramid.CORNER, Math.floor(along * 2 / Pyramid.SLOPE)), px = Pyramid.HALF - half * 0.4 + Pyramid.WIDE - Pyramid.WAITING;
			BlockState[] column = Columns.one(land, (int) Math.floor(px), (int) along - Pyramid.HALF - 1, MIN_Y, HEIGHT);
			int floor = Pyramid.stand(along);
			assertTrue(column[BASE + floor + 3 - MIN_Y].is(Blk.of("smooth_quartz").getBlock()) || column[BASE + floor + 3 - MIN_Y].is(Blk.of("sandstone").getBlock()), "the stone on sledge " + k);
			stones++;
		}
		assertTrue(stones >= 11, stones + " sledges on the first stretch");
	}
}
