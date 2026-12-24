package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Noise;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The streets of the people who build the pyramid of F11: mud brick, one main street with a drain down the middle of it, and lanes. There
 * are long halls with forty places to sleep in each, houses with a yard in front and a stair to the roof, a bakery with a yard of silos,
 * the rope walk, the coppersmiths and the house of whoever ran it all. Every door stands open and every oven is cold.
 *
 * <p>{@code u} is blocks east and {@code v} blocks south of its north west corner. In a lot {@code a} runs along its front, {@code b} in
 * from it.
 */
public final class WorkTown {
	public static final int WIDTH = 288, DEPTH = 168;
	/** The main street: its first and its last row. */
	static final int STREET = 80, STREET_TO = 88;

	/** What a lot is laid by. */
	@FunctionalInterface
	private interface Lay {
		void at(Column c, Lot lot, int a, int b);
	}

	/** A piece of ground with something on it: its low corner, how wide its front is, how deep it is, which side its front is on and a number of its own. */
	public record Lot(String kind, int u, int v, int wide, int deep, Direction front, int number) {
		boolean across() {
			return front.getAxis() == Direction.Axis.X;
		}

		int lastU() {
			return u + (across() ? deep : wide) - 1;
		}

		int lastV() {
			return v + (across() ? wide : deep) - 1;
		}

		/** Which way is in from the street, and which way is right for somebody who goes in. */
		Direction in() {
			return front.getOpposite();
		}

		Direction right() {
			return in().getClockWise();
		}
	}

	final long seed;
	public final int x, z, base;
	private final Pyramid.Palette p;
	private final List<Lot> lots = new ArrayList<>();
	private final Map<Long, List<Lot>> near = new HashMap<>();
	private final Map<String, Lay> kinds = new HashMap<>();
	private final BlockState air = Blocks.AIR.defaultBlockState(), mud = Blk.of("packed_mud"), slab = Blk.of("mud_brick_slab"), top = Blk.of("mud_brick_slab[type=top]"), post = Blk.of("stripped_oak_log"),
		plank = Blk.of("oak_slab[type=top]"), low = Blk.of("oak_slab"), pot = Blk.of("decorated_pot"), basket = Blk.of("composter"), cloth = Blk.of("white_wool"), grey = Blk.of("light_gray_wool"), hay = Blk.of("hay_block"),
		candle = Blk.of("candle[candles=2,lit=true]"), glow = Blk.of("light[level=11]"), dim = Blk.of("light[level=8]"), lantern = Blk.of("lantern"), ash = Blk.of("light_gray_concrete_powder"), fence = Blk.of("oak_fence"),
		water = Blk.of("water"), jar = Blk.of("cauldron"), stone = Blk.of("sandstone_slab"), anvil = Blk.of("smithing_table"), copper = Blk.of("cut_copper"), brown = Blk.of("brown_carpet"), white = Blk.of("white_carpet");
	private final BlockState box = Blk.of("barrel[facing=up]");
	private final BlockState[] stand = new BlockState[4], stair = new BlockState[4], logs = new BlockState[4], doorLow = new BlockState[4], doorHigh = new BlockState[4], furnace = new BlockState[4], ladder = new BlockState[4];

	WorkTown(long seed, int x, int z, int base, Pyramid.Palette palette) {
		this.seed = seed;
		this.x = x;
		this.z = z;
		this.base = base;
		this.p = palette;
		for (Direction way : Direction.Plane.HORIZONTAL) {
			int i = way.get2DDataValue();
			stair[i] = Blk.of("mud_brick_stairs[facing=" + way.getName() + "]");
			logs[i] = Blk.of("stripped_oak_log[axis=" + way.getAxis().getName() + "]");
			doorLow[i] = Blk.of("oak_door[half=lower,open=true,hinge=left,facing=" + way.getName() + "]");
			doorHigh[i] = Blk.of("oak_door[half=upper,open=true,hinge=left,facing=" + way.getName() + "]");
			furnace[i] = Blk.of("furnace[facing=" + way.getName() + "]");
			ladder[i] = Blk.of("ladder[facing=" + way.getName() + "]");
			stand[i] = Blk.of("lectern[facing=" + way.getName() + "]");
		}
		kinds.put("hall", this::hall);
		kinds.put("house", this::house);
		kinds.put("bakery", this::bakery);
		kinds.put("silos", this::silos);
		kinds.put("smiths", this::smiths);
		kinds.put("rope", this::rope);
		kinds.put("yard", this::yard);
		kinds.put("great", this::great);
		plan();
	}

