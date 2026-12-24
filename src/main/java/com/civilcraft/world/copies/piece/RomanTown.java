package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Noise;
import com.civilcraft.world.structure.Notes;
import com.civilcraft.world.structure.SiteLoot;
import com.civilcraft.world.structure.StructureSpec;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Container;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import org.jspecify.annotations.Nullable;

/**
 * The town of C12 on its tile: an oval 1600 by 1000 inside a wall with seven gates. Streets run on a grid of blocks 64 by 48 and every
 * block between them is one of 24 laid out plans, six big buildings or a garden, turned and recoloured so no street repeats. The forum
 * stands in the middle, an amphitheatre and two theatres at the east end. Every column is worked out from its place alone.
 */
public final class RomanTown {
	public static final int A = 800;
	public static final int B = 500;
	public static final int PX = 64;
	public static final int PZ = 48;
	public static final int INSULAE = 24;
	/** Block of the bakery, from the town's middle, and the spots inside it that the copy names. */
	public static final int BAKERY_CI = 2;
	public static final int BAKERY_CJ = 1;
	public static final int[] POST = {17, 1, 4};
	public static final int[] THIN = {44, 2, 21};
	/** Gates, as the street's x or z and the side: 0 north, 1 south, 2 west, 3 east. */
	public static final int[][] GATES = {{0, 0}, {0, 1}, {0, 2}, {0, 3}, {384, 0}, {-384, 0}, {-384, 1}};
	static final int[] AMPH = {600, 0, 130, 95};
	static final int[] THEATRE_A = {470, -290, 78};
	static final int[] THEATRE_B = {330, 300, 50};

	public record Palette(BlockState paving, BlockState grout, BlockState loose, BlockState glaze) {
	}

	private RomanTown() {
	}

	/** Blocks by name, as the specs name them. */
	static final class T {
		static final Block RED_TERRACOTTA = Blk.of("red_terracotta").getBlock();
		static final Block YELLOW_TERRACOTTA = Blk.of("yellow_terracotta").getBlock();
		static final Block ORANGE_TERRACOTTA = Blk.of("orange_terracotta").getBlock();
		static final Block WHITE_TERRACOTTA = Blk.of("white_terracotta").getBlock();
		static final Block GREEN_TERRACOTTA = Blk.of("green_terracotta").getBlock();
		static final Block CYAN_TERRACOTTA = Blk.of("cyan_terracotta").getBlock();
		static final Block BROWN_TERRACOTTA = Blk.of("brown_terracotta").getBlock();
		static final Block WHITE_CONCRETE = Blk.of("white_concrete").getBlock();
	}

	private static final String[] PLANS = {
		"dayb_ins_01", "dayb_ins_02", "dayb_ins_03", "dayb_ins_04", "dayb_ins_05", "dayb_ins_06",
		"dayb_ins_07", "dayb_ins_08", "dayb_ins_09", "dayb_ins_10", "dayb_ins_11", "dayb_ins_12",
		"dayb_ins_13", "dayb_ins_14", "dayb_ins_15", "dayb_ins_16", "dayb_ins_17", "dayb_ins_18",
		"dayb_ins_19", "dayb_ins_20", "dayb_ins_21", "dayb_ins_22", "dayb_ins_23", "dayb_ins_24"};

	private static volatile @Nullable Town laid;

	/**
	 * Puts the chests and the writing stands of the blocks round somebody where they belong. The town is laid column by column, so it only leaves a mark
	 * for each, and what was put in place once is never put there again.
	 */
	public static void furnish(ServerLevel level, BlockPos near) {
		Town town = laid;
		if (town == null) {
			return;
		}
		int lx = near.getX() - town.x, lz = near.getZ() - town.z;
		for (int ci = Math.floorDiv(lx - NEAR, PX); ci <= Math.floorDiv(lx + NEAR, PX); ci++) {
			for (int cj = Math.floorDiv(lz - NEAR, PZ); cj <= Math.floorDiv(lz + NEAR, PZ); cj++) {
				town.furnish(level, ci, cj);
			}
		}
	}

