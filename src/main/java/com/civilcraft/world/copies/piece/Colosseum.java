package com.civilcraft.world.copies.piece;

import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import net.minecraft.world.level.block.state.BlockState;
import eu.pb4.polymer.virtualentity.api.elements.BlockDisplayElement;

/**
 * The arena of B11 The Colosseum as the stamp engraved it: an oval 1,150 by 950, a wall of 80 arches a
 * storey in three storeys and a solid fourth, 160 high, masts on its rim with striped awnings running in over the seats, tiers of
 * seats from the top down to the arena wall, a sand floor 560 by 350 and three floors of undercroft under it with cells, cages,
 * ramps and lifts. Shape only: the copy round it is written by its own author. This is the worked example for
 * {@code docs/copies-authoring.md}.
 */
public final class Colosseum {
	/** Half the outside length and width. */
	public static final int A = 575;
	public static final int B = 475;
	/** Half the sand's length and width. */
	public static final int SAND_A = 280;
	public static final int SAND_B = 175;
	public static final int ARCHES = 80;
	/** Heights above the ground: the floors of the second and third storeys, the roof over the galleries and the top of the wall. */
	static final int FLOOR2 = 50;
	static final int FLOOR3 = 94;
	static final int ROOF = 136;
	public static final int TOP = 160;
	static final int MAST = 20;
	/** How high the arena wall stands over the sand. */
	static final int PODIUM = 12;
	/** The undercroft's floors, each this far under the one above, three of them. */
	static final int LEVEL = 7;
	static final int LEVELS = 3;
	/** Where the galleries are, in from the outer face, and where the seats start. */
	static final int FACE = 6;
	static final int SEATS = 38;

	private Colosseum() {
	}

	/** The arena on a copy's land, its middle picked from the seed 900 to 1,300 blocks out, its ground at {@code base}. */
	public static SetPiece arena(long seed, int base) {
		int[] at = SetPiece.spot(seed, 11, 900, 1300);
		return arena(at[0], at[1], base);
	}

	public static SetPiece arena(int x, int z, int base) {
		Stone s = new Stone();
		return SetPiece.at("The Colosseum", x, z, base).apron(64)
			.add(new Ring(x, z, A, B, SAND_A, SAND_B).bays(ARCHES).reaches(0, TOP + MAST).section((c, at) -> bowl(c, at, s)))
			.add(Ring.whole(x, z, SAND_A, SAND_B).reaches(LEVEL * LEVELS + 2, 1).section((c, at) -> floor(c, at, s)))
			.zone("sand", 0, 1, 0)
			.zone("thin", 130, 1, 40)
			.zone("post", -54, -LEVEL, 15)
			.zone("subject", A - 3, 1, 0)
			.zone("box", SAND_A + 12, PODIUM + 7, 0)
			.mover(Mover.grid(2, x + 7, base - LEVEL * LEVELS, z + 3, 24, 20, spot -> lift(spot.getX() - x, spot.getZ() - z),
				(scene, spot) -> rise(scene, s)))
			.build();
	}

	/** The blocks, looked up once for each arena. Cream stone and carmine lines, as the stamp was printed. */
	private static final class Stone {
		final BlockState air = Blk.of("air"), body = Blk.of("smooth_sandstone"), line = Blk.of("cut_sandstone"), ink = Blk.of("red_terracotta"),
			fill = Blk.of("sandstone"), seat = Blk.of("smooth_sandstone"), edge = Blk.of("cut_sandstone"), walk = Blk.of("cut_sandstone"),
			sand = Blk.of("sand"), rake = Blk.of("smooth_sandstone"), deck = Blk.of("spruce_planks"), brick = Blk.of("stone_bricks"),
			bars = Blk.of("iron_bars"), chain = Blk.of("iron_chain"), lamp = Blk.of("lantern[hanging=true]"), red = Blk.of("red_wool"),
			cream = Blk.of("white_wool"), mast = Blk.of("stripped_spruce_log"), crate = Blk.of("barrel");
	}

	// the bowl

	private static void bowl(Column c, At at, Stone s) {
		int y0 = at.base;
		double v = at.v, w = at.width;
		if (v < 1) {
			front(c, at, s);
		} else if (v < FACE) {
			wall(c, at, s);
		} else if (v < SEATS) {
			galleries(c, at, s);
		} else if (v < w - 6) {
			seats(c, at, s);
		} else {
			podium(c, at, s);
		}
		if (v >= 1 && v < w * 0.74) {
			boolean stripe = (int) Math.floor(at.inBay / (at.bayLength / 4)) % 2 == 0;
			c.set(y0 + TOP + 14 - (int) (v * 0.05), stripe ? s.red : s.cream);
		}
		if (v >= 2 && v < 4 && at.fromBayEnd() < 1.2) {
			c.fill(y0 + TOP + 1, y0 + TOP + MAST, s.mast);
		}
	}

	/** How far off the nearer of the two axes, where the four great gates run in. */
	private static double offAxis(At at) {
		return Math.min(Math.abs(at.lx), Math.abs(at.lz));
	}