	/** Who lives where. North of the street everything opens south to it, and south of it north. */
	private void plan() {
		for (int i = 0; i < 5; i++) {
			lot("hall", 4 + i * 13, 4, 12, 75, Direction.SOUTH);
			lot("hall", 143 + i * 13, 90, 12, 74, Direction.NORTH);
		}
		lot("bakery", 74, 45, 62, 34, Direction.SOUTH);
		lot("silos", 74, 4, 36, 62, Direction.WEST);
		for (int i = 0; i < 4; i++) {
			lot("house", 143 + i * 16, 59, 15, 20, Direction.SOUTH);
			lot("house", 143 + i * 16, 33, 15, 20, Direction.NORTH);
			lot("house", 143 + i * 16, 4, 15, 22, Direction.SOUTH);
			lot("house", 74 + i * 16, 90, 15, 20, Direction.NORTH);
			lot("house", 74 + i * 16, 116, 15, 20, Direction.SOUTH);
			lot("house", 74 + i * 16, 143, 15, 21, Direction.NORTH);
		}
		lot("great", 214, 20, 68, 59, Direction.SOUTH);
		lot("smiths", 4, 90, 64, 34, Direction.NORTH);
		lot("rope", 4, 132, 32, 64, Direction.EAST);
		lot("yard", 214, 90, 68, 74, Direction.NORTH);
	}

	private void lot(String kind, int u, int v, int wide, int deep, Direction front) {
		Lot lot = new Lot(kind, u, v, wide, deep, front, lots.size());
		lots.add(lot);
		for (int i = lot.u >> 4; i <= lot.lastU() >> 4; i++) {
			for (int j = lot.v >> 4; j <= lot.lastV() >> 4; j++) {
				near.computeIfAbsent(BlockPos.asLong(i, 0, j), k -> new ArrayList<>()).add(lot);
			}
		}
	}

	public List<Lot> lots() {
		return lots;
	}

	/** A place in a lot, {@code h} over the street, as a block of the world. */
	public BlockPos at(Lot lot, int a, int b, int h) {
		int u = switch (lot.front) {
			case SOUTH -> lot.u + a;
			case NORTH -> lot.u + lot.wide - 1 - a;
			case EAST -> lot.u + lot.deep - 1 - b;
			default -> lot.u + b;
		};
		int v = switch (lot.front) {
			case SOUTH -> lot.v + lot.deep - 1 - b;
			case NORTH -> lot.v + b;
			case EAST -> lot.v + lot.wide - 1 - a;
			default -> lot.v + a;
		};
		return new BlockPos(x + u, base + h, z + v);
	}

	SetPiece piece() {
		return SetPiece.at("The Work Streets", x + WIDTH / 2, z + DEPTH / 2, base).apron(24)
			.add(new Rect(x + WIDTH / 2, z + DEPTH / 2, WIDTH, DEPTH).reaches(8, 20).section((c, at) -> lay(c)))
			.zone("streets", WIDTH / 2 - 3, 1, (STREET + STREET_TO) / 2 - DEPTH / 2)
			.build();
	}

	private void set(Column c, int h, BlockState state) {
		c.set(base + h, state);
	}

	private void fill(Column c, int h0, int h1, BlockState state) {
		c.fill(base + h0, base + h1, state);
	}

	private double roll(long a, long b, int salt) {
		return Noise.unit(Noise.hash(seed, a, b, salt));
	}

	void lay(Column c) {
		int u = c.x - x, v = c.z - z;
		ground(c, u, v);
		List<Lot> here = near.get(BlockPos.asLong(u >> 4, 0, v >> 4));
		if (here != null) {
			for (Lot lot : here) {
				if (u >= lot.u && u <= lot.lastU() && v >= lot.v && v <= lot.lastV()) {
					int a = switch (lot.front) {
						case SOUTH -> u - lot.u;
						case NORTH -> lot.u + lot.wide - 1 - u;
						case EAST -> lot.v + lot.wide - 1 - v;
						default -> v - lot.v;
					};
					int b = switch (lot.front) {
						case SOUTH -> lot.v + lot.deep - 1 - v;
						case NORTH -> v - lot.v;
						case EAST -> lot.u + lot.deep - 1 - u;
						default -> u - lot.u;
					};
					kinds.get(lot.kind).at(c, lot, a, b);
					return;
				}
			}
		}
		street(c, u, v);
	}

	private void ground(Column c, int u, int v) {
		fill(c, -3, -1, p.sand());
		set(c, 0, Noise.at(seed + 401, u, v, 11) > 0.35 ? p.sand() : mud);
	}

