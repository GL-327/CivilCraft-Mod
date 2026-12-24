package com.civilcraft.world.copies.piece;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Columns;
import com.civilcraft.world.copies.land.Land;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

class HaulWayTest {
	private static Pyramid pyramid;

	@BeforeAll
	static void start() {
		PyramidTest.boot();
		pyramid = PyramidTest.pyramid();
	}

	/** A sledge with a stone on it goes all the way without leaving the ground, the lane or the field. */
	@Test
	void aStoneCanBeHauledUpEveryRampToEveryStack() {
		for (int ramp = 0; ramp < 4; ramp++) {
			for (int stack = 0; stack < PyramidTop.STACKS; stack++) {
				HaulWay way = new HaulWay(ramp, stack);
				Vec3 last = way.at(0);
				for (double s = 1; s < way.length(); s++) {
					Vec3 at = way.at(s);
					assertTrue(at.subtract(last).length() < 1.05, "it jumps at " + s);
					last = at;
					double ground = pyramid.walk((int) Math.floor(at.x), (int) Math.floor(at.z)) / 2.0;
					assertEquals(at.y, ground, 0.7, "the ground on ramp " + ramp + " at " + s + ", " + at);
					Pyramid.Way there = pyramid.way(Math.floor(at.x) + 0.5, Math.floor(at.z) + 0.5);
					if (s < way.level) {
						assertTrue(there != null && there.ramp() == ramp && there.in() > 6 && there.in() < 14, "in the free lane of ramp " + ramp + " at " + s + ": " + there);
					}
				}
				for (int[] at : PyramidTop.columns(ramp, stack)) {
					assertTrue(Math.max(Math.abs(at[0] + 0.5), Math.abs(at[1] + 0.5)) < Pyramid.FIELD, "a stack stands on the field");
					assertTrue(way.at(way.length()).subtract(at[0], Pyramid.TOP, at[1]).horizontalDistance() > 4, "and not under the sledge");
				}
			}
		}
	}

	@Test
	void everySledgeStandsWhereItsWaySaysItBegins() {
		HaulWay way = new HaulWay(2, 0);
		for (int k = 0; k < Pyramid.SLEDGES; k++) {
			double along = Pyramid.along(k), s = HaulWay.begin(along);
			Vec3 at = way.at(s);
			Pyramid.Way there = pyramid.way(at.x, at.z);
			assertEquals(along, there.along(), 0.8, "sledge " + k);
			assertEquals(s, way.nearest(at, s - 6, s + 20), 0.6, "and somebody who stands there is found there");
		}
	}

	@Test
	void theStacksFillOneAfterTheOtherAndBeginAgain() {
		assertEquals(0, PyramidTop.lying(0, 0));
		assertEquals(3, PyramidTop.lying(3, 0));
		assertEquals(60, PyramidTop.lying(61, 0));
		assertEquals(1, PyramidTop.lying(61, 1));
		assertEquals(60, PyramidTop.lying(PyramidTop.HOLDS - 1, 0));
		assertEquals(2, PyramidTop.lying(PyramidTop.HOLDS + 2, 0));
		assertEquals(60, PyramidTop.lying(PyramidTop.HOLDS + 2, 5));
		assertEquals(Pyramid.TOP + 1, PyramidTop.bottom(3));
		assertEquals(Pyramid.TOP + 4, PyramidTop.bottom(4));
	}

	/** Whoever clicks on the stone or the runners of a sledge has to mean that one, whichever way its ramp goes. */
	@Test
	void aClickOnAStoneFindsItsSledge() {
		for (int ramp = 0; ramp < 4; ramp++) {
			for (int k = 0; k < Pyramid.SLEDGES; k++) {
				if (Pyramid.corner(Pyramid.along(k))) {
					continue;
				}
				for (int u = -4; u < 4; u++) {
					for (int v = 0; v < 5; v++) {
						int[] at = Pyramid.onSledge(ramp, k, u, v);
						int[] found = pyramid.sledgeAt(pyramid.at(at[0], Pyramid.stand(Pyramid.along(k)) + 3, at[1]));
						assertTrue(found != null && found[0] == ramp && found[1] == k, "sledge " + k + " on ramp " + ramp + ", " + u + " along and " + v + " in: " + java.util.Arrays.toString(found));
					}
				}
			}
		}
	}

