package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Noise;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The gardens of C11 The Hanging Gardens: a stepped mountain 900 by 900 of twelve terraces, each 20 higher than
 * the one below it and 14 narrower on every side, climbing from the plain to the top of the world. The last terrace is a plateau 592
 * across with a lake, a stage lift with a tree painted on a flat, and an orchard that bears light. Every ring has a path and a garden
 * of its own, cut into plots 44 long that each grow something else. The side that faces the way in is the front and is dressed in vines,
 * niches and falls. The back is the other side of the scenery: battens, braces, ropes and weights. A stair of 20 steps joins each
 * terrace to the next, a tube of climbing water joins them too, and every corner is a pavilion.
 */
public final class HangingTerraces {
	public static final int SIZE = 900;
	public static final int HALF = SIZE / 2;
	/** How far each terrace is stepped back and how high it is. */
	public static final int RUN = 14;
	public static final int RISE = 20;
	public static final int LEVELS = 12;
	/** Where the plateau begins, in blocks in from the outer edge, and how high above the plain it stands. */
	public static final int PLATEAU = RUN * (LEVELS - 1);
	public static final int TOP = LEVELS * RISE;
	public static final int PLOT = 44;
	public static final int STAIR = 20;
	/** How many kinds of garden there are. */
	public static final int KINDS = 11;
	private static final int FALL_EVERY = 96;
	private static final int LAKE = 72;

	private HangingTerraces() {
	}

	/** The copy's own blocks: the rock the mountain is made of, the soil under every bed and the trellis. */
	public record Palette(BlockState slate, BlockState loam, BlockState trellis) {
	}

	/** The mountain, its middle 900 to 1,250 blocks out from the way in. */
	public static SetPiece terraces(long seed, int base, Palette palette) {
		int[] at = SetPiece.spot(seed, 41, 900, 1250);
		return terraces(seed, at[0], at[1], base, palette);
	}

	public static SetPiece terraces(long seed, int x, int z, int base, Palette palette) {
		Stuff s = new Stuff(seed, x, z, palette);
		SetPiece.Builder b = SetPiece.at("The Gardens", x, z, base).apron(56);
		b.add(new Rect(x, z, SIZE, SIZE).reaches(8, Math.min(TOP + 19, 319 - base)).section((c, at) -> lay(c, at, s)));
		int[] thin = s.where(s.front, 4, 150), post = s.where((s.front + 2) & 3, 6 * RUN + 5, -22);
		b.zone("subject", 0, TOP + 4, -3);
		b.zone("thin", thin[0], RISE + 2, thin[1]);
		b.zone("post", post[0], height(5) + 1, post[1]);
		return b.build();
	}

	/** The side that faces the way in: 0 east, 1 south, 2 west, 3 north. */
	public static int front(int x, int z) {
		return Math.abs(x) > Math.abs(z) ? (x > 0 ? 2 : 0) : (z > 0 ? 3 : 1);
	}

	/** How high a terrace is above the plain, from nought for the plain. */
	public static int height(int terrace) {
		return (terrace + 1) * RISE;
	}

	/** Which side the stair up to terrace {@code to} climbs on, and where along it begins. */
	public static int stairSide(int front, int to) {
		return (front + to) & 3;
	}

	public static int stairAt(int to) {
		return ((to & 1) == 0 ? -1 : 1) * (70 + 10 * (to % 4));
	}

	// blocks

	private static final class Stuff {
		final long seed;
		final int front;
		final int x;
		final int z;
		final Palette p;
		final BlockState air = Blk.of("air"), water = Blk.of("water"), grass = Blk.of("grass_block"), clay = Blk.of("clay"), mud = Blk.of("mud"), glass = Blk.of("glass"),
			soulSand = Blk.of("soul_sand"), bubbles = Blk.of("bubble_column[drag=false]"), lantern = Blk.of("lantern"), hung = Blk.of("lantern[hanging=true]"),
			chain = Blk.of("iron_chain[axis=y]"), planks = Blk.of("spruce_planks"), dark = Blk.of("dark_oak_planks"), logY = Blk.of("stripped_spruce_log[axis=y]"),
			logX = Blk.of("stripped_spruce_log[axis=x]"), logZ = Blk.of("stripped_spruce_log[axis=z]"), canvas = Blk.of("white_wool"), canvas2 = Blk.of("light_gray_wool"),
			weight = Blk.of("iron_block"), sack = Blk.of("hay_block[axis=y]"), moss = Blk.of("moss_block"), mossCarpet = Blk.of("moss_carpet"), leaves = Blk.of("oak_leaves[persistent=true]"),
			azalea = Blk.of("azalea_leaves[persistent=true]"), flowering = Blk.of("flowering_azalea_leaves[persistent=true]"), cherry = Blk.of("cherry_log[axis=y]"),
			cherryLeaves = Blk.of("cherry_leaves[persistent=true]"), oak = Blk.of("oak_log[axis=y]"), jungle = Blk.of("jungle_log[axis=y]"), jungleLeaves = Blk.of("jungle_leaves[persistent=true]"),
			spruceLog = Blk.of("spruce_log[axis=y]"), petals = Blk.of("pink_petals[facing=north,flower_amount=4]"), grassTuft = Blk.of("short_grass"), tall = Blk.of("tall_grass[half=lower]"),
			tallUp = Blk.of("tall_grass[half=upper]"), fern = Blk.of("fern"), largeFern = Blk.of("large_fern[half=lower]"), largeFernUp = Blk.of("large_fern[half=upper]"),
			sugar = Blk.of("sugar_cane[age=0]"), lily = Blk.of("lily_pad"), caneRoot = Blk.of("sand"), farmland = Blk.of("farmland[moisture=7]"), wheat = Blk.of("wheat[age=7]"),
			carrots = Blk.of("carrots[age=7]"), potatoes = Blk.of("potatoes[age=7]"), beets = Blk.of("beetroots[age=3]"), berry = Blk.of("sweet_berry_bush[age=3]"),
			vinePlant = Blk.of("cave_vines_plant[berries=true]"), vineEnd = Blk.of("cave_vines[age=20,berries=true]"), fence = Blk.of("oak_fence"), hay = Blk.of("hay_block[axis=y]"),
			pumpkin = Blk.of("carved_pumpkin[facing=south]"), coarse = Blk.of("coarse_dirt"), podzol = Blk.of("podzol"), gravel = Blk.of("gravel"), sand = Blk.of("sand"),
			dripleaf = Blk.of("big_dripleaf[facing=north,tilt=none,waterlogged=false]"), dripStem = Blk.of("big_dripleaf_stem[facing=north]"), smallDrip = Blk.of("small_dripleaf[half=lower,facing=north]"),
			smallDripUp = Blk.of("small_dripleaf[half=upper,facing=north]"), spore = Blk.of("spore_blossom"), mushroom = Blk.of("brown_mushroom"), redMushroom = Blk.of("red_mushroom"),
			azaleaBush = Blk.of("azalea"), floweringBush = Blk.of("flowering_azalea"), bamboo = Blk.of("bamboo[age=1,leaves=none,stage=0]"), bambooSmall = Blk.of("bamboo[age=1,leaves=small,stage=0]"),
			bambooBig = Blk.of("bamboo[age=1,leaves=large,stage=1]"), bambooPost = Blk.of("stripped_bamboo_block[axis=y]"), beeNest = Blk.of("bee_nest[facing=south,honey_level=0]"),
			rose = Blk.of("rose_bush[half=lower]"), roseUp = Blk.of("rose_bush[half=upper]"), peony = Blk.of("peony[half=lower]"), peonyUp = Blk.of("peony[half=upper]"),
			lilac = Blk.of("lilac[half=lower]"), lilacUp = Blk.of("lilac[half=upper]"), sunflower = Blk.of("sunflower[half=lower]"), sunflowerUp = Blk.of("sunflower[half=upper]"),
			path = Blk.of("dirt_path"), brick = Blk.of("stone_bricks"), kerbSlab = Blk.of("stone_brick_slab[type=bottom]"), kerbWall = Blk.of("stone_brick_wall"), polished = Blk.of("polished_andesite"),
			quartz = Blk.of("smooth_quartz"), quartzPillar = Blk.of("quartz_pillar[axis=y]"), quartzSlab = Blk.of("quartz_slab[type=bottom]"), campfire = Blk.of("campfire[lit=false]"),
			bench = Blk.of("spruce_stairs[facing=south,half=bottom]"), table = Blk.of("smithing_table"), barrel = Blk.of("barrel[facing=up]"), sea = Blk.of("sea_lantern"), glowBerry = Blk.of("shroomlight"),
			rodUp = Blk.of("end_rod[facing=up]"), stairE = Blk.of("spruce_stairs[facing=east,half=bottom]"), lectern = Blk.of("lectern[facing=south]"), bed = Blk.of("red_carpet"),
			skyFlat = Blk.of("lime_wool"), flatGreen = Blk.of("green_wool"), flatDark = Blk.of("green_concrete"), flatBrown = Blk.of("brown_wool"), flatLight = Blk.of("lime_concrete"),
			flatRed = Blk.of("red_wool"), orange = Blk.of("orange_wool"), trunkPaint = Blk.of("brown_terracotta"), mossyBrick = Blk.of("mossy_stone_bricks"), cracked = Blk.of("cracked_stone_bricks");
		final BlockState[][] walls;
		final BlockState[] roofs;
		final BlockState[] paths;
		final BlockState[] floors;
		final BlockState[] vines = new BlockState[4];
		final BlockState[] flowers;
		final BlockState[] pots;
		final int[][] order = new int[LEVELS * 4][KINDS];

