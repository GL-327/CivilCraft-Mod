package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Noise;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The quarry of F11. It is cut into the west side of a chalk cliff in benches ten blocks high, wherever the stone was good. A way for the
 * sledges goes up through the middle of it to the last bench. On its floor lies one stone as long as a street, with a trench round it and
 * a crack across it, and nobody ever finished it.
 *
 * <p>{@code u} is blocks in from its mouth in the west, {@code v} blocks from its north side.
 */
public final class Quarry {
	public static final int LONG = 300, DEEP = 192, CLIFF = 60, BENCH = 10;
	/** The way up: its middle, half its width, where it begins and how many blocks along it take it one up. */
	static final int WAY = 122, WAY_HALF = 3, WAY_FROM = 70, WAY_RUN = 3;
	/** The great stone: its low corner, how long and how wide it is and how high it stands in its trench. */
	static final int STONE_U = 26, STONE_V = 44, STONE_LONG = 74, STONE_WIDE = 13, STONE_HIGH = 9, TRENCH = 3;
	/** The size of the squares the benches are cut in. */
	private static final int CELL = 11;

	final long seed;
	/** Its low corner. */
	public final int x, z, base;
	private final Pyramid.Palette p;
	private final BlockState air = Blocks.AIR.defaultBlockState(), logX = Blk.of("stripped_oak_log[axis=x]"), logZ = Blk.of("stripped_oak_log[axis=z]"), post = Blk.of("stripped_oak_log"), plank = Blk.of("oak_slab"),
		slab = Blk.of("sandstone_slab"), silt = Blk.of("packed_mud"), basket = Blk.of("composter"), pot = Blk.of("decorated_pot"), copper = Blk.of("cut_copper"), cloth = Blk.of("white_wool"),
		lantern = Blk.of("lantern"), half = Blk.of("mud_brick_slab"), wedge = Blk.of("oak_trapdoor[open=true,facing=south]");

	Quarry(long seed, int x, int z, int base, Pyramid.Palette palette) {
		this.seed = seed;
		this.x = x;
		this.z = z;
		this.base = base;
		this.p = palette;
	}

	SetPiece piece() {
		return SetPiece.at("The Quarry", x + LONG / 2, z + DEEP / 2, base).sheer()
			.add(new Rect(x + LONG / 2, z + DEEP / 2, LONG, DEEP).reaches(14, CLIFF + 24).section((c, at) -> lay(c)))
			.zone("quarry", 14 - LONG / 2, 1, 20)
			.build();
	}

	/** A place in it as a block of the world. */
	public BlockPos at(int u, int v, int h) {
		return new BlockPos(x + u, base + h, z + v);
	}

	private double roll(long a, long b, int salt) {
		return Noise.unit(Noise.hash(seed, a, b, salt));
	}

	/** How many benches the stone still stands at a place. */
	private int benches(int u, int v) {
		int i = Math.floorDiv(u, CELL), j = Math.floorDiv(v, CELL);
		double cu = (i + 0.5) * CELL, cv = (j + 0.5) * CELL;
		// The mouth is wide and the back is narrow, and the floor takes a bite out of the north for the great stone.
		double in = cu - 96 - 22 * Noise.at(seed + 301, cu, cv, 60), side = Math.max(34 - cv - 22, cv - 158) + 20 * Noise.at(seed + 302, cu, cv, 48);
		double far = Math.max(in, side * 1.25 + Math.max(0, cu - 60) * 0.12);
		int max = CLIFF / BENCH;
		return (int) Math.clamp(Math.ceil(far / 27 + 0.7 * roll(i, j, 303) - 0.35), 0, max);
	}

	/** How high the way up is at a place along it. */
	static int way(int u) {
		return Math.clamp((u - WAY_FROM) / WAY_RUN, 0, CLIFF);
	}

	private static boolean onWay(int u, int v) {
		return u >= WAY_FROM && Math.abs(v - WAY) <= WAY_HALF && u < LONG - 6;
	}

	/** How high the stone stands at a column, over the desert. */
	int top(int wx, int wz) {
		int u = wx - x, v = wz - z;
		if (onWay(u, v)) {
			return way(u);
		}
		return stone(u, v) >= 0 ? 0 : benches(u, v) * BENCH;
	}