	private static final int NEAR = 28;

	/** The name of the n'th plan, in the order the plans were drawn. */
	static String insula(int n) {
		return PLANS[n];
	}

	public static SetPiece town(int x, int z, int base, Palette palette) {
		Town town = new Town(x, z, base, palette);
		laid = town;
		SetPiece.Builder piece = SetPiece.at("dayb_town", x, z, base).apron(56);
		piece.add(Ring.whole(x, z, A - 1, B - 1).section(town::floor).reaches(8, 44));
		piece.add(new Ring(x, z, A, B, A - 7, B - 7).section(town::wall).reaches(2, 16));
		for (int[] g : GATES) {
			piece.add(ramp(x, z, base, g, -1)).add(ramp(x, z, base, g, 1));
		}
		piece.add(new Ring(x + AMPH[0], z + AMPH[1], AMPH[2], AMPH[3], 52, 36).section(tiers(base, 26, 3, true)).reaches(1, 30));
		piece.add(Ring.whole(x + AMPH[0], z + AMPH[1], 52, 36).section((c, at) -> c.set(at.base, Blk.of("sand"))));
		piece.add(new Ring(x + THEATRE_A[0], z + THEATRE_A[1], THEATRE_A[2], THEATRE_A[2], 24, 24).section(half(tiers(base, 20, 3, false), x + THEATRE_A[0], z + THEATRE_A[1], true)).reaches(1, 24));
		piece.add(new Ring(x + THEATRE_B[0], z + THEATRE_B[1], THEATRE_B[2], THEATRE_B[2], 14, 14).section(half(tiers(base, 12, 2, false), x + THEATRE_B[0], z + THEATRE_B[1], false)).reaches(1, 16));
		piece.add(new Rect(x + THEATRE_A[0], z + THEATRE_A[1] - 34, 62, 5).section(stage(14)).reaches(1, 22));
		piece.add(new Rect(x + THEATRE_B[0], z + THEATRE_B[1] + 22, 38, 4).section(stage(10)).reaches(1, 16));
		piece.zone("subject", 0, 1, 0);
		piece.zone("post", BAKERY_CI * PX + 4 + POST[0], 1, BAKERY_CJ * PZ + 4 + POST[2]);
		piece.zone("thin", BAKERY_CI * PX + 4 + THIN[0], THIN[1], BAKERY_CJ * PZ + 4 + THIN[2]);
		piece.zone("gate", -A + 8, 1, 0);
		return piece.build();
	}

	/** Wall height from the ground, at the walk. */
	static final int WALK = 10;

	private static Shape ramp(int x, int z, int base, int[] gate, int side) {
		int at = gate[0], which = gate[1];
		if (which < 2) {
			double zw = B * Math.sqrt(1 - Math.pow(at / (double) A, 2));
			int z0 = (int) Math.round(which == 0 ? -zw + 7 : zw - 7 - 11);
			int sign = which == 0 ? 1 : -1;
			return new Rect(x + at + side * 8 - (side > 0 ? 0 : 0), z + z0 + 5, 4, 11).section((c, a) -> {
				int h = (int) Math.ceil(sign > 0 ? 10 - a.v : a.v);
				c.fill(a.base + 1, a.base + Math.min(WALK, Math.max(0, h)), (side > 0 ? Blk.of("stone_bricks") : Blk.of("stone_bricks")));
			}).reaches(0, WALK);
		}
		int x0 = which == 2 ? -A + 7 : A - 7 - 11;
		int sign = which == 2 ? 1 : -1;
		return new Rect(x + x0 + 5, z + side * 8, 11, 4).section((c, a) -> {
			int h = (int) Math.ceil(sign > 0 ? 10 - a.u : a.u);
			c.fill(a.base + 1, a.base + Math.min(WALK, Math.max(0, h)), Blk.of("stone_bricks"));
		}).reaches(0, WALK);
	}

