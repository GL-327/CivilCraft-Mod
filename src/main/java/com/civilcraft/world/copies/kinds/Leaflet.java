package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.mobs.Loot;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.look.Look;
import com.civilcraft.stats.Vitals;
import com.civilcraft.vfx.Beam;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyBoss;
import com.civilcraft.world.copies.Kit;
import com.civilcraft.world.copies.CopySites;
import com.civilcraft.world.copies.Letter;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.animal.sheep.Sheep;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Copy 1.5, The Leaflet, the tutorial copy. Subject: one orientation leaflet, folded in three, contractor not named. It is one page that
 * was opened and folds out: a bright island in the shape of a sheet with a margin round it, printed all over with arrows, numbered discs
 * and smiling stick figures, and everything on it is cut from card. Nothing in it means harm: no hunter, no keeper and no fight that can
 * be lost. Six numbered spots lie in a ring that a new player walks round in a couple of minutes, and the arrows lead from one to the
 * next and back to the middle. Behind each spot stands what its step is about, as large as a hall, and standing on a spot says what the
 * step is. It has no thin point.
 *
 * <p>The structures stand once each in {@link #stands}: the six steps, the leaflet, the post and three that no step mentions. The step 3
 * structure has a {@code target} zone for the practice target and the step 6 structure a {@code tunnel} zone.
 */
public final class Leaflet extends Copy {
	public static final String SUBJECT = "one orientation leaflet, folded in three, contractor not named";
	/** Where the subject stands: the leaflet itself, a wall of printed sheet, a little south of where people arrive. */
	public static final int[] SUBJECT_AT = {0, 26};
	/** The camp MFLUX left. */
	public static final int[] POST_AT = {118, 0};
	/** A seventh numbered spot that no arrow leads to. Nobody says why. */
	public static final int[] SEVENTH_AT = {-62, 0};
	/** Where a step was begun in pencil, where somebody began to cut the page and where a leaflet lies that was folded into a boat. */
	private static final int[] PENCIL_AT = {-124, 0}, SCISSORS_AT = {104, -104}, BOAT_AT = {-100, 111};
	/** What each step is about, out beyond its disc: north, then round with the sun. */
	private static final int[][] HOUSES = {{0, -77}, {76, -50}, {76, 50}, {0, 77}, {-76, 50}, {-76, -50}};
	/** Half the page from left to right and from top to foot, and how round its corners are. */
	private static final double WIDE = 152, HIGH = 134, ROUND = 30;
	/** Where the page is folded, and how wide the white line is there. */
	private static final int FOLD = 26;

	private static final int SEA = 62;
	private static final int FAR = 200;
	private static final double RING = 44;
	private static final String[] LINES = {"", "Mine an ore. Break the dark rock with the pick from the chest.", "Make a tool. The bench is drawn on the wall for anyone who cannot see it.",
		"Hit the target. It does not mind.", "Open a chest. Opening is the whole step.", "Read a page. All of it, please.", "Go home. The door is the shape of a door."};
	/** Five columns by seven rows of the digits 1 to 7, top row first. */
	private static final String[][] DIGITS = {
		{"..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."},
		{".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"},
		{".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."},
		{"...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."},
		{"#####", "#....", "####.", "....#", "....#", "#...#", ".###."},
		{".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."},
		{"#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."}};
	private static final int[][] EYES = {{-2, -2}, {-2, -1}, {2, -2}, {2, -1}};
	private static final int[][] SMILE = {{-3, 1}, {-2, 2}, {-1, 3}, {0, 3}, {1, 3}, {2, 2}, {3, 1}};
	private static @Nullable Block inkBlock;

	public Leaflet() {
		super("1.5", Letter.A, "The Leaflet", 0xFFD43B);
	}

	@Override
	public String subject() {
		return SUBJECT;
	}

	/** The six steps, the leaflet, the post and what no step mentions, each standing once with its front to the middle. */
	@Override
	public List<Stand> stands() {
		List<Stand> stands = new java.util.ArrayList<>();
		String[] steps = {"leaflet_step_1", "leaflet_step_2", "leaflet_step_3", "leaflet_step_4", "leaflet_step_5", "leaflet_step_6"};
		for (int k = 1; k <= 6; k++) {
			int[] at = houseAt(k);
			stands.add(new Stand(steps[k - 1], at[0], at[1], facing(at)));
		}
		stands.add(new Stand("leaflet_the_leaflet", SUBJECT_AT[0], SUBJECT_AT[1], facing(SUBJECT_AT)));
		stands.add(new Stand("leaflet_post", POST_AT[0], POST_AT[1], facing(POST_AT)));
		stands.add(new Stand("leaflet_step_7", PENCIL_AT[0], PENCIL_AT[1], facing(PENCIL_AT)));
		stands.add(new Stand("leaflet_scissors", SCISSORS_AT[0], SCISSORS_AT[1], 1));
		stands.add(new Stand("leaflet_paper_boat", BOAT_AT[0], BOAT_AT[1], facing(BOAT_AT)));
		return stands;
	}

	/** The quarter turns that put a structure's front, its south side as drawn, towards the middle. */
	static int facing(int[] at) {
		return Math.abs(at[0]) > Math.abs(at[1]) ? at[0] > 0 ? 1 : 3 : at[1] > 0 ? 2 : 0;
	}

	@Override
	public @Nullable BlockPos subjectSite(CopySites sites) {
		CopySites.Placed placed = sites.standing("leaflet_the_leaflet");
		return placed != null ? placed.zone("subject") : new BlockPos(SUBJECT_AT[0], sites.surface(SUBJECT_AT[0], SUBJECT_AT[1]) + 1, SUBJECT_AT[1]);
	}

	/** It has none that leads anywhere. The seventh spot stands in for it, and nothing shows there. */
	@Override
	public BlockPos thinPointSite(CopySites sites) {
		return new BlockPos(SEVENTH_AT[0], sites.surface(SEVENTH_AT[0], SEVENTH_AT[1]) + 1, SEVENTH_AT[1]);
	}

	@Override
	public @Nullable BlockPos postSite(CopySites sites) {
		CopySites.Placed placed = sites.standing("leaflet_post");
		return placed != null ? placed.zone("post") : null;
	}

	/** What the printed step {@code k} says, 1 to 6: the line a player is read standing on its disc. */
	public static String step(int k) {
		return LINES[k];
	}

	/** The middle of step {@code k}'s numbered disc, 1 to 6. The ring is clockwise from the north. */
	public static int[] stepAt(int k) {
		double a = Math.toRadians(-90 + (k - 1) * 60);
		return new int[] {(int) Math.round(Math.cos(a) * RING), (int) Math.round(Math.sin(a) * RING)};
	}

	/** Where step {@code k}'s structure stands: out beyond its disc towards the edge of the page. */
	public static int[] houseAt(int k) {
		return HOUSES[k - 1].clone();
	}

	/** The nodes of the printed route: the middle, steps 1 to 6 and the middle again. */
	private static int[] node(int i) {
		return i == 0 || i == 7 ? new int[] {0, 0} : stepAt(i);
	}

	/** What is printed on the ground at a spot: 0 nothing, 1 ink, 2 marker and from 3 on the colours of {@link Page#proof}. */
	static int printed(int x, int z) {
		for (int k = 0; k <= 6; k++) {
			int[] at = k == 0 ? new int[] {0, 0} : stepAt(k);
			double r = k == 0 ? 6.6 : 5.6, dx = x - at[0], dz = z - at[1], d = Math.hypot(dx, dz);
			if (d > r) {
				continue;
			}
			if (d > r - 0.9) {
				return 1;
			}
			if (k == 0) {
				for (int[] p : EYES) {
					if (p[0] == dx && p[1] == dz) {
						return 1;
					}
				}
				for (int[] p : SMILE) {
					if (p[0] == dx && p[1] == dz) {
						return 1;
					}
				}
				return 2;
			}
			return glyph(k, (int) dx, (int) dz) ? 1 : 2;
		}
		if (glyph(7, x - SEVENTH_AT[0], z - SEVENTH_AT[1])) {
			return 1;
		}
		for (int i = 0; i < 7; i++) {
			if (arrow(x, z, node(i), node(i + 1), i == 0 ? 6.6 : 5.6, i == 6 ? 6.6 : 5.6)) {
				return 1;
			}
		}
		// The four at the sides have a short arrow each from the disc to the front of what stands there.
		for (int k = 2; k <= 6; k++) {
			if (k != 4 && arrow(x, z, stepAt(k), door(k), 5.6, 0)) {
				return 1;
			}
		}
		return proofs(x, z);
	}

	/** The middle of the front of step {@code k}'s structure. */
	private static int[] door(int k) {
		int[] at = HOUSES[k - 1];
		return at[0] == 0 ? new int[] {0, at[1] - Integer.signum(at[1]) * 27} : new int[] {at[0] - Integer.signum(at[0]) * 28, at[1]};
	}

	private static boolean arrow(int x, int z, int[] a, int[] b, double from, double to) {
		double len = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / len, uz = (b[1] - a[1]) / len;
		double relX = x - a[0], relZ = z - a[1], s = relX * ux + relZ * uz, w = Math.abs(relX * uz - relZ * ux);
		double start = from + 1.0, tip = len - to - 1.1;
		return s >= tip - 5 && s <= tip && w <= 0.8 * (tip - s) + 0.4 || s >= start && s < tip - 5 && w <= 0.7 && Math.floorMod((int) Math.floor(s - start), 6) < 4;
	}

	/** What a printer leaves in the margin: a mark in every corner to line the colours up by, a row of all of them and the number of the page. */
	private static int proofs(int x, int z) {
		double dx = Math.abs(x) - (WIDE - 19), dz = Math.abs(z) - (HIGH - 19), d = Math.hypot(dx, dz);
		if (Math.abs(d - 4) < 0.55 || d < 6.5 && (Math.abs(dx) < 0.5 || Math.abs(dz) < 0.5)) {
			return 1;
		}
		int row = z - (int) (HIGH - 9), col = x - 44;
		if (row >= -2 && row <= 2 && col >= 0 && col < 49 && col % 7 < 5) {
			return 3 + col / 7;
		}
		boolean dot = x == 0 && z == (int) HIGH - 6;
		return dot || glyph(1, x + 4, z - (int) HIGH + 9) || glyph(5, x - 5, z - (int) HIGH + 9) ? 1 : 0;
	}

	/** How far inside the edge of the page a spot is, before the edge wavers. */
	private static double inside(int x, int z) {
		double qx = Math.abs(x) - (WIDE - ROUND), qz = Math.abs(z) - (HIGH - ROUND);
		return ROUND - Math.hypot(Math.max(qx, 0), Math.max(qz, 0)) - Math.min(Math.max(qx, qz), 0);
	}

	/** Whether a pixel of a digit is inked, with the middle of the digit at 0, 0. */
	private static boolean glyph(int digit, int dx, int dz) {
		int col = dx + 2, row = dz + 3;
		return col >= 0 && col < 5 && row >= 0 && row < 7 && DIGITS[digit - 1][row].charAt(col) == '#';
	}

	/** How far a spot is from the nearest printed disc or arrow, roughly. Trees and figures keep off the route. */
	private static double route(int x, int z) {
		double best = Double.MAX_VALUE;
		for (int i = 0; i < 7; i++) {
			best = Math.min(best, off(x, z, node(i), node(i + 1)));
		}
		for (int k = 1; k <= 6; k++) {
			best = Math.min(best, off(x, z, stepAt(k), door(k)));
		}
		return Math.min(best, off(x, z, new int[] {30, 0}, new int[] {98, 0}) + 4);
	}

	private static double off(int x, int z, int[] a, int[] b) {
		double len = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / len, uz = (b[1] - a[1]) / len;
		double s = Math.max(0, Math.min(len, (x - a[0]) * ux + (z - a[1]) * uz));
		return Math.hypot(x - a[0] - ux * s, z - a[1] - uz * s);
	}

	@Override
	public String arrival() {
		return "The display says START HERE. You are already here.";
	}

	@Override
	public List<String> biomes() {
		return List.of("printed_lawn", "ink_shore", "fold_creases");
	}

	@Override
	public List<String> rock() {
		return List.of("cc:leaflet_paper");
	}

	@Override
	public String bossPlace() {
		return "";
	}

	@Override
	public @Nullable CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return null;
	}

	@Override
	public @Nullable BlockPos arrivalHint() {
		return new BlockPos(0, 0, 0);
	}

	/**
	 * Standing in it keeps you safe and tells you what to do. Anyone in the water can breathe and anyone who swims out too far is
	 * carried back. On a printed arrow you go faster, as shown. Standing on a numbered disc reads you the step, and once in a while
	 * it reads you the wrong one and does not take it back.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		Acts.effect(player, MobEffects.WATER_BREATHING, 4, 1);
		double far = Math.hypot(player.getX(), player.getZ());
		if (far > FAR) {
			Vec3 back = new Vec3(-player.getX(), 0, -player.getZ()).normalize().scale(0.5);
			player.setDeltaMovement(player.getDeltaMovement().add(back.x, 0.1, back.z));
			player.connection.send(new ClientboundSetEntityMotionPacket(player));
			Txt.actionBar(player, "&7Please keep to the page.");
			return;
		}
		if (inkBlock == null) {
			inkBlock = Blk.of("cc:print_ink").getBlock();
		}
		if (level.getBlockState(player.blockPosition().below()).getBlock() == inkBlock) {
			Acts.effect(player, MobEffects.SPEED, 2, 0);
		}
		for (int k = 1; k <= 6; k++) {
			int[] at = stepAt(k);
			if (Math.hypot(player.getX() - at[0], player.getZ() - at[1]) < 6) {
				int shown = level.getRandom().nextInt(25) == 0 ? k % 6 + 1 : k;
				Txt.actionBar(player, "&e&lStep " + shown + ". &f" + LINES[shown]);
				return;
			}
		}
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Page(seed);
	}

	/**
	 * One page about three hundred blocks from side to side, in three panels with a white fold between each. The middle panel lies flat and the
	 * two beside it rise a little towards the edge, the way a page does that was folded for a long time. Round it runs the margin, and round
	 * that a sea with waves cut from blue card in three rows.
	 */
	private static final class Page extends Land {
		/** The figures that stand about, as they are printed: a face, a body of lines and one arm or two in the air. */
		private static final String[][] FIGURES = {
			{"...YYYYY..K", "..YYYYYYY.K", "..YKYYYKY.K", "..YYYYYYY.K", "..YKYYYKY.K", "..YYKKKYYK.", "...YYYYYK..", ".....KKK...", "....KK.....", "...K.K.....", "..K..K.....", ".K...K.....", ".....K.....", "....K.K....",
				"....K.K....", "...K...K...", "...K...K..."},
			{"K..YYYYY..K", "K.YYYYYYY.K", "K.YKYYYKY.K", "K.YYYYYYY.K", "K.YKYYYKY.K", ".KYYKKKYYK.", "..KYYYYYK..", "...KKKKK...", ".....K.....", ".....K.....", ".....K.....", ".....K.....", "....K.K....", "....K.K....",
				"...K...K...", "...K...K...", "..K.....K.."}};
		private final BlockState bed = b("bedrock"), water = b("water"), paper = b("cc:leaflet_paper"), lawn = b("cc:lawn_print"), ink = b("cc:print_ink"), marker = b("cc:marker_block"),
			trunk = b("stripped_birch_log[axis=y]"), leafA = b("lime_concrete"), leafB = b("lime_wool"), white = b("white_concrete"), sky = b("light_blue_concrete"), blue = b("blue_concrete"),
			thread = b("white_stained_glass_pane"), yellow = b("yellow_concrete"), orange = b("orange_concrete"), red = b("red_concrete"), stem = b("green_concrete"),
			poppy = b("poppy"), daisy = b("azure_bluet"), tulip = b("red_tulip"), orchid = b("blue_orchid");
		/** The row of colours in the margin. */
		private final BlockState[] proof = {sky, b("magenta_concrete"), yellow, b("black_concrete"), red, blue, leafA};

		Page(long seed) {
			super(seed);
		}

		/** What one column is. */
		private final class Here {
			final int top;
			final int biome;
			final double shore;

			Here(int x, int z) {
				shore = inside(x, z) + 1.6 * Noise.at(seed ^ 1, x, z, 40);
				double ax = Math.abs(x), beyond = ax - FOLD;
				double inland = 65 + (Math.abs(beyond) < 1.5 ? -1 : 0) + Math.max(0, beyond) * 0.045 + 0.35 * Noise.at(seed ^ 2, x, z, 30);
				top = shore >= 0 ? (int) Math.round(Noise.mix(63, inland, Noise.step(0, 9, shore))) : SEA - 1 - (int) Math.min(16, -shore * 0.4);
				biome = shore < 16 ? 1 : Math.abs(beyond) < 9 ? 2 : 0;
			}
		}

		@Override
		public int seaLevel() {
			return SEA + 1;
		}

		@Override
		public int surface(int x, int z) {
			return new Here(x, z).top;
		}

		@Override
		public int biome(int x, int z) {
			return new Here(x, z).biome;
		}

		@Override
		public void column(Column c) {
			Here h = new Here(c.x, c.z);
			c.set(c.minY, bed);
			c.fill(c.minY + 1, h.top, paper);
			if (h.top <= SEA) {
				c.fill(h.top + 1, SEA, water);
			}
			if (h.shore < 0) {
				wave(c, -h.shore);
				return;
			}
			double fold = Math.abs(Math.abs(c.x) - FOLD);
			boolean frame = h.shore >= 11 && h.shore < 12.1;
			BlockState skin = h.shore < 11 ? paper : frame ? ink : fold < 0.5 && Math.floorMod(c.z, 5) < 3 ? ink : fold < 2.5 ? paper : lawn;
			int print = printed(c.x, c.z);
			c.set(h.top, print == 1 ? ink : print == 2 ? marker : print > 2 ? proof[print - 3] : skin);
		}

		/** The sea is cut from card: three rows of waves, each a little further out and a little higher. */
		private void wave(Column c, double out) {
			for (int row = 0; row < 3; row++) {
				double at = 13 + row * 11;
				if (Math.abs(out - at) < 0.75) {
					int along = Math.abs(c.x) - WIDE > Math.abs(c.z) - HIGH ? c.z : c.x;
					int high = (int) Math.round(0.8 + row * 0.6 + 1.7 * Math.sin(along * 0.42 + row * 1.9));
					if (high > 0) {
						c.fill(SEA - 1, SEA + high - 1, row % 2 == 0 ? sky : blue);
						c.set(SEA + high, white);
					}
				}
			}
		}

		@Override
		public void dress(Dresser d) {
			// Trees as they are drawn: a straight trunk and two rounds of card pushed into each other.
			d.scatter(0.8, 0, (x, y, z) -> {
				if (!open(d, x, y, z, 5)) {
					return;
				}
				int tall = d.range(4, 8);
				double r = d.range(2.8, 4.6);
				d.post(x, y, z, tall, trunk);
				slotted(d, x, y + tall + (int) r, z, r, d.random.nextBoolean() ? leafA : leafB);
			});
			d.scatter(0.7, 0, (x, y, z) -> {
				if (open(d, x, y, z, 4)) {
					slotted(d, x, y, z, d.range(1.8, 2.7), leafB);
				}
			});
			// Flowers to press out, taller than people.
			d.scatter(0.8, 0, (x, y, z) -> {
				if (open(d, x, y, z, 3)) {
					flower(d, x, y, z, d.range(4, 7), d.random.nextBoolean(), switch (d.random.nextInt(4)) {
						case 0 -> red;
						case 1 -> yellow;
						case 2 -> sky;
						default -> white;
					});
				}
			});
			d.scatter(1.6, 0, (x, y, z) -> {
				if (open(d, x, y, z, 3)) {
					d.patch(x, y, z, 4, 9, switch (d.random.nextInt(4)) {
						case 0 -> poppy;
						case 1 -> daisy;
						case 2 -> tulip;
						default -> orchid;
					});
				}
			});
			// Somebody who is glad to see you, now and then.
			d.scatter(0.1, -1, (x, y, z) -> {
				if (open(d, x, y, z, 7)) {
					figure(d, x, y, z, FIGURES[d.random.nextInt(FIGURES.length)], d.random.nextBoolean());
				}
			});
			// Clouds of white card. They hang on two threads from a good way up.
			d.scatter(0.09, 0, (x, y, z) -> cloud(d, x, y + d.range(30, 44), z, d.random.nextBoolean()));
		}

		/** Open lawn, off the printed route and out of the way of whoever has just come in. What stands on the page keeps the rest of it clear. */
		private boolean open(Dresser d, int x, int y, int z, double room) {
			return d.get(x, y - 1, z).getBlock() == lawn.getBlock() && route(x, z) > room + 2 && Math.hypot(x, z) > 16 + room
				&& !(Math.abs(x) < 26 && z > 6 && z < 40) && Math.hypot(x - SEVENTH_AT[0], z - SEVENTH_AT[1]) > 8;
		}

		/** Two rounds of card with a slot in each. */
		private void slotted(Dresser d, int x, int y, int z, double r, BlockState skin) {
			int n = (int) Math.ceil(r);
			for (int a = -n; a <= n; a++) {
				for (int b = -n; b <= n; b++) {
					double far = Math.hypot(a, b);
					if (far <= r + 0.2 && d.get(x + a, y + b, z).isAir()) {
						d.set(x + a, y + b, z, far > r - 0.75 ? ink : skin);
					}
					if (far <= r + 0.2 && d.get(x, y + b, z + a).isAir()) {
						d.set(x, y + b, z + a, far > r - 0.75 ? ink : skin);
					}
				}
			}
		}

		private void flower(Dresser d, int x, int y, int z, int tall, boolean alongX, BlockState petals) {
			d.post(x, y, z, tall, stem);
			for (int a = -2; a <= 2; a++) {
				for (int b = -2; b <= 2; b++) {
					if (Math.abs(a) + Math.abs(b) < 4) {
						d.set(x + (alongX ? a : 0), y + tall + 1 + b, z + (alongX ? 0 : a), a == 0 && b == 0 ? petals == yellow ? orange : yellow : petals);
					}
				}
			}
			d.set(x + (alongX ? 1 : 0), y + 1, z + (alongX ? 0 : 1), stem);
			d.set(x - (alongX ? 1 : 0), y + 2, z - (alongX ? 0 : 1), stem);
		}

		private void figure(Dresser d, int x, int y, int z, String[] rows, boolean alongX) {
			for (int row = 0; row < rows.length; row++) {
				for (int col = 0; col < rows[row].length(); col++) {
					char mark = rows[row].charAt(col);
					if (mark != '.') {
						int side = col - rows[row].length() / 2;
						d.set(x + (alongX ? side : 0), y + rows.length - 1 - row, z + (alongX ? 0 : side), mark == 'Y' ? yellow : ink);
					}
				}
			}
		}

		private void cloud(Dresser d, int x, int y, int z, boolean alongX) {
			double[][] puffs = {{-6, 2.6, 3.4}, {-1, 4.4, 4.8}, {4.6, 3.4, 4}, {8.4, 1.8, 2.6}};
			for (int a = -10; a <= 12; a++) {
				for (int b = 0; b <= 9; b++) {
					double out = 9;
					for (double[] puff : puffs) {
						out = Math.min(out, Math.hypot(a - puff[0], b - puff[1]) - puff[2]);
					}
					if (out <= 0.2) {
						d.set(x + (alongX ? a : 0), y + b, z + (alongX ? 0 : a), out > -0.75 ? ink : b < 2 ? sky : white);
					}
				}
			}
			for (int a : new int[] {-5, 5}) {
				d.post(x + (alongX ? a : 0), y + 7, z + (alongX ? 0 : a), 26, thread);
			}
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		kit.block("lawn_print", "Printed Lawn", 0.6, 0, "Green in the exact shade of the word GRASS. Slightly raised, like a rash.");
		kit.block("leaflet_paper", "Leaflet Paper", 0.9, 0, "Thick, glossy and warm. It will not tear however you ask.");
		kit.block("print_ink", "Printed Arrow", 0.8, 0, "A dark blue that dried while it was still pointing.");
		kit.block("marker_block", "Marker Block", 0.7, 6, "Yellow, wet looking and on every important word.");
		kit.ore("graphite", "Graphite", 0, -40, 90, 0, Items.COAL, "The grey you were asked to shade with. It is greasy and a little sorry.");
		kit.ore("bent_staple", "Bent Staple", 1, -48, 80, 0, Items.IRON_NUGGET, "Bent in the middle and very certain about it.");
		kit.ore("highlight", "Highlight", 2, -64, 40, 6, Items.GLOWSTONE_DUST, "It is not on anything in particular. It simply insists.");
		kit.ore("gloss", "Gloss", 3, -64, 10, 4, Items.QUARTZ, "The shine that makes the print look wet. Hold it still and the room slides about in it.");

		kit.armour("popup", "Pop-Up", new String[] {"Paper Boat Hat", "Fold-Out Vest", "Tab and Slot Skirt", "Flat-Pack Shoes"}, 0xF4F0DE, 0.9,
				"Folds out of one sheet. The instructions show it being done by a very calm person.", DEFENSE, 20, HEALTH_REGEN, 8)
			.two("Dotted Line. +25 Defense and +20 Health.", DEFENSE, 25, HEALTH, 20)
			.four("Fold Away: struck below a third of your health, you fold flat for two seconds and take almost nothing from anything.", DEFENSE, 35, HEALTH, 40)
			.on(1, Kit.onHurt("Fold Away", 30, "With the whole set worn, a hit that leaves you under a third of your health folds you flat for two seconds. Almost nothing gets through.", (player, from) -> {
				if (Gear.setForm(player, "popup") > 0 && Vitals.hp(player) < Vitals.maxHp(player) / 3) {
					Acts.effect(player, MobEffects.RESISTANCE, 2, 4);
					Sfx.burst(player.level(), player.position().add(0, 1, 0), ParticleTypes.CLOUD, 12, 0.2);
					Acts.sound(player, "item.book.page_turn", 1, 0.8);
				}
			})).winged().make();

		kit.gear("ruler", "Ruler", ItemKind.SWORD, true, "Twelve inches of opinion. Whatever it touches comes out straight.",
			List.of(Kit.click("Measure Up", 40, 6, "Draws a straight line twelve blocks long. Everything on it is cut for 200 and has to stand still for a second.", player -> {
				ServerLevel level = player.level();
				Vec3 eye = player.getEyePosition().add(0, -0.4, 0), look = player.getLookAngle(), end = eye.add(look.scale(12));
				Gear.along(player, eye, end, 0.9).forEach(each -> {
					act.strike(player, each, 200);
					Acts.effect(each, MobEffects.SLOWNESS, 1, 6);
				});
				Beam.fire(level, eye, end, new Beam.Options(0x3A5FE0, 0.18f, 8, true));
				Acts.sound(player, "block.note_block.hat", 1, 1.4);
			})), DAMAGE, 200, STRENGTH, 80, CRIT_DAMAGE, 40, SPEED, 6);
		kit.gear("pencil", "Pencil", ItemKind.SPEAR, false, "Sharp at one end and soft at the other. It has never once been used for the soft end.",
			List.of(Kit.onHit("Underline", 1, "Whatever you hit is underlined: it glows for four seconds and is slowed for two.", (player, target) -> {
				Acts.effect(target, MobEffects.GLOWING, 4, 1);
				Acts.effect(target, MobEffects.SLOWNESS, 2, 2);
				Sfx.burst(player.level(), target.position().add(0, 0.2, 0), ParticleTypes.END_ROD, 8, 0.3);
			})), DAMAGE, 176, STRENGTH, 80, CRIT_CHANCE, 8);
		kit.gear("rubber_band", "Rubber Band", ItemKind.BOW, false, "It is a bow the way a handshake is a contract.",
			List.of(Kit.onHit("Snap", 1, "A moment after an arrow lands the band snaps back and cuts the same target again for 70.", (player, target) ->
				Tasks.later(10, () -> {
					if (target.isAlive()) {
						act.strike(player, target, 70);
						Acts.sound(player, "entity.fishing_bobber.retrieve", 1, 1.6);
					}
				}))), DAMAGE, 168, STRENGTH, 74, CRIT_CHANCE, 10);
		kit.gear("highlighter", "Highlighter", ItemKind.STAFF, false, "The cap is on. The cap is always on. Something would happen if it came off.",
			List.of(Kit.click("Highlight", 70, 4, "A bright yellow line twenty blocks long. Everything it crosses is cut and glows for eight seconds, so nobody loses it.", player -> {
				act.lance(player, 0xFFF04A, 20, 1.4, 300).forEach(each -> Acts.effect(each, MobEffects.GLOWING, 8, 1));
				Acts.sound(player, "block.beacon.power_select", 0.8, 1.7);
			})), DAMAGE, 90, INTELLIGENCE, 210, HEALTH_REGEN, 6);
		kit.gear("desk_stapler", "Desk Stapler", ItemKind.MACE, false, "It holds things together, which is rarely what you want to be done to a person.",
			List.of(Kit.click("Staple", 55, 6, "Brings the head down three blocks ahead of you. Everything within four and a half blocks is cut for 230 and held to the spot for three seconds.", player -> {
				Vec3 at = player.position().add(com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(3));
				act.blast(player, at, 0xDDE6F0, 4.5, 4, 230, hit -> hit.forEach(each -> Acts.effect(each, MobEffects.SLOWNESS, 3, 8)));
				Acts.sound(player, "block.iron_trapdoor.close", 1.2, 0.6);
			})), DAMAGE, 232, STRENGTH, 95, DEFENSE, 18);

		kit.tool(ItemKind.PICKAXE, "paper_punch", "Paper Punch", "Makes a very neat hole in anything, and keeps the little circles.",
			Kit.click("Punch Through", 35, 20, "For twelve seconds the stone gives way: +120 Mining Speed and +15 Mining Fortune.", player -> act.buff(player, "paper_punch", 12, MINING_SPEED, 120, MINING_FORTUNE, 15)), HEALTH, 20);
		kit.tool(ItemKind.TOOL_AXE, "craft_knife", "Craft Knife", "The blade snaps off in sections. You were told that was a feature.", null, STRENGTH, 10);
		kit.tool(ItemKind.SHOVEL, "bookmark_spade", "Bookmark Spade", "It keeps your place in the ground.", null, DEFENSE, 10);
		kit.tool(ItemKind.HOE, "lined_hoe", "Lined Hoe", "Stays within the margin. Complains if you do not.", null, HEALTH, 20);
		kit.tool(ItemKind.FISHING_ROD, "clip_rod", "Clip Rod", "One bent clip and a long thread. The fish read it as a hint.", null, INTELLIGENCE, 20);

		kit.charm("sticky_note", "Sticky Note", Items.PAPER, "Stuck on you while you were not looking. It says GET THERE FIRST.",
			"While no enemy is within ten blocks of you, you have 25 more Speed.", player -> {
				if (Gear.nearby(player.level(), player.position(), 10, Gear.enemies(player)).isEmpty()) {
					act.buff(player, "sticky_note", 1.5, SPEED, 25);
				}
			}, HEALTH, 30);
		kit.charm("gold_star", "Gold Star", Items.NETHER_STAR, "Given for finishing. Nobody could say what you finished.",
			"While you are above nine tenths of your health you have 40 more Strength.", player -> {
				if (Vitals.hp(player) > Vitals.maxHp(player) * 0.9) {
					act.buff(player, "gold_star", 1.5, STRENGTH, 40);
				}
			}, HEALTH, 60, MAGIC_FIND, 5);
		kit.food("free_biscuit", "Free Biscuit", Items.COOKIE, "On the table by the door. Nobody says by whom.", "Eat", "Heals a quarter of your health.", 15, player -> Acts.heal(player, 0.25),
			"minecraft:wheat", 2, "minecraft:sugar", 1);
		kit.food("welcome_juice", "Welcome Juice", Items.HONEY_BOTTLE, "Orange in colour and in nothing else.", "Drink", "Heals a third of your health and gives 40 more Defense for 20 seconds.", 30, player -> {
			Acts.heal(player, 0.33);
			act.buff(player, "welcome_juice", 20, DEFENSE, 40);
		}, "minecraft:glass_bottle", 1, "minecraft:sweet_berries", 2);
		kit.odd("free_pen", "Complimentary Pen", Items.FEATHER, "It says Thank You For Visiting. It has said so for a long time.",
			Kit.click("Draw a Friend", 0, 120, "Draws a stick figure on the ground beside you. For twenty seconds everyone on your side within seven blocks mends 3% of their health each second.", player -> {
				Vec3 at = player.position();
				ServerLevel level = player.level();
				Acts.ring(level, at, Blk.of("yellow_concrete"), 8, 3, 0.5f, 400);
				Tasks.Handle friend = Tasks.every(10, () -> {
					for (ServerPlayer near : level.players()) {
						if ((near == player || Gear.friendly(player, near)) && near.position().distanceTo(at) < 7) {
							Acts.heal(near, 0.015);
						}
					}
					level.sendParticles(ParticleTypes.HAPPY_VILLAGER, at.x, at.y + 1.5, at.z, 4, 1.5, 0.6, 1.5, 0.0);
				});
				Tasks.later(400, friend::cancel);
				Acts.sound(player, "item.book.page_turn", 1.2, 1.2);
			}));

		creatures(kit);

		kit.loot("leaflet_step_1", Loot.drop("paper_punch", 1, 1, 1.0), Loot.drop("minecraft:stick", 4, 8, 1.0));
		kit.loot("leaflet_step_4", Loot.drop("free_biscuit", 3, 6, 1.0), Loot.drop("welcome_juice", 1, 3, 0.9), Loot.rare("sticky_note", 0.9));
		// Up on the sun, under the black, in the lid: what there is for whoever goes round the back.
		kit.loot("leaflet_high", Loot.drop("minecraft:paper", 3, 9, 1.0), Loot.drop("free_biscuit", 1, 3, 0.9), Loot.drop("welcome_juice", 1, 2, 0.7), Loot.drop("minecraft:gold_nugget", 3, 12, 0.6), Loot.rare("sticky_note", 0.2));
		kit.loot("leaflet_the_leaflet", Loot.rare("gold_star", 1.0), Loot.drop("minecraft:paper", 6, 16, 1.0), Loot.drop("free_biscuit", 2, 4, 0.8));
	}

	/**
	 * Three that never mean anything by it. The target is a snow golem body, which has never attacked a player and throws only at
	 * things that mean harm, so it has nothing to do here. It mends fully in seconds and so it cannot be beaten.
	 */
	private void creatures(Kit kit) {
		MobType target = kit.creature(MobType.define("leaflet_practice_target", EntityTypes.SNOW_GOLEM).name("Practice Target").hp(1500).speed(0.01).every(20, mob -> {
			// It stands where it was put. It cannot be hurt for long and cannot hurt anybody. Now and then it nods at nobody.
			if (mob.getHealth() < mob.getMaxHealth()) {
				mob.heal(mob.getMaxHealth() * 0.25f);
			}
			if (mob.getRandom().nextInt(30) == 0) {
				Acts.sound(mob, "entity.villager.yes", 0.7, 1.1);
			}
		}), null);
		MobType crane = kit.creature(MobType.define("leaflet_folded_crane", EntityTypes.PARROT).name("Folded Crane").hp(8).every(100, mob -> {
			// A page turns every time it changes direction, and there is no page.
			Acts.sound(mob, "item.book.page_turn", 0.8, 0.9 + mob.getRandom().nextFloat() * 0.5);
			((ServerLevel) mob.level()).sendParticles(ParticleTypes.CLOUD, mob.getX(), mob.getY() + 0.3, mob.getZ(), 3, 0.2, 0.1, 0.2, 0.0);
		}), Look.shell("leaflet_folded_crane").zoomed(1.5));
		MobType ewe = kit.creature(MobType.define("leaflet_cutout_ewe", EntityTypes.SHEEP).name("Cutout Ewe").hp(14).every(120, mob -> {
			// It is the same white all over and it says the same note every time.
			if (mob instanceof Sheep sheep && sheep.getColor() != DyeColor.WHITE) {
				sheep.setColor(DyeColor.WHITE);
			}
			Acts.sound(mob, "entity.sheep.ambient", 0.8, 1.5);
		}), null);
		local(target, 2);
		local(crane, 4);
		local(ewe, 5);
	}
}
