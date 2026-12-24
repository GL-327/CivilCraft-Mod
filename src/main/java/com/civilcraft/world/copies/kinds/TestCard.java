package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.mobs.Loot;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.boss.Move;
import com.civilcraft.mobs.look.Look;
import com.civilcraft.slayer.Body;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Beam;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Telegraph;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyBoss;
import com.civilcraft.world.copies.Kit;
import com.civilcraft.world.copies.Letter;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy E8, Test Card. Subject: the test card between bands of D8. The land lies in seven broad bands of colour that run to the
 * horizon, each a country with its own ground and weather, with hard edges between them. A grid is drawn on the sky in glass and a
 * ring the size of the sky hangs in it. One long tone comes from everywhere. A clock stands at every edge counting down to ten.
 *
 * <p>The one thing only this copy does is the programme. Every few minutes the tone stops and for one minute the bands go. Wherever
 * the land has a set standing in it (a kitchen the size of a valley, a weather map to walk across, a stadium with its crowd standing
 * still, a sitting room with the test card on the television) the set is drawn over the ground, and things lie about in it that
 * can be picked up. Then the tone comes back and the bands with it, and what was picked up is all that is left. Which set stands
 * where is worked out from the programme's number, so it is never the same twice. On the white band the chairs are set out in
 * rows facing the ring, and each programme there are a few more.
 */
public final class TestCard extends Copy {
	private static final String[] PARTS = {"white_country", "yellow_country", "blue_country", "green_country", "purple_country", "red_country", "night_country"};
	private static final int WHITE = 0xFFFFFF;
	private static final int MAGENTA = 0xE060D0;
	private static final int CYAN = 0x58D0F0;
	private static final int BLUE = 0x3A58D8;
	private static final int YELLOW = 0xF0D84A;
	private static final int[] BARS = {0xF4F4F0, 0xE8D030, 0x58C8E8, 0x58C848, 0xA050C8, 0xD83838, 0x2840B0};
	private static final Set<Long> LAID = new HashSet<>();
	private static Acts acts;
	private static MobType fringe;
	private static MobType sitter;
	private static MobType letterbox;
	private static MobType body;

	public TestCard() {
		super(Letter.E, 8, "Test Card", 0xE8D060);
	}

	@Override
	public String subject() {
		return "the test card between bands of D8, one long tone";
	}

	@Override
	public String subjectPlace() {
		return "testcard_the_card";
	}

	@Override
	public String thinPointPlace() {
		return "testcard_white_dot";
	}

	@Override
	public String postPlace() {
		return "testcard_post";
	}