	/** Seating that steps down from the outer edge to the floor, with a way through the outer wall at each end for the arena. */
	private static Section tiers(int base, int most, int run, boolean channels) {
		BlockState stone = Blk.of("tuff_bricks"), seat = Blk.of("smooth_sandstone"), wall = Blk.of("sandstone");
		return (c, at) -> {
			double v = at.v;
			int h = (int) Math.max(2, most - Math.floor(v / run));
			if (channels && Math.abs(at.lz) <= 3 && at.u >= 0) {
				return;
			}
			if (v < 3) {
				c.fill(at.base + 1, at.base + most + 4, wall);
				if (Math.floorMod((int) at.u, 10) < 2) {
					c.fill(at.base + most + 1, at.base + most + 4, Blocks.AIR.defaultBlockState());
				}
				return;
			}
			c.fill(at.base + 1, at.base + h - 1, stone);
			c.set(at.base + h, seat);
			if (Math.floorMod((int) v, run * 6) == 0) {
				c.set(at.base + h + 1, Blk.of("lantern"));
			}
		};
	}

	private static Section half(Section whole, int cx, int cz, boolean northOpen) {
		return (c, at) -> {
			if (northOpen ? c.z > cz : c.z < cz) {
				return;
			}
			whole.lay(c, at);
		};
	}

	private static Section stage(int height) {
		BlockState wall = Blk.of("smooth_sandstone"), red = Blk.of("red_terracotta"), pillar = Blk.of("quartz_pillar");
		return (c, at) -> {
			c.fill(at.base + 1, at.base + height, Math.floorMod((int) at.u, 6) == 0 ? pillar : Math.floorMod((int) at.u, 12) < 6 ? red : wall);
			if (Math.floorMod((int) at.u, 12) == 3) {
				c.fill(at.base + 1, at.base + 4, Blocks.AIR.defaultBlockState());
			}
		};
	}

	/** Everything that is the same for the whole town and the specs it lays. */
	static final class Town {
		final int x, z, base;
		final Palette p;
		final BlockState flag = Blk.of("smooth_stone"), tuff = Blk.of("tuff_bricks"), marble = Blk.of("calcite"), pillar = Blk.of("quartz_pillar"), capital = Blk.of("chiseled_quartz_block"),
			slab = Blk.of("smooth_stone_slab[type=bottom]"), plinth = Blk.of("polished_andesite"), air = Blocks.AIR.defaultBlockState(), grass = Blk.of("grass_block"),
			mw = Blk.of("white_concrete"), mk = Blk.of("black_concrete"), mr = Blk.of("red_concrete"), my = Blk.of("yellow_concrete"), mb = Blk.of("light_blue_concrete"),
			lantern = Blk.of("lantern"), water = Blk.of("water"), qslab = Blk.of("quartz_slab[type=bottom]"), brick = Blk.of("bricks"), cypLog = Blk.of("spruce_log[axis=y]"),
			cypLeaves = Blk.of("spruce_leaves[persistent=true]"), mark = Blk.of("light[level=1]"), oakLeaves = Blk.of("oak_leaves[persistent=true]"), oakLog = Blk.of("oak_log[axis=y]"), wallT = Blk.of("tuff_brick_wall"),
			stoneBrick = Blk.of("stone_bricks"), vine = Blk.of("jungle_leaves[persistent=true]"), fence = Blk.of("spruce_fence"), sand = Blk.of("sand"), sandstone = Blk.of("sandstone");
		private final Map<String, StructureSpec> specs = new HashMap<>();
		private final Map<Block, Block>[] recolour;
		private final java.util.Set<Block> plaster = java.util.Set.of(T.RED_TERRACOTTA, T.YELLOW_TERRACOTTA, T.ORANGE_TERRACOTTA, T.WHITE_TERRACOTTA,
			T.GREEN_TERRACOTTA, T.CYAN_TERRACOTTA, T.WHITE_CONCRETE, T.BROWN_TERRACOTTA);