	/** The main street with its drain, the wall round it all and what stands about between the houses. */
	private void street(Column c, int u, int v) {
		int edge = Math.min(Math.min(u, WIDTH - 1 - u), Math.min(v, DEPTH - 1 - v));
		boolean main = v >= STREET && v <= STREET_TO;
		if (edge < 2) {
			// A wall as thick as a man is long, with a round top. The main street and two lanes go out through it.
			boolean gate = main || Math.abs(u - 140) < 2 || Math.abs(u - 71) < 2 && v > 20;
			if (!gate) {
				fill(c, 0, edge == 1 ? 5 : 4, p.brick());
				if (edge == 0) {
					set(c, 5, slab);
				}
			} else if (main && (v == STREET || v == STREET_TO)) {
				fill(c, 0, 8, Math.floorMod(u, 2) == 0 ? p.chalk() : p.casing());
				if (edge == 0) {
					set(c, 9, lantern);
				}
			}
			return;
		}
		if (!main) {
			// Jars along the lanes that nobody's door opens on.
			if ((u == 68 || u == 73 || u == 137 || u == 142 || u == 207 || u == 213) && roll(u, v, 402) < 0.09) {
				set(c, 1, roll(v, u, 403) < 0.5 ? pot : basket);
			}
			return;
		}
		int off = v - (STREET + STREET_TO) / 2;
		if (off == 0) {
			set(c, 0, Math.floorMod(u, 7) == 3 ? p.core() : stone);
			set(c, -1, p.core());
		} else if (Math.abs(off) == 1) {
			set(c, 0, p.core());
		}
		if (Math.abs(off) == 3 && Math.floorMod(u, 24) == 12) {
			fill(c, 1, 3, post);
			set(c, 4, lantern);
		}
		// Cloth over the street for the noon, from one side to the other.
		int span = Math.floorDiv(u, 36), into = Math.floorMod(u, 36);
		if (into > 6 && into < 17 && roll(span, 1, 404) < 0.75) {
			int sag = Math.abs(off) == 4 ? 7 : 6;
			set(c, sag, into / 3 % 2 == 0 ? cloth : roll(span, 2, 405) < 0.5 ? grey : Blk.of("orange_wool"));
			if (Math.abs(off) == 4 && (into == 7 || into == 16)) {
				fill(c, 1, 6, post);
			}
		}
	}

	// walls and roofs

	private static int side(int at, int size) {
		return Math.min(at, size - 1 - at);
	}

	/** The wall of a house: brick, or brick with a coat of lime that has come off near the ground. */
	private BlockState wall(Lot lot, int along, int h, boolean limed) {
		return limed && (h > 1 || roll(along, lot.number, 406) < 0.4) && roll(along * 7L + h, lot.number, 407) > 0.06 ? p.chalk() : p.brick();
	}

	private void door(Column c, Lot lot, int h) {
		int out = lot.front.get2DDataValue();
		set(c, h, doorLow[out]);
		set(c, h + 1, doorHigh[out]);
		set(c, h + 2, logs[lot.right().get2DDataValue()]);
	}

	/** A roof of palm trunks with mud on it. */
	private void roof(Column c, Lot lot, int a, int h) {
		set(c, h, p.brick());
		if (Math.floorMod(a, 3) == 1) {
			set(c, h - 1, logs[lot.in().get2DDataValue()]);
		}
	}

	private static BlockState at(BlockState[] states, Direction way) {
		return states[way.get2DDataValue()];
	}

	// where they slept

	/** A long hall: a porch on posts, forty places to sleep in two rows and a room at the back for whoever woke them. */
	private void hall(Column c, Lot lot, int a, int b) {
		int deep = lot.deep, edge = side(a, lot.wide), porch = 9, back = deep - 13;
		boolean fallen = roll(lot.number, 1, 408) < 0.5 && Math.abs(b - 26 - 22 * roll(lot.number, 2, 409)) + Noise.at(seed + 410, a, b, 5) * 3 < 5;
		set(c, 0, b < porch ? mud : p.brick());
		if (edge == 0 || b == deep - 1) {
			fill(c, 1, b < porch ? 3 : 5, p.brick());
			if (b == porch + 4 || b > porch && Math.floorMod(b, 9) == 5 && edge == 0) {
				set(c, 4, air);
			}
			return;
		}
		if (b < porch) {
			// The porch has a low wall in front of it and a roof on four posts.
			if (b == 0) {
				if (Math.abs(a - 5.5) > 1) {
					fill(c, 1, 1, p.brick());
					set(c, 2, slab);
				}
			}
			if (b == 3 && (a == 3 || a == 8)) {
				fill(c, 1, 3, post);
			}
			if (b >= 3) {
				set(c, 4, a == 3 || a == 8 ? at(logs, lot.in()) : plank);
			}
			if (b == 7 && a == 1) {
				set(c, 1, jar);
			} else if (b == 8 && a > 8) {
				set(c, 1, pot);
			}
			return;
		}
		int arch = edge == 1 ? 5 : edge < 4 ? 6 : 7;
		if (b == porch || b == back) {
			fill(c, 1, arch, p.brick());
			if (a == 5 || a == 6) {
				fill(c, 1, 3, air);
				set(c, 4, at(logs, lot.right()));
			}
			return;
		}
		fill(c, 1, arch - 1, air);
		if (!fallen) {
			set(c, arch, p.brick());
			if (arch < 7) {
				set(c, arch + 1, slab);
			}
		} else if (roll(a, b, 411) < 0.5) {
			set(c, 1, roll(b, a, 412) < 0.5 ? slab : p.brick());
			return;
		}
		if (b < back) {
			int into = b - porch;
			if ((a == 5 || a == 6) && into % 10 == 5) {
				fill(c, 1, arch - 1, a == 5 ? post : air);
				if (a == 6) {
					set(c, 3, Blk.of("lantern[hanging=true]"));
					set(c, 4, logs[lot.right().get2DDataValue()]);
				}
			}
			if (a < 5 || a > 6) {
				// A raised place each, two blocks wide, with a mat on it and a stone for the head.
				int place = into / 3;
				if (into % 3 != 2 && into > 1 && b < back - 1) {
					set(c, 1, slab);
					boolean head = edge == 1;
					if (into % 3 == 0 && edge < 5) {
						set(c, 1, head ? p.brick() : top);
						if (!head) {
							set(c, 2, roll(place, a > 6 ? 3 : 2, 414) < 0.5 ? white : brown);
						}
					}
				}
			}
			return;
		}
		// The room at the back: a table, a bed of its own and the only chair.
		int into = b - back;
		if (into == 3 && a == 2) {
			set(c, 1, candle);
			set(c, 2, glow);
		} else if (into > 4 && into < 9 && a >= 8 && a <= 9) {
			set(c, 1, top);
			set(c, 2, white);
		} else if (into >= 6 && into <= 7 && a >= 2 && a <= 4) {
			set(c, 1, plank);
			if (a == 3 && into == 6) {
				set(c, 2, candle);
			}
		} else if (into == 10 && a == 5) {
			set(c, 1, box);
		} else if (into == 9 && a == 5 && lot.number == 0) {
			set(c, 1, at(stand, lot.front));
		} else if (into == 10 && a % 2 == 0) {
			set(c, 1, pot);
		}
	}