	/** How far inside the trench of the great stone a place is: 0 at its outer edge, {@link #TRENCH} and more on the stone itself, less than 0 outside. */
	private static int stone(int u, int v) {
		return Math.min(Math.min(u - STONE_U + TRENCH, STONE_U + STONE_LONG - 1 + TRENCH - u), Math.min(v - STONE_V + TRENCH, STONE_V + STONE_WIDE - 1 + TRENCH - v));
	}

	private void set(Column c, int h, BlockState state) {
		c.set(base + h, state);
	}

	private void fill(Column c, int h0, int h1, BlockState state) {
		c.fill(base + h0, base + h1, state);
	}

	/** Chalk as it was laid down: thin beds, a line of flint here and there, the good white stone in the middle of a bench. */
	private BlockState rock(int u, int v, int h) {
		int in = Math.floorMod(h - 1, BENCH);
		return in == 0 ? p.core() : in == 5 && Noise.at(seed + 304, u, h, v, 7) > 0.2 ? Blk.of("tuff") : in > 5 && in < 9 && Noise.at(seed + 305, u, v, 40) > 0.1 ? p.casing() : p.chalk();
	}

	void lay(Column c) {
		int u = c.x - x, v = c.z - z, top = benches(u, v) * BENCH, great = stone(u, v);
		if (great >= 0) {
			giant(c, u, v, great);
			return;
		}
		set(c, 0, Noise.at(seed + 306, u, v, 14) > 0.2 ? p.sand() : p.chalk());
		boolean way = onWay(u, v), beside = !way && u >= WAY_FROM - 2 && Math.abs(v - WAY) <= WAY_HALF + 1 && u < LONG - 6;
		int road = way(u);
		if (way || beside) {
			for (int h = 1; h <= Math.max(top, road); h++) {
				set(c, h, h > top ? p.brick() : rock(u, v, h));
			}
			if (way) {
				fill(c, road + 1, top + 1, air);
				set(c, road, Math.floorMod(u, 3) == 0 && Math.abs(v - WAY) < 3 ? logZ : silt);
				if (u > WAY_FROM && Math.floorMod(u - WAY_FROM, WAY_RUN) == WAY_RUN - 1 && way(u + 1) > road) {
					set(c, road + 1, half);
				}
			} else if (top < road) {
				// A wall of brick where it stands clear of a bench, with a kerb.
				set(c, road + 1, Math.floorMod(u, 9) == 0 ? post : half);
			}
			return;
		}
		for (int h = 1; h <= top; h++) {
			set(c, h, rock(u, v, h));
		}
		face(c, u, v, top);
		int level = top / BENCH;
		if (top < CLIFF) {
			work(c, u, v, top, level);
		} else if (Noise.at(seed + 307, u, v, 20) > -0.3) {
			set(c, top, p.sand());
		}
	}

	/** What the chisels left on the side of a bench: grooves at a slant, and slots along its foot where wedges went in. */
	private void face(Column c, int u, int v, int top) {
		int low = Math.min(Math.min(benches(u + 1, v), benches(u - 1, v)), Math.min(benches(u, v + 1), benches(u, v - 1))) * BENCH;
		for (int h = low + 1; h <= top; h++) {
			int in = Math.floorMod(h - 1, BENCH);
			if (in == 0 && Math.floorMod(u + v, 3) == 0) {
				set(c, h, air);
			} else if (in == 9 && Math.floorMod(u + v, 7) == 0) {
				set(c, h, p.casing());
			}
		}
	}