		@SuppressWarnings("unchecked")
		Town(int x, int z, int base, Palette p) {
			this.x = x;
			this.z = z;
			this.base = base;
			this.p = p;
			recolour = new Map[6];
			for (int i = 0; i < 6; i++) {
				recolour[i] = new HashMap<>();
			}
			swap(1, T.RED_TERRACOTTA, T.YELLOW_TERRACOTTA);
			swap(1, T.YELLOW_TERRACOTTA, T.RED_TERRACOTTA);
			recolour[2].put(T.RED_TERRACOTTA, T.ORANGE_TERRACOTTA);
			recolour[2].put(T.YELLOW_TERRACOTTA, T.WHITE_TERRACOTTA);
			swap(3, T.GREEN_TERRACOTTA, T.RED_TERRACOTTA);
			swap(3, T.RED_TERRACOTTA, T.GREEN_TERRACOTTA);
			recolour[4].put(T.YELLOW_TERRACOTTA, T.CYAN_TERRACOTTA);
			recolour[4].put(T.ORANGE_TERRACOTTA, T.RED_TERRACOTTA);
			recolour[5].put(T.RED_TERRACOTTA, T.BROWN_TERRACOTTA);
			recolour[5].put(T.WHITE_TERRACOTTA, T.YELLOW_TERRACOTTA);
		}

		private void swap(int v, Block a, Block b) {
			recolour[v].put(a, b);
		}

		private long hash(long a, long b, long salt) {
			return Noise.hash(0xDA1BEF0L + salt, a, b);
		}

		synchronized StructureSpec spec(String id) {
			return specs.computeIfAbsent(id, StructureSpec::load);
		}

		/** What stands in a block of the grid: its spec, how it is turned and which colours it wears. Null for a garden. */
		String blockSpec(int ci, int cj) {
			if (ci == BAKERY_CI && cj == BAKERY_CJ) {
				return "dayb_bakery";
			}
			if (ci == 1 && cj == -1) {
				return "dayb_baths_a";
			}
			if (ci == -2 && cj == -1) {
				return "dayb_baths_b";
			}
			if (ci == -2 && cj == 0) {
				return "dayb_market";
			}
			if (ci == 3 && cj == -1) {
				return "dayb_palaestra";
			}
			if (ci == -3 && cj == 1) {
				return "dayb_granary";
			}
			int pick = (int) Math.floorMod(hash(ci, cj, 1), INSULAE);
			int left = (int) Math.floorMod(hash(ci - 1, cj, 1), INSULAE), up = (int) Math.floorMod(hash(ci, cj - 1, 1), INSULAE);
			for (int tries = 0; tries < 6 && (pick == left || pick == up); tries++) {
				pick = (pick + 1 + (int) Math.floorMod(hash(ci, cj, 2 + tries), 5)) % INSULAE;
			}
			return insula(pick);
		}

		boolean reserved(int lx, int lz, int margin) {
			return Math.hypot((lx - AMPH[0]) / (AMPH[2] + margin + 8.0), (lz - AMPH[1]) / (AMPH[3] + margin + 8.0)) < 1
				|| Math.hypot(lx - THEATRE_A[0], lz - THEATRE_A[1]) < THEATRE_A[2] + margin + 4 || Math.hypot(lx - THEATRE_B[0], lz - THEATRE_B[1]) < THEATRE_B[2] + margin + 4
				|| (Math.abs(lx - THEATRE_A[0]) < 34 && Math.abs(lz - THEATRE_A[1] + 34) < margin + 4)
				|| Math.hypot((lx - 0) / (A - 18.0), (lz - 0) / (B - 18.0)) > 1;
		}

		private boolean wholeBlockInside(int lx0, int lz0) {
			for (int dx : new int[] {0, 55}) {
				for (int dz : new int[] {0, 39}) {
					if (Math.hypot((lx0 + dx) / (A - 20.0), (lz0 + dz) / (B - 20.0)) > 1) {
						return false;
					}
				}
			}
			return true;
		}