	// where they lived

	/** A house: a yard with an oven in it, a stair up its side to the roof, and two rooms behind. */
	private void house(Column c, Lot lot, int a, int b) {
		boolean limed = roll(lot.number, 3, 415) < 0.55, turned = roll(lot.number, 4, 416) < 0.5, tall = roll(lot.number, 5, 417) < 0.35;
		int wide = lot.wide, deep = lot.deep, front = 8, i = turned ? wide - 1 - a : a, edge = side(a, wide);
		Direction in = lot.in();
		set(c, 0, b < front ? mud : p.brick());
		if (b < front) {
			yard(c, lot, i, a, b, front, limed, edge, in);
			return;
		}
		int partition = 9;
		boolean wall = edge == 0 || b == front || b == deep - 1;
		if (!wall) {
			fill(c, 1, 4, air);
		}
		roof(c, lot, a, 5);
		if (wall) {
			fillWall(c, lot, a + b, 1, 5, limed);
			if (b == front && i == 5) {
				door(c, lot, 1);
			} else if (b == front && (i == 3 || i == 7 || i == 11)) {
				set(c, 3, air);
			}
			set(c, 6, i == 1 && b == front ? air : slab);
		} else if (i == partition) {
			fillWall(c, lot, a + b, 1, 4, limed);
			if (b == front + 4) {
				fill(c, 1, 2, air);
			}
		} else if (i < partition) {
			// The room for the day: a post, a bench along the back, a lamp and jars.
			if (i == 5 && b == front + 5) {
				fill(c, 1, 4, post);
			} else if (b == deep - 2) {
				set(c, 1, i < 5 ? slab : i == 7 ? pot : air);
				if (i == 5) {
					set(c, 1, p.brick());
					set(c, 2, candle);
					set(c, 3, glow);
				}
			} else if (i == 1 && b > front + 2 && b < deep - 4) {
				set(c, 1, b % 2 == 0 ? pot : basket);
			} else if (i >= 6 && i <= 7 && b == front + 8 && deep > 20) {
				set(c, 1, low);
			}
		} else {
			// The room for the night.
			int at = b - front - 1;
			if (at % 4 != 3 && at % 4 != 0 && b < deep - 2 && i > partition + 1) {
				set(c, 1, slab);
				if (at % 4 == 1) {
					set(c, 1, top);
					set(c, 2, roll(at, lot.number, 418) < 0.5 ? white : Blk.of("orange_carpet"));
				}
			} else if (i == partition + 1 && b == front + 2) {
				set(c, 1, candle);
				set(c, 2, dim);
			}
		}
		if (!wall || edge > 0) {
			top(c, lot, i, a, b, front, tall, limed);
		}
	}

	private void fillWall(Column c, Lot lot, int along, int h0, int h1, boolean limed) {
		for (int h = h0; h <= h1; h++) {
			set(c, h, h == h1 && limed ? p.brick() : wall(lot, along, h, limed));
		}
	}