		Stuff(long seed, int x, int z, Palette p) {
			this.seed = seed;
			this.x = x;
			this.z = z;
			this.p = p;
			this.front = front(x, z);
			for (int ring = 0; ring < LEVELS * 4; ring++) {
				Integer[] kinds = new Integer[KINDS];
				for (int j = 0; j < KINDS; j++) {
					kinds[j] = j;
				}
				final int salt = ring;
				java.util.Arrays.sort(kinds, java.util.Comparator.comparingDouble(j -> rnd(j, salt, 30)));
				for (int j = 0; j < KINDS; j++) {
					order[ring][j] = kinds[j];
				}
			}
			walls = new BlockState[][] {
				{Blk.of("stone_bricks"), Blk.of("mossy_stone_bricks"), Blk.of("stone_brick_slab[type=bottom]")},
				{Blk.of("cut_sandstone"), Blk.of("sandstone"), Blk.of("cut_sandstone_slab[type=bottom]")},
				{Blk.of("polished_andesite"), Blk.of("andesite"), Blk.of("polished_andesite_slab[type=bottom]")},
				{Blk.of("mud_bricks"), Blk.of("packed_mud"), Blk.of("mud_brick_slab[type=bottom]")},
				{Blk.of("quartz_bricks"), Blk.of("calcite"), Blk.of("quartz_slab[type=bottom]")},
				{Blk.of("tuff_bricks"), Blk.of("tuff"), Blk.of("tuff_brick_slab[type=bottom]")}};
			roofs = new BlockState[] {Blk.of("orange_terracotta"), Blk.of("oxidized_copper"), Blk.of("blue_terracotta"), Blk.of("yellow_terracotta"), Blk.of("red_terracotta"),
				Blk.of("purple_terracotta")};
			paths = new BlockState[] {Blk.of("gravel"), Blk.of("mud_bricks"), Blk.of("polished_andesite"), Blk.of("coarse_dirt"), Blk.of("smooth_sandstone"), Blk.of("cobblestone")};
			floors = new BlockState[] {Blk.of("polished_diorite"), Blk.of("smooth_sandstone"), Blk.of("polished_andesite"), Blk.of("mud_bricks"), Blk.of("smooth_quartz"), Blk.of("polished_tuff")};
			vines[0] = Blk.of("vine[west=true]");
			vines[1] = Blk.of("vine[north=true]");
			vines[2] = Blk.of("vine[east=true]");
			vines[3] = Blk.of("vine[south=true]");
			flowers = new BlockState[] {Blk.of("poppy"), Blk.of("dandelion"), Blk.of("cornflower"), Blk.of("azure_bluet"), Blk.of("oxeye_daisy"), Blk.of("allium"), Blk.of("red_tulip"),
				Blk.of("pink_tulip"), Blk.of("orange_tulip"), Blk.of("white_tulip"), Blk.of("lily_of_the_valley"), Blk.of("blue_orchid")};
			pots = new BlockState[] {Blk.of("potted_fern"), Blk.of("potted_azalea_bush"), Blk.of("potted_cornflower"), Blk.of("potted_red_tulip"), Blk.of("potted_oxeye_daisy"),
				Blk.of("potted_allium"), Blk.of("potted_flowering_azalea_bush"), Blk.of("potted_pink_tulip")};
		}

		double rnd(int a, int b, int salt) {
			return Noise.unit(Noise.hash(seed ^ (salt * 0x9E3779B1L), a, b));
		}

		int pick(int a, int b, int salt, int count) {
			return (int) (rnd(a, b, salt) * count);
		}

		/** A spot on a side of the mountain in world offsets from its middle. {@code e} is the blocks in from the outer edge. */
		int[] where(int side, int e, int u) {
			return switch (side) {
				case 0 -> new int[] {HALF - e, u};
				case 1 -> new int[] {u, HALF - e};
				case 2 -> new int[] {-(HALF - e), u};
				default -> new int[] {u, -(HALF - e)};
			};
		}
	}

	// one column

	/** Where a column is in the mountain, worked out once and handed to every part. */
	private static final class F {
		int lx, lz, ex, ez, e, k, h, d, u, side, rel, base;
		boolean xSide;
	}

	private static void lay(Column c, At at, Stuff s) {
		F f = new F();
		f.lx = (int) Math.round(at.lx);
		f.lz = (int) Math.round(at.lz);
		f.ex = HALF - Math.abs(f.lx);
		f.ez = HALF - Math.abs(f.lz);
		f.e = Math.min(f.ex, f.ez);
		f.k = Math.min(LEVELS - 1, f.e / RUN);
		f.base = at.base;
		f.h = at.base + height(f.k);
		f.xSide = f.ex <= f.ez;
		f.side = f.xSide ? (f.lx > 0 ? 0 : 2) : (f.lz > 0 ? 1 : 3);
		f.u = f.xSide ? f.lz : f.lx;
		f.d = f.e - f.k * RUN;
		f.rel = (f.side - s.front) & 3;
		c.fill(f.base + 1, f.h - 4, s.p.slate());
		c.fill(f.h - 3, f.h - 1, s.p.loam());
		if (f.k == LEVELS - 1 && f.d >= RUN) {
			plateau(c, f, s);
			return;
		}
		int cornerX = f.ex - f.k * RUN, cornerZ = f.ez - f.k * RUN;
		if (cornerX < RUN && cornerZ < RUN) {
			pavilion(c, f, s, cornerX, cornerZ);
			return;
		}
		if (f.k >= 1 && f.d <= 1) {
			face(c, f, s);
		}
		surface(c, f, s);
		if (f.k < LEVELS - 1 && f.d >= RUN - 2) {
			wallDecor(c, f, s);
		}
		stairs(c, f, s);
		lift(c, f, s);
		rope(c, f, s);
		if (f.k == 0 && f.side == s.front && f.u >= 142 && f.u <= 158 && f.d >= 2 && f.d <= 6) {
			gardenersBench(c, f, s);
		}
		if (f.k == 6 && f.side == ((s.front + 2) & 3)) {
			backstage(c, f, s);
		}
	}