		private boolean blockMeets(int lx0, int lz0) {
			for (int dx = 0; dx <= 55; dx += 11) {
				for (int dz = 0; dz <= 39; dz += 13) {
					if (reserved(lx0 + dx, lz0 + dz, 0) && Math.hypot((lx0 + dx) / (A - 20.0), (lz0 + dz) / (B - 20.0)) <= 1) {
						return true;
					}
				}
			}
			return false;
		}

		/** The ground, streets, blocks and forum inside the oval. */
		void floor(Column c, At at) {
			int lx = c.x - x, lz = c.z - z, b = at.base;
			c.set(b, p.paving());
			boolean gridLine = Math.floorMod(c.x, 40) == 0 || Math.floorMod(c.z, 40) == 0;
			if (Math.abs(lx) < PX && lx >= -PX && lx < PX && lz >= -PZ && lz < PZ) {
				forum(c, lx, lz, b);
			} else {
				int ci = Math.floorDiv(lx, PX), cj = Math.floorDiv(lz, PZ), sx = Math.floorMod(lx, PX), sz = Math.floorMod(lz, PZ);
				boolean street = sx < 4 || sx >= 60 || sz < 4 || sz >= 44;
				if (street) {
					street(c, lx, lz, sx, sz, b);
				} else if (!wholeBlockInside(ci * PX + 4, cj * PZ + 4) || blockMeets(ci * PX + 4, cj * PZ + 4)) {
					open(c, lx, lz, b);
				} else {
					lot(c, ci, cj, sx - 4, sz - 4, b);
				}
			}
			if (gridLine) {
				groutLine(c, b);
			}
		}

		private void groutLine(Column c, int b) {
			BlockState ground = c.get(b);
			if (!ground.isAir()) {
				c.set(b, p.grout());
			}
			for (int y = b + 1; y <= b + 9; y++) {
				if (plaster.contains(c.get(y).getBlock())) {
					c.set(y, p.grout());
				}
			}
		}

		private void street(Column c, int lx, int lz, int sx, int sz, int b) {
			boolean ns = sx < 4 || sx >= 60, ew = sz < 4 || sz >= 44;
			int across = ns ? (sx < 4 ? sx + 4 : sx - 60) : (sz < 4 ? sz + 4 : sz - 44);
			if (across == 0 || across == 7) {
				c.set(b, flag);
			} else if (!(ns && ew) && (across == 2 || across == 5)) {
				c.set(b, Blk.of("polished_basalt[axis=" + (ns ? "z" : "x") + "]"));
			}
			if (ns && !ew && sz >= 22 && sz < 24 && across >= 1 && across <= 6 && across % 2 == 0) {
				c.set(b + 1, qslab);
			}
			if (ew && !ns && sx >= 30 && sx < 32 && across >= 1 && across <= 6 && across % 2 == 1) {
				c.set(b + 1, qslab);
			}
			if (ns && ew && sx == 60 && sz == 44 || ns && ew && sx == 3 && sz == 3 && Math.floorMod(lx + lz, 3) == 0) {
				for (int dy = 1; dy <= 3; dy++) {
					c.set(b + dy, dy == 3 ? capital : pillar);
				}
				c.set(b + 4, lantern);
			}
			if (ns && ew && sx == 61 && sz == 45) {
				c.set(b, water);
			}
			if (!(ns && ew) && across == 0 && Math.floorMod(ns ? lz : lx, 16) == 8) {
				c.fill(b + 1, b + 3, wallT);
				c.set(b + 4, lantern);
			}
			if (hash(c.x, c.z, 9) % 900 == 0 && c.get(b).getBlock() != p.grout().getBlock()) {
				c.set(b - 1, air);
				c.set(b, p.loose());
			}
		}

