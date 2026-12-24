package com.civilcraft.world.copies.piece;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.world.copies.Archers;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Columns;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.piece.ClayArmyTest.Voxels;
import com.civilcraft.world.structure.StructureSpec;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockState;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/**
 * The two other pits of E11: that every head is where it is said to be and everybody kneels on something, that the second can be walked from
 * the plain to the crew's post and out again over the ranks that are half dug up, and that the deepest can be walked down four stairs to the
 * hole in its floor and back.
 */
class ClayPitsTest {
	private static final int BASE = ClayArmyTest.BASE;

	@BeforeAll
	static void boot() {
		ClayArmyTest.boot();
	}

	@AfterAll
	static void clear() {
		ClayArmyTest.clear();
	}

	private static ClayArmy.Palette palette() {
		return new ClayArmy.Palette(Blk.of("end_stone"), Blk.of("terracotta"), Blk.of("packed_mud"), Blk.of("clay"), Blk.of("mud_bricks"));
	}

	private static ClayPits.Dug dug() {
		return new ClayPits.Dug(ClayArmyTest.SEED, 0, 0, BASE, palette());
	}

	private static ClayPits.Deep deep() {
		return new ClayPits.Deep(ClayArmyTest.SEED, 0, 0, BASE, palette());
	}

	/** Compares what an army says with what stands in the ground, over all of a pit. */
	private static void headsAreTrue(ClayArmy.Kneeling army, SetPiece piece, int least) {
		Land land = ClayArmyTest.land(piece);
		Box box = piece.bounds();
		Set<BlockPos> said = new HashSet<>(), seen = new HashSet<>();
		army.heads(0, 0, 200, said::add);
		for (int x = box.minX(); x <= box.maxX(); x++) {
			for (int z = box.minZ(); z <= box.maxZ(); z++) {
				BlockState[] column = Columns.one(land, x, z, ClayArmyTest.MIN_Y, ClayArmyTest.HEIGHT);
				for (int y = 1; y < column.length; y++) {
					if (Archers.isHead(column[y])) {
						seen.add(new BlockPos(x, y + ClayArmyTest.MIN_Y, z));
						assertTrue(Archers.is(column[y - 2]) && Archers.isLegs(column[y - 4]), "a head with nobody under it at " + x + " " + z);
						assertFalse(column[y - 6].isAir(), "nothing under him at " + x + " " + z);
					}
				}
			}
		}
		assertEquals(said, seen);
		assertTrue(seen.size() > least, "only " + seen.size());
	}

	@Test
	void theHeadsOfTheSecondPitAreWhereTheyAreSaidToBe() {
		ClayPits.Dug dug = dug();
		headsAreTrue(dug, dug.piece(), 100);
	}

	@Test
	void theHeadsOfTheDeepestPitAreWhereTheyAreSaidToBe() {
		ClayPits.Deep deep = deep();
		headsAreTrue(deep, deep.piece(), 60);
	}

	/** The game puts a book on the stand and fills the boxes of these, so both have to be there, and none may be larger than the room kept for it. */
	/** Whoever breaks a figure asks all the pits whether it was one that never turned, so each may only answer for its own. */
	@Test
	void aPitSpeaksForItsOwnFiguresOnly() {
		List<ClayArmy.Kneeling> pits = List.of(dug(), deep(), ClayArmyTest.pit());
		int[] half = {ClayPits.DUG_X / 2, ClayPits.DEEP_HALF, ClayArmy.WIDTH / 2};
		for (int i = 0; i < half.length; i++) {
			int own = 0, others = 0;
			for (int x = 0; x < half[i] + 500; x++) {
				for (int z = -600; z < 600; z++) {
					if (pits.get(i).stillAt(x, z)) {
						own += x <= half[i] ? 1 : 0;
						others += x > half[i] ? 1 : 0;
					}
				}
			}
			assertTrue(own > 0, "nobody in pit " + i + " is still");
			assertEquals(0, others, "beside pit " + i);
		}
	}