	/** The engaged columns, the cornices and the plinth on the outer face. */
	private static void front(Column c, At at, Stone s) {
		int y0 = at.base;
		c.fill(y0 + 1, y0 + 2, s.line);
		if (at.fromBayEnd() <= 2.5) {
			c.fill(y0 + 3, y0 + TOP - 3, s.body);
		}
		for (int top : new int[] {FLOOR2, FLOOR3, ROOF}) {
			c.fill(y0 + top - 3, y0 + top - 1, s.body);
			c.set(y0 + top - 2, s.ink);
		}
		c.fill(y0 + TOP - 2, y0 + TOP, s.body);
		c.set(y0 + TOP - 1, s.ink);
		gate(c, at, s, true);
	}

	/** The outer wall, three storeys of arches and the attic with its windows, lined like an engraving. */
	private static void wall(Column c, At at, Stone s) {
		int y0 = at.base;
		boolean face = at.v < 2;
		for (int h = 1; h <= TOP; h++) {
			c.set(y0 + h, face && h % 4 == 0 ? s.line : s.body);
		}
		int[] floors = {0, FLOOR2, FLOOR3}, tops = {FLOOR2, FLOOR3, ROOF};
		double mid = at.fromBayMiddle();
		for (int storey = 0; storey < 3; storey++) {
			int r = storey == 0 ? 15 : 14, sill = floors[storey] + (storey == 0 ? 0 : 3), spring = tops[storey] - 4 - r;
			if (mid >= r + 2) {
				continue;
			}
			for (int h = sill + 1; h < tops[storey] - 3; h++) {
				double round = h <= spring ? 0 : Math.hypot(h - spring, mid);
				if (mid < r && (h <= spring || round < r)) {
					c.set(y0 + h, s.air);
				} else if (face && h > spring && round < r + 2) {
					c.set(y0 + h, s.ink);
				}
			}
		}
		if (at.bay % 2 == 0 && mid < 3) {
			c.fill(y0 + ROOF + 8, y0 + ROOF + 13, s.air);
		}
		gate(c, at, s, true);
	}

	/** Two vaulted galleries round the bowl, one behind the other, on each of the three storeys. The roof over them is the top walk. */
	private static void galleries(Column c, At at, Stone s) {
		int y0 = at.base;
		double v = at.v, mid = at.fromBayMiddle();
		c.fill(y0 + 1, y0 + ROOF, s.body);
		c.set(y0 + ROOF, s.walk);
		int[] floors = {0, FLOOR2, FLOOR3}, nexts = {FLOOR2, FLOOR3, ROOF};
		for (int storey = 0; storey < 3; storey++) {
			int f = floors[storey], ceiling = nexts[storey] - 3;
			if (v >= 6 && v < 18 || v >= 22 && v < 34) {
				double from = v < 18 ? 6 : 22, half = 6, middle = from + half, spring = ceiling - half;
				for (int h = f + 1; h <= ceiling; h++) {
					if (h <= spring || Math.hypot(h - spring, v - middle) < half) {
						c.set(y0 + h, s.air);
					}
				}
			} else if (v >= 18 && v < 22 && mid < 8) {
				for (int h = f + 1; h <= f + 22; h++) {
					if (h <= f + 14 || Math.hypot(h - (f + 14), mid) < 8) {
						c.set(y0 + h, s.air);
					}
				}
			} else if (v >= 34 && mid < 3) {
				c.fill(y0 + f + 1, y0 + f + 8, s.air);
			}
		}
		gate(c, at, s, false);
	}

	/** How high the seats stand this far out from the arena wall: rows two deep and one high, a walk every 25 rows and a step up past it. */
	static int seatHeight(double out) {
		int zone = (int) Math.floor(out / 54);
		double into = out - zone * 54;
		return Math.min(ROOF, PODIUM + zone * 28 + (into < 50 ? (int) Math.floor(into / 2) : 25));
	}

	private static void seats(Column c, At at, Stone s) {
		int y0 = at.base;
		double out = at.width - 6 - at.v, into = out - Math.floor(out / 54) * 54;
		boolean box = at.lx > 0 && Math.abs(at.lz) <= 9 && out < 10;
		int top = box ? PODIUM + 6 : seatHeight(out);
		c.fill(y0 + 1, y0 + top - 1, s.fill);
		BlockState surface = box ? s.ink : into >= 50 ? s.walk : out >= 54 && into < 1 ? s.ink : into % 2 < 1 ? s.edge : s.seat;
		c.set(y0 + top, surface);
		// The ways in from the galleries: every fourth bay, out onto the seats from the second and third storeys, and cells at the bottom.
		if (at.bay % 4 == 0 && at.fromBayMiddle() < 2.5) {
			for (int f : new int[] {FLOOR2, FLOOR3}) {
				if (top > f + 7) {
					c.fill(y0 + f + 1, y0 + f + 7, s.air);
				}
			}
			if (out > 6) {
				c.fill(y0 + 1, y0 + 8, s.air);
			}
		}
		if (offAxis(at) <= 6) {
			c.fill(y0 + 1, y0 + Math.min(14, top - 3), s.air);
		}
	}