		/** Land inside the wall that nothing was built on: gardens of cypress, vines and fig trees. */
		private void open(Column c, int lx, int lz, int b) {
			c.set(b, grass);
			long h = hash(Math.floorDiv(lx, 6), Math.floorDiv(lz, 6), 5);
			int kind = (int) Math.floorMod(Math.floorDiv(lx, PX) * 7 + Math.floorDiv(lz, PZ) * 3, 3);
			int row = Math.floorMod(lz, 4);
			if (kind == 0 && row == 1 && Math.floorMod(lx, 4) != 0) {
				c.set(b + 1, fence);
				c.set(b + 2, vine);
			} else if (kind == 1 && Math.floorMod(h, 7) == 0 && Math.floorMod(lx, 6) == 3 && Math.floorMod(lz, 6) == 3) {
				c.fill(b + 1, b + 5, cypLog);
				c.fill(b + 4, b + 9, cypLeaves);
			} else if (kind == 2 && Math.floorMod(lx, 7) == 3 && Math.floorMod(lz, 7) == 3) {
				c.fill(b + 1, b + 3, oakLog);
				c.fill(b + 3, b + 5, oakLeaves);
			}
		}

		/** Whether a block of the grid is built on, and neither forum nor garden. */
		private boolean built(int ci, int cj) {
			return !(ci >= -1 && ci <= 0 && cj >= -1 && cj <= 0) && wholeBlockInside(ci * PX + 4, cj * PZ + 4) && !blockMeets(ci * PX + 4, cj * PZ + 4);
		}

		private int turned(int ci, int cj, String id) {
			return !id.startsWith("dayb_ins_") || Math.floorMod(hash(ci, cj, 3), 2) == 0 ? 0 : 2;
		}

		private final Map<String, Long> told = new HashMap<>();

		/** What somebody wrote lies in one house of the town only, the one of its plan nearest to the forum. */
		private synchronized boolean tells(int ci, int cj, String id) {
			if (told.isEmpty()) {
				for (int out = 1; out <= A / PZ; out++) {
					for (int i = -out; i <= out; i++) {
						for (int j = -out; j <= out; j++) {
							if (Math.max(Math.abs(i), Math.abs(j)) == out && built(i, j)) {
								told.putIfAbsent(blockSpec(i, j), i * 1000L + j);
							}
						}
					}
				}
			}
			return told.getOrDefault(id, Long.MIN_VALUE) == ci * 1000L + cj;
		}

		void furnish(ServerLevel level, int ci, int cj) {
			if (!built(ci, cj)) {
				return;
			}
			String id = blockSpec(ci, cj);
			StructureSpec spec = spec(id);
			if (spec == null || spec.loot().isEmpty() && spec.notes().isEmpty()) {
				return;
			}
			Rotation turn = turned(ci, cj, id) == 2 ? Rotation.CLOCKWISE_180 : Rotation.NONE;
			for (StructureSpec.LootMarker marker : spec.loot()) {
				BlockPos at = spot(ci, cj, spec, turn, marker.x(), marker.y(), marker.z());
				if (!level.isLoaded(at) || level.getBlockState(at) != mark) {
					continue;
				}
				Direction named = Direction.byName(marker.facing());
				Direction facing = turn.rotate(named == null || !named.getAxis().isHorizontal() ? Direction.NORTH : named);
				level.setBlock(at, Blocks.CHEST.defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, facing), Block.UPDATE_ALL);
				if (level.getBlockEntity(at) instanceof Container container) {
					SiteLoot.fill(container, id, marker.table(), level.getRandom());
				}
			}
			for (StructureSpec.NoteMarker note : spec.notes()) {
				BlockPos at = spot(ci, cj, spec, turn, note.x(), note.y(), note.z());
				if (!level.isLoaded(at) || level.getBlockState(at) != mark) {
					continue;
				}
				if (tells(ci, cj, id)) {
					Notes.put(level, at, note, turn);
				} else {
					level.setBlock(at, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
				}
			}
		}

		private BlockPos spot(int ci, int cj, StructureSpec spec, Rotation turn, int sx, int sy, int sz) {
			boolean flipped = turn == Rotation.CLOCKWISE_180;
			return new BlockPos(x + ci * PX + 4 + (flipped ? spec.sizeX() - 1 - sx : sx), base + sy, z + cj * PZ + 4 + (flipped ? spec.sizeZ() - 1 - sz : sz));
		}