	@Test
	void everyCornerTheCrewLeftHasAStandForItsBookAndSomethingToOpen() {
		for (String name : List.of(ClayArmy.HEADS, ClayArmy.PAINT, ClayArmy.BEAMS, ClayArmy.MESS, ClayPits.POST)) {
			StructureSpec spec = StructureSpec.load(name);
			assertNotNull(spec, name);
			boolean post = name.equals(ClayPits.POST);
			assertTrue(spec.sizeX() == (post ? 26 : ClayArmy.PROP_WIDE) && spec.sizeY() <= (post ? 12 : 8) && spec.sizeZ() == (post ? 18 : ClayArmy.PROP_DEEP), name + " is " + spec.sizeX() + " by " + spec.sizeY() + " by " + spec.sizeZ());
			int stands = 0, boxes = 0, beams = 0;
			for (int x = 0; x < spec.sizeX(); x++) {
				for (int y = 0; y < spec.sizeY(); y++) {
					for (int z = 0; z < spec.sizeZ(); z++) {
						BlockState state = spec.state(x, y, z);
						stands += state.is(Blocks.LECTERN) ? 1 : 0;
						boxes += state.is(Blocks.BARREL) || state.is(Blocks.CHEST) ? 1 : 0;
						beams += x == 6 && state.getBlock() instanceof RotatedPillarBlock && state.getValue(RotatedPillarBlock.AXIS) == Direction.Axis.X ? 1 : 0;
					}
				}
			}
			assertEquals(1, stands, name);
			assertTrue(boxes > 0, name);
			if (name.equals(ClayArmy.BEAMS)) {
				assertEquals(40, beams, "the note says how many beams are left over");
			}
		}
	}

	/** Twelve of them kneel along the floor where the other bookend can lean them over it, and the place where he kneels himself is free. */
	@Test
	void theFarEndHasItsRanksAndRoomForTheOtherOne() {
		StructureSpec spec = StructureSpec.load("ranks_far_end");
		assertNotNull(spec);
		StructureSpec.Zone boss = spec.zone("boss"), him = spec.zone("bookend");
		int row = 0;
		for (int[] head : SiteHeads.in(spec)) {
			if (Math.abs(head[0] - boss.minX()) == 11 && head[1] == boss.minY() + Archers.HEAD_LAYER) {
				row++;
			}
		}
		assertEquals(12, row);
		assertEquals(12, him.maxX() - him.minX() + 1);
		assertEquals(12, him.maxZ() - him.minZ() + 1);
		for (int x = him.minX(); x <= him.maxX(); x++) {
			for (int z = him.minZ(); z <= him.maxZ(); z++) {
				assertFalse(spec.state(x, 0, z).isAir(), "nothing for him to kneel on at " + x + " " + z);
				for (int y = 1; y < spec.sizeY(); y++) {
					assertTrue(spec.state(x, y, z).isAir(), "something is in his way at " + x + " " + y + " " + z);
				}
			}
		}
		// The floor in front of him is flat and nothing stands on it.
		for (int down = -13; down <= 27; down++) {
			for (int aside = -8; aside <= 8; aside++) {
				assertFalse(spec.state(boss.minX() + aside, 0, boss.minZ() + down).isAir(), "a hole at " + aside + " " + down);
				for (int y = 1; y < 24; y++) {
					assertTrue(spec.state(boss.minX() + aside, y, boss.minZ() + down).isAir(), "something over the floor at " + aside + " " + y + " " + down);
				}
			}
		}
	}