	/** The yard of a house, from the street to its front wall. */
	private void yard(Column c, Lot lot, int i, int a, int b, int front, boolean limed, int edge, Direction in) {
		if (b == 0 || edge == 0) {
			fillWall(c, lot, a + b, 1, 3, limed);
			if (b == 0 && i == 7) {
				door(c, lot, 1);
			} else {
				set(c, 4, slab);
			}
			return;
		}
		if (i == 1 && b >= front - 5) {
			// Five steps to the roof, up the side wall.
			int h = b - front + 6;
			fill(c, 1, h - 1, p.brick());
			set(c, h, at(stair, in));
			return;
		}
		int kind = lot.number % 4;
		if (i >= 11 && i <= 13 && b >= front - 3) {
			// The oven, like a hive, and cold.
			boolean corner = (i == 11 || i == 13) && b == front - 3;
			fill(c, 1, i == 12 && b == front - 2 ? 3 : corner ? 1 : 2, p.brick());
			if (i == 12 && b == front - 3) {
				set(c, 1, at(furnace, lot.front));
				set(c, 2, p.brick());
			}
			if (!(i == 12 && b == front - 2) && !corner) {
				set(c, 3, slab);
			}
		} else if (kind == 0 && i >= 3 && i <= 9 && b >= front - 4) {
			set(c, 3, i % 2 == 0 ? cloth : grey);
			if ((i == 3 || i == 9) && b == front - 4) {
				fill(c, 1, 2, post);
			}
		} else if (kind == 1 && i == 4 && b == 3) {
			set(c, 0, Blk.of("rooted_dirt"));
			fill(c, 1, 4, Blk.of("mangrove_log"));
			set(c, 5, Blk.of("azalea_leaves[persistent=true]"));
		} else if (kind == 1 && Math.hypot(i - 4, b - 3) < 2.4) {
			fill(c, 4, 5, Blk.of("azalea_leaves[persistent=true]"));
		} else if (kind == 2 && b == 2 && i > 2 && i < 6) {
			set(c, 1, Blk.of("grindstone[face=floor]"));
		} else if (b == 1 && i > 9 && i % 2 == 1) {
			set(c, 1, pot);
		} else if (kind == 3 && i == 4 && b < 6 && b > 1) {
			// A line of washing.
			if (b == 2 || b == 5) {
				fill(c, 1, 2, fence);
			} else {
				set(c, 2, cloth);
			}
			set(c, 3, fence);
		}
	}

	/** The roof, where they slept in the hot months: a hood that catches the north wind, a mat, some shade. */
	private void top(Column c, Lot lot, int i, int a, int b, int front, boolean tall, boolean limed) {
		if (tall && i >= 8 && b >= front + 3) {
			// A room up here as well.
			boolean wall = i == 8 || i == lot.wide - 1 || b == front + 3 || b == lot.deep - 1;
			if (wall) {
				fillWall(c, lot, a + b, 6, 8, limed);
				if (i == 8 && b == front + 6) {
					fill(c, 6, 7, air);
				}
			} else {
				fill(c, 6, 8, air);
				if (i == 11 && b == front + 5) {
					set(c, 6, candle);
					set(c, 7, glow);
				} else if (i > 9 && b > front + 7 && b % 2 == 0) {
					set(c, 6, basket);
				}
			}
			roof(c, lot, a, 9);
			if (wall) {
				set(c, 10, slab);
			}
			return;
		}
		int kind = (lot.number + 1) % 3;
		if (b == lot.deep - 3 && i >= 3 && i <= 5) {
			fill(c, 6, 7, p.brick());
			set(c, 8, at(stair, lot.front));
			if (i == 4) {
				set(c, 6, air);
			}
		} else if (kind == 0 && i >= 2 && i <= 6 && b >= front + 2 && b <= front + 6) {
			boolean pole = (i == 2 || i == 6) && (b == front + 2 || b == front + 6);
			if (pole) {
				fill(c, 6, 8, fence);
			}
			set(c, 9, (i + b) % 3 == 0 ? grey : cloth);
			if (i == 4 && b > front + 2 && b < front + 6) {
				set(c, 6, white);
			}
		} else if (kind == 1 && i > 2 && i < 6 && b == front + 4) {
			set(c, 6, i == 4 ? pot : hay);
		}
	}

	// bread

	/** The bakery: rows of moulds set in beds of ash, six ovens along the back and a long table with the lids still on it. */
	private void bakery(Column c, Lot lot, int a, int b) {
		int edge = side(a, lot.wide);
		set(c, 0, mud);
		if (edge == 0 || b == 0 || b == lot.deep - 1) {
			boolean gate = b == 0 && Math.abs(a - lot.wide / 2) < 3;
			if (!gate) {
				fill(c, 1, 3, p.brick());
				set(c, 4, slab);
			} else if (Math.abs(a - lot.wide / 2) == 2) {
				fill(c, 1, 4, post);
				set(c, 5, low);
			} else {
				set(c, 5, low);
			}
			return;
		}
		if (b >= lot.deep - 12) {
			if (a == 1 && b > lot.deep - 6) {
				set(c, 1, box);
			} else if (a == 1 && b == lot.deep - 8) {
				set(c, 1, at(stand, lot.front));
			}
			// A roof over the ovens, open in front.
			if (b == lot.deep - 12 && a % 10 == 5) {
				fill(c, 1, 5, post);
			}
			set(c, 6, a % 10 == 5 ? at(logs, lot.in()) : Math.floorMod(b, 4) == 0 ? air : plank);
			int oven = Math.floorMod(a - 3, 10), row = b - (lot.deep - 6);
			if (oven < 5 && a > 2 && a < lot.wide - 4 && row >= 0) {
				double r = Math.hypot(oven - 2, row - 2);
				if (r < 2.9) {
					fill(c, 1, r < 1.2 ? 4 : r < 2.1 ? 3 : 2, p.brick());
				}
				if (oven == 2 && row == 0) {
					set(c, 1, at(furnace, lot.front));
					set(c, 2, p.brick());
				}
			} else if (row == -1 && oven == 2 && a > 2 && a < lot.wide - 4) {
				set(c, 0, ash);
			} else if (b == lot.deep - 9 && a > 5 && a < lot.wide - 6) {
				set(c, 1, a % 7 == 3 ? post : plank);
				if (a % 5 == 1) {
					set(c, 2, Blk.of("flower_pot"));
				} else if (a % 11 == 4) {
					set(c, 2, candle);
				}
			}
			return;
		}
		// The beds: a trench of ash with a mould in every other place.
		int bed = Math.floorMod(a - 4, 9);
		if (a > 3 && a < lot.wide - 4 && bed < 5 && b >= 4 && b <= lot.deep - 17 && Math.abs(a - lot.wide / 2) > 3) {
			set(c, 0, ash);
			if (bed % 2 == 0 && b % 2 == 0 && roll(a, b, 420) < 0.8) {
				set(c, 1, Blk.of("flower_pot"));
			}
		} else if (b == lot.deep - 15 && edge > 2 && a % 12 == 6) {
			set(c, 1, hay);
		} else if (b == 2 && edge > 1 && edge < 8) {
			set(c, 1, edge % 2 == 0 ? pot : basket);
		}
	}