	/** What is on a bench: stones half cut free, stones that are free, chips and what the people cut them with. */
	private void work(Column c, int u, int v, int top, int level) {
		int i = Math.floorDiv(u, CELL), j = Math.floorDiv(v, CELL), a = Math.floorMod(u, CELL), b = Math.floorMod(v, CELL);
		boolean open = benches(i * CELL - 1, j * CELL + 5) == level || benches(i * CELL + 5, j * CELL - 1) == level;
		double kind = roll(i, j, 308);
		if (level == 0 && (u < 14 && Math.abs(v - 96) < 30 || Math.abs(v - WAY) < 8)) {
			// The mouth stays open, for the sledges.
			return;
		}
		if (kind < 0.30 && open) {
			// Four stones marked out and cut round, not yet broken off underneath.
			int s = a % 5, t = b % 5;
			if (a > 9 || b > 9) {
				return;
			}
			if (s == 0 || t == 0) {
				set(c, top, p.core());
				if (level > 0) {
					set(c, top, air);
					set(c, top - 1, p.core());
				}
			} else if (level == 0) {
				fill(c, 1, 3, p.chalk());
			}
		} else if (kind < 0.46) {
			if (a >= 2 && a <= 5 && b >= 3 && b <= 6) {
				set(c, top + 1, a == 2 || a == 5 ? logZ : air);
				fill(c, top + 2, top + 4, roll(i, j, 309) < 0.6 ? p.casing() : p.chalk());
				if (b == 6 && a == 4) {
					set(c, top + 3, p.marked());
				}
			} else if (a >= 6 && a <= 8 && b == 5) {
				set(c, top + 1, a == 6 ? plank : logX);
			}
		} else if (kind < 0.56) {
			if (a == 3 && b == 3 || a == 7 && b == 7) {
				set(c, top + 1, basket);
			} else if (a == 4 && b == 6) {
				set(c, top + 1, copper);
			} else if (roll(u, v, 310) < 0.18) {
				set(c, top + 1, slab);
			}
		} else if (kind < 0.62 && open) {
			// Shade, with the water under it.
			if ((a == 1 || a == 9) && (b == 1 || b == 9)) {
				fill(c, top + 1, top + 4, post);
			}
			if (a >= 1 && a <= 9 && b >= 1 && b <= 9) {
				set(c, top + 5, (a + b) % 4 == 0 ? Blk.of("light_gray_wool") : cloth);
				if (a > 3 && a < 7 && b == 5) {
					set(c, top + 1, a == 5 ? lantern : pot);
				}
			}
		} else if (roll(u, v, 311) < 0.03) {
			set(c, top + 1, slab);
		}
	}

	/** The stone nobody finished. It lies in its trench with its underside still part of the hill, marked out in red for the cuts that were to come. */
	private void giant(Column c, int u, int v, int in) {
		int a = u - STONE_U, b = v - STONE_V;
		if (in < TRENCH) {
			// Down to the floor of the trench by steps along its north side.
			int down = b < 0 ? Math.clamp(a + 4, 1, 5) : 5;
			fill(c, -down + 1, STONE_HIGH + 2, air);
			set(c, -down, down < 5 ? p.core() : roll(u, v, 312) < 0.2 ? p.core() : p.chalk());
			if (down == 5 && Math.floorMod(u, 12) == 6 && (b == -2 || b == STONE_WIDE + 1)) {
				// Props, and the pounders' lamps.
				set(c, -4, Blk.of("candle[candles=3,lit=true]"));
				set(c, -3, Blk.of("light[level=12]"));
			}
			if (down == 5 && a == 40 && in == TRENCH - 1) {
				fill(c, -4, STONE_HIGH - 6, b < 0 ? Blk.of("ladder[facing=north]") : Blk.of("ladder[facing=south]"));
			}
			return;
		}
		int high = STONE_HIGH - 5;
		// It narrows a little to the east, and its corners were rounded off while they waited.
		boolean rim = b == 0 || b == STONE_WIDE - 1 || a == 0 || a == STONE_LONG - 1;
		// The crack goes right across it, a bit at a slant, and is why they stopped.
		double crack = a - 45 - 0.5 * b - 1.4 * Noise.at(seed + 313, b, 0, 4);
		for (int h = -5; h <= high; h++) {
			set(c, h, Math.abs(crack) < 0.8 && h > -4 ? h > high - (b % 3 == 0 ? 1 : 2) ? air : Blk.of("tuff") : h == -5 && rim ? p.core() : p.casing());
		}
		if (Math.abs(crack) < 0.8) {
			return;
		}
		if (a % 12 == 0 && a > 0 || b == STONE_WIDE / 2) {
			set(c, high, p.painted());
		}
		if (rim && Math.floorMod(a + b, 6) == 3) {
			set(c, high, p.core());
		}
		if (Math.abs(a - 20) < 2 && b == 4) {
			set(c, high + 1, basket);
		} else if (Math.abs(a - 62) <= 2 && Math.abs(b - 6) <= 2) {
			// Somebody sat here and thought about it. The shade is still up.
			boolean corner = Math.abs(a - 62) == 2 && Math.abs(b - 6) == 2;
			if (corner) {
				fill(c, high + 1, high + 3, post);
			}
			set(c, high + 4, cloth);
			if (a == 62 && b == 6) {
				set(c, high + 1, plank);
			}
		}
	}
}