	@Override
	public String arrival() {
		return "Reading: one tone, steady. The programme will begin shortly.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:testcard_bar_stone", "cc:testcard_step_block", "cc:testcard_grid_block");
	}

	@Override
	public String bossPlace() {
		return "testcard_continuity_desk";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Bars(seed);
	}

	/**
	 * Once a second for each person there. The tone is kept up between programmes and goes out for the programme. Then, all worked out
	 * from the clock and so the same for everyone: the programme itself, the clocks at the edges, the chairs on the white band and
	 * the wrong moments, which nobody explains.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		long t = level.getGameTime();
		long seed = level.getSeed();
		boolean on = Prog.on(seed, t);
		long minute = t / 1200;
		long inMinute = t % 1200;
		boolean voice = !on && Math.floorMod(Noise.hash(seed ^ 0x51, minute, 0), 6L) == 0 && inMinute >= 600 && inMinute < 700;
		// The tone: a long note every few seconds. It is missing during a programme and for a breath while a voice speaks.
		if (!on && !voice && Math.floorMod(t / 20, 4L) == 0) {
			Acts.sound(player, "block.beacon.ambient", 0.4, 1.0);
		}
		long begin = Prog.begin(seed, Math.floorDiv(t, Prog.PERIOD));
		if (t >= begin && t < begin + 20) {
			Acts.sound(player, "block.beacon.deactivate", 1.6, 0.6);
		} else if (t >= begin + Prog.LENGTH && t < begin + Prog.LENGTH + 20) {
			Acts.sound(player, "block.beacon.activate", 1.6, 0.9);
		}
		// Wrong moment: the tone stops, a voice says one word and the tone comes back.
		if (voice && inMinute < 620) {
			String[] words = {"Sorry.", "Soon.", "Hello.", "Again.", "Yes.", "Stay."};
			Txt.actionBar(player, "&7" + words[(int) Math.floorMod(Noise.hash(seed ^ 0x53, minute, 1), (long) words.length)]);
			Acts.sound(player, "entity.villager.ambient", 1.2, 0.5);
		}
		// Wrong moment: somebody adjusts the picture and the whole sky slides up one band and back.
		if (Math.floorMod(Noise.hash(seed ^ 0x52, minute, 0), 9L) == 0 && inMinute >= 300 && inMinute < 320) {
			Sky.slide(player, level, seed);
		}
		Show.run(player, level, seed, t);
		if (on) {
			Prog.pickups(level, seed, Math.floorDiv(t, Prog.PERIOD), player);
		}
		Clocks.tick(player, level, seed, t);
		Chairs.run(player, level, seed, t);
	}

	/** The seven countries: where each one is, how high its ground stands, and what the sky has drawn on it. */
	private static final class Bands {
		static final int WIDTH = 200;
		static final int BASE = 96;
		static final int WATER = 92;
		static final int SKY = 296;

		private Bands() {
		}

		static int band(int x) {
			return Math.floorMod(Math.floorDiv(x + 100, WIDTH), 7);
		}

		/** How far a column is from the nearest edge between two bands. */
		static int edge(int x) {
			int m = Math.floorMod(x + 100, WIDTH);
			return Math.min(m, WIDTH - 1 - m);
		}

		/** The top solid block. Every band is drawn to the same level at its edges, so the borders are flat plains. */
		static int top(long seed, int x, int z) {
			int b = band(x);
			double flat = BASE + 4 * Noise.layers(seed ^ 2, x, z, 240, 2);
			double own;
			switch (b) {
				case 0 -> own = flat + 2 * Noise.at(seed ^ 3, x, z, 40);
				case 1 -> own = flat + 30 * Math.pow(Math.max(0, 0.5 + 0.5 * Noise.layers(seed ^ 4, x, z, 110, 3)), 1.9);
				case 2 -> {
					own = flat - 3 + 6 * Noise.layers(seed ^ 5, x, z, 70, 2);
					Noise.Cell lake = Noise.cell(seed ^ 6, x, z, 150);
					double r = 40 + lake.roll(2) * 24;
					if (lake.roll(1) < 0.7 && lake.distance() < r) {
						double tt = lake.distance() / r;
						own = Math.min(own, WATER + 4 - 16 * (1 - tt * tt));
					}
				}
				case 3 -> own = flat + 6 + 46 * Math.pow(Math.max(0, 0.5 + 0.5 * Noise.layers(seed ^ 7, x, z, 130, 3)), 1.5) + 5 * Noise.ridge(seed ^ 8, x, z, 50);
				case 4 -> {
					Noise.Cell pillar = Noise.cell(seed ^ 9, x, z, 70);
					double rad = 5 + pillar.roll(2) * 8;
					own = flat + 2 + 3 * Noise.layers(seed ^ 14, x, z, 30, 2);
					if (pillar.roll(1) < 0.6 && pillar.distance() < rad) {
						double tt = pillar.distance() / rad;
						own = flat + 34 + pillar.roll(3) * 84 * (1 - 0.35 * tt * tt);
					}
				}
				case 5 -> {
					double v = 0.5 + 0.5 * Noise.layers(seed ^ 10, x, z, 170, 2);
					own = flat + 6 + Math.floor(v * 5) / 5 * 64 + 2 * Noise.at(seed ^ 15, x, z, 20);
					double gorge = Noise.ridge(seed ^ 11, x, z, 100);
					own -= 44 * Noise.step(0.8, 0.9, gorge);
				}
				default -> {
					own = flat - 8 + 10 * Noise.layers(seed ^ 12, x, z, 90, 3);
					own -= 38 * Noise.step(0.7, 0.9, Noise.ridge(seed ^ 13, x, z, 120));
				}
			}
			return (int) Math.round(Noise.mix(flat, own, Noise.step(0, 18, edge(x))));
		}

		/** The sky has a grid drawn on it every 48 blocks and a ring a hundred and fifty across every 1024. Null where it is clear. */
		static BlockState sky(int x, int z) {
			int dx = Math.floorMod(x + 512, 1024) - 512, dz = Math.floorMod(z + 662, 1024) - 512;
			if (Math.abs(Math.hypot(dx, dz) - 150) < 1.5) {
				return Blk.of("white_stained_glass");
			}
			if (Math.floorMod(x, 48) == 0 || Math.floorMod(z, 48) == 0) {
				return Blk.of("light_gray_stained_glass");
			}
			return null;
		}

		static boolean high(int y) {
			return y > SKY - 40;
		}
	}

	/** The sky sliding. The lines of the grid and the ring near somebody go up six blocks for five seconds and come back. */
	private static final class Sky {
		private Sky() {
		}

		static void slide(ServerPlayer player, ServerLevel level, long seed) {
			int px = player.getBlockX(), pz = player.getBlockZ();
			BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
			List<int[]> moved = new ArrayList<>();
			for (int x = px - 48; x <= px + 48; x++) {
				for (int z = pz - 48; z <= pz + 48; z++) {
					BlockState line = Bands.sky(x, z);
					if (line == null || !level.hasChunkAt(pos.set(x, Bands.SKY, z)) || !level.getBlockState(pos.set(x, Bands.SKY, z)).is(line.getBlock())) {
						continue;
					}
					level.setBlock(pos.set(x, Bands.SKY, z), Blk.of("air"), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
					level.setBlock(pos.set(x, Bands.SKY + 6, z), line, Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
					moved.add(new int[] {x, z});
				}
			}
			Tasks.later(100, () -> {
				BlockPos.MutableBlockPos back = new BlockPos.MutableBlockPos();
				for (int[] at : moved) {
					BlockState line = Bands.sky(at[0], at[1]);
					level.setBlock(back.set(at[0], Bands.SKY + 6, at[1]), Blk.of("air"), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
					level.setBlock(back.set(at[0], Bands.SKY, at[1]), line, Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
				}
			});
		}
	}

	/**
	 * The clocks. One stands on every edge between two bands, about every 190 blocks along it: a plinth, a post and a black panel with
	 * a two digit display. They count down from ten to two and start again. Now and then one of them gets to one.
	 */
	private static final class Clocks {
		private static final boolean[][] SEGMENTS = {
			{true, true, true, true, true, true, false}, {false, true, true, false, false, false, false}, {true, true, false, true, true, false, true},
			{true, true, true, true, false, false, true}, {false, true, true, false, false, true, true}, {true, false, true, true, false, true, true},
			{true, false, true, true, true, true, true}, {true, true, true, false, false, false, false}, {true, true, true, true, true, true, true},
			{true, true, true, true, false, true, true}};
		private static BlockState lit;
		private static BlockState dark;

		private Clocks() {
		}

		/** The clock standing at a column, as the edge it is on, its row, how high its feet are and its two indices. Null when there is none. */
		static int[] at(long seed, int x, int z) {
			int j = Math.floorDiv(x + 200, 200);
			int edge = 200 * j - 100;
			if (Math.abs(x - edge) > 8) {
				return null;
			}
			int k0 = Math.floorDiv(z + 96, 192);
			for (int k = k0 - 1; k <= k0 + 1; k++) {
				int row = row(seed, j, k);
				if (Math.abs(z - row) <= 1) {
					return new int[] {edge, row, Bands.top(seed, edge, row), j, k};
				}
			}
			return null;
		}

		static int row(long seed, int j, int k) {
			return k * 192 + (int) (Noise.unit(Noise.hash(seed ^ 0xC1, j, k)) * 50) - 25;
		}

		/** What a clock says: ten down to two, a step each second. Under one minute in twelve it goes on to one before it starts again. */
		static int value(long seed, long t, int j, int k) {
			long s = t / 20 + Math.floorMod(Noise.hash(seed ^ 0xC3, j, k), 9L);
			int step = (int) Math.floorMod(s, 9L);
			if (step == 8 && Math.floorMod(Noise.hash(seed ^ 0xC2, t / 1200, j * 31L + k), 12L) == 0) {
				return 1;
			}
			return 10 - step;
		}

		/** Whether a pixel of the display is lit. The panel is fifteen wide and nine tall, the digits five wide and seven tall. */
		static boolean pixel(int value, int px, int py) {
			int digit, lx;
			if (px >= 2 && px <= 6) {
				digit = value / 10;
				lx = px - 2;
				if (digit == 0) {
					return false;
				}
			} else if (px >= 8 && px <= 12) {
				digit = value % 10;
				lx = px - 8;
			} else {
				return false;
			}
			int ly = py - 1;
			boolean[] on = SEGMENTS[digit];
			boolean across = lx >= 1 && lx <= 3;
			return across && ly == 6 && on[0] || lx == 4 && (ly == 4 || ly == 5) && on[1] || lx == 4 && (ly == 1 || ly == 2) && on[2] || across && ly == 0 && on[3]
				|| lx == 0 && (ly == 1 || ly == 2) && on[4] || lx == 0 && (ly == 4 || ly == 5) && on[5] || across && ly == 3 && on[6];
		}

		static void tick(ServerPlayer player, ServerLevel level, long seed, long t) {
			if (lit == null) {
				lit = Blk.of("sea_lantern");
				dark = Blk.of("black_concrete");
			}
			int px = player.getBlockX(), pz = player.getBlockZ();
			BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
			for (int j = Math.floorDiv(px - 40 + 200, 200); j <= Math.floorDiv(px + 40 + 200, 200); j++) {
				int edge = 200 * j - 100;
				if (Math.abs(edge - px) > 40) {
					continue;
				}
				for (int k = Math.floorDiv(pz - 40 + 96, 192); k <= Math.floorDiv(pz + 40 + 96, 192); k++) {
					int row = row(seed, j, k);
					if (Math.abs(row - pz) > 40 || !level.hasChunkAt(pos.set(edge, 64, row))) {
						continue;
					}
					int y0 = Bands.top(seed, edge, row);
					int value = value(seed, t, j, k);
					for (int py = 1; py <= 7; py++) {
						for (int cx = 1; cx <= 13; cx++) {
							BlockState want = pixel(value, cx, py) ? lit : dark;
							pos.set(edge - 7 + cx, y0 + 11 + py, row);
							BlockState now = level.getBlockState(pos);
							if (now.getBlock() != want.getBlock() && (now.is(lit.getBlock()) || now.is(dark.getBlock()))) {
								level.setBlock(pos, want, Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
							}
						}
					}
				}
			}
		}
	}

	/** The chairs. They stand in rows on the white band facing the ring and there are a few more after every programme. */
	private static final class Chairs {
		private static BlockState chair;

		private Chairs() {
		}

		static int count(long t) {
			return (int) Math.min(600, 8 + 3 * Math.floorDiv(t, Prog.PERIOD));
		}

		static void run(ServerPlayer player, ServerLevel level, long seed, long t) {
			int px = player.getBlockX(), pz = player.getBlockZ();
			if (Math.abs(px) > 140 || pz < -80 || pz > 180) {
				return;
			}
			if (chair == null) {
				chair = Blk.of("dark_oak_stairs[facing=south]");
			}
			BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
			int placed = 0;
			int total = count(t);
			for (int i = 0; i < total && placed < 30; i++) {
				int x = (i % 15 - 7) * 3, z = -12 + i / 15 * 3;
				if (Math.abs(x - px) > 40 || Math.abs(z - pz) > 40 || !level.hasChunkAt(pos.set(x, 64, z))) {
					continue;
				}
				int top = Bands.top(seed, x, z);
				BlockState floor = level.getBlockState(pos.set(x, top, z));
				if ((!floor.is(Show.skin(0).getBlock()) && !floor.is(Show.GREY.getBlock())) || !level.getBlockState(pos.set(x, top + 1, z)).isAir()) {
					continue;
				}
				level.setBlock(pos, chair, Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
				placed++;
			}
		}
	}

	/**
	 * The programme. One in every eight minutes or so the tone stops for one minute and the bands go. Everything about it is worked out
	 * from the number of the programme, the seed and the clock, so everybody sees the same and nothing needs remembering.
	 */
	private static final class Prog {
		static final long PERIOD = 9600;
		static final long LENGTH = 1200;
		static final int MAXH = 40;
		private static Set<Block> palette;

		private Prog() {
		}

		/** The tick programme {@code n} starts on, somewhere in the first four minutes of its stretch. */
		static long begin(long seed, long n) {
			return n * PERIOD + (long) (Noise.unit(Noise.hash(seed ^ 0x7C, n, 1)) * 4800);
		}

		static boolean on(long seed, long t) {
			long start = begin(seed, Math.floorDiv(t, PERIOD));
			return t >= start && t < start + LENGTH;
		}

		/** A set: what is on, and its middle and size. */
		record Spot(int kind, int ax, int az, int radius) {
		}

		/** The set that stands in a band's slice of the land, if there is one. Only the white, yellow and green bands carry them. */
		static Spot spot(long seed, long n, int k, int cz) {
			int b = Math.floorMod(k, 7);
			if (b != 0 && b != 1 && b != 3) {
				return null;
			}
			long h = Noise.hash(seed ^ 0x5E7, k, cz);
			int ax = k * 200 + (int) (Noise.unit(h) * 50 - 25);
			int az = cz * 240 + 120 + (int) (Noise.unit(Noise.mix(h + 1)) * 80 - 40);
			if (Math.hypot(ax, az) < 140 || Noise.unit(Noise.mix(h + 2)) > 0.75) {
				return null;
			}
			int kind = (int) Math.floorMod(Noise.hash(seed ^ 0x9A, n, k, cz), 4L);
			return new Spot(kind, ax, az, 44 + (int) (Noise.unit(Noise.mix(h + 3)) * 12));
		}

		static Spot at(long seed, long n, int x, int z) {
			int k = Math.floorDiv(x + 100, 200);
			int c0 = Math.floorDiv(z, 240);
			for (int cz = c0 - 1; cz <= c0 + 1; cz++) {
				Spot s = spot(seed, n, k, cz);
				if (s != null && Math.hypot(x - s.ax, z - s.az) < s.radius) {
					return s;
				}
			}
			return null;
		}

		/** One column of a set, from the block over the ground upward, or null when it is bare floor. */
		static BlockState[] stack(long seed, Spot s, int x, int z) {
			Stk st = new Stk();
			int dx = x - s.ax, dz = z - s.az;
			switch (s.kind) {
				case 0 -> Sets.kitchen(st, dx, dz);
				case 1 -> Sets.weather(st, seed, dx, dz, x, z);
				case 2 -> Sets.stadium(st, dx, dz);
				default -> Sets.room(st, dx, dz);
			}
			return st.done();
		}

		/** Takes down what a set put up in a column: only blocks the sets are made of, so nothing else is touched. */
		static int clear(ServerLevel level, BlockPos.MutableBlockPos pos, int x, int top, int z) {
			if (palette == null) {
				palette = new HashSet<>();
				for (BlockState each : Sets.all()) {
					palette.add(each.getBlock());
				}
			}
			int removed = 0;
			BlockState air = Blk.of("air");
			for (int y = top + 1; y <= top + MAXH; y++) {
				if (palette.contains(level.getBlockState(pos.set(x, y, z)).getBlock())) {
					level.setBlock(pos, air, Show.FLAGS);
					removed++;
				}
			}
			return removed;
		}

		/** Things lie about in a set for the minute. Whatever is picked up stays picked up. */
		static void pickups(ServerLevel level, long seed, long n, ServerPlayer player) {
			int k0 = Math.floorDiv(player.getBlockX() + 100, 200), c0 = Math.floorDiv(player.getBlockZ(), 240);
			for (int k = k0 - 1; k <= k0 + 1; k++) {
				for (int cz = c0 - 1; cz <= c0 + 1; cz++) {
					Spot s = spot(seed, n, k, cz);
					if (s == null || Math.hypot(player.getX() - s.ax, player.getZ() - s.az) > s.radius + 20) {
						continue;
					}
					long key = Noise.hash(seed ^ 0x33, n, k * 977L + cz);
					if (!LAID.add(key)) {
						continue;
					}
					if (LAID.size() > 400) {
						LAID.clear();
						LAID.add(key);
					}
					boolean luck = Noise.unit(Noise.mix(key)) < 0.34;
					String[][] things = switch (s.kind) {
						case 0 -> new String[][] {{"testcard_set_supper", "2"}, {"testcard_interval_tea", "1"}};
						case 1 -> new String[][] {{"raw_testcard_magentine", "6"}, {"raw_testcard_greyscale_iron", "3"}};
						case 2 -> new String[][] {{"testcard_set_supper", "1"}, {luck ? "testcard_folding_chair" : "raw_testcard_toneglass", luck ? "1" : "2"}};
						default -> new String[][] {{"testcard_interval_tea", "3"}, {luck ? "testcard_tone_fork" : "raw_testcard_gridsilver", "1"}};
					};
					double y = Bands.top(seed, s.ax, s.az) + 16;
					for (int i = 0; i < things.length; i++) {
						ItemEntity drop = new ItemEntity(level, s.ax + 3.5 + i * 1.2, y, s.az + 0.5, CustomItems.stack(things[i][0], Integer.parseInt(things[i][1])));
						drop.setDeltaMovement(0, 0, 0);
						level.addFreshEntity(drop);
						Tasks.later((int) LENGTH - 40, () -> {
							if (!drop.isRemoved()) {
								drop.discard();
							}
						});
					}
				}
			}
		}
	}

	/** A column of blocks for a set, filled from the bottom. */
	private static final class Stk {
		private final BlockState[] a = new BlockState[Prog.MAXH];
		private int top;

		void put(int from, int to, BlockState state) {
			for (int y = Math.max(1, from); y <= Math.min(Prog.MAXH, to); y++) {
				a[y - 1] = state;
				top = Math.max(top, y);
			}
		}

		BlockState[] done() {
			return top == 0 ? null : java.util.Arrays.copyOf(a, top);
		}
	}

	/** The four sets, each drawn from the middle outward. Heights count from the block over the ground. */
	private static final class Sets {
		private static final BlockState PLANKS = Blk.of("oak_planks"), LOG = Blk.of("stripped_oak_log"), RED_CARPET = Blk.of("red_carpet"), WHITE_CARPET = Blk.of("white_carpet"),
			GREY = Blk.of("gray_concrete"), STEW = Blk.of("orange_terracotta"), CRUST = Blk.of("orange_terracotta"), CRUMB = Blk.of("yellow_terracotta"), SMOOTH = Blk.of("smooth_stone"),
			BLACK = Blk.of("black_concrete"), MAGMA = Blk.of("magma_block"), LIME_CARPET = Blk.of("lime_carpet"), SEA_CARPET = Blk.of("light_blue_carpet"),
			WHITE_CONCRETE = Blk.of("white_concrete"), BLUE_CONCRETE = Blk.of("blue_concrete"), RED_CONCRETE = Blk.of("red_concrete"), YELLOW_CONCRETE = Blk.of("yellow_concrete"),
			ORANGE_CONCRETE = Blk.of("orange_concrete"), WHITE_WOOL = Blk.of("white_wool"), RAIN = Blk.of("light_blue_stained_glass"), BRICK = Blk.of("stone_bricks"),
			IRON = Blk.of("iron_block"), LAMP = Blk.of("sea_lantern"), BROWN_WOOL = Blk.of("brown_wool"), ORANGE_WOOL = Blk.of("orange_wool"), BRICKS = Blk.of("bricks"),
			SHROOM = Blk.of("shroomlight"), SHADE = Blk.of("yellow_stained_glass"), BIRCH = Blk.of("birch_planks"), BROWN_CARPET = Blk.of("brown_carpet"),
			ORANGE_CARPET = Blk.of("orange_carpet"), SPRUCE = Blk.of("spruce_planks"), HEAD = Blk.of("white_terracotta");
		private static final BlockState[] CROWD = {Blk.of("red_wool"), Blk.of("yellow_wool"), Blk.of("blue_wool"), Blk.of("white_wool"), Blk.of("lime_wool"), Blk.of("magenta_wool"), Blk.of("orange_wool")};
		private static final BlockState[] SCREEN = {Blk.of("white_concrete"), Blk.of("yellow_concrete"), Blk.of("light_blue_concrete"), Blk.of("lime_concrete"), Blk.of("purple_concrete"),
			Blk.of("red_concrete"), Blk.of("blue_concrete")};

		private Sets() {
		}

		static List<BlockState> all() {
			List<BlockState> every = new ArrayList<>(List.of(PLANKS, LOG, RED_CARPET, WHITE_CARPET, GREY, STEW, CRUMB, SMOOTH, BLACK, MAGMA, LIME_CARPET, SEA_CARPET, WHITE_CONCRETE,
				BLUE_CONCRETE, RED_CONCRETE, YELLOW_CONCRETE, ORANGE_CONCRETE, WHITE_WOOL, RAIN, BRICK, IRON, LAMP, BROWN_WOOL, ORANGE_WOOL, BRICKS, SHROOM, SHADE, BIRCH, BROWN_CARPET,
				ORANGE_CARPET, SPRUCE, HEAD));
			every.addAll(List.of(CROWD));
			every.addAll(List.of(SCREEN));
			return every;
		}

		/** A table the length of a street with a pot, a loaf and a stove on it. A meal is cooking. */
		static void kitchen(Stk s, int dx, int dz) {
			if (Math.abs(dx) <= 20 && Math.abs(dz) <= 9) {
				if (Math.abs(dx) >= 17 && Math.abs(dz) >= 6) {
					s.put(1, 9, LOG);
				}
				s.put(10, 10, PLANKS);
				if (Math.abs(dx) <= 19 && Math.abs(dz) <= 8) {
					s.put(11, 11, ((dx >> 1) + (dz >> 1) & 1) == 0 ? RED_CARPET : WHITE_CARPET);
				}
			}
			double pot = Math.hypot(dx + 9, dz);
			if (pot < 8) {
				s.put(12, 12, GREY);
				if (pot >= 6.5) {
					s.put(13, 19, GREY);
				} else {
					s.put(13, 16, STEW);
				}
			}
			double ex = (dx - 10) / 9.0, ez = (dz + 1) / 5.0, inside = 1 - ex * ex - ez * ez;
			if (inside > 0) {
				int h = (int) (5 * Math.sqrt(inside));
				if (h > 0) {
					s.put(12, 11 + h, CRUMB);
					s.put(12 + h, 12 + h, CRUST);
				}
			}
			if (dx >= 26 && dx <= 40 && Math.abs(dz) <= 8) {
				s.put(1, 8, SMOOTH);
				int[][] rings = {{30, -4}, {36, -4}, {30, 4}, {36, 4}};
				for (int[] ring : rings) {
					if (Math.hypot(dx - ring[0], dz - ring[1]) < 3.2) {
						s.put(9, 9, BLACK);
					}
				}
				if (Math.hypot(dx - 33, dz) < 3.2) {
					s.put(9, 9, MAGMA);
				}
			}
		}

		/** A map you can walk across: sea and land in carpet, isobars round a high and a low, a cold front, a warm front, a sun and a cloud with rain. */
		static void weather(Stk s, long seed, int dx, int dz, int x, int z) {
			double land = Noise.at(seed ^ 0x71, x, z, 36) + 0.4 * Noise.at(seed ^ 0x72, x, z, 14);
			s.put(1, 1, land > -0.05 ? LIME_CARPET : SEA_CARPET);
			double high = Math.hypot(dx + 14, dz + 10), low = Math.hypot(dx - 18, dz - 12);
			if (high < 30 && Math.floorMod((int) Math.round(high), 7) == 0 || low < 30 && Math.floorMod((int) Math.round(low), 7) == 0) {
				s.put(1, 1, WHITE_CONCRETE);
			}
			// Cold front: a blue line with teeth. Warm front: a red line with humps. Both run across the map at a slant.
			double cp = (dx + 30) * 0.8 + (dz + 20) * 0.6, cq = -(dx + 30) * 0.6 + (dz + 20) * 0.8;
			if (Math.abs(cp) < 48) {
				int fm = Math.floorMod((int) Math.floor(cp), 7);
				if (Math.abs(cq) < 0.8 || fm < 4 && cq > 0.8 && cq < 0.8 + 3.2 * (1 - fm / 4.0)) {
					s.put(1, 2, BLUE_CONCRETE);
				}
			}
			double wp = -(dx - 10) * 0.6 + (dz + 30) * 0.8, wq = -(dx - 10) * 0.8 - (dz + 30) * 0.6;
			if (Math.abs(wp) < 40) {
				int fm = Math.floorMod((int) Math.floor(wp), 8);
				if (Math.abs(wq) < 0.8 || fm < 5 && wq > 0.8 && wq < 0.8 + 3.0 * Math.sin(Math.PI * fm / 5.0)) {
					s.put(1, 2, RED_CONCRETE);
				}
			}
			double sun = Math.hypot(dx + 24, dz - 22);
			if (sun < 6) {
				s.put(1, 2, YELLOW_CONCRETE);
			} else if (sun < 10 && Math.cos(8 * Math.atan2(dz - 22, dx + 24)) > 0.6) {
				s.put(1, 1, ORANGE_CONCRETE);
			}
			double[][] cloud = {{24, -26, 6}, {31, -24, 5}, {17, -24, 5}};
			for (double[] ball : cloud) {
				double d = Math.hypot(dx - ball[0], dz - ball[1]);
				if (d < ball[2]) {
					s.put(1, 1 + (int) (Math.sqrt(ball[2] * ball[2] - d * d) * 0.7), WHITE_WOOL);
				}
			}
			if (dx >= 16 && dx <= 32 && dz >= -17 && dz <= -8 && Math.floorMod(dx, 3) == 0 && Math.floorMod(dz, 3) == 0) {
				s.put(1, 5, RAIN);
			}
		}

		/** An oval of terraces with a pitch in it, floodlights at the corners and a crowd standing still on every step. */
		static void stadium(Stk s, int dx, int dz) {
			double rho = Math.hypot(dx / 28.0, dz / 20.0);
			if (rho < 0.93) {
				s.put(1, 1, LIME_CARPET);
				if (dx == 0 || rho >= 0.89 || Math.abs(Math.hypot(dx, dz) - 5.4) < 0.6) {
					s.put(1, 1, WHITE_CARPET);
				}
				if (Math.abs(dx) == 24 && Math.abs(dz) == 3) {
					s.put(1, 6, WHITE_CONCRETE);
				}
				if (Math.abs(dx) == 24 && Math.abs(dz) < 3) {
					s.put(6, 6, WHITE_CONCRETE);
				}
			} else if (rho >= 1.0 && rho < 1.5) {
				int step = (int) ((rho - 1.0) * 12);
				int h = 2 * (step + 1);
				s.put(1, h, BRICK);
				if (Math.floorMod(dx, 2) == 0 && Math.floorMod(dz, 2) == 0) {
					s.put(h + 1, h + 2, CROWD[Math.floorMod(dx * 7 + dz * 13 + (dx * dz >> 2), 7)]);
					s.put(h + 3, h + 3, HEAD);
				}
			}
			if (Math.abs(Math.abs(dx) - 34) <= 1 && Math.abs(Math.abs(dz) - 24) <= 1) {
				if (Math.abs(dx) == 34 && Math.abs(dz) == 24) {
					s.put(1, 30, IRON);
				}
				s.put(31, 32, LAMP);
			}
		}

		/** A sitting room: a sofa as long as a ship, a standing lamp, a fire lit in the grate and a television showing the test card. */
		static void room(Stk s, int dx, int dz) {
			s.put(1, 1, BROWN_CARPET);
			double rug = Math.hypot(dx, dz - 4);
			if (rug < 14) {
				s.put(1, 1, rug >= 11 ? WHITE_CARPET : ORANGE_CARPET);
			}
			if (dx >= -24 && dx <= 4 && dz >= -26 && dz <= -14) {
				s.put(1, 6, BROWN_WOOL);
				if (dz <= -23) {
					s.put(7, 14, BROWN_WOOL);
				}
				if (dx <= -21 || dx >= 1) {
					s.put(7, 9, BROWN_WOOL);
				}
				if (dz >= -22 && dx >= -20 && dx <= 0 && Math.floorMod(dx + 20, 10) < 9) {
					s.put(7, 7, ORANGE_WOOL);
				}
			}
			if (dx >= 27 && dx <= 31 && Math.abs(dz) <= 12) {
				s.put(1, 6, SPRUCE);
			}
			if (dx >= 28 && dx <= 30 && Math.abs(dz) <= 10) {
				boolean rim = Math.abs(dz) == 10;
				for (int y = 7; y <= 22; y++) {
					boolean edge = rim || y <= 8 || y >= 21;
					if (edge) {
						s.put(y, y, IRON);
					} else if (dx == 28 && Math.abs(dz) <= 8 && y >= 9 && y <= 20) {
						s.put(y, y, SCREEN[Math.min(6, Math.floorDiv((dz + 8) * 7, 17))]);
					} else {
						s.put(y, y, BLACK);
					}
				}
			}
			double lamp = Math.hypot(dx + 30, dz - 12);
			if (lamp < 0.5) {
				s.put(1, 22, BIRCH);
				s.put(23, 26, LAMP);
			} else if (lamp >= 3.5 && lamp <= 5) {
				s.put(23, 27, SHADE);
			}
			if (Math.abs(dx) <= 12 && dz >= 24 && dz <= 29) {
				boolean opening = Math.abs(dx) <= 6 && dz <= 27;
				s.put(opening ? 13 : 1, 22, BRICKS);
				if (opening) {
					s.put(1, 1, BRICK);
					if (Math.abs(dx) <= 3 && dz <= 26) {
						s.put(2, 3, SHROOM);
					}
				}
			}
		}
	}

	/**
	 * What the programme does each second to the ground near somebody. Where a column's top is one of the bar colours, the grey of a
	 * programme or the studio floor, it is made what it should be now: bars between programmes, grey or studio floor during one. A
	 * studio floor column also carries its set above it, and takes it down again when the programme ends. Nothing built by hand is
	 * touched and no more than {@link #BUDGET} blocks are changed in a second, shared among everyone there.
	 */
	private static final class Show {
		static final int FLAGS = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE;
		static final BlockState GREY = Blk.of("light_gray_concrete");
		private static final int REACH = 18;
		private static final int BUDGET = 1200;
		private static final String[] SKINS = {"white_concrete", "yellow_concrete", "light_blue_concrete", "lime_concrete", "purple_concrete", "red_concrete", "blue_concrete"};
		private static BlockState[] skins;
		private static BlockState floor;
		private static long second = -1;
		private static int spent;

		private Show() {
		}

		static BlockState skin(int band) {
			if (skins == null) {
				skins = new BlockState[7];
				for (int i = 0; i < 7; i++) {
					skins[i] = Blk.of(SKINS[i]);
				}
			}
			return skins[band];
		}

		private static boolean bar(BlockState state) {
			for (int i = 0; i < 7; i++) {
				if (state.is(skin(i).getBlock())) {
					return true;
				}
			}
			return false;
		}

		static void run(ServerPlayer player, ServerLevel level, long seed, long t) {
			if (t / 20 != second) {
				second = t / 20;
				spent = 0;
			}
			if (spent >= BUDGET) {
				return;
			}
			if (floor == null) {
				floor = Blk.of("cc:testcard_set_floor");
			}
			boolean on = Prog.on(seed, t);
			long n = Math.floorDiv(t, Prog.PERIOD);
			int quota = Math.min(BUDGET - spent, Math.max(200, BUDGET / Math.max(1, level.players().size())));
			int used = 0;
			BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
			int span = REACH * 2 + 1;
			int turn = level.getRandom().nextInt(span);
			for (int i = 0; i < span && used < quota; i++) {
				int z = player.getBlockZ() - REACH + (i + turn) % span;
				for (int x = player.getBlockX() - REACH; x <= player.getBlockX() + REACH && used < quota; x++) {
					if (!level.hasChunkAt(pos.set(x, 64, z))) {
						continue;
					}
					int top = Bands.top(seed, x, z);
					BlockState at = level.getBlockState(pos.set(x, top, z));
					boolean studio = at.is(floor.getBlock());
					if (!studio && !at.is(GREY.getBlock()) && !bar(at)) {
						continue;
					}
					Prog.Spot spot = on ? Prog.at(seed, n, x, z) : null;
					if (spot != null) {
						if (!studio) {
							level.setBlock(pos.set(x, top, z), floor, FLAGS);
							used++;
						}
						BlockState[] stack = Prog.stack(seed, spot, x, z);
						if (stack != null) {
							for (int k = 0; k < stack.length; k++) {
								if (stack[k] == null || !level.getBlockState(pos.set(x, top + 1 + k, z)).isAir()) {
									continue;
								}
								level.setBlock(pos, stack[k], FLAGS);
								used++;
							}
						}
					} else {
						if (studio) {
							used += Prog.clear(level, pos, x, top, z);
						}
						BlockState want = on ? GREY : skin(Bands.band(x));
						if (at.getBlock() != want.getBlock()) {
							level.setBlock(pos.set(x, top, z), want, FLAGS);
							used++;
						}
					}
				}
			}
			spent += used;
		}
	}

	/** Seven countries in cells that are bands of two hundred. Each is hard edged and has its own ground, but they meet on flat plains. */
	private static final class Bars extends Land {
		private final BlockState stone = b("cc:testcard_bar_stone"), step = b("cc:testcard_step_block"), grid = b("cc:testcard_grid_block"), bed = b("bedrock"), water = b("water"),
			air = b("air"), iron = b("iron_block"), black = b("black_concrete"), white = b("white_concrete"), lamp = b("sea_lantern"), dust = b("light_gray_concrete");
		private final BlockState[] skins = {b("white_concrete"), b("yellow_concrete"), b("light_blue_concrete"), b("lime_concrete"), b("purple_concrete"), b("red_concrete"), b("blue_concrete")};
		private final BlockState[] deep = {b("white_concrete"), b("yellow_terracotta"), b("cyan_concrete"), b("green_concrete"), b("magenta_concrete"), b("red_terracotta"), b("blue_concrete")};

		Bars(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return Bands.WATER + 1;
		}

		@Override
		public int surface(int x, int z) {
			return Bands.top(seed, x, z);
		}

		@Override
		public int biome(int x, int z) {
			return Bands.band(x);
		}

		@Override
		public void column(Column c) {
			int x = c.x, z = c.z;
			int top = Bands.top(seed, x, z);
			int b = Bands.band(x);
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top, stone);
			// Underneath the picture the grey step ramp runs in sheets every 24 blocks and a grid is drawn on every other one.
			for (int y = c.minY + 2; y < top - 3; y++) {
				int m = Math.floorMod(y + (x >> 4), 24);
				if (m < 2) {
					c.set(y, step);
				} else if (m == 12 && (Math.floorMod(x, 6) == 0 || Math.floorMod(z, 6) == 0)) {
					c.set(y, grid);
				}
			}
			// Hollow sheets where two slow fields cross zero.
			for (int y = -48; y < top - 10; y += 6) {
				if (Math.abs(Noise.at(seed ^ 31, x, y, z, 46)) < 0.06 && Math.abs(Noise.at(seed ^ 32, x, y, z, 46)) < 0.06) {
					c.fill(y, y + 2, air);
				}
			}
			c.fill(top - 3, top - 2, deep[b]);
			c.fill(top - 1, top, skins[b]);
			if (b == 2 && top < Bands.WATER) {
				c.fill(top + 1, Bands.WATER, water);
			}
			BlockState line = Bands.sky(x, z);
			if (line != null) {
				c.set(Bands.SKY, line);
			}
			int[] clock = Clocks.at(seed, x, z);
			if (clock != null) {
				int dx = x - clock[0], y0 = clock[2];
				if (Math.abs(dx) <= 1 && Math.abs(z - clock[1]) <= 1) {
					c.fill(Math.min(top, y0) - 1, y0 + 1, step);
				}
				if (dx == 0 && z == clock[1]) {
					c.fill(y0 + 2, y0 + 10, iron);
				}
				if (z == clock[1] && Math.abs(dx) <= 7) {
					for (int py = 0; py <= 8; py++) {
						c.set(y0 + 11 + py, py == 0 || py == 8 || Math.abs(dx) == 7 ? iron : black);
					}
				}
			}
		}

		@Override
		public void dress(Dresser d) {
			// White: floodlights on long legs, the way a set is lit.
			d.scatter(0.3, 0, (x, y, z) -> {
				if (Bands.high(y)) {
					return;
				}
				int h = d.range(14, 24);
				d.post(x, y - 1, z, h, iron);
				d.beam(x - 3, y + h, z, x + 3, y + h, z, 0.5, 0.5, iron);
				d.set(x - 3, y + h - 1, z, lamp);
				d.set(x + 3, y + h - 1, z, lamp);
			});
			// Yellow: arches of dust-coloured concrete, the cranes the cameras rode on.
			d.scatter(0.25, 1, (x, y, z) -> {
				if (!Bands.high(y)) {
					d.arch(x, y - 1, z, d.range(0.0, Math.PI), d.range(14.0, 26.0), d.range(8.0, 18.0), 1.4, b("yellow_concrete"));
				}
			});
			// Blue: reeds of pale concrete at the water's edge with a bead of glass on each.
			d.scatter(1.2, 2, (x, y, z) -> {
				if (Bands.high(y)) {
					return;
				}
				int h = d.range(3, 8);
				d.post(x, y, z, h, b("light_blue_concrete"));
				d.set(x, y + h, z, b("light_blue_stained_glass"));
			});
			// Green: lollipops, a post with a round of leaves on the top that are only ever the one green.
			d.scatter(0.6, 3, (x, y, z) -> {
				if (Bands.high(y)) {
					return;
				}
				int h = d.range(6, 14);
				d.post(x, y, z, h, b("green_concrete"));
				d.blob(x, y + h + 2, z, d.range(2.5, 4.5), d.range(2.0, 3.5), d.range(2.5, 4.5), 0.2, false, b("lime_concrete"));
			});
			// Purple: shards that lean the way the picture was pushed.
			d.scatter(0.8, 4, (x, y, z) -> {
				if (!Bands.high(y)) {
					d.spike(x, y, z, d.range(1.0, 2.4), d.range(6, 16), d.range(-1.5, 1.5), d.range(-1.5, 1.5), b("purple_concrete"));
				}
			});
			// Red: slats stood on end, a stripe at a time.
			d.scatter(0.7, 5, (x, y, z) -> {
				if (Bands.high(y)) {
					return;
				}
				int h = d.range(4, 18);
				d.post(x, y, z, h, b("red_concrete"));
				d.set(x, y + h, z, black);
			});
			// Night: small stars on the ground, one block each.
			d.scatter(2.0, 6, (x, y, z) -> {
				if (!Bands.high(y)) {
					d.set(x, y, z, lamp);
				}
			});
			// Every band: a pylon of the grey step ramp, a block narrower at each step, for no reason.
			d.scatter(0.1, -1, (x, y, z) -> {
				if (Bands.high(y)) {
					return;
				}
				for (int i = 0; i < 6; i++) {
					d.disc(x, y + i * 2, z, 3.2 - i * 0.5, false, i % 2 == 0 ? dust : white);
					d.disc(x, y + i * 2 + 1, z, 3.2 - i * 0.5, false, i % 2 == 0 ? dust : white);
				}
			});
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("testcard_bar_stone", "Bar Stone", 1.3, 0, "Stone that was cut in stripes and put back crooked. It still reads as one grey.");
		kit.block("testcard_step_block", "Step Block", 1.5, 0, "One step of the grey ramp, picked out of eight. It is not the lightest and it is not the darkest.");
		kit.block("testcard_grid_block", "Grid Block", 1.2, 0, "A block with lines drawn on it to say where everything should be. It was drawn a little off.");
		kit.block("testcard_set_floor", "Studio Floor", 1.0, 3, "Floor from a set. It looks like somebody's kitchen from a long way off and like nothing from here.");
		kit.ore("testcard_magentine", "Magentine", 0, -20, 160, 0, Items.AMETHYST_SHARD, "The colour that comes out when two of the others are misaligned. It is only ever slightly wrong.");
		kit.ore("testcard_greyscale_iron", "Greyscale Iron", 1, -40, 130, 0, Items.RAW_IRON, "Iron in eight steps from white to black. It has been checked and all eight are there.");
		kit.ore("testcard_toneglass", "Toneglass", 2, -64, 70, 3, Items.QUARTZ, "Glass that rings with one note when it is touched. Nobody has found out how to make it ring another.");
		kit.ore("testcard_gridsilver", "Gridsilver", 3, -64, 0, 1, Items.IRON_NUGGET, "Silver drawn into the lines of a grid. It was meant to say where to stand.");
		kit.part("testcard_cue_card", "Cue Card", Items.PAPER, "Held up out of shot. It says Smile. It has said Smile for a very long time.");

		kit.armour("testcard", "Test Card", new String[] {"Monitor Head", "Bar Plate", "Ramp Greaves", "Step Boots"}, 0xE8D060, 1.0,
				"A box for a head with a circle on its face. Seven bars down the front and a cape cut like a level meter. Every piece is the colour it was told to be.",
				CRIT_DAMAGE, 40, SPEED, 10)
			.two("Hard Edged. +45 Defense and +20 Crit Damage.", DEFENSE, 45, CRIT_DAMAGE, 20)
			.four("Hold the Line: while the tone plays you have 120 more Defense. While a programme is on you have 60 more Strength and 15 more Speed instead.", STRENGTH, 30)
			.always(player -> {
				ServerLevel level = player.level();
				if (Prog.on(level.getSeed(), level.getGameTime())) {
					act.buff(player, "testcard_programme", 2.5, STRENGTH, 60, SPEED, 15);
				} else {
					act.buff(player, "testcard_tone", 2.5, DEFENSE, 120);
				}
			}).winged().make();

		kit.gear("testcard_pattern_blade", "Pattern Blade", ItemKind.SWORD, true, "Seven bars of colour ground into one edge with a grey ramp for a ridge. It is the same blade from every side.",
			List.of(Kit.click("Hold the Bars", 60, 9, "Seven bars of colour fan out in front of you one after another. Each cuts for 80, so what stands across three of them is cut for 240.", player -> {
				ServerLevel level = player.level();
				Vec3 eye = player.getEyePosition().add(0, -0.4, 0);
				Vec3 look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				Vec3 side = new Vec3(-look.z, 0, look.x);
				for (int i = 0; i < 7; i++) {
					int n = i;
					Tasks.later(i * 3, () -> {
						Vec3 from = eye.add(side.scale((n - 3) * 1.1)), to = from.add(look.scale(11));
						Gear.along(player, from, to, 1.2).forEach(each -> act.strike(player, each, 80));
						Beam.fire(level, from, to, new Beam.Options(BARS[n], 0.25f, 6, true));
					});
				}
				Acts.sound(player, "block.note_block.bit", 1, 0.8);
			})), DAMAGE, 205, STRENGTH, 85, CRIT_DAMAGE, 50, SPEED, 10);
		kit.gear("testcard_still_frame", "Still Frame", ItemKind.DAGGER, false, "One picture, held. It is very sharp in the middle and blurred at the edges.",
			List.of(Kit.onHit("Hold Still", 0, "A hit on an enemy that is standing still cuts it for 190 more.", (player, target) -> {
				if (target.getDeltaMovement().horizontalDistanceSqr() < 0.0004) {
					act.strike(player, target, 190);
					Sfx.burst(player.level(), target.getEyePosition(), ParticleTypes.END_ROD, 4, 0.1);
					Acts.sound(player, "block.note_block.bit", 1, 1.9);
				}
			})), DAMAGE, 125, STRENGTH, 60, CRIT_CHANCE, 25, CRIT_DAMAGE, 70);
		kit.gear("testcard_boom_pole", "Boom Pole", ItemKind.SPEAR, false, "A microphone on a pole. It is always held just out of the picture and it is always in the way.",
			List.of(Kit.click("Boom Over", 55, 7, "The pole swings overhead 16 blocks long and two wide. It cuts for 260 and what it hits glows for six seconds.", player -> {
				act.lance(player, YELLOW, 16, 2.0, 260).forEach(each -> Acts.effect(each, MobEffects.GLOWING, 6, 1));
				Acts.sound(player, "item.trident.throw", 1.2, 0.7);
			})), DAMAGE, 178, STRENGTH, 85, SPEED, 10);
		kit.gear("testcard_clapperboard", "Clapperboard", ItemKind.AXE, false, "Scene 12. Take 41. It has been on take 41 for as long as anybody has had it.",
			List.of(Kit.click("Take Two", 55, 8, "A clap five blocks round for 200. A second later the same clap lands again for 200 on the same ground.", player -> {
				Vec3 at = player.position().add(com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(2.5));
				act.blast(player, at, WHITE, 4.5, 8, 200, hit -> Acts.sound(player, "block.wooden_trapdoor.close", 1.4, 0.7));
				act.blast(player, at, YELLOW, 4.5, 28, 200, hit -> Acts.sound(player, "block.wooden_trapdoor.close", 1.4, 0.6));
			})), DAMAGE, 215, STRENGTH, 95, DEFENSE, 15);
		kit.gear("testcard_tuning_staff", "Tuning Staff", ItemKind.STAFF, false, "A dial on a pole with a ring on the end. Turn it and everything gets a little further away from the tone.",
			List.of(Kit.click("Sweep the Dial", 70, 11, "Three rings go out from you at three, six and nine blocks. Each cuts for 95, so what stands close is cut for 285.", player -> {
				Vec3 at = player.position();
				int[] radii = {3, 6, 9};
				for (int i = 0; i < 3; i++) {
					act.blast(player, at, CYAN, radii[i], 6 + i * 8, 95, hit -> Acts.sound(player, "block.note_block.chime", 1.2, 0.6));
				}
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "testcard_bar_pick", "Bar Pick", "A pick that takes the colour out of whatever it hits and keeps it for the grip.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "testcard_gantry_axe", "Gantry Axe", "Cut from a lighting gantry. It was bolted to something and has not noticed.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "testcard_rostrum_spade", "Rostrum Spade", "A flat blade on a short stand. It is for digging up the ground in front of the desk.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "testcard_line_hoe", "Line Hoe", "The rows come out in bands. Each band is a different crop and none of them are wrong.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "testcard_tone_rod", "Tone Rod", "The line hums. What bites is the right pitch or it would not have come.", null, INTELLIGENCE, 20);

		kit.charm("testcard_tone_fork", "Tone Fork", Items.AMETHYST_SHARD, "Struck once, a long time ago. It has not stopped.",
			"Between programmes you mend 1% of your health every five seconds. During one you have 50 more Strength.", player -> {
				ServerLevel level = player.level();
				if (Prog.on(level.getSeed(), level.getGameTime())) {
					act.buff(player, "testcard_fork", 1.5, STRENGTH, 50);
				} else if (Acts.every(player, "testcard_fork", 5)) {
					Acts.heal(player, 0.01);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("testcard_folding_chair", "Folding Chair", Items.STICK, "It was set out for somebody. It has never been sat in and it is not warm.",
			"While you sneak you have 70 more Defense and mend 0.8% of your health every three seconds.", player -> {
				if (player.isShiftKeyDown()) {
					act.buff(player, "testcard_chair", 1.5, DEFENSE, 70);
					if (Acts.every(player, "testcard_chair", 3)) {
						Acts.heal(player, 0.008);
					}
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("testcard_set_supper", "Set Supper", Items.MUSHROOM_STEW, "A meal that was cooking in the kitchen of the programme. It is hot and nobody will say whose it was.", "Eat",
			"Heals 30% of your health and gives 40 more Strength for 20 seconds.", 25, player -> {
				Acts.heal(player, 0.3);
				act.buff(player, "testcard_supper", 20, STRENGTH, 40);
			}, "minecraft:bowl", 1, "minecraft:carrot", 2);
		kit.food("testcard_interval_tea", "Interval Tea", Items.HONEY_BOTTLE, "Tea made in the gap between two things. The cup says Back Soon.", "Drink",
			"Heals 10% of your health and gives 50 more Intelligence and 20 more Speed for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.1);
				act.buff(player, "testcard_tea", 30, INTELLIGENCE, 50, SPEED, 20);
			}, "minecraft:glass_bottle", 1, "minecraft:sugar", 2);
		kit.odd("testcard_cut_back", "Cut Back", Items.COMPASS, "A switch with two positions. In one of them you are somewhere else.",
			Kit.click("Cut Back", 40, 20, "Marks where you stand. Four seconds later you are put back there and mend 12% of your health.", player -> {
				ServerLevel level = player.level();
				Vec3 mark = player.position();
				Sfx.circle(level, mark.add(0, 0.3, 0), 1.2, ParticleTypes.END_ROD, 24);
				Acts.sound(player, "block.note_block.bit", 1, 1.4);
				Tasks.later(80, () -> {
					if (player.isAlive() && player.level() == level) {
						player.teleportTo(mark.x, mark.y, mark.z);
						Acts.heal(player, 0.12);
						Sfx.circle(level, mark.add(0, 0.3, 0), 1.6, ParticleTypes.END_ROD, 24);
						Acts.sound(player, "block.note_block.bit", 1, 0.7);
					}
				});
			}));

		creatures(kit);
		site("testcard_waiting_room", "The Waiting Room", 4, "testcard_sitter", "testcard_sitter", "testcard_fringe");
		site("testcard_control_room", "The Control Room", 3, "testcard_fringe", "testcard_sitter", "testcard_fringe");
		site("testcard_caption_store", "The Caption Store", 3, "testcard_fringe", "testcard_fringe", "testcard_sitter");
		site("testcard_made_earlier", "The One They Made Earlier", 2, "testcard_sitter", "testcard_fringe", "testcard_fringe");
		kit.loot("testcard_waiting_room", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("testcard_interval_tea", 1, 3, 0.6), Loot.rare("testcard_folding_chair", 0.02));
		kit.loot("testcard_control_room", Loot.drop("minecraft:redstone", 4, 12, 0.6), Loot.drop("testcard_set_supper", 1, 3, 0.5), Loot.rare("testcard_tone_fork", 0.02));
		kit.loot("testcard_caption_store", Loot.drop("minecraft:ink_sac", 3, 9, 0.7), Loot.drop("testcard_interval_tea", 1, 3, 0.6), Loot.rare("testcard_cut_back", 0.01));
		kit.loot("testcard_made_earlier", Loot.drop("minecraft:sugar", 3, 9, 0.7), Loot.drop("testcard_set_supper", 1, 3, 0.6), Loot.rare("testcard_folding_chair", 0.02));
		kit.loot("testcard_continuity_desk", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("testcard_set_supper", 2, 4, 0.8));
		kit.loot("testcard_the_card", Loot.drop("testcard_set_supper", 2, 4, 0.8), Loot.drop("testcard_interval_tea", 1, 3, 0.7));
		kit.loot("testcard_white_dot", Loot.drop("minecraft:quartz", 3, 8, 0.7));
		kit.loot("testcard_post", Loot.drop("testcard_set_supper", 2, 4, 0.8), Loot.drop("testcard_interval_tea", 1, 3, 0.7));
	}

	/** Whether a player is looking at something, near enough that it counts. */
	private static boolean watched(ServerPlayer player, LivingEntity mob) {
		Vec3 to = mob.getEyePosition().subtract(player.getEyePosition());
		double distance = to.length();
		return distance < 40 && distance > 0.1 && player.getLookAngle().dot(to.scale(1 / distance)) > 0.93;
	}

	private void creatures(Kit kit) {
		fringe = kit.creature(MobType.define("testcard_fringe", EntityTypes.ZOMBIE).name("Fringe").hp(28).speed(1.0).every(50, mob -> {
			// Out of register. The magenta goes where you are and the cyan a beat later a few blocks to the side. Be in neither.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 324 && player.distanceToSqr(mob) > 9) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 where = player.position();
				Vec3 away = com.civilcraft.slayer.Kit.flat(where.subtract(mob.position()));
				Vec3 beside = where.add(new Vec3(-away.z, 0, away.x).scale(4.5));
				Telegraph.circle(level, where, 2.6, 30, MAGENTA).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(where) <= 2.6) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.09).knockback(0));
					}
				});
				Telegraph.circle(level, beside, 2.6, 50, CYAN).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(beside) <= 2.6) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.09).knockback(0));
					}
				});
				Acts.sound(mob, "block.note_block.bit", 1.2, 0.6);
			}
		}), Look.suit("testcard_fringe").withHead());
		sitter = kit.creature(MobType.define("testcard_sitter", EntityTypes.ZOMBIE).name("Sitter").hp(30).speed(1.0).every(8, mob -> {
			// It has waited a long time for somebody to arrive. It does not move while it is watched and it is quick when it is not.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 1600) {
				if (watched(player, mob)) {
					mob.getNavigation().stop();
					Acts.effect(mob, MobEffects.SLOWNESS, 0.6, 9);
				} else {
					mob.removeEffect(MobEffects.SLOWNESS);
					Acts.effect(mob, MobEffects.SPEED, 0.6, 2);
				}
			}
		}), Look.suit("testcard_sitter").withHead());
		letterbox = kit.creature(MobType.define("testcard_letterbox", EntityTypes.VINDICATOR).name("Letterbox").hp(46).speed(1.05).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:iron_axe").every(60, mob -> {
				// It crops the picture: a bar above you and a bar below. The gap in the middle is the only part of it that is safe.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 36 && player.distanceToSqr(mob) < 576) {
					ServerLevel level = (ServerLevel) mob.level();
					Vec3 at = player.position();
					Vec3 way = com.civilcraft.slayer.Kit.flat(at.subtract(mob.position()));
					Vec3 across = new Vec3(-way.z, 0, way.x);
					for (int sign = -1; sign <= 1; sign += 2) {
						Vec3 mid = at.add(across.scale(4.2 * sign));
						Telegraph bar = Telegraph.line(level, mid.subtract(way.scale(12)), mid.add(way.scale(12)), 3.2, 36, BLUE);
						bar.onFire(() -> {
							if (player.isAlive() && bar.contains(player.position())) {
								Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.11).knockback(0));
							}
						});
					}
					Acts.sound(mob, "block.note_block.snare", 1.2, 0.7);
				}
			}), Look.suit("testcard_letterbox").withHead());
		local(fringe, 6);
		local(sitter, 5);
		hunter(letterbox);
		body = kit.creature(CopyBoss.body("testcard_continuity", "Continuity", EntityTypes.ZOMBIE, 2.6), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new Continuity(this, level, centre, participants);
	}

	/**
	 * Continuity: the one who speaks between programmes. It sits at a desk in the middle of the ring under the lights, smiling, its mouth
	 * moving with no sound. The tone is playing through the whole fight. When it is about to do anything the tone stops, and that is the
	 * warning. It asks for a stand by and punishes the ones who move, slides one bar over and back, closes a ring with a gap in it and
	 * seats the arena in rows.
	 */
	private static final class Continuity extends CopyBoss {
		private long hush;

		Continuity(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("testcard_folding_chair", 0.06), rare("testcard_tone_fork", 0.06));
			basicAttack(pct(10), 1.6);
			move(bars(), 1.5, 10);
			move(standBy(), 1.6, 14);
			move(slide(), 1.4, 12);
			move(ring().fromPhase(2), 2.0, 13);
			move(seatingPlan().fromPhase(3), 2.0, 18);
			phase(0.6, () -> {
				say("&7And now, over to somebody else.");
				call(fringe, 2, 9);
			});
			phase(0.3, () -> {
				say("&7We apologise. Normal service has been waiting.");
				call(sitter, 3, 9);
			});
		}

		/** The tone stops for a while. Everything the keeper does begins with this. */
		private void quiet(int ticks) {
			hush = level().getGameTime() + ticks;
			Acts.sound(boss(), "block.beacon.deactivate", 3, 0.6);
		}

		@Override
		protected void tickBody() {
			long now = level().getGameTime();
			if (now >= hush && now % 80 == 0) {
				Acts.sound(boss(), "block.beacon.ambient", 2.5, 1.0);
			}
		}

		/** Seven bars of colour stand across the floor. Five are lit and struck. The two left dark are the only ground that is safe. */
		private Move bars() {
			return lanes("Colour Bars", WHITE, 6.0, 15, target -> {
				quiet(60);
				List<Vec3> ends = new ArrayList<>();
				int skip = boss().getRandom().nextInt(7), skip2 = (skip + 2 + boss().getRandom().nextInt(4)) % 7;
				for (int i = 0; i < 7; i++) {
					if (i == skip || i == skip2) {
						continue;
					}
					double x = (i - 3) * 7.0;
					ends.add(centre().add(x, 0, -25));
					ends.add(centre().add(x, 0, 25));
				}
				return ends;
			});
		}

		/** The tone stops and a card says so. Where everybody stands now is where they have to be when it comes back. */
		private Move standBy() {
			return Move.of("Please Stand By", (fight, target, windup) -> {
				quiet(windup + 60);
				say("&7Please stand by.");
				Map<UUID, Vec3> held = new HashMap<>();
				for (ServerPlayer player : fight.present()) {
					Vec3 at = player.position();
					held.put(player.getUUID(), at);
					fight.mark(Telegraph.circle(level(), at, 1.6, windup + 40, WHITE), () -> {
					});
				}
				fight.after(windup + 40, () -> {
					for (ServerPlayer player : fight.present()) {
						Vec3 was = held.get(player.getUUID());
						if (player.isAlive() && (was == null || player.position().distanceTo(was) > 1.6)) {
							Damage.deal(player, boss(), Hit.mob(fight.damage(pct(24))).knockback(0));
						}
					}
					Acts.sound(boss(), "block.beacon.activate", 3, 0.8);
				});
			});
		}

		/** One bar lights, then the next one over, then the first again, as if somebody had nudged the picture and thought better of it. */
		private Move slide() {
			return Move.of("Slide", (fight, target, windup) -> {
				quiet(windup + 50);
				boolean across = boss().getRandom().nextBoolean();
				int first = 1 + boss().getRandom().nextInt(5), way = boss().getRandom().nextBoolean() ? 1 : -1;
				int[] order = {first, first + way, first};
				for (int step = 0; step < 3; step++) {
					int bar = order[step];
					fight.after(step * 18, () -> {
						double off = (bar - 3) * 7.0;
						Vec3 from = across ? centre().add(-25, 0, off) : centre().add(off, 0, -25), to = across ? centre().add(25, 0, off) : centre().add(off, 0, 25);
						Telegraph mark = Telegraph.line(level(), from, to, 6.5, windup, BARS[bar]);
						fight.mark(mark, () -> {
							fight.hit(mark, pct(17), 0.6, from);
							Acts.sound(boss(), "block.note_block.bit", 1.6, 0.6 + bar * 0.1);
						});
					});
				}
			});
		}

		/** A ring closes in from the edge, then a circle goes off in the middle. Between them is a gap that is struck by neither. */
		private Move ring() {
			return Move.of("The Ring", (fight, target, windup) -> {
				quiet(windup + 50);
				Vec3 at = boss().position();
				Telegraph outer = Telegraph.ring(level(), at, 15, 27, windup, WHITE);
				fight.mark(outer, () -> {
					fight.hit(outer, pct(22), 0.8, at);
					Acts.sound(boss(), "block.bell.use", 2, 0.6);
				});
				Telegraph inner = Telegraph.circle(level(), at, 7, windup + 24, YELLOW);
				fight.mark(inner, () -> {
					fight.hit(inner, pct(22), 0.8, at);
					Acts.sound(boss(), "block.bell.use", 2, 0.9);
				});
			});
		}

		/** A grid of circles. Half go off at once and the other half a moment later, so the safe ground moves. */
		private Move seatingPlan() {
			return Move.of("Seating Plan", (fight, target, windup) -> {
				quiet(windup + 70);
				say("&7Please take your seats.");
				for (int i = -2; i <= 2; i++) {
					for (int j = -2; j <= 2; j++) {
						Vec3 at = centre().add(i * 8.5, 0, j * 8.5);
						boolean late = ((i + j) & 1) != 0;
						Telegraph mark = Telegraph.circle(level(), at, 3.1, windup + (late ? 26 : 0), late ? CYAN : MAGENTA);
						fight.mark(mark, () -> {
							fight.hit(mark, pct(15), 0.5, at);
							Sfx.burst(level(), at.add(0, 0.5, 0), ParticleTypes.END_ROD, 6, 0.2);
						});
					}
				}
			});
		}

		/** A desk with seven bars across the front, a presenter behind it, a ring of light on the wall and a lamp stand on each side. */
		@Override
		protected void dress() {
			hideBody(boss());
			final float k = 1.7f;
			BlockState wood = Blk.of("dark_oak_planks"), top = Blk.of("white_concrete"), suit = Blk.of("blue_concrete"), skin = Blk.of("orange_terracotta"), hair = Blk.of("brown_concrete"),
				tie = Blk.of("red_concrete"), white = Blk.of("white_concrete"), black = Blk.of("black_concrete"), iron = Blk.of("iron_block"), lamp = Blk.of("sea_lantern"),
				grey = Blk.of("light_gray_concrete");
			Body desk = Body.on(boss());
			desk.block(wood, 0, 0.6 * k, 0, 6.4f * k, 1.2f * k, 2.4f * k).block(top, 0, 1.3 * k, 0, 6.6f * k, 0.2f * k, 2.6f * k);
			for (int i = 0; i < 7; i++) {
				desk.block(Blk.of(new String[] {"white_concrete", "yellow_concrete", "light_blue_concrete", "lime_concrete", "purple_concrete", "red_concrete", "blue_concrete"}[i]),
					(i - 3) * 0.9 * k, 0.6 * k, 1.22 * k, 0.9f * k, 1.0f * k, 0.1f * k);
			}
			desk.block(suit, 0, 2.3 * k, -0.2 * k, 1.5f * k, 1.8f * k, 0.9f * k).block(tie, 0, 2.25 * k, 0.3 * k, 0.2f * k, 1.0f * k, 0.1f * k)
				.block(suit, -0.95 * k, 2.2 * k, 0.25 * k, 0.4f * k, 0.4f * k, 1.0f * k).block(suit, 0.95 * k, 2.2 * k, 0.25 * k, 0.4f * k, 0.4f * k, 1.0f * k)
				.block(skin, 0, 3.7 * k, -0.2 * k, 1.2f * k, 1.2f * k, 1.0f * k).block(hair, 0, 4.4 * k, -0.25 * k, 1.3f * k, 0.3f * k, 1.1f * k)
				.block(white, 0, 3.45 * k, 0.32 * k, 0.8f * k, 0.14f * k, 0.05f * k).block(black, -0.3 * k, 3.95 * k, 0.32 * k, 0.16f * k, 0.16f * k, 0.05f * k)
				.block(black, 0.3 * k, 3.95 * k, 0.32 * k, 0.16f * k, 0.16f * k, 0.05f * k)
				.block(iron, 0.9 * k, 1.7 * k, 0.6 * k, 0.1f * k, 0.6f * k, 0.1f * k).block(black, 0.9 * k, 2.1 * k, 0.6 * k, 0.25f * k, 0.25f * k, 0.25f * k);
			for (int i = 0; i < 20; i++) {
				double a = Math.PI * 2 * i / 20;
				desk.block(white, Math.cos(a) * 3.8 * k, (4.2 + Math.sin(a) * 3.8) * k, -1.7 * k, 0.7f * k, 0.7f * k, 0.3f * k);
			}
			desk.block(grey, 0, 4.2 * k, -1.75 * k, 7.0f * k, 0.12f * k, 0.2f * k).block(grey, 0, 4.2 * k, -1.75 * k, 0.12f * k, 7.0f * k, 0.2f * k);
			for (int side = -1; side <= 1; side += 2) {
				desk.block(iron, side * 4.4 * k, 2.5 * k, 0.8 * k, 0.12f * k, 5.0f * k, 0.12f * k).block(lamp, side * 4.4 * k, 5.1 * k, 0.8 * k, 0.7f * k, 0.5f * k, 0.5f * k);
			}
			desk.start();
			onCleanup(desk::stop);
		}
	}
}