	// the stairs, the lifts and what is busy

	/** Whether the stair, the lift or the way off them to terrace {@code to} is in this stretch of its side. */
	private static boolean busy(Stuff s, int to, int side, int u, int slack) {
		if (to < 1 || to >= LEVELS || side != stairSide(s.front, to)) {
			return false;
		}
		int a = stairAt(to);
		return u >= a - slack && u < a + 46 + slack;
	}

	private static int ringLimit(int terrace) {
		return HALF - (terrace + 1) * RUN - 10;
	}

	/** The long stair beside the cliff of the next terrace: four wide, one step to every block along it, with a rail on its open side. */
	private static void stairs(Column c, F f, Stuff s) {
		if (f.k >= LEVELS - 1 || f.d < 10 || f.side != stairSide(s.front, f.k + 1)) {
			return;
		}
		int i = f.u - stairAt(f.k + 1);
		if (i < 0 || i >= STAIR) {
			return;
		}
		BlockState wall = s.walls[(f.k + 1) % 6][0], trim = s.walls[(f.k + 1) % 6][1];
		int top = f.h + 1 + i;
		c.fill(f.h, top - 1, wall);
		c.set(top, i % 5 == 4 ? trim : wall);
		for (int y = top + 1; y <= top + 6; y++) {
			c.set(y, s.air);
		}
		if (f.d == 10 && i >= 2) {
			c.set(top + 1, s.kerbWall);
			if (i % 4 == 2) {
				c.set(top + 2, s.lantern);
			}
		}
		if (f.d == 13 && i % 6 == 3) {
			c.set(top + 1, Blk.of("flower_pot"));
		}
	}

	/** A glass tube of water that climbs from soul sand at the foot of a terrace to the lip of the next, with a doorway at its foot. */
	private static void lift(Column c, F f, Stuff s) {
		if (f.k >= LEVELS - 1 || f.side != stairSide(s.front, f.k + 1) || f.d < 11) {
			return;
		}
		int to = f.k + 1, du = f.u - (stairAt(to) + 34), top = f.base + height(to);
		if (du < -1 || du > 2) {
			return;
		}
		if (f.d >= 12 && du >= 0 && du <= 1) {
			c.set(f.h - 1, s.soulSand);
			c.set(f.h, s.soulSand);
			for (int y = f.h + 1; y <= top; y++) {
				c.set(y, s.bubbles);
			}
			for (int y = top + 1; y <= top + 3; y++) {
				c.set(y, s.air);
			}
			return;
		}
		boolean doorway = f.d == 11 && du == 0;
		for (int y = f.h + 1; y <= top; y++) {
			c.set(y, doorway && y <= f.h + 2 ? s.air : s.glass);
		}
		if (f.d == 11 && du == 1) {
			c.set(f.h + 3, s.sea);
		}
		if (f.d == 11 && du == 0) {
			c.set(f.h, s.paths[f.k % 6]);
		}
	}

	/** Where the rope of terrace {@code k} is, as offsets from the middle of the mountain and its height above the plain: a bell on a post at the lip. */
	public static int[] ropeSpot(int front, int k) {
		int side = stairSide(front, k), u = stairAt(k) + 24, e = k * RUN + 1;
		int[] at = switch (side) {
			case 0 -> new int[] {HALF - e, u};
			case 1 -> new int[] {u, HALF - e};
			case 2 -> new int[] {-(HALF - e), u};
			default -> new int[] {u, -(HALF - e)};
		};
		return new int[] {at[0], height(k) + 1, at[1]};
	}

	/** A post with a bell at the lip of each terrace and a chain from it down the wall to a weight, which is the rope that swaps the garden below. */
	private static void rope(Column c, F f, Stuff s) {
		if (f.k < 1 || f.k >= LEVELS || f.u != stairAt(f.k) + 24 && f.u != stairAt(f.k + 1) + 24) {
			return;
		}
		if (f.k >= 1 && f.side == stairSide(s.front, f.k) && f.u == stairAt(f.k) + 24 && f.d == 1) {
			c.fill(f.h + 1, f.h + 3, s.fence);
			c.set(f.h + 4, Blk.of("bell[attachment=floor,facing=north,powered=false]"));
		}
		if (f.k + 1 < LEVELS && f.side == stairSide(s.front, f.k + 1) && f.u == stairAt(f.k + 1) + 24 && f.d == 13) {
			int top = f.base + height(f.k + 1);
			for (int y = top; y > top - 9; y--) {
				c.set(y, s.chain);
			}
			c.set(top - 9, s.weight);
		}
	}

	// cliff faces

	/** The wall of this terrace above the one below it: lush on the front, battens and canvas on the back, a mixture on the sides. */
	private static void face(Column c, F f, Stuff s) {
		int low = f.h - RISE;
		boolean batten = f.rel == 2 || f.rel != 0 && Math.floorMod(Math.floorDiv(f.u, 44) + f.k, 3) == 0;
		BlockState[] wall = s.walls[f.k % 6];
		boolean clear = Math.abs(f.u) < ringLimit(f.k) && !busy(s, f.k, f.side, f.u, 6);
		boolean fall = f.d == 0 && clear && fallColumn(s, f.k, f.side, f.u) == 0;
		int m = Math.floorMod(f.u, 12);
		boolean niche = !batten && !fall && clear && m >= 4 && m <= 7 && fallColumn(s, f.k, f.side, f.u) > 3;
		for (int y = low + 1; y <= f.h; y++) {
			int yy = y - low;
			if (f.d == 1) {
				if (niche && yy >= 4 && yy <= 8) {
					c.set(y, s.air);
				}
				continue;
			}
			if (fall) {
				c.set(y, s.water);
			} else if (niche && yy >= 3 && yy <= 8) {
				c.set(y, yy == 3 ? wall[2] : yy == 4 ? s.pots[s.pick(f.u / 12, f.k, 11, s.pots.length)] : yy == 8 ? s.hung : s.air);
			} else {
				c.set(y, batten ? battenBlock(f, s, yy) : wallBlock(f, s, wall, yy));
			}
		}
	}

	private static BlockState wallBlock(F f, Stuff s, BlockState[] wall, int yy) {
		double r = s.rnd(f.u * 31 + f.k, yy + f.side * 97, 3);
		if (yy == RISE - 1) {
			return wall[2];
		}
		return r < 0.14 ? wall[1] : r > 0.93 ? s.mossyBrick : yy % 7 == 0 ? wall[1] : wall[0];
	}

	/** The back of the scenery: vertical battens every six blocks, a rail every seven, braces and the bare canvas between. */
	private static BlockState battenBlock(F f, Stuff s, int yy) {
		boolean post = Math.floorMod(f.u, 6) == 0, rail = yy % 7 == 0, brace = Math.floorMod(f.u + yy, 13) == 0 || Math.floorMod(f.u - yy, 17) == 0;
		if (post) {
			return s.logY;
		}
		if (rail) {
			return f.xSide ? s.logZ : s.logX;
		}
		if (brace) {
			return s.dark;
		}
		return Math.floorMod(f.u / 6, 5) == 2 ? s.canvas2 : s.canvas;
	}