	/** Eight silos like hives, each with a door at the top for the grain and one at its foot for the people. */
	private void silos(Column c, Lot lot, int a, int b) {
		set(c, 0, mud);
		int edge = side(a, lot.wide), end = side(b, lot.deep);
		if (edge == 0 || end == 0) {
			if (!(b == 0 && Math.abs(a - lot.wide / 2) < 2)) {
				fill(c, 1, 2, p.brick());
				set(c, 3, slab);
			}
			return;
		}
		int across = lot.wide / 3, along = lot.deep / 5, i = Math.clamp(a / across, 0, 2), j = Math.clamp(b / along, 0, 4);
		double da = a - (i + 0.5) * across + 0.5, db = b - (j + 0.5) * along + 0.5, r = Math.hypot(da, db), wide = 4.6;
		if (i == 1 && j == 2) {
			return;
		}
		if (r < wide) {
			int high = (int) Math.round(9.5 * Math.sqrt(Math.max(0, 1 - Math.pow(r / (wide + 0.35), 2.6)))) + 1;
			boolean shell = r > wide - 1.3;
			fill(c, 1, high, shell || r > 1.2 ? p.brick() : hay);
			if (!shell) {
				fill(c, 1, 2, hay);
			}
			if (db > -0.6 && db < 0.6 && Math.abs(Math.abs(da) - (wide - 0.6)) < 0.7 && da > 0) {
				fill(c, 1, 2, air);
				set(c, 3, at(logs, lot.in()));
			}
			if (r < 0.8) {
				set(c, high + 1, slab);
			}
		} else if (r < wide + 1 && Math.abs(db) < 0.6 && da < 0) {
			fill(c, 1, 5, fence);
		}
	}

	// work

	/** The coppersmiths: a row of open sheds, each with a hearth, a block and the thing that was on it. */
	private void smiths(Column c, Lot lot, int a, int b) {
		set(c, 0, mud);
		int edge = side(a, lot.wide), shed = a / 16, i = a % 16, back = lot.deep - 1;
		if (b == back || edge == 0) {
			fill(c, 1, 4, p.brick());
			set(c, 5, slab);
			return;
		}
		if (b < lot.deep - 15) {
			// The yard before them, with charcoal, copper in lumps and saws as long as a man.
			double heap = 3.4 - Math.hypot(i - 8, b - 9) * 0.9;
			if (shed % 2 == 0 && heap >= 1) {
				fill(c, 1, (int) heap, Blk.of("coal_block"));
			} else if (shed % 2 == 1 && i > 3 && i < 12 && b >= 7 && b <= 10) {
				if (b == 7 || b == 10) {
					set(c, 1, i % 4 == 0 ? post : low);
				} else if (i > 5 && i < 10) {
					set(c, 1, i % 2 == 0 ? copper : Blk.of("copper_block"));
				}
			} else if (b == 0 && i % 8 == 0) {
				fill(c, 1, 2, p.brick());
			}
			return;
		}
		int into = b - (lot.deep - 15);
		if (i == 0) {
			fill(c, 1, 4, into == 0 || into % 5 == 0 ? post : p.brick());
		} else if (into == 0 && i == 8) {
			fill(c, 1, 4, post);
		}
		set(c, 5, i % 4 == 0 ? at(logs, lot.in()) : plank);
		if (i == 0) {
			return;
		}
		if (into >= 9 && into <= 11 && i >= 6 && i <= 9) {
			boolean rim = into != 10 || i == 6 || i == 9;
			fill(c, 1, 2, rim ? p.brick() : air);
			if (!rim) {
				set(c, 1, Blk.of("coal_block"));
				set(c, 5, air);
			}
		} else if (into == 5 && i == 8) {
			set(c, 1, anvil);
		} else if (into == 5 && i == 10) {
			set(c, 1, jar);
		} else if (into == 13 && i > 1 && i < 15) {
			set(c, 1, plank);
			set(c, 2, i % 5 == 2 ? Blk.of("lightning_rod[facing=" + lot.right().getName() + "]") : i % 5 == 4 ? candle : air);
		} else if (into == 12 && i == 13) {
			set(c, 1, glow);
		} else if (into == 12 && i == 3 && shed % 2 == 1) {
			set(c, 1, box);
		}
	}