		private void lot(Column c, int ci, int cj, int px, int pz, int b) {
			String id = blockSpec(ci, cj);
			StructureSpec spec = spec(id);
			if (spec == null) {
				return;
			}
			boolean special = !id.startsWith("dayb_ins_");
			int turn = turned(ci, cj, id);
			int tint = special ? 0 : (int) Math.floorMod(hash(ci, cj, 4), 6);
			int sx = turn == 2 ? spec.sizeX() - 1 - px : px, sz = turn == 2 ? spec.sizeZ() - 1 - pz : pz;
			if (sx < 0 || sz < 0 || sx >= spec.sizeX() || sz >= spec.sizeZ()) {
				return;
			}
			Map<Block, Block> map = recolour[tint];
			for (int sy = 0; sy < spec.sizeY(); sy++) {
				BlockState state = spec.state(sx, sy, sz);
				if (state.isAir()) {
					continue;
				}
				Block to = map.get(state.getBlock());
				if (to != null) {
					state = to.withPropertiesOf(state);
				}
				c.set(b + sy, turn == 2 ? state.rotate(Rotation.CLOCKWISE_180) : state);
			}
		}

		/** The forum: a paved square with a colonnade, a temple at the north end, fountains and a great painted tile in the middle. */
		private void forum(Column c, int lx, int lz, int b) {
			int ax = Math.abs(lx), az = Math.abs(lz);
			boolean gateX = ax <= 6, gateZ = az <= 6;
			c.set(b, (lx + lz) % 2 == 0 && (Math.floorMod(lx, 8) < 4) == (Math.floorMod(lz, 8) < 4) ? flag : p.paving());
			if (az < 5 || ax < 5) {
				c.set(b, flag);
			}
			if (ax <= 9 && az <= 6) {
				int px = lx + 9, pz = lz + 6;
				c.set(b, (px + pz) % 5 == 0 ? mr : px % 6 < 3 && pz % 6 < 3 ? mk : px == 0 || pz == 0 || px == 18 || pz == 12 ? mb : mw);
			}
			// the colonnade round the edge, open where the two main streets come in
			boolean edgeX = ax >= 58 && ax <= 63, edgeZ = az >= 42 && az <= 47;
			if (edgeX && !gateZ || edgeZ && !gateX) {
				c.set(b, Math.floorMod(lx, 2) == 0 ? mw : mk);
				boolean col = ax == 60 && Math.floorMod(lz, 4) == 0 || az == 44 && Math.floorMod(lx, 4) == 0;
				if (col) {
					c.fill(b + 1, b + 7, pillar);
					c.set(b + 8, capital);
				}
				if (ax == 60 || az == 44) {
					c.set(b + 8, Math.floorMod(lx + lz, 4) == 0 ? capital : qslab);
				}
				if (ax >= 60 || az >= 44) {
					c.set(b + 8, qslab);
				}
				if ((ax == 61 && Math.floorMod(lz, 8) == 2) || (az == 45 && Math.floorMod(lx, 8) == 2)) {
					c.set(b + 7, Blk.of("lantern[hanging=true]"));
				}
			}
			// temple on its podium at the north end
			if (lz >= -44 && lz <= -14 && ax <= 24) {
				temple(c, lx, lz, b);
			}
			// fountains and pedestals
			if (Math.abs(ax - 30) <= 1 && Math.abs(az - 24) <= 1) {
				c.set(b, ax == 30 && az == 24 ? water : marble);
				if (ax == 30 && az == 24) {
					c.fill(b + 1, b + 3, marble);
					c.set(b + 4, lantern);
				}
			}
			if ((ax == 40 && az == 12 || ax == 20 && az == 12) && lz > 0) {
				c.fill(b + 1, b + 3, marble);
				c.set(b + 4, lantern);
			}
		}