	// what hangs in front of the wall of the next terrace

	/** Where a fall of terrace {@code k} lands, or 0 on the fall and its distance otherwise. Returns a big number when there is none. */
	private static int fallColumn(Stuff s, int k, int side, int u) {
		int off = 20 + (k * 29 + side * 13) % 50;
		int n = Math.floorDiv(u - off + FALL_EVERY / 2, FALL_EVERY);
		return Math.abs(u - (off + n * FALL_EVERY));
	}

	/** In the narrow zone against the wall of the next terrace: vines, pilasters, ropes and weights on the back, pools where the falls land. */
	private static void wallDecor(Column c, F f, Stuff s) {
		int next = f.k + 1;
		boolean back = ((f.side - s.front) & 3) == 2;
		boolean lateralBatten = ((f.side - s.front) & 3) != 0 && Math.floorMod(Math.floorDiv(f.u, 44) + next, 3) == 0;
		if (busy(s, next, f.side, f.u, 4) || Math.abs(f.u) >= ringLimit(f.k)) {
			return;
		}
		int top = f.base + height(next), ground = f.h;
		int m = fallColumn(s, next, f.side, f.u);
		if (f.d >= 12 && m <= 2) {
			if (f.d <= 13) {
				c.set(ground, s.water);
				if (m == 0 && f.d == 13) {
					c.set(ground, s.water);
				}
			}
			return;
		}
		if (f.d != 13) {
			return;
		}
		if (back || lateralBatten) {
			int q = Math.floorMod(f.u, 24);
			if (q == 7 || q == 19) {
				int len = 8 + s.pick(f.u / 24, next, 5, 8);
				for (int y = top; y > top - len; y--) {
					c.set(y, s.chain);
				}
				c.set(top - len, s.weight);
				c.set(top - len - 1, s.weight);
			} else if (q == 13) {
				c.fill(ground + 1, ground + 2, s.sack);
			}
			return;
		}
		int q = Math.floorMod(f.u, 8);
		if (q == 0) {
			BlockState wall = s.walls[next % 6][0];
			for (int y = ground + 1; y <= top - 2; y++) {
				c.set(y, y % 5 == 0 ? s.walls[next % 6][2] : wall);
			}
			c.set(top - 1, s.walls[next % 6][2]);
			return;
		}
		if (s.rnd(f.u, next, 8) < 0.55) {
			int len = 3 + s.pick(f.u, next, 9, Math.min(14, RISE - 4));
			BlockState vine = s.vines[f.side];
			for (int y = top; y > top - len; y--) {
				c.set(y, vine);
			}
		}
		if (q == 4) {
			c.set(ground + 1, s.pots[s.pick(f.u / 8, next, 12, s.pots.length)]);
		}
	}

	// the top of a terrace

	/** The surface of a terrace ring: parapet, beds, path, hedge and the zone by the wall. */
	private static void surface(Column c, F f, Stuff s) {
		int h = f.h, k = f.k;
		boolean stairTop = f.k >= 1 && busy(s, k, f.side, f.u, 0);
		if (f.d == 0) {
			c.set(h, s.walls[k % 6][0]);
			boolean gap = stairTop || fallColumn(s, k, f.side, f.u) <= 1 && k >= 1 || Math.abs(f.u) >= ringLimit(k);
			if (!gap) {
				int q = Math.floorMod(f.u, 4);
				c.set(h + 1, q == 0 ? s.kerbWall : s.walls[k % 6][2]);
				if (q == 0 && Math.floorMod(f.u, 16) == 0) {
					c.set(h + 2, s.lantern);
				}
			}
			if (k >= 1 && fallColumn(s, k, f.side, f.u) == 0 && !stairTop && Math.abs(f.u) < ringLimit(k)) {
				c.set(h, s.water);
			}
			return;
		}
		if (f.d >= 8 && f.d <= 9) {
			c.set(h, s.paths[k % 6]);
			if (Math.floorMod(f.u, 24) == 12 && f.d == 8) {
				c.set(h, s.walls[k % 6][1]);
			}
			pergola(c, f, s);
			return;
		}
		if (f.d == 10) {
			c.set(h, s.grass);
			if (busy(s, k + 1, f.side, f.u, 2)) {
				pergola(c, f, s);
				return;
			}
			if (Math.floorMod(f.u, 8) == 0) {
				c.set(h + 1, s.walls[k % 6][0]);
				c.set(h + 2, s.lantern);
			} else if (Math.floorMod(f.u, 8) < 6) {
				c.set(h + 1, s.rnd(f.u, k, 13) < 0.25 ? s.flowering : s.azalea);
			}
			pergola(c, f, s);
			return;
		}
		if (f.d >= 11) {
			zone(c, f, s);
			pergola(c, f, s);
			return;
		}
		bed(c, f, s);
		pergola(c, f, s);
	}

	/** The zone by the wall. Moss, a bench and the root of whatever hangs down the wall. */
	private static void zone(Column c, F f, Stuff s) {
		int h = f.h;
		c.set(h, f.d == 11 ? s.grass : s.moss);
		if (f.d == 11 && s.rnd(f.u, f.k, 14) < 0.5 && !busy(s, f.k + 1, f.side, f.u, 2)) {
			c.set(h + 1, s.rnd(f.u, f.k, 15) < 0.5 ? s.grassTuft : s.flowers[s.pick(f.u, f.k, 16, s.flowers.length)]);
		}
		if (f.d == 12 && Math.floorMod(f.u, 32) == 16 && !busy(s, f.k + 1, f.side, f.u, 4) && fallColumn(s, f.k + 1, f.side, f.u) > 3) {
			c.set(h + 1, Blk.of("spruce_stairs[facing=" + (f.side == 0 ? "east" : f.side == 1 ? "south" : f.side == 2 ? "west" : "north") + ",half=bottom]"));
		}
	}

	/** A pergola every 64 along and six long over the beds, the path and the zone, on one stretch in three. */
	private static void pergola(Column c, F f, Stuff s) {
		int m = Math.floorMod(f.u, 64);
		if (m > 5 || f.d < 7 || f.d > 12 || s.pick(Math.floorDiv(f.u, 64), f.k * 4 + f.side, 20, 3) != 0 || Math.abs(f.u) >= ringLimit(f.k) - 8) {
			return;
		}
		if (busy(s, f.k + 1, f.side, f.u, 8) || fallColumn(s, f.k + 1, f.side, f.u) <= 6) {
			return;
		}
		int h = f.h;
		if ((m == 0 || m == 5) && (f.d == 7 || f.d == 12)) {
			c.fill(h + 1, h + 4, s.spruceLog);
		}
		c.set(h + 5, Blk.of("spruce_slab[type=bottom]"));
		if (m >= 1 && m <= 4 && s.rnd(f.u, f.d, 21) < 0.5) {
			c.set(h + 6, s.flowering);
		}
		if (m >= 1 && m <= 4 && (f.d == 7 || f.d == 12) && s.rnd(f.u, f.d, 22) < 0.6) {
			c.set(h + 4, s.vinePlant);
			c.set(h + 3, s.vineEnd);
		}
		if ((m == 2 || m == 3) && f.d == 9) {
			c.set(h + 4, s.hung);
		}
	}

	// the beds