	/** The rope walk: a shed sixty four long, with four ropes still on the wheel at one end and the sledge at the other. */
	private void rope(Column c, Lot lot, int a, int b) {
		set(c, 0, mud);
		int edge = side(a, lot.wide);
		boolean shed = a >= 8 && a < 24;
		if (!shed) {
			// Coils ready to go, and flax hung up to dry.
			int i = a < 8 ? a : lot.wide - 1 - a, j = Math.floorMod(b, 10);
			double r = Math.hypot(i - 3, j - 4);
			if (b < lot.deep - 3 && b > 2 && r < 2.6 && r > 1 && roll(b / 10, a < 8 ? 1 : 2, 421) < 0.7) {
				fill(c, 1, roll(b / 10, a < 8 ? 3 : 4, 422) < 0.5 ? 1 : 2, Blk.of("brown_wool"));
			}
			return;
		}
		int i = a - 8;
		if ((i == 0 || i == 15) && b % 8 == 0) {
			fill(c, 1, 4, post);
		}
		set(c, 5, b % 8 == 0 ? at(logs, lot.right()) : i % 5 == 2 && b % 8 > 2 && b % 8 < 6 ? air : plank);
		if (i % 4 == 2) {
			if (b == 3 || b == lot.deep - 5) {
				fill(c, 1, 2, post);
			} else if (b > 3 && b < lot.deep - 5) {
				set(c, 2, lot.across() ? p.ropeX() : p.ropeZ());
				if (b % 16 == 11) {
					set(c, 1, fence);
				}
			}
		}
		if (b == 2 && i > 0 && i < 15) {
			fill(c, 1, 3, i % 4 == 2 ? post : i % 2 == 0 ? low : air);
		} else if (b % 16 == 8 && i == 8) {
			set(c, 4, Blk.of("lantern[hanging=true]"));
		}
	}

	/** The yard of the dressers: stones on rollers in rows, some with two smooth sides and some with five, and chips up to the ankles. */
	private void yard(Column c, Lot lot, int a, int b) {
		double chips = Noise.at(seed + 423, a, b, 9);
		set(c, 0, chips > 0.1 ? p.casing() : p.sand());
		int i = Math.floorMod(a - 4, 10), j = Math.floorMod(b - 6, 11), x0 = Math.floorDiv(a - 4, 10), z0 = Math.floorDiv(b - 6, 11);
		if (a < 4 || b < 6 || a > lot.wide - 5 || b > lot.deep - 6 || Math.abs(a - lot.wide / 2) < 4) {
			return;
		}
		double r = roll(x0 * 31L + z0, lot.number, 424);
		if (r < 0.62) {
			if (i < 5 && j < 5) {
				set(c, 1, i == 1 || i == 3 ? at(logs, lot.in()) : air);
				int done = 2 + (int) (roll(z0, x0, 425) * 3);
				for (int h = 2; h <= 4; h++) {
					set(c, h, i <= done && (j < 4 || h > 2) ? p.casing() : p.core());
				}
				if (i == 2 && j == 0) {
					set(c, 3, p.marked());
				}
			} else if (i == 6 && j == 2) {
				set(c, 1, r < 0.2 ? basket : r < 0.4 ? Blk.of("grindstone[face=floor]") : air);
			}
		} else if (r < 0.78) {
			// Shade for six, with a jar in it.
			boolean pole = (i == 0 || i == 7) && (j == 0 || j == 7);
			if (pole) {
				fill(c, 1, 3, post);
			}
			if (i < 8 && j < 8) {
				set(c, 4, (i + j) % 3 == 0 ? grey : cloth);
				if (i == 3 && j == 4) {
					set(c, 1, jar);
				} else if (j == 5 && i > 0 && i < 7) {
					set(c, 1, slab);
				}
			}
		} else if (roll(a, b, 426) < 0.09) {
			set(c, 1, stone);
		}
	}

	// the great house