		private void temple(Column c, int lx, int lz, int b) {
			int ax = Math.abs(lx);
			if (lz >= -18 && lz <= -14) {
				c.fill(b + 1, b + (-13 - lz), marble);
				return;
			}
			if (lz < -18) {
				c.fill(b + 1, b + 5, marble);
				boolean ring = ax == 20 || lz == -42 || lz == -22;
				boolean col = Math.floorMod(lx + 20, 8) == 0 && (lz == -42 || lz == -22) || ax == 20 && Math.floorMod(lz + 42, 5) == 0;
				if (col) {
					c.fill(b + 6, b + 14, pillar);
					c.set(b + 15, capital);
				}
				boolean cella = ax <= 12 && lz >= -38 && lz <= -26;
				if (cella) {
					boolean wall = ax == 12 || lz == -38 || lz == -26 && ax > 2;
					if (wall) {
						c.fill(b + 6, b + 14, Blk.of("smooth_sandstone"));
					} else {
						c.set(b + 6, mr);
						if (lz == -37 && ax <= 2) {
							c.fill(b + 6, b + 7, marble);
							c.set(b + 8, Blk.of("candle[candles=3,lit=true]"));
						}
						if (Math.abs(ax - 8) == 0 && Math.floorMod(lz, 6) == 0) {
							c.set(b + 12, Blk.of("lantern[hanging=true]"));
						}
					}
				}
				int roof = b + 22 - (int) (Math.abs(lz + 32) * 0.6);
				if (lz >= -43 && lz <= -21 && ax <= 22) {
					c.set(roof, brick);
					c.set(roof - 1, Blk.of("red_sandstone"));
					if (cella) {
						c.fill(b + 15, roof - 2, air);
					} else {
						c.set(b + 15, ring ? qslab : air);
					}
				}
			}
		}

		/** Wall: a solid course with a walk along its top, a parapet outside and the gates cut through. */
		void wall(Column c, At at) {
			int lx = c.x - x, lz = c.z - z, b = at.base;
			c.set(b, tuff);
			for (int[] g : GATES) {
				boolean ns = g[1] < 2;
				int along = ns ? lx : lz;
				boolean near = ns ? (g[1] == 0 ? lz < 0 : lz > 0) : g[1] == 2 ? lx < 0 : lx > 0;
				if (near && along >= g[0] - 4 && along <= g[0] + 3 && (ns ? true : true) && Math.abs(ns ? lz : lx) > 380) {
					c.set(b, p.paving());
					c.fill(b + 8, b + 9, tuff);
					c.fill(b + 10, b + 11, tuff);
					if (along >= g[0] - 4 && along <= g[0] + 3) {
						c.fill(b + 1, b + 7, air);
					}
					c.set(b + 7, Blk.of("tuff_brick_stairs[facing=" + (ns ? "east" : "south") + "]"));
					c.fill(b + 8, b + 9, tuff);
					c.set(b + 10, flag);
					if (along == g[0] - 4 || along == g[0] + 3) {
						c.fill(b + 1, b + 12, tuff);
						if (at.v > 2 && at.v < 5) {
							c.set(b + 7, lantern);
						}
					}
					if (at.v < 1.5) {
						c.set(b + 11, tuff);
					}
					return;
				}
			}
			c.fill(b + 1, b + WALK - 1, Math.floorMod((int) (at.u / 5), 7) == 0 ? Blk.of("stone_bricks") : tuff);
			c.set(b + WALK, flag);
			if (at.v < 1.5) {
				c.set(b + WALK + 1, tuff);
				if (Math.floorMod((int) at.u, 4) < 2) {
					c.set(b + WALK + 2, tuff);
				}
			}
			if (Math.floorMod((int) at.u, 30) == 0 && at.v > 2 && at.v < 5) {
				c.set(b + WALK + 1, lantern);
			}
		}
	}

	/** Every spec the town reads, for tests. */
	public static List<String> specs() {
		java.util.ArrayList<String> all = new java.util.ArrayList<>();
		for (int i = 0; i < INSULAE; i++) {
			all.add(insula(i));
		}
		all.addAll(List.of("dayb_bakery", "dayb_baths_a", "dayb_baths_b", "dayb_market", "dayb_palaestra", "dayb_granary"));
		return all;
	}
}