	/** Every side of every terrace walks through all the kinds in an order of its own, so no plot is beside one of its own kind. */
	private static int kindOf(Stuff s, int k, int side, int u) {
		int seg = Math.floorDiv(u + HALF, PLOT);
		Integer hauled = HAULED.get(Noise.hash(s.seed ^ 0x5EEDL, k * 4 + side, seg));
		return hauled != null ? hauled : s.order[k * 4 + side][Math.floorMod(seg, KINDS)];
	}

	/** Plots whose garden was swapped by a rope, by mountain and plot. Everything made after is made as they are. */
	private static final java.util.Map<Long, Integer> HAULED = new java.util.concurrent.ConcurrentHashMap<>();

	public static final String[] KIND_NAMES = {"the blossom orchard", "the fruit orchard", "the rose beds", "the reed lake", "the vineyard", "the knot garden", "the fern grotto", "the palm walk",
		"the crop terrace", "the wild meadow", "the bamboo grove"};

	/** The kind of garden a plot grows now. */
	public static int kindOf(long seed, int mountainX, int mountainZ, int k, int side, int seg) {
		return kindOf(new Stuff(seed, mountainX, mountainZ, new Palette(Blk.of("stone"), Blk.of("dirt"), Blk.of("oak_fence"))), k, side, seg * PLOT - HALF);
	}

	/** Swaps a plot for another kind of garden, for everything made from now on. */
	public static void swap(long seed, int k, int side, int seg, int kind) {
		HAULED.put(Noise.hash(seed ^ 0x5EEDL, k * 4 + side, seg), kind);
	}