	/** The wall round the sand, with a parapet along its top. */
	private static void podium(Column c, At at, Stone s) {
		int y0 = at.base;
		c.fill(y0 + 1, y0 + PODIUM - 1, s.body);
		c.set(y0 + PODIUM, s.ink);
		if (at.v >= at.width - 2) {
			c.fill(y0 + PODIUM + 1, y0 + PODIUM + 2, s.body);
		}
		if (offAxis(at) <= 6) {
			c.fill(y0 + 1, y0 + 9, s.air);
		}
	}

	/** The four great gates on the axes: a tall arch in the outer wall and a passage straight in to the sand. */
	private static void gate(Column c, At at, Stone s, boolean outer) {
		double g = offAxis(at);
		if (outer && g <= 8) {
			int y0 = at.base;
			for (int h = 1; h <= 32; h++) {
				if (h <= 24 || Math.hypot(h - 24, g) < 8) {
					c.set(y0 + h, s.air);
				}
			}
		} else if (!outer && g <= 6) {
			c.fill(at.base + 1, at.base + 14, s.air);
		}
	}

	// the sand and the undercroft

	/** Whether a lift shaft goes through here, from blocks off the arena's middle. */
	static boolean lift(double lx, double lz) {
		return Math.floorMod((int) Math.floor(lx) - 6, 24) < 3 && Math.floorMod((int) Math.floor(lz) - 2, 20) < 3 && Math.abs(lz) > 6
			&& (lx * lx) / ((SAND_A - 8.0) * (SAND_A - 8.0)) + (lz * lz) / ((SAND_B - 8.0) * (SAND_B - 8.0)) < 1;
	}

	private static void floor(Column c, At at, Stone s) {
		int y0 = at.base, ix = (int) Math.floor(at.lx), iz = (int) Math.floor(at.lz);
		c.set(y0, Math.floorMod(iz, 3) == 0 ? s.rake : s.sand);
		c.set(y0 - 1, s.deck);
		boolean rim = at.edge < 2, corridor = Math.abs(at.lz) <= 3, shaft = lift(at.lx, at.lz);
		for (int level = 0; level < LEVELS; level++) {
			int floor = y0 - 1 - LEVEL * (level + 1);
			c.set(floor, s.brick);
			for (int h = 1; h < LEVEL; h++) {
				int y = floor + h;
				BlockState state = s.air;
				if (rim) {
					state = s.brick;
				} else if (!corridor) {
					boolean crossWall = Math.floorMod(ix, 12) == 0, alongWall = Math.floorMod(iz, 10) == 0;
					boolean door = h <= 3 && (crossWall && Math.floorMod(iz, 10) >= 4 && Math.floorMod(iz, 10) <= 6
						|| alongWall && Math.floorMod(ix, 12) >= 5 && Math.floorMod(ix, 12) <= 7);
					if (Math.abs(at.lz) <= 4) {
						state = Math.floorMod(ix, 12) >= 5 && Math.floorMod(ix, 12) <= 7 && h <= 3 ? s.air : s.bars;
					} else if ((crossWall || alongWall) && !door) {
						state = s.brick;
					}
				}
				if (state == s.air && h == LEVEL - 1 && Math.floorMod(ix, 12) == 6 && Math.floorMod(iz, 10) == 5) {
					state = s.lamp;
				}
				c.set(y, state);
			}
		}
		if (shaft && !rim) {
			c.fill(y0 - LEVEL * LEVELS, y0 - 2, s.air);
			if (Math.floorMod(ix - 6, 24) == 1 && Math.floorMod(iz - 2, 20) == 1) {
				c.fill(y0 - 7, y0 - 2, s.chain);
			}
		}
		// A ramp at each end of the long axis, from the sand down to the first floor of the undercroft.
		double far = Math.abs(at.lx);
		if (Math.abs(at.lz) <= 4 && far >= 200 && far <= 262) {
			int ramp = y0 - 1 - (int) Math.round((262 - far) / 62.0 * LEVEL);
			c.fill(ramp + 1, y0, s.air);
			c.set(ramp, s.deck);
		}
	}

	/** A lift platform with a crate on it, rising from the bottom floor to just under the sand and going down again. */
	private static void rise(Scene scene, Stone s) {
		Xf low = Xf.at(-1.5, 0, -1.5).scale(3f, 0.25f, 3f), lowCrate = Xf.at(-0.5, 0.25, -0.5);
		Xf high = Xf.at(-1.5, LEVEL * LEVELS - 2, -1.5).scale(3f, 0.25f, 3f), highCrate = Xf.at(-0.5, LEVEL * LEVELS - 1.75, -0.5);
		BlockDisplayElement platform = scene.add(Displays.block(s.deck, low)), crate = scene.add(Displays.block(s.crate, lowCrate));
		boolean[] up = {false};
		scene.every(160, () -> {
			up[0] = !up[0];
			scene.tween(platform, up[0] ? high : low, 80);
			scene.tween(crate, up[0] ? highCrate : lowCrate, 80);
		});
	}
}