	/** A ramp leans in as it climbs. A sledge on it is a sledge all the same: straight runners and a stone with straight sides. */
	@Test
	void everySledgeIsSquare() {
		Land land = PyramidTest.land(pyramid.piece());
		int whole = 0;
		for (int ramp = 0; ramp < 4; ramp++) {
			for (int k = 0; k < Pyramid.SLEDGES; k++) {
				if (Pyramid.corner(Pyramid.along(k))) {
					continue;
				}
				int[] first = Pyramid.onSledge(ramp, k, -4, 0), along = Pyramid.onSledge(ramp, k, -3, 0), across = Pyramid.onSledge(ramp, k, -4, 1);
				int floor = Pyramid.stand(Pyramid.along(k));
				BlockState stone = Blk.of(pyramid.white(ramp, k) ? "smooth_quartz" : "sandstone");
				for (int u = 0; u < 8; u++) {
					for (int v = 0; v < 5; v++) {
						int[] at = Pyramid.onSledge(ramp, k, u - 4, v);
						String where = "ramp " + ramp + " sledge " + k + ", " + u + " along and " + v + " in";
						assertEquals(first[0] + u * (along[0] - first[0]) + v * (across[0] - first[0]), at[0], where);
						assertEquals(first[1] + u * (along[1] - first[1]) + v * (across[1] - first[1]), at[1], where);
						BlockState[] column = Columns.one(land, at[0], at[1], PyramidTest.MIN_Y, PyramidTest.HEIGHT);
						BlockState low = column[PyramidTest.BASE + floor + 1 - PyramidTest.MIN_Y], high = column[PyramidTest.BASE + floor + 4 - PyramidTest.MIN_Y];
						assertEquals(v == 0 || v == 4 || u == 1 || u == 6, low != null && low.is(Blocks.STRIPPED_OAK_LOG), where + " has " + low + " under it");
						assertEquals(u >= 1 && u <= 5, high != null && high.is(stone.getBlock()), where + " has " + high + " on it");
						whole++;
					}
				}
				for (int u = 4; u < 20; u++) {
					for (int v = 1; v < 4; v++) {
						int[] at = Pyramid.onSledge(ramp, k, u, v);
						BlockState ground = Columns.one(land, at[0], at[1], PyramidTest.MIN_Y, PyramidTest.HEIGHT)[PyramidTest.BASE + (pyramid.walk(at[0], at[1]) + 1) / 2 + 1 - PyramidTest.MIN_Y];
						assertEquals(v != 2, ground != null && ground.is(Blocks.IRON_CHAIN), "ramp " + ramp + " sledge " + k + ", a rope " + u + " ahead and " + v + " in, there is " + ground);
					}
				}
			}
		}
		assertTrue(whole > 70 * 40, whole + " columns");
	}

	/** What is drawn in place of a sledge on its way up has its stone on top, whichever way the ramp goes. */
	@Test
	void aSledgeOnItsWayNeverRollsOver() {
		for (int ramp = 0; ramp < 4; ramp++) {
			HaulWay way = new HaulWay(ramp, 0);
			for (double s = 0; s < way.length(); s += 5) {
				Vec3 on = way.way(s);
				var turned = com.civilcraft.vfx.Xf.identity().heading(on.x, on.y, on.z).matrix();
				var up = turned.transformDirection(new org.joml.Vector3f(0, 1, 0));
				var side = turned.transformDirection(new org.joml.Vector3f(1, 0, 0));
				var ahead = turned.transformDirection(new org.joml.Vector3f(0, 0, 1));
				assertTrue(up.y > 0.98 && Math.abs(side.y) < 1.0E-4, "ramp " + ramp + " at " + s + ": up is " + up + " and its side " + side);
				assertTrue(new Vec3(ahead.x, ahead.y, ahead.z).dot(on.normalize()) > 0.9999, "ramp " + ramp + " at " + s + " it looks to " + ahead);
			}
		}
	}

	/** A stone that is set and the same stone in a piece of land made anew have to be the same blocks, or a stack would jump. */
	@Test
	void aStackIsMadeAnewTheWayItWasLaid() {
		int per = PyramidTop.LAYERS * PyramidTop.LAYER;
		pyramid.field().count(ramp -> ramp == 3 ? PyramidTop.HOLDS + 7 : 2 * per + 9 + ramp);
		try {
			Land land = PyramidTest.land(pyramid.piece());
			for (int ramp = 0; ramp < 4; ramp++) {
				for (int stack = 0; stack < 4; stack++) {
					Map<BlockPos, BlockState> laid = new HashMap<>();
					int lies = PyramidTop.lying(ramp == 3 ? PyramidTop.HOLDS + 7 : 2 * per + 9 + ramp, stack);
					for (int i = 0; i < lies; i++) {
						for (var block : pyramid.field().laid(ramp, stack * per + i).entrySet()) {
							assertTrue(laid.put(block.getKey(), block.getValue()) == null, "two stones in one place at " + block.getKey());
						}
					}
					for (int[] at : PyramidTop.columns(ramp, stack)) {
						BlockState[] column = Columns.one(land, at[0], at[1], PyramidTest.MIN_Y, PyramidTest.HEIGHT);
						for (int h = Pyramid.TOP + 1; h <= Pyramid.TOP + PyramidTop.LAYERS * PyramidTop.STONE_HIGH; h++) {
							BlockState state = column[PyramidTest.BASE + h - PyramidTest.MIN_Y], stone = laid.get(new BlockPos(at[0], h, at[1]));
							String where = "ramp " + ramp + " stack " + stack + " at " + at[0] + " " + h + " " + at[1];
							if (stone == null) {
								// Sand blows in between them. No more than that.
								assertTrue(state == null || state.isAir() || h < Pyramid.TOP + 4 && state.is(Blk.of("white_concrete_powder").getBlock()), where + " is " + state);
							} else {
								assertEquals(stone, state == null ? Blocks.AIR.defaultBlockState() : state, where);
							}
						}
					}
				}
			}
		} finally {
			pyramid.field().count(ramp -> 0);
		}
	}
}