	/**
	 * Where whoever ran it lived: a garden with a pool, a porch of eight painted columns and a hall behind it with a room to each side. The
	 * plan of the whole pyramid is on the floor of the hall, and somebody has walked across it with paint on his feet.
	 */
	private void great(Column c, Lot lot, int a, int b) {
		int wide = lot.wide, deep = lot.deep, edge = side(a, wide), house = 33, mid = Math.abs(2 * a - wide + 1) / 2;
		set(c, 0, mud);
		if (edge == 0 || b == 0 || b == deep - 1) {
			if (b == 0 && mid < 3) {
				if (mid == 2) {
					fill(c, 1, 5, p.painted());
				}
				set(c, 6, p.casing());
				return;
			}
			fillWall(c, lot, a + b, 1, 4, true);
			set(c, 5, slab);
			return;
		}
		if (b < house) {
			garden(c, lot, a, b, mid, house);
			return;
		}
		int in = b - house, room = side(a, wide) - 3;
		if (room < 0) {
			return;
		}
		set(c, 0, p.casing());
		if (in < 5) {
			// The porch.
			if (in == 1 && Math.floorMod(a - wide / 2 + 28, 8) < 1 && room >= 0) {
				fill(c, 1, 6, p.painted());
				set(c, 1, p.casing());
				set(c, 6, p.casing());
			}
			set(c, 7, p.casing());
			set(c, 8, in == 0 ? p.casing() : slab);
			if (in == 0) {
				set(c, 0, at(stair, lot.in()));
				set(c, 9, slab);
			}
			return;
		}
		int back = deep - 3 - house;
		if (in > back) {
			return;
		}
		boolean outer = room == 0 || in == 5 || in == back, inner = mid == 14;
		if (outer || inner) {
			fillWall(c, lot, a + b, 1, 7, true);
			set(c, 1, p.painted());
			set(c, 8, slab);
			if (in == 5 && mid < 2 || inner && Math.abs(in - 14) < 2) {
				fill(c, 1, 4, air);
				set(c, 5, p.casing());
			} else if (in == 5 && mid % 8 == 5) {
				fill(c, 3, 4, air);
			}
			return;
		}
		fill(c, 1, 6, air);
		roof(c, lot, a, 7);
		if (mid < 14) {
			int pr = Math.max(mid, Math.abs(in - 14));
			set(c, 0, pr == 8 || pr < 8 && mid == Math.abs(in - 14) ? p.painted() : pr < 5 ? p.core() : p.casing());
			if (mid == 10 && Math.abs(in - 14) == 5) {
				fill(c, 1, 6, p.painted());
				set(c, 1, p.casing());
			}
			if (mid == 0 && in == 14) {
				set(c, 6, Blk.of("lantern[hanging=true]"));
			}
			if (in == back - 1 && mid % 6 == 3) {
				set(c, 1, p.casing());
				set(c, 2, candle);
				set(c, 3, glow);
			}
			return;
		}
		// The rooms at the sides: one to sleep in and one full of drawings nobody can read.
		if (a >= wide / 2 && (in == 6 && mid > 18 && mid < 22 || in == 12 && mid == 16)) {
			set(c, 1, in == 12 ? at(stand, lot.front) : box);
			return;
		}
		boolean left = a < wide / 2;
		int i = mid - 15;
		if (left) {
			if (in > 9 && in < 13 && i > 3 && i < 9) {
				set(c, 1, i == 8 ? p.casing() : top);
				if (i < 8) {
					set(c, 2, white);
				}
			} else if (in == back - 1 && i % 3 == 1) {
				set(c, 1, pot);
			} else if (in == 7 && i == 1) {
				set(c, 1, candle);
				set(c, 2, glow);
			}
		} else if (i > 1 && in > 8 && in % 5 < 2 && in < back - 2) {
			set(c, 1, i % 4 == 2 ? post : plank);
			set(c, 2, i % 4 == 0 ? Blk.of("white_carpet") : i % 7 == 3 ? candle : air);
		} else if (in == 7 && i == 1) {
			set(c, 1, candle);
			set(c, 2, glow);
		} else if (room == 1) {
			fill(c, 1, 3, in % 3 == 0 ? post : Blk.of("chiseled_bookshelf[facing=" + lot.right().getOpposite().getName() + "]"));
		}
	}

	/** A pool with a palm at each corner, beds of flowers and a path from the gate to the porch on both sides of it. */
	private void garden(Column c, Lot lot, int a, int b, int mid, int house) {
		int pool = Math.min(9 - mid, Math.min(b - 8, house - 9 - b));
		if (pool >= 0) {
			set(c, 0, p.casing());
			if (pool > 0) {
				set(c, -2, p.casing());
				fill(c, -1, 0, water);
				if (pool > 1 && roll(a, b, 430) < 0.07) {
					set(c, 1, Blk.of("lily_pad"));
				}
			}
			return;
		}
		if (mid < 3 || b == house - 4 || b == 4 || mid == 12) {
			set(c, 0, p.core());
			return;
		}
		set(c, 0, Blk.of("grass_block"));
		boolean tree = (mid == 16 || mid == 26) && (b == 9 || b == 18 || b == 27);
		double near = Math.hypot(Math.abs(mid - 21) - 5, Math.floorMod(b - 9 + 4, 9) - 4);
		if (tree) {
			fill(c, 1, 6, Blk.of("jungle_log"));
			set(c, 7, Blk.of("jungle_leaves[persistent=true]"));
		} else if (near < 3.3 && b > 5 && b < house - 2) {
			set(c, near < 1.6 ? 7 : 6, Blk.of("jungle_leaves[persistent=true]"));
			set(c, 1, roll(a, b, 431) < 0.4 ? Blk.of("cornflower") : Blk.of("short_grass"));
		} else {
			set(c, 1, roll(a, b, 432) < 0.12 ? Blk.of("oxeye_daisy") : roll(a, b, 433) < 0.3 ? Blk.of("short_grass") : air);
		}
	}
}