	/** The columns of a plot's beds, as x0, z0, x1, z1 in the world. */
	public static int[] plotColumns(int mountainX, int mountainZ, int k, int side, int seg) {
		int u0 = seg * PLOT - HALF, u1 = u0 + PLOT - 1, e0 = k * RUN + 1, e1 = k * RUN + 7;
		int[] a = whereStatic(mountainX, mountainZ, side, e0, u0), b = whereStatic(mountainX, mountainZ, side, e1, u1);
		return new int[] {Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[0], b[0]), Math.max(a[1], b[1])};
	}

	private static int[] whereStatic(int x, int z, int side, int e, int u) {
		return switch (side) {
			case 0 -> new int[] {x + HALF - e, z + u};
			case 1 -> new int[] {x + u, z + HALF - e};
			case 2 -> new int[] {x - (HALF - e), z + u};
			default -> new int[] {x + u, z - (HALF - e)};
		};
	}

	/** The kind of garden in the plot at one spot, for tests. */
	public static int kindAt(long seed, int x, int z, int k, int side, int u) {
		return kindOf(new Stuff(seed, x, z, new Palette(Blk.of("stone"), Blk.of("dirt"), Blk.of("oak_fence"))), k, side, u);
	}

	private static void bed(Column c, F f, Stuff s) {
		if (f.d < 1) {
			return;
		}
		int h = f.h, u = f.u, d = f.d;
		boolean stairLanding = busy(s, f.k, f.side, u, 0) && u - stairAt(f.k) >= 10 && u - stairAt(f.k) < STAIR + 6;
		int kind = kindOf(s, f.k, f.side, u);
		double r = s.rnd(u, d + f.k * 16 + f.side * 256, 40);
		c.set(h, s.grass);
		if (stairLanding || fallColumn(s, f.k, f.side, u) <= 2 && f.k >= 1 && d <= 2) {
			if (fallColumn(s, f.k, f.side, u) == 0) {
				c.set(h, s.water);
			}
			return;
		}
		switch (kind) {
			case 0 -> orchard(c, f, s, s.cherry, s.cherryLeaves, null, 4, 3.4, 2.5, r, true);
			case 1 -> orchard(c, f, s, s.oak, s.leaves, (f.k & 1) == 0 ? s.flatRed : s.orange, 4, 2.9, 2.2, r, false);
			case 2 -> roses(c, f, s, r);
			case 3 -> lake(c, f, s, r);
			case 4 -> vineyard(c, f, s, r);
			case 5 -> knot(c, f, s, r);
			case 6 -> grotto(c, f, s, r);
			case 7 -> palms(c, f, s, r);
			case 8 -> crops(c, f, s, r);
			case 9 -> meadow(c, f, s, r);
			default -> bamboo(c, f, s, r);
		}
	}

	private static boolean airAt(Column c, int y) {
		return c.get(y).isAir();
	}

	private static void leaf(Column c, int y, BlockState state) {
		if (airAt(c, y)) {
			c.set(y, state);
		}
	}

	/** A lattice of trees along the bed. Each is trunk, crown and sometimes fruit. */
	private static void orchard(Column c, F f, Stuff s, BlockState log, BlockState leaves, BlockState fruit, int line, double rx, double ry, double r, boolean petals) {
		int spacing = 7, h = f.h;
		if (petals && r < 0.3) {
			c.set(h + 1, s.petals);
		} else if (r < 0.1) {
			c.set(h + 1, s.grassTuft);
		}
		int i0 = Math.floorDiv(f.u, spacing);
		for (int i = i0 - 1; i <= i0 + 1; i++) {
			int uc = i * spacing + 3 + s.pick(i, f.k * 4 + f.side, 41, 3) - 1, dc = line + s.pick(i, f.k, 42, 2);
			int du = f.u - uc, dd = f.d - dc;
			if (Math.abs(du) > 4 || Math.abs(dd) > 4) {
				continue;
			}
			if (Math.abs(i * spacing) >= ringLimit(f.k) - 6 || fallColumn(s, f.k + 1, f.side, uc) <= 5 || busy(s, f.k + 1, f.side, uc, 12) || busy(s, f.k, f.side, uc, 4)) {
				continue;
			}
			int trunk = 3 + s.pick(i, f.k * 2, 43, 3);
			if (du == 0 && dd == 0) {
				c.fill(h + 1, h + trunk, log);
			}
			for (int dy = -2; dy <= 2; dy++) {
				double q = (du * du + dd * dd) / (rx * rx) + dy * dy / (ry * ry);
				if (q <= 1.0 + 0.3 * (s.rnd(f.u, h + dy + f.d * 7, 44) - 0.5) && !(du == 0 && dd == 0 && dy < 0)) {
					int y = h + trunk + dy + 1;
					boolean shine = fruit != null && s.rnd(f.u * 3 + dy, f.d, 45) < 0.12;
					leaf(c, y, shine ? fruit : leaves);
				}
			}
		}
	}

	private static void roses(Column c, F f, Stuff s, double r) {
		int h = f.h, band = Math.floorMod(Math.floorDiv(f.u, 3), 4);
		if (f.d == 1 || f.d == 7) {
			c.set(h + 1, f.d == 1 && r < 0.35 ? s.flowering : s.azalea);
			return;
		}
		if (Math.floorMod(f.u, 3) == 2) {
			c.set(h, s.path);
			return;
		}
		BlockState low = band == 0 ? s.rose : band == 1 ? s.peony : band == 2 ? s.lilac : s.rose;
		BlockState up = band == 0 ? s.roseUp : band == 1 ? s.peonyUp : band == 2 ? s.lilacUp : s.roseUp;
		if (f.d % 2 == 0 || r < 0.5) {
			c.set(h + 1, low);
			c.set(h + 2, up);
		} else {
			c.set(h + 1, s.flowers[Math.floorMod(Math.floorDiv(f.u, 3) + f.k, s.flowers.length)]);
		}
	}

	private static void lake(Column c, F f, Stuff s, double r) {
		int h = f.h, pu = Math.floorMod(f.u + HALF, PLOT);
		boolean inside = pu >= 4 && pu <= 39 && f.d >= 2 && f.d <= 6;
		if (inside) {
			boolean edge = pu <= 5 || pu >= 38 || f.d == 2 || f.d == 6;
			c.set(h - 2, s.clay);
			c.set(h - 1, s.water);
			c.set(h, s.water);
			if (!edge && r < 0.25) {
				c.set(h + 1, s.lily);
			}
			if (f.d == 4 && pu == 22) {
				int len = 10 + s.pick(f.u, f.k, 46, Math.max(4, 40 - f.k * 3));
				for (int y = h + 1; y <= Math.min(h + len, f.base + TOP + 18); y++) {
					c.set(y, s.water);
				}
			}
			return;
		}
		boolean shore = pu >= 3 && pu <= 40 && (f.d == 1 || f.d == 7 || f.d >= 2 && f.d <= 6);
		if (shore) {
			c.set(h, s.sand);
			// The corners do not touch the water.
			if (r < 0.35 && f.d != 0 && !((pu == 3 || pu == 40) && (f.d == 1 || f.d == 7))) {
				int len = 1 + s.pick(f.u, f.d, 47, 3);
				c.fill(h + 1, h + len, s.sugar);
			}
			return;
		}
		c.set(h + 1, r < 0.3 ? s.fern : s.grassTuft);
	}

	private static void vineyard(Column c, F f, Stuff s, double r) {
		int h = f.h;
		boolean row = f.d == 2 || f.d == 5;
		c.set(h, row ? s.coarse : s.grass);
		if (!row) {
			if (r < 0.25) {
				c.set(h + 1, s.grassTuft);
			}
			return;
		}
		boolean post = Math.floorMod(f.u, 6) == 0;
		if (post) {
			c.fill(h + 1, h + 3, s.fence);
		}
		c.set(h + 3, s.jungleLeaves);
		if (!post && s.rnd(f.u, f.d, 48) < 0.7) {
			int len = 1 + s.pick(f.u, f.d, 49, 2);
			// Leaves hold no strand up, so it has its root in moss.
			c.set(h + 3, s.moss);
			for (int i = 1; i <= len; i++) {
				c.set(h + 3 - i, i == len ? s.vineEnd : s.vinePlant);
			}
		}
	}

	private static void knot(Column c, F f, Stuff s, double r) {
		int h = f.h, a = Math.floorMod(f.u, 8), b = f.d - 1;
		int cell = Math.abs(a - 4) + Math.abs(b - 3);
		if (cell == 3 || cell == 1 && b != 3) {
			c.set(h + 1, cell == 3 ? s.azalea : s.flowering);
		} else if (cell == 2 || cell == 0) {
			c.set(h, cell == 0 ? s.grass : s.gravel);
			if (cell == 0) {
				c.set(h + 1, s.flowers[s.pick(f.u / 8, f.k, 50, s.flowers.length)]);
			}
		} else {
			c.set(h + 1, s.flowers[Math.floorMod(Math.floorDiv(f.u, 8) + (b > 3 ? 2 : 0) + f.k, s.flowers.length)]);
		}
	}

	private static void grotto(Column c, F f, Stuff s, double r) {
		int h = f.h;
		c.set(h, s.moss);
		if (r < 0.2) {
			c.set(h + 1, s.largeFern);
			c.set(h + 2, s.largeFernUp);
		} else if (r < 0.34) {
			c.set(h + 1, s.fern);
		} else if (r < 0.42) {
			int len = 1 + s.pick(f.u, f.d, 51, 3);
			c.fill(h + 1, h + len, s.dripStem);
			c.set(h + len + 1, s.dripleaf);
		} else if (r < 0.5) {
			c.set(h + 1, s.smallDrip);
			c.set(h + 2, s.smallDripUp);
		} else if (r < 0.57) {
			c.set(h + 1, s.rnd(f.u, f.d, 52) < 0.5 ? s.mushroom : s.redMushroom);
		} else if (r < 0.64) {
			c.set(h + 1, s.rnd(f.u, f.d, 53) < 0.5 ? s.azaleaBush : s.floweringBush);
		} else if (r < 0.7) {
			c.set(h + 1, s.mossCarpet);
		}
		if (Math.floorMod(f.u, 11) == 0 && (f.d == 2 || f.d == 6)) {
			c.fill(h + 1, h + 5, s.walls[f.k % 6][0]);
			if (f.d == 2) {
				c.set(h + 6, s.walls[f.k % 6][2]);
			}
		} else if (Math.floorMod(f.u, 11) == 0 && f.d == 4) {
			c.set(h + 6, s.walls[f.k % 6][2]);
		}
		if (f.d == 4 && Math.floorMod(f.u, 11) == 0 || f.d != 4 && Math.floorMod(f.u, 11) == 0 && false) {
			c.set(h + 5, s.spore);
		}
		if (f.d >= 2 && f.d <= 6 && Math.floorMod(f.u, 11) == 0) {
			c.set(h + 6, s.walls[f.k % 6][2]);
			if (f.d == 4) {
				c.set(h + 5, s.spore);
			}
		}
	}

	private static void palms(Column c, F f, Stuff s, double r) {
		int h = f.h, spacing = 9;
		c.set(h, s.grass);
		c.set(h + 1, r < 0.35 ? s.tall : r < 0.5 ? s.fern : Blk.of("air"));
		if (r < 0.35) {
			c.set(h + 2, s.tallUp);
		}
		int i0 = Math.floorDiv(f.u, spacing);
		for (int i = i0 - 1; i <= i0 + 1; i++) {
			int uc = i * spacing + 4, dc = 3 + s.pick(i, f.k, 54, 3);
			int du = f.u - uc, dd = f.d - dc;
			if (Math.abs(du) > 3 || Math.abs(dd) > 3 || Math.abs(i * spacing) >= ringLimit(f.k) - 6 || fallColumn(s, f.k + 1, f.side, uc) <= 5 || busy(s, f.k + 1, f.side, uc, 12) || busy(s, f.k, f.side, uc, 4)) {
				continue;
			}
			int trunk = 6 + s.pick(i, f.k + f.side, 55, 4);
			if (du == 0 && dd == 0) {
				c.fill(h + 1, h + trunk, s.jungle);
			}
			if (Math.abs(du) <= 1 && Math.abs(dd) == 1 && du == 0 || Math.abs(dd) == 0 && Math.abs(du) == 1) {
				if (trunk > 4 && s.rnd(i, du + dd * 5, 56) < 0.7) {
					c.set(h + trunk - 2, Blk.of("cocoa[age=2,facing=" + (du == 1 ? "west" : du == -1 ? "east" : dd == 1 ? "north" : "south") + "]"));
				}
			}
			int rad = Math.max(Math.abs(du), Math.abs(dd));
			double reach = Math.hypot(du, dd);
			if (reach <= 3.2) {
				int y = h + trunk + (reach < 1.5 ? 1 : reach < 2.5 ? 0 : -1);
				leaf(c, y, s.jungleLeaves);
				if (reach < 1.5) {
					leaf(c, y + 1, s.jungleLeaves);
				}
				if (rad == 3 || reach > 2.6) {
					leaf(c, y - 1, s.jungleLeaves);
				}
			}
		}
	}

	private static void crops(Column c, F f, Stuff s, double r) {
		int h = f.h, pu = Math.floorMod(f.u + HALF, PLOT), rowType = Math.floorMod(Math.floorDiv(f.u + HALF, PLOT) + f.k, 3);
		if (f.d == 4) {
			c.set(h, s.water);
			return;
		}
		if (pu < 2 || pu > 41) {
			c.set(h, s.coarse);
			c.set(h + 1, s.berry);
			return;
		}
		c.set(h, s.farmland);
		BlockState crop = f.d < 4 ? s.wheat : rowType == 0 ? s.carrots : rowType == 1 ? s.potatoes : s.beets;
		c.set(h + 1, crop);
		if (pu == 20 && (f.d == 1 || f.d == 7)) {
			c.set(h, s.coarse);
			c.set(h + 1, s.fence);
			c.set(h + 2, s.fence);
			c.set(h + 3, s.hay);
			c.set(h + 4, s.pumpkin);
		}
		if (pu == 21 && (f.d == 1 || f.d == 7)) {
			c.set(h, s.coarse);
			c.set(h + 3, s.hay);
		}
	}

	private static void meadow(Column c, F f, Stuff s, double r) {
		int h = f.h;
		if (r < 0.5) {
			c.set(h + 1, s.flowers[s.pick(f.u / 2, f.d / 2 + f.k, 57, s.flowers.length)]);
		} else if (r < 0.62) {
			c.set(h + 1, s.sunflower);
			c.set(h + 2, s.sunflowerUp);
		} else if (r < 0.8) {
			c.set(h + 1, s.tall);
			c.set(h + 2, s.tallUp);
		} else if (r < 0.9) {
			c.set(h + 1, s.grassTuft);
		}
		if (Math.floorMod(f.u + HALF, PLOT) == 10 && f.d == 3) {
			c.fill(h + 1, h + 3, s.fence);
			c.set(h + 4, s.beeNest);
		}
	}

	private static void bamboo(Column c, F f, Stuff s, double r) {
		int h = f.h;
		c.set(h, s.podzol);
		if (Math.floorMod(f.u, 12) == 6 && f.d == 1) {
			c.fill(h + 1, h + 3, s.bambooPost);
			c.set(h + 4, s.lantern);
			return;
		}
		if (r < 0.34 && f.d >= 2 && f.d <= 7) {
			int len = 6 + s.pick(f.u, f.d, 58, 6);
			c.fill(h + 1, h + len - 3, s.bamboo);
			c.set(h + len - 2, s.bambooSmall);
			c.set(h + len - 1, s.bambooBig);
			c.set(h + len, s.bambooBig);
		} else if (r < 0.5) {
			c.set(h + 1, s.grassTuft);
		} else if (r < 0.56) {
			c.set(h + 1, s.fern);
		}
	}

	// pavilions on the corners

	/** A pavilion 14 across: a floor, four pillars, a pyramid roof in the colour of the terrace, benches, a basin and a lantern. */
	private static void pavilion(Column c, F f, Stuff s, int px, int pz) {
		int h = f.h, k = f.k;
		BlockState[] w = s.walls[k % 6];
		c.set(h, s.floors[k % 6]);
		if (px == 0 || pz == 0) {
			c.set(h + 1, w[2]);
		}
		if ((px == 2 || px == 11) && (pz == 2 || pz == 11)) {
			c.fill(h + 1, h + 6, w[0]);
			c.set(h + 4, w[2]);
		}
		double ring = Math.max(Math.abs(px - 6.5), Math.abs(pz - 6.5));
		if ((px == 2 || px == 11 || pz == 2 || pz == 11) && ring <= 4.6) {
			c.set(h + 6, w[2]);
		}
		c.set(h + 7 + (int) ((6.6 - ring) / 1.7), s.roofs[k % 6]);
		if (px >= 6 && px <= 7 && pz >= 6 && pz <= 7) {
			c.set(h - 1, s.clay);
			c.set(h, s.water);
			if (px == 6 && pz == 6) {
				c.fill(h + 7, h + 9, Blk.of("iron_chain[axis=y]"));
				c.set(h + 6, s.hung);
			}
		}
		if (px == 3 && pz >= 4 && pz <= 9) {
			c.set(h + 1, Blk.of("spruce_stairs[facing=east,half=bottom]"));
		}
		if (pz == 3 && px >= 4 && px <= 9) {
			c.set(h + 1, Blk.of("spruce_stairs[facing=south,half=bottom]"));
		}
		if (px == 1 && pz == 1) {
			c.fill(h + 1, h + 1, s.pots[s.pick(f.k, f.side, 59, s.pots.length)]);
		}
	}

	// the plateau

	/** The top: a lake with a causeway across it, the stage lift with a flat tree on it, groves that bear light and avenues with lamps. */
	private static void plateau(Column c, F f, Stuff s) {
		int h = f.h, x = f.lx, z = f.lz;
		double r = Math.hypot(x, z);
		c.set(h, s.grass);
		boolean avenueX = Math.abs(z) <= 3, avenueZ = Math.abs(x) <= 3;
		if (r < LAKE + 8 && r >= LAKE) {
			c.set(h, s.walls[5][0]);
			if (r > LAKE + 5 && Math.floorMod((int) Math.round(Math.atan2(z, x) * 100), 24) < 2) {
				c.set(h + 1, s.lantern);
			}
		}
		if (r < LAKE) {
			if (avenueX || avenueZ) {
				c.set(h, s.walls[0][0]);
				c.set(h - 1, s.walls[0][0]);
				if (Math.abs(avenueX ? z : x) == 3) {
					c.set(h + 1, s.walls[0][2]);
					if (Math.floorMod(avenueX ? x : z, 12) == 0) {
						c.set(h + 1, s.walls[0][0]);
						c.set(h + 2, s.lantern);
					}
				}
			} else if (r > 22) {
				c.set(h - 3, s.clay);
				c.set(h - 2, s.water);
				c.set(h - 1, s.water);
				c.set(h, s.water);
				if (s.rnd(x, z, 60) < 0.05) {
					c.set(h + 1, s.lily);
				}
			}
		}
		if (r <= 22 && r > 14) {
			c.set(h, s.walls[1][0]);
			c.set(h - 1, s.walls[1][0]);
		}
		if (r <= 14) {
			c.set(h, s.floors[3]);
			stageLift(c, f, s);
			return;
		}
		if (r >= LAKE + 8) {
			if (avenueX || avenueZ) {
				c.set(h, s.walls[0][0]);
				if (Math.abs(avenueX ? z : x) == 3 && Math.floorMod(avenueX ? x : z, 14) == 0) {
					c.fill(h + 1, h + 2, s.walls[0][0]);
					c.set(h + 3, s.lantern);
				}
				return;
			}
			grove(c, f, s);
		}
	}

	/** Quarters of tall trees in a lattice. Each carries glow berries hanging under its crown, which is what grows up here and nowhere lower. */
	private static void grove(Column c, F f, Stuff s) {
		int h = f.h, spacing = 11;
		double edge = Math.min(HALF - PLATEAU - RUN - Math.abs(f.lx), HALF - PLATEAU - RUN - Math.abs(f.lz));
		double r = s.rnd(f.lx, f.lz, 61);
		if (r < 0.18) {
			c.set(h + 1, s.flowers[s.pick(f.lx / 3, f.lz / 3, 62, s.flowers.length)]);
		} else if (r < 0.32) {
			c.set(h + 1, s.grassTuft);
		}
		int i0 = Math.floorDiv(f.lx, spacing), j0 = Math.floorDiv(f.lz, spacing);
		for (int i = i0 - 1; i <= i0 + 1; i++) {
			for (int j = j0 - 1; j <= j0 + 1; j++) {
				int xc = i * spacing + 5 + s.pick(i, j, 63, 3) - 1, zc = j * spacing + 5 + s.pick(j, i, 64, 3) - 1;
				if (Math.abs(xc) <= 4 || Math.abs(zc) <= 4 || Math.hypot(xc, zc) < LAKE + 16 || Math.abs(xc) > 270 || Math.abs(zc) > 270) {
					continue;
				}
				int du = f.lx - xc, dz = f.lz - zc;
				if (Math.abs(du) > 5 || Math.abs(dz) > 5) {
					continue;
				}
				int trunk = 8 + s.pick(i, j, 65, 5);
				if (du == 0 && dz == 0) {
					c.fill(h + 1, h + trunk, s.oak);
				}
				double reach = Math.hypot(du, dz) / 4.4;
				for (int dy = -3; dy <= 3; dy++) {
					double q = reach * reach + dy * dy / 11.0;
					if (q <= 1.0 + 0.3 * (s.rnd(f.lx * 5 + dy, f.lz, 66) - 0.5)) {
						leaf(c, h + trunk + dy + 1, s.rnd(f.lx, f.lz + dy, 67) < 0.12 ? s.flowering : s.azalea);
					}
				}
				if (reach < 0.85 && Math.hypot(du, dz) > 0 && s.rnd(du + i * 7, dz + j * 11, 68) < 0.5) {
					int len = 2 + s.pick(du, dz + j, 69, 4);
					int top = h + trunk - 2;
					c.set(top + 1, s.oak);
					for (int y = top; y > top - len; y--) {
						c.set(y, y == top - len + 1 ? s.vineEnd : s.vinePlant);
					}
				}
			}
		}
	}

	/** The lift that raised the tree: a deck on four posts with ropes to a beam, and the flat of a tree standing on it, painted on its front only. */
	private static void stageLift(Column c, F f, Stuff s) {
		int h = f.h, x = f.lx, z = f.lz;
		int deck = h + 3;
		boolean onDeck = Math.abs(x) <= 6 && Math.abs(z) <= 6 && z >= -6;
		boolean post = Math.abs(x) == 6 && Math.abs(z) == 6;
		if (post) {
			c.fill(h + 1, h + 15, s.logY);
		}
		if (Math.abs(x) <= 6 && Math.abs(z) <= 6) {
			c.fill(h + 1, deck - 1, Blk.of("air"));
			c.set(deck, (x + z) % 2 == 0 ? s.planks : s.dark);
			if (post) {
				c.fill(h + 1, h + 15, s.logY);
			}
		}
		if (Math.abs(x) <= 6 && Math.abs(z) == 6 && Math.abs(x) != 6 && x % 3 == 0) {
			c.fill(deck + 1, h + 14, s.chain);
		}
		if (Math.abs(z) <= 6 && Math.abs(x) == 6) {
			c.set(h + 15, s.logZ);
		}
		if (Math.abs(x) <= 6 && Math.abs(z) == 6 && Math.abs(x) <= 5) {
			c.set(h + 15, s.logX);
		}
		if (z == 0 && Math.abs(x) <= 4) {
			treeFlat(c, s, deck, x);
		}
		if (z == -1 && Math.abs(x) <= 4) {
			treeFront(c, s, deck, x);
		}
		if (z == 1 && Math.abs(x) <= 4) {
			treeBack(c, s, deck, x);
		}
		if (onDeck && z >= 3 && Math.abs(x) == 5) {
			c.set(deck + 1, s.weight);
		}
		if (z == 4 && Math.abs(x) <= 4 && x % 4 == 0) {
			c.set(deck + 1, s.pots[(x + 8) % s.pots.length]);
		}
	}

	private static final String[] TREE = {
		"..GGGGG..", ".GGGLGGG.", "GGLGGGGGG", "GGGGGLGGG", "GLGGGGGGG", "GGGGLGGGG", ".GGGGGGG.", "..GGGGG..", "....T....", "....T....", "....T....", "...TTT..."};

	private static char treeCell(int x, int row) {
		if (row < 0 || row >= TREE.length) {
			return '.';
		}
		String line = TREE[TREE.length - 1 - row];
		int col = x + 4;
		return col < 0 || col >= line.length() ? '.' : line.charAt(col);
	}

	private static void treeFlat(Column c, Stuff s, int deck, int x) {
		for (int row = 0; row < TREE.length; row++) {
			if (treeCell(x, row) != '.') {
				c.set(deck + 1 + row, s.planks);
			}
		}
		c.set(deck + 1, s.planks);
	}

	private static void treeFront(Column c, Stuff s, int deck, int x) {
		for (int row = 0; row < TREE.length; row++) {
			char ch = treeCell(x, row);
			if (ch == 'G') {
				c.set(deck + 1 + row, s.flatGreen);
			} else if (ch == 'L') {
				c.set(deck + 1 + row, s.skyFlat);
			} else if (ch == 'T') {
				c.set(deck + 1 + row, s.flatBrown);
			}
		}
	}

	private static void treeBack(Column c, Stuff s, int deck, int x) {
		for (int row = 0; row < TREE.length; row++) {
			if (treeCell(x, row) != '.' && (row % 3 == 0 || Math.floorMod(x, 4) == 0)) {
				c.set(deck + 1 + row, s.logX);
			}
		}
		if (Math.abs(x) == 3) {
			c.fill(deck + 1, deck + 4, s.dark);
		}
	}

	// where the list of plants was left, and the camp behind the scenery

	private static void gardenersBench(Column c, F f, Stuff s) {
		int h = f.h;
		if (f.d == 4 && f.u >= 147 && f.u <= 153) {
			c.set(h + 1, f.u == 150 ? s.lectern : s.bench);
		}
		if (f.d == 3 && f.u >= 146 && f.u <= 154 && Math.floorMod(f.u, 2) == 0) {
			c.set(h + 1, s.pots[(f.u / 2) % s.pots.length]);
		}
		c.set(h, f.d == 4 || f.d == 3 ? s.walls[0][0] : c.get(h));
	}

	/** Behind the back wall of the sixth terrace: a room among the braces with a hammock, a table and a lamp. */
	private static void backstage(Column c, F f, Stuff s) {
		int low = f.base + height(5);
		boolean door = f.d == 0 && f.u >= -23 && f.u <= -21;
		boolean inside = f.u >= -30 && f.u <= -14 && f.d >= 0 && f.d <= 9;
		if (!inside) {
			return;
		}
		boolean shell = f.u == -30 || f.u == -14 || f.d == 9;
		for (int y = low + 1; y <= low + 6; y++) {
			if (door && y <= low + 3 || f.d >= 1 && !shell && f.d != 9) {
				c.set(y, s.air);
			} else if (shell || f.d == 0) {
				c.set(y, y % 3 == 0 ? s.logY : s.planks);
			}
		}
		c.set(low, s.planks);
		if (f.d == 8 && f.u >= -28 && f.u <= -16) {
			if (f.u == -28 || f.u == -16) {
				c.fill(low + 1, low + 4, s.logY);
			} else {
				c.set(low + 2, f.u % 2 == 0 ? s.canvas : s.canvas2);
			}
		}
		if (f.d == 3 && f.u == -18 || f.d == 3 && f.u == -17) {
			c.set(low + 1, s.table);
		}
		if (f.d == 2 && f.u == -26) {
			c.set(low + 1, s.barrel);
		}
		if (f.d == 5 && f.u == -22) {
			c.set(low + 6, s.hung);
		}
		if (f.d == 1 && f.u == -22 + 1) {
			c.set(low + 1, s.campfire);
		}
	}
}