	@Test
	void theSecondPitCanBeWalkedDownToThePostAndUpOverTheRanks() {
		SetPiece piece = dug().piece();
		int west = -ClayPits.DUG_X / 2, north = -ClayPits.DUG_Z / 2, floor = BASE - ClayPits.DUG_DEPTH;
		Voxels v = new Voxels(ClayArmyTest.land(piece), west - 12, west + ClayPits.DUG_X + 12, north - 12, north + ClayPits.DUG_Z + 12, floor - 3, BASE + 14);
		BlockPos rim = piece.zone("dug_rim");
		assertTrue(ClayArmyTest.stand(v, rim.getX(), rim.getY(), rim.getZ()), "the rim");
		boolean[] seen = ClayArmyTest.reach(v, rim.getX(), rim.getY(), rim.getZ());
		assertTrue(ClayArmyTest.near(v, seen, new BlockPos(west - 2, floor + 1, north + 8), 1), "the foot of the stair on the west side");
		assertTrue(ClayArmyTest.near(v, seen, piece.zone("post"), 0), "the middle of the crew's post");
		assertTrue(ClayArmyTest.near(v, seen, piece.zone("bench"), 1), "beside the post");
		for (int file = 0; file < ClayPits.DUG_X / ClayArmy.STEP; file++) {
			assertTrue(ClayArmyTest.near(v, seen, new BlockPos(west + file * ClayArmy.STEP, floor + 1, north + 28), 2), "between the files at " + file);
		}
		// The banks go up a step for every rank, and the ramps in them come out on the grass.
		for (int rank = 0; rank < 4; rank++) {
			int high = 2 + 2 * rank;
			assertTrue(ClayArmyTest.near(v, seen, new BlockPos(west + 12, floor + high + 1, north + 36 + rank * ClayArmy.STEP), 5), "on the bank over rank " + rank);
		}
		assertTrue(ClayArmyTest.near(v, seen, new BlockPos(west + 1, BASE + 1, north + 74), 3), "out at the top on the south side");
		ClayArmyTest.noTraps(v, seen, rim, "the second pit");
		ClayArmyTest.stairsEndLevel(v, seen, "the second pit");
	}

	@Test
	void theDeepestPitCanBeWalkedDownToTheHoleAndBack() {
		ClayPits.Deep deep = deep();
		SetPiece piece = deep.piece();
		int floor = BASE - ClayPits.DEEP_DEPTH, wide = ClayPits.DEEP_HALF + 9;
		Voxels v = new Voxels(ClayArmyTest.land(piece), -wide, wide, -wide, wide, floor - ClayPits.HOLE - 3, BASE + 14);
		BlockPos rim = piece.zone("deep_rim");
		assertTrue(ClayArmyTest.stand(v, rim.getX(), rim.getY(), rim.getZ()), "the rim");
		boolean[] seen = ClayArmyTest.reach(v, rim.getX(), rim.getY(), rim.getZ());
		for (int step = 0; step <= ClayPits.DEEP_STEPS; step++) {
			int y = floor + step * ClayPits.DEEP_HIGH + 1, out = step == 0 ? ClayPits.DEEP_FLOOR - 3 : ClayPits.DEEP_FLOOR + (step - 1) * ClayPits.DEEP_WIDE + 2;
			for (int[] side : new int[][] {{0, 1}, {1, 0}, {0, -1}, {-1, 0}}) {
				BlockPos at = new BlockPos(side[0] * out + side[1] * 9, y, side[1] * out + side[0] * 9);
				assertTrue(ClayArmyTest.near(v, seen, at, 3), "step " + step + " on the side towards " + side[0] + " " + side[1]);
			}
		}
		assertTrue(ClayArmyTest.near(v, seen, piece.zone("level"), 1), "beside the level");
		assertTrue(ClayArmyTest.near(v, seen, piece.zone("thin"), 1), "down in the hole where the bob is");
		assertTrue(ClayArmyTest.near(v, seen, deep.hole(), 1), "where the way on is");
		ClayArmyTest.noTraps(v, seen, rim, "the deepest pit");
		ClayArmyTest.stairsEndLevel(v, seen, "the deepest pit");
	}
}
