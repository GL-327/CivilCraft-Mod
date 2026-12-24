package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.Rarity;
import com.civilcraft.items.Source;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.mobs.Loot;
import com.civilcraft.mobs.MobTiers;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.Mobs;
import com.civilcraft.mobs.boss.Move;
import com.civilcraft.mobs.look.Look;
import com.civilcraft.slayer.Body;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Telegraph;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyBoss;
import com.civilcraft.world.copies.CopySites;
import com.civilcraft.world.copies.CopyWorlds;
import com.civilcraft.world.copies.Kit;
import com.civilcraft.world.copies.Letter;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import com.civilcraft.world.copies.piece.Colosseum;
import com.civilcraft.world.copies.piece.SetPiece;
import com.civilcraft.world.structure.SiteLoot;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.Filterable;
import net.minecraft.world.Container;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.WrittenBookContent;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LecternBlock;
import net.minecraft.world.level.block.entity.LecternBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy B11, The Colosseum. Subject: one postage stamp of the arena, engraved in two inks and franked. The land is the stamp: cream
 * paper and carmine ink, seven low hills with a city on them that nobody is in, a white margin and an edge cut in half round bites
 * 12 across with the album page below them. The arena of the stamp stands on the land as a set piece. The one thing only this copy
 * does is the bill: every day a notice on the gates says which games are tomorrow's, and whoever stands in the ring in the middle
 * of the sand fights them in rounds raised through the floor on the lifts. Whoever sits through a whole bill is paid by the post.
 */
public final class Franked extends Copy {
	private static final String[] PARTS = {"seven_hills", "forum_plain", "ink_terraces", "paper_margin"};
	private static final int CARMINE = 0xB8352E;
	private static final int CREAM = 0xF0E6CC;
	private static final int GOLD = 0xE0B24E;
	/** The height of the ground of the land and of the arena. */
	private static final int BASE = 84;
	/** The arena's middle and the height of its ground, from the land that was made last. */
	private static final int[] ARENA = new int[3];
	private static SetPiece arena;
	/** A bill day is ten minutes: the notice changes at every one of them and the week is seven. */
	private static final long DAY = 12_000;
	private static final String[] WEEK = {"first", "second", "third", "fourth", "fifth", "sixth", "seventh"};
	private static final String[] SCENERY = {"a painted tree", "a ring of fence", "four pillars"};
	private static final String[] NUMBERS = {"no", "one", "two", "three", "four", "five", "six", "seven", "eight"};
	private static final Map<UUID, UUID> LAST_TARGET = new HashMap<>();
	private static final Map<UUID, Integer> RUN = new HashMap<>();
	private static final Map<UUID, Long> TOLD = new HashMap<>();
	private static Acts acts;
	private static MobType usher;
	private static MobType poster;
	private static MobType retiarius;
	private static MobType body;

	private Fight fight;
	private final Map<UUID, Integer> hold = new HashMap<>();

	public Franked() {
		super(Letter.B, 11, "The Colosseum", 0xB63A30);
	}

	@Override
	public String subject() {
		return "one postage stamp from the back of A-11, arena, engraved, two colours, franked";
	}

	@Override
	public String arrival() {
		return "Reading: bright. Every edge is cut clean.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:colosseum_hatch", "cc:colosseum_carmine", "cc:colosseum_gilt");
	}

	@Override
	public String bossPlace() {
		return "colosseum_bill_yard";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Stamp(seed);
	}

	/** The stamp seller's booth stands in front of the east gate, a short walk from where the subject is. */
	@Override
	public List<Stand> stands() {
		return ARENA[2] == 0 ? List.of() : List.of(new Stand("colosseum_stamp_booth", ARENA[0] + Colosseum.A + 18, ARENA[1], 0));
	}

	// the land

	/**
	 * The stamp. A rectangle 5,800 by 4,600 of three kinds of ground in cells about 520 across: seven low hills with stone pines and
	 * cypress, a flat forum with streets and colonnades, and terraces of red ink with poppies. Round the edge is a white margin 100
	 * wide, and the edge itself is cut in half round bites 12 across with a tooth of 4 between them, dropping to the album page.
	 * The page runs 160 blocks and ends at a wall. Two bands of grey cloud lie across the sky and the postmark hangs over the east.
	 */
	private static final class Stamp extends Land {
		private static final int W = 2900;
		private static final int H = 2300;
		private static final int MARGIN = 100;
		private static final int PAGE = BASE - 12;
		private static final int STRIP = 160;
		private static final int WALL = 250;
		private static final int SKY = 300;
		private static final int BAND_Z = -450;
		private static final int MARK_X = 1500;
		private static final int MARK_Z = -200;
		private static final String WORD = "TOMORROW";
		private final BlockState bed = b("bedrock"), hatch = b("cc:colosseum_hatch"), carmine = b("cc:colosseum_carmine"), gilt = b("cc:colosseum_gilt"),
			paper = b("cc:colosseum_paper"), band = b("light_gray_stained_glass"), mark = b("white_stained_glass"), pineLog = b("spruce_log[axis=y]"),
			pineLeaf = b("spruce_leaves[persistent=true]"), plane = b("oak_log[axis=y]"), planeLeaf = b("oak_leaves[persistent=true]"), olive = b("birch_log[axis=y]"),
			oliveLeaf = b("birch_leaves[persistent=true]"), pillar = b("quartz_pillar[axis=y]"), lintel = b("cut_sandstone"), poppy = b("poppy"), tulip = b("red_tulip"),
			white = b("white_tulip"), grass = b("short_grass"), lamp = b("lantern");
		private final SetPiece piece;

		Stamp(long seed) {
			super(seed);
			piece = Colosseum.arena(seed, BASE);
			arena = piece;
			ARENA[0] = piece.x;
			ARENA[1] = piece.z;
			ARENA[2] = BASE;
		}

		@Override
		public int seaLevel() {
			return 10;
		}

		@Override
		public List<SetPiece> pieces() {
			return List.of(piece);
		}

		/** How far inside the stamp's edge a column is, negative past it. */
		private static int inside(int x, int z) {
			return Math.min(W - Math.abs(x), H - Math.abs(z));
		}

		/** Whether a column is inside one of the half round bites along the edge. */
		private static boolean bitten(int x, int z, int in) {
			if (in >= 7) {
				return false;
			}
			int along = W - Math.abs(x) < H - Math.abs(z) ? z : x;
			int off = Math.floorMod(along + 8, 16) - 8;
			return Math.hypot(in, off) < 6.0;
		}

		private int kind(int x, int z) {
			return (int) (Noise.cell(seed ^ 1, x, z, 520).roll(1) * 3);
		}

		/** The land's own height before the arena is set on it. */
		private int own(int x, int z) {
			int in = inside(x, z);
			if (in < 0) {
				return -in > STRIP ? WALL : PAGE;
			}
			if (bitten(x, z, in)) {
				return PAGE;
			}
			Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 520);
			int kind = (int) (cell.roll(1) * 3);
			double blend = Noise.step(2, 70, cell.edge());
			double delta;
			if (kind == 0) {
				delta = 34 * Noise.step(-0.25, 0.75, Noise.layers(seed ^ 7, x, z, 200, 3)) + 5 * Noise.at(seed ^ 8, x, z, 36);
			} else if (kind == 1) {
				delta = 2 + 3 * Noise.at(seed ^ 9, x, z, 60);
			} else {
				double t = 30 * Noise.step(-0.2, 0.8, Noise.layers(seed ^ 12, x, z, 260, 2)) / 6.0, f = Math.floor(t);
				delta = (f + Noise.step(0.72, 1.0, t - f)) * 6.0;
			}
			double far = Math.hypot(x - piece.x, z - piece.z);
			double land = Noise.mix(BASE, BASE + delta * blend, Noise.step(560, 980, far));
			return (int) Math.round(Noise.mix(BASE + 3, land, Noise.step(MARGIN, MARGIN + 70, in)));
		}

		@Override
		public int surface(int x, int z) {
			return piece.surface(x, z, own(x, z));
		}

		@Override
		public int biome(int x, int z) {
			return inside(x, z) < MARGIN - 10 ? 3 : kind(x, z);
		}

		@Override
		public void column(Column c) {
			int x = c.x, z = c.z, top = own(x, z);
			c.set(c.minY, bed);
			if (top >= WALL) {
				c.fill(c.minY + 1, WALL, paper);
			} else {
				c.fill(c.minY + 1, top - 1, hatch);
				for (int y = c.minY + 9; y < top - 2; y += 9) {
					c.set(y, carmine);
				}
				int kind = biome(x, z);
				BlockState face;
				if (top <= PAGE || kind == 3) {
					face = paper;
				} else if (kind == 0) {
					face = Math.floorMod(x + z, 24) < 2 ? carmine : hatch;
				} else if (kind == 1) {
					face = Math.floorMod(x, 64) < 3 || Math.floorMod(z, 64) < 3 ? carmine : Noise.at(seed ^ 14, x, z, 50) > 0.35 ? gilt : hatch;
				} else {
					face = carmine;
				}
				c.set(top, face);
			}
			sky(c);
		}

		/** Two wavy bands of grey cloud side by side for the franking, and over the east the ring of the postmark with the day written in it. */
		private void sky(Column c) {
			int x = c.x, z = c.z;
			double wave = 55 * Math.sin(x / 120.0);
			if (Math.abs(z - (BAND_Z + wave)) < 9 || Math.abs(z - (BAND_Z + 70 + wave)) < 9) {
				c.fill(SKY, SKY + 1, band);
			}
			int px = x - MARK_X, pz = z - MARK_Z;
			if (Math.abs(px) <= 112 && Math.abs(pz) <= 112) {
				double r = Math.hypot(px, pz);
				if (r > 100 && r < 108 || r > 92 && r < 95 || letter(px, pz)) {
					c.fill(SKY + 3, SKY + 4, mark);
				}
			}
		}

		/** Whether a spot inside the postmark is a pixel of the word, each pixel three blocks. Read from below with north at the top. */
		private static boolean letter(int px, int pz) {
			int col = Math.floorDiv(px + 70, 3), row = Math.floorDiv(pz + 10, 3);
			if (col < 0 || col >= WORD.length() * 6 || row < 0 || row > 6 || col % 6 == 5) {
				return false;
			}
			return glyph(WORD.charAt(col / 6))[row].charAt(col % 6) == '#';
		}

		private static String[] glyph(char letter) {
			return switch (letter) {
				case 'T' -> new String[] {"#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."};
				case 'O' -> new String[] {".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."};
				case 'M' -> new String[] {"#...#", "##.##", "#.#.#", "#...#", "#...#", "#...#", "#...#"};
				case 'R' -> new String[] {"####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"};
				default -> new String[] {"#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"};
			};
		}

		@Override
		public void dress(Dresser d) {
			// Seven hills: stone pines with flat crowns and tall dark cypress, and a colonnade now and then on a crest.
			d.scatter(0.3, 0, (x, y, z) -> {
				int height = d.range(9, 13);
				d.post(x, y, z, height, pineLog);
				d.disc(x, y + height, z, 4.2, true, pineLeaf);
				d.disc(x, y + height + 1, z, 2.6, true, pineLeaf);
			});
			d.scatter(0.4, 0, (x, y, z) -> d.spike(x, y, z, 1.8, d.range(9, 14), 0, 0, pineLeaf));
			d.scatter(0.05, 0, (x, y, z) -> colonnade(d, x, y, z));
			d.scatter(0.8, 0, (x, y, z) -> d.patch(x, y, z, 5, 10, grass));
			// The forum: plane trees along the streets, colonnades, a plinth with a lamp on it and a triumphal arch.
			d.scatter(0.12, 1, (x, y, z) -> d.tree(x, y, z, d.range(5, 7), d.range(3.0, 4.0), plane, planeLeaf));
			d.scatter(0.1, 1, (x, y, z) -> colonnade(d, x, y, z));
			d.scatter(0.06, 1, (x, y, z) -> {
				d.post(x, y, z, 3, lintel);
				d.set(x, y + 4, z, lamp);
			});
			d.scatter(0.012, 1, (x, y, z) -> d.arch(x, y, z, d.range(0.0, 3.14), 9, 8, 2, lintel));
			// Terraces of ink: poppies and tulips in drifts and small olive trees.
			d.scatter(1.3, 2, (x, y, z) -> d.patch(x, y, z, 6, 18, poppy));
			d.scatter(0.7, 2, (x, y, z) -> d.patch(x, y, z, 5, 10, tulip));
			d.scatter(0.25, 2, (x, y, z) -> d.tree(x, y, z, d.range(2, 3), d.range(2.0, 2.8), olive, oliveLeaf));
			// The margin: a few white flowers on the paper and nothing else.
			d.scatter(0.15, 3, (x, y, z) -> d.patch(x, y, z, 4, 4, white));
		}

		/** Four cream columns in a row with a lintel along the top, twelve blocks long. */
		private void colonnade(Dresser d, int x, int y, int z) {
			boolean alongX = d.range(0, 1) == 0;
			for (int i = 0; i < 4; i++) {
				d.post(alongX ? x + i * 4 : x, y, alongX ? z : z + i * 4, 7, pillar);
			}
			for (int i = 0; i <= 12; i++) {
				d.set(alongX ? x + i : x, y + 7, alongX ? z : z + i, lintel);
			}
		}
	}

	// what is in the air

	/**
	 * Now and then something small goes wrong near the arena: the roar of a crowd comes from every seat for one second and then
	 * nothing, a shadow the shape of a pair of tweezers crosses the sand, and the number on every seat is reprinted and goes back.
	 * Besides that the bill runs from here: it is read on the gates, fought on the sand, watched from the seats and paid at the post.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		SetPiece a = arena;
		if (a == null) {
			return;
		}
		double dx = player.getX() - a.x, dz = player.getZ() - a.z;
		double sand = ellipse(dx, dz, Colosseum.SAND_A, Colosseum.SAND_B), whole = ellipse(dx, dz, Colosseum.A, Colosseum.B);
		if (whole < 1.6) {
			strange(player, level, a, whole);
		}
		if (whole < 1.0) {
			reading(player, level);
		}
		if (sand < 1.0 && player.getY() < a.base + 8 && player.getY() > a.base - 3) {
			onSand(player, level, a, dx, dz);
		} else if (sand > 1.04 && whole < 0.9 && player.getY() > a.base + 8) {
			onSeats(player, level, dx, dz);
		}
		step(level, a);
		payout(player, level, a);
		dressPost(level, player, a);
	}

	private static double ellipse(double dx, double dz, double a, double b) {
		return dx * dx / (a * a) + dz * dz / (b * b);
	}

	private void strange(ServerPlayer player, ServerLevel level, SetPiece a, double whole) {
		int roll = level.getRandom().nextInt(1400);
		if (roll < 2) {
			for (int i = 0; i < 12; i++) {
				double angle = Math.PI * 2 * i / 12;
				Acts.sound(level, new Vec3(a.x + Math.cos(angle) * 330, a.base + 40, a.z + Math.sin(angle) * 230), "entity.villager.ambient", 3.0, 0.5);
				Acts.sound(level, new Vec3(a.x + Math.cos(angle) * 260, a.base + 26, a.z + Math.sin(angle) * 190), "entity.villager.yes", 3.0, 0.6);
			}
		} else if (roll < 4) {
			tweezers(level, a);
		}
		long t = level.getGameTime(), window = t / 9600;
		if (whole < 1.0 && roll(window, 5) < 0.3) {
			long into = t % 9600;
			Long told = TOLD.get(player.getUUID());
			if (into < 60 && (told == null || told != window * 2)) {
				TOLD.put(player.getUUID(), window * 2);
				Txt.actionBar(player, "&7The number on every seat is different. The stamp has been reprinted.");
			} else if (into >= 400 && into < 460 && (told == null || told != window * 2 + 1)) {
				TOLD.put(player.getUUID(), window * 2 + 1);
				Txt.actionBar(player, "&7The numbers on the seats have changed back.");
			}
		}
	}

	/** A shadow of a pair of long tweezers, points first, crosses the whole sand in four seconds. */
	private static void tweezers(ServerLevel level, SetPiece a) {
		double y = a.base + 1.2, z = a.z;
		for (int frame = 0; frame < 80; frame++) {
			double front = a.x - 320 + frame * 8.0;
			Tasks.later(frame, () -> {
				for (int side : new int[] {-1, 1}) {
					Sfx.line(level, new Vec3(front - 70, y, z + side * 7), new Vec3(front, y, z + side * 1.6), ParticleTypes.SQUID_INK, 3.0);
				}
				Sfx.line(level, new Vec3(front - 76, y, z - 7), new Vec3(front - 76, y, z + 7), ParticleTypes.SQUID_INK, 3.0);
			});
		}
		Acts.sound(level, new Vec3(a.x, a.base + 30, a.z), "entity.horse.breathe", 3.0, 0.5);
	}

	// the bill

	/** One line of a day's bill: what is raised, how many, and what stands on the sand while it is fought. */
	private record Line(MobType type, int count, int scenery) {
	}

	private static final class Fight {
		final long day;
		final List<Line> lines;
		final List<Vec3> lifts;
		final List<Mob> live = new ArrayList<>();
		final List<BlockPos> scenery = new ArrayList<>();
		final Set<UUID> fighters = new HashSet<>();
		final Set<UUID> seated = new HashSet<>();
		final Set<UUID> left = new HashSet<>();
		int line = -1;
		int empty;
		boolean raising;
		long started;
		long lastStep;

		Fight(long day, List<Line> lines, List<Vec3> lifts, long now) {
			this.day = day;
			this.lines = lines;
			this.lifts = lifts;
			this.started = now;
			this.lastStep = now;
		}
	}

	private static double roll(long salt, int more) {
		return Noise.unit(Noise.hash(4107L, salt, more));
	}

	private static long day(ServerLevel level) {
		return level.getGameTime() / DAY;
	}

	private static int weekday(long day) {
		return (int) (day % 7);
	}

	/** What is printed on every seat today, and for a moment now and then something else. */
	private static int value(ServerLevel level) {
		long t = level.getGameTime(), window = t / 9600;
		int v = 1 + (int) (roll(t / DAY, 3) * 6);
		return roll(window, 5) < 0.3 && t % 9600 < 400 ? 1 + v % 6 : v;
	}

	/** The bill for a day: the same for everyone, harder as the week goes on and starting over after the seventh. */
	private List<Line> bill(long day) {
		int w = weekday(day), lines = 3 + (w >= 4 ? 1 : 0) + (w == 6 ? 1 : 0);
		List<Line> out = new ArrayList<>();
		for (int i = 0; i < lines; i++) {
			MobType pick = i == lines - 1 && w >= 2 ? retiarius : roll(day, 10 + i) < 0.5 ? usher : poster;
			int count = Math.min(7, 2 + w / 2 + i);
			out.add(new Line(pick, pick == retiarius ? Math.max(1, count / 2) : count, (int) (roll(day, 20 + i) * 3)));
		}
		return out;
	}

	private static String describe(Line line) {
		String name = line.type().name().toLowerCase(java.util.Locale.ROOT);
		return NUMBERS[Math.min(8, line.count())] + " " + name + (line.count() == 1 ? "" : "s") + " and " + SCENERY[line.scenery()];
	}

	/** What the day pays, as pairs of an item and a count. Ores are the copy's own, the laurel and the gladius are paid nowhere else. */
	private List<Object> prize(long day) {
		List<Copy.Ore> ores = ores();
		return switch (weekday(day)) {
			case 0 -> List.of(ores.get(0).rawId(), 6, ores.get(1).rawId(), 2, "colosseum_laurel", 1);
			case 1 -> List.of(ores.get(0).rawId(), 8, ores.get(1).rawId(), 4, "colosseum_laurel", 1);
			case 2 -> List.of(ores.get(1).rawId(), 6, ores.get(2).rawId(), 2, "colosseum_chestnut_cone", 2);
			case 3 -> List.of(ores.get(0).pureId(), 4, ores.get(2).rawId(), 4, ores.get(3).rawId(), 1);
			case 4 -> List.of(ores.get(1).pureId(), 3, ores.get(2).rawId(), 5, ores.get(3).rawId(), 2);
			case 5 -> List.of(ores.get(2).pureId(), 3, ores.get(3).rawId(), 3, "colosseum_laurel", 2);
			default -> List.of(ores.get(3).pureId(), 2, "colosseum_victors_gladius", 1, "colosseum_laurel", 3);
		};
	}

	private String prizeText(long day) {
		List<Object> prize = prize(day);
		StringBuilder text = new StringBuilder();
		for (int i = 0; i < prize.size(); i += 2) {
			ItemStack stack = Loot.resolve((String) prize.get(i), 1);
			text.append(i > 0 ? ", " : "").append(prize.get(i + 1)).append(" ").append(stack == null ? prize.get(i) : stack.getHoverName().getString());
		}
		return text.toString();
	}

	private static void give(ServerPlayer player, String id, int count) {
		ItemStack stack = Loot.resolve(id, count);
		if (stack != null && !player.getInventory().add(stack)) {
			player.drop(stack, false, net.minecraft.util.Prediction.PREDICTED);
		}
	}

	private static String tagDay(String prefix, long day) {
		return prefix + day;
	}

	/** Tags of days gone by are dropped and today's is checked. */
	private static boolean has(ServerPlayer player, String prefix, long day) {
		for (String tag : new ArrayList<>(player.entityTags())) {
			if (tag.startsWith(prefix) && !tag.equals(tagDay(prefix, day))) {
				player.removeTag(tag);
			}
		}
		return player.entityTags().contains(tagDay(prefix, day));
	}

	/** The notice on the gates, read once a day by whoever comes in. */
	private void reading(ServerPlayer player, ServerLevel level) {
		long day = day(level);
		if (has(player, "colosseum_read_", day)) {
			return;
		}
		player.addTag(tagDay("colosseum_read_", day));
		List<Line> lines = bill(day);
		player.sendSystemMessage(Txt.of("&6&lNOTICE. Tomorrow's games, the " + WEEK[weekday(day)] + " day of the week."));
		for (int i = 0; i < lines.size(); i++) {
			player.sendSystemMessage(Txt.of("&e Line " + (i + 1) + ": &f" + describe(lines.get(i))));
		}
		player.sendSystemMessage(Txt.of("&e Prize: &f" + prizeText(day)));
		player.sendSystemMessage(Txt.of("&7Stand in the ring in the middle of the sand to answer the bill. Sit through it in the seats to be paid at the post."));
		Acts.sound(player, "block.bell.resonate", 2.0, 0.5);
	}

	private void onSand(ServerPlayer player, ServerLevel level, SetPiece a, double dx, double dz) {
		long day = day(level);
		boolean paid = has(player, "colosseum_paid_", day);
		if (fight != null) {
			if (!paid && !fight.left.contains(player.getUUID())) {
				fight.fighters.add(player.getUUID());
			}
			return;
		}
		if (paid) {
			hold.remove(player.getUUID());
			return;
		}
		Vec3 mid = new Vec3(a.x + 0.5, a.base + 1.2, a.z + 0.5);
		if (player.position().distanceTo(mid) < 70) {
			Sfx.circle(level, mid, 4, ParticleTypes.END_ROD, 24);
		}
		if (Math.hypot(dx, dz) <= 4.5) {
			int held = hold.merge(player.getUUID(), 1, Integer::sum);
			if (held == 1) {
				Txt.actionBar(player, "&6Hold still in the ring and the bill will be read.");
			}
			if (held >= 4) {
				hold.remove(player.getUUID());
				begin(player, level, a);
			}
		} else {
			hold.remove(player.getUUID());
		}
	}

	private void begin(ServerPlayer starter, ServerLevel level, SetPiece a) {
		long day = day(level);
		List<Vec3> lifts = new ArrayList<>();
		for (int i = -12; i <= 12; i++) {
			for (int j = -8; j <= 8; j++) {
				double lx = 6 + 24 * i + 1.5, lz = 2 + 20 * j + 1.5, ra = Colosseum.SAND_A - 14, rb = Colosseum.SAND_B - 14;
				if (Math.abs(lz) > 6 && lx * lx / (ra * ra) + lz * lz / (rb * rb) < 1) {
					lifts.add(new Vec3(a.x + lx, a.base + 1, a.z + lz));
				}
			}
		}
		Vec3 near = starter.position();
		lifts.sort(Comparator.comparingDouble(v -> v.distanceToSqr(near)));
		fight = new Fight(day, bill(day), lifts.subList(0, Math.min(10, lifts.size())), level.getGameTime());
		fight.fighters.add(starter.getUUID());
		tell(level, "&6The Crier reads the bill. &fIt is the " + WEEK[weekday(day)] + " day.");
		Acts.sound(starter, "block.bell.resonate", 3.0, 0.4);
		Tasks.later(40, () -> nextLine(level));
		fight.raising = true;
	}

	private void tell(ServerLevel level, String text) {
		if (fight == null) {
			return;
		}
		for (ServerPlayer player : level.players()) {
			if (fight.fighters.contains(player.getUUID()) || fight.seated.contains(player.getUUID())) {
				Txt.actionBar(player, text);
			}
		}
	}

	/** Reads the next line, marks where it will come up and raises it a couple of seconds later with its scenery. */
	private void nextLine(ServerLevel level) {
		Fight f = fight;
		SetPiece a = arena;
		if (f == null || a == null) {
			return;
		}
		f.line++;
		Line line = f.lines.get(f.line);
		tell(level, "&6Line " + (f.line + 1) + ": &f" + describe(line));
		f.raising = true;
		List<Vec3> spots = new ArrayList<>();
		for (int i = 0; i < Math.min(line.count(), f.lifts.size()); i++) {
			spots.add(f.lifts.get(i));
		}
		for (Vec3 at : spots) {
			Telegraph.circle(level, at.add(0, 0.1, 0), 2.4, 45, CARMINE);
			Acts.sound(level, at, "block.piston.extend", 1.4, 0.6);
		}
		if (spots.isEmpty()) {
			spots.add(new Vec3(a.x + 8, a.base + 1, a.z + 8));
		}
		scenery(level, f, line.scenery(), new Vec3(a.x, a.base + 1, a.z));
		Tasks.later(45, () -> {
			if (fight != f) {
				return;
			}
			for (int i = 0; i < line.count(); i++) {
				Vec3 spot = spots.get(i % spots.size()).add((i / spots.size()) * 0.8 - 0.4, 0.3, 0);
				Mob mob = Mobs.spawn(line.type(), level, spot, null);
				Mobs.setLevel(mob, mobLevel(), MobTiers.maxHp(line.type().maxHp(), mobLevel(), 1));
				f.live.add(mob);
				Sfx.burst(level, spot, ParticleTypes.POOF, 14, 0.12);
			}
			f.raising = false;
		});
	}

	/** Puts the scenery of a line on the sand round the middle: a painted tree, a ring of fence or four pillars. */
	private void scenery(ServerLevel level, Fight f, int kind, Vec3 mid) {
		int x0 = (int) Math.floor(mid.x), y0 = (int) Math.floor(mid.y), z0 = (int) Math.floor(mid.z);
		BlockState fence = Blk.of("spruce_fence"), log = Blk.of("oak_log[axis=y]"), leaves = Blk.of("oak_leaves[persistent=true]"), pillar = Blk.of("quartz_pillar[axis=y]");
		if (kind == 0) {
			for (int dy = 0; dy < 6; dy++) {
				put(level, f, x0 + 24, y0 + dy, z0 - 14, log);
			}
			for (int dx = -2; dx <= 2; dx++) {
				for (int dz = -2; dz <= 2; dz++) {
					for (int dy = 5; dy <= 7; dy++) {
						if (Math.abs(dx) + Math.abs(dz) + (dy - 5) <= 3) {
							put(level, f, x0 + 24 + dx, y0 + dy, z0 - 14 + dz, leaves);
						}
					}
				}
			}
		} else if (kind == 1) {
			for (int i = 0; i < 24; i++) {
				double angle = Math.PI * 2 * i / 24;
				put(level, f, x0 + (int) Math.round(Math.cos(angle) * 18), y0, z0 + (int) Math.round(Math.sin(angle) * 14), fence);
				put(level, f, x0 + (int) Math.round(Math.cos(angle) * 18), y0 + 1, z0 + (int) Math.round(Math.sin(angle) * 14), fence);
			}
		} else {
			for (int[] at : new int[][] {{-30, -10}, {30, -10}, {-30, 14}, {30, 14}}) {
				for (int dy = 0; dy < 5; dy++) {
					put(level, f, x0 + at[0], y0 + dy, z0 + at[1], pillar);
				}
			}
		}
	}

	private static void put(ServerLevel level, Fight f, int x, int y, int z, BlockState state) {
		BlockPos pos = new BlockPos(x, y, z);
		if (level.getBlockState(pos).isAir()) {
			level.setBlock(pos, state, Block.UPDATE_ALL);
			f.scenery.add(pos);
		}
	}

	private static void clearScenery(ServerLevel level, Fight f) {
		for (BlockPos pos : f.scenery) {
			level.setBlock(pos, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
		}
		f.scenery.clear();
	}

	/** Once a second or so: who is on the sand, who is seated, whether the line is beaten and what comes next. */
	private void step(ServerLevel level, SetPiece a) {
		Fight f = fight;
		long now = level.getGameTime();
		if (f == null || now - f.lastStep < 15) {
			return;
		}
		f.lastStep = now;
		int there = 0;
		for (ServerPlayer player : level.players()) {
			double dx = player.getX() - a.x, dz = player.getZ() - a.z;
			boolean onSand = ellipse(dx, dz, Colosseum.SAND_A, Colosseum.SAND_B) < 1.0 && player.getY() < a.base + 8 && player.getY() > a.base - 3 && player.isAlive();
			boolean seat = ellipse(dx, dz, Colosseum.SAND_A, Colosseum.SAND_B) > 1.04 && ellipse(dx, dz, Colosseum.A, Colosseum.B) < 0.9 && player.getY() > a.base + 8;
			if (onSand && f.fighters.contains(player.getUUID())) {
				there++;
			}
			UUID id = player.getUUID();
			if (seat && player.isShiftKeyDown() && !f.left.contains(id) && !f.fighters.contains(id) && f.line <= 0) {
				f.seated.add(id);
			} else if (f.seated.contains(id) && !(seat && player.isShiftKeyDown())) {
				f.seated.remove(id);
				f.left.add(id);
				Txt.actionBar(player, "&7You stood up in the middle of the bill. The seat is not yours now.");
			}
		}
		if (there == 0) {
			f.empty++;
			if (f.empty > 8) {
				end(level, f, "&7The sand is empty. The bill is called off for today.");
			}
			return;
		}
		f.empty = 0;
		if (now - f.started > 20 * 60 * 8) {
			end(level, f, "&7The bill ran too long and was called off.");
			return;
		}
		if (f.raising) {
			return;
		}
		f.live.removeIf(mob -> !mob.isAlive());
		if (f.live.isEmpty()) {
			clearScenery(level, f);
			if (f.line + 1 >= f.lines.size()) {
				win(level, f, a);
			} else {
				f.raising = true;
				Tasks.later(30, () -> nextLine(level));
			}
		}
	}

	private void end(ServerLevel level, Fight f, String why) {
		tell(level, why);
		clearScenery(level, f);
		for (Mob mob : f.live) {
			mob.discard();
		}
		if (fight == f) {
			fight = null;
		}
	}

	private void win(ServerLevel level, Fight f, SetPiece a) {
		List<Object> prize = prize(f.day);
		int value = value(level);
		for (ServerPlayer player : level.players()) {
			UUID id = player.getUUID();
			double dx = player.getX() - a.x, dz = player.getZ() - a.z;
			if (f.fighters.contains(id) && player.isAlive() && ellipse(dx, dz, Colosseum.SAND_A, Colosseum.SAND_B) < 1.0) {
				player.addTag(tagDay("colosseum_paid_", f.day));
				for (int i = 0; i < prize.size(); i += 2) {
					give(player, (String) prize.get(i), (Integer) prize.get(i + 1));
				}
				Txt.actionBar(player, "&6The bill is answered. &fThe prize is yours.");
				Acts.sound(player, "block.amethyst_block.resonate", 2.0, 1.2);
			} else if (f.seated.contains(id)) {
				player.addTag("colosseum_owed_" + value + "_" + f.day);
				Txt.actionBar(player, "&6You sat through the whole bill. &fThe post will pay seat number " + value + ".");
			}
		}
		fight = null;
	}

	/** Seats are numbered with the value of the stamp, and so is every other. Sitting is sneaking on one. */
	private void onSeats(ServerPlayer player, ServerLevel level, double dx, double dz) {
		if (player.isShiftKeyDown()) {
			int seat = 1 + Math.floorMod((int) Math.floor(dx) * 7 + (int) Math.floor(dz) * 13, 9000);
			Txt.actionBar(player, "&7Seat " + seat + ". It is numbered " + value(level) + ", like every seat.");
		}
	}

	/** What a seat won is paid at the post to anyone who comes within ten blocks of it with the right slip. */
	private void payout(ServerPlayer player, ServerLevel level, SetPiece a) {
		BlockPos post = a.zone("post");
		if (post == null || player.blockPosition().distSqr(post) > 100) {
			return;
		}
		for (String tag : new ArrayList<>(player.entityTags())) {
			if (!tag.startsWith("colosseum_owed_")) {
				continue;
			}
			String[] parts = tag.substring("colosseum_owed_".length()).split("_");
			int value = Integer.parseInt(parts[0]);
			player.removeTag(tag);
			give(player, ores().get(0).rawId(), 3 * value);
			give(player, ores().get(1).rawId(), value);
			if (value >= 5) {
				give(player, "colosseum_laurel", 1);
			}
			Txt.actionBar(player, "&6The post pays out seat " + value + ". &fThree times that in the first ore and once in the second.");
			Acts.sound(player, "entity.villager.trade", 1.4, 1.0);
		}
	}

	/** The cell of the people's post is dressed the first time anyone comes near it: a table, a bed, notices on the wall and the log. */
	private void dressPost(ServerLevel level, ServerPlayer player, SetPiece a) {
		BlockPos post = a.zone("post");
		if (post == null || Math.abs(player.getX() - post.getX()) > 24 || Math.abs(player.getZ() - post.getZ()) > 24 || Math.abs(player.getY() - post.getY()) > 14) {
			return;
		}
		BlockPos lectern = post.offset(0, 0, -1);
		if (!level.isLoaded(lectern) || level.getBlockState(lectern).is(Blocks.LECTERN)) {
			return;
		}
		level.setBlock(post.offset(-1, 0, 0), Blk.of("smithing_table"), Block.UPDATE_ALL);
		level.setBlock(post.offset(1, 0, 0), Blk.of("smithing_table"), Block.UPDATE_ALL);
		level.setBlock(lectern, Blocks.LECTERN.defaultBlockState().setValue(LecternBlock.FACING, Direction.SOUTH).setValue(LecternBlock.HAS_BOOK, true), Block.UPDATE_ALL);
		if (level.getBlockEntity(lectern) instanceof LecternBlockEntity block) {
			block.setBook(book("The Post", List.of("Day one. We are to wait here for the games to be announced. They have been announced. They are tomorrow.",
				"Day two. A new notice went up on every gate. We went to read it. It is the same notice. We took the old one down to be tidy.",
				"Day three. We have kept every notice. They are on the wall. If you count them you will find there is one for each day and the days do not end.",
				"The seats are numbered with the value of the stamp. Sit in one through a whole bill and we will pay out what it won. We have never lost count.")));
		}
		level.setBlock(post.offset(-4, 0, 3), Blk.of("red_bed[facing=north,part=foot]"), Block.UPDATE_ALL);
		level.setBlock(post.offset(-4, 0, 2), Blk.of("red_bed[facing=north,part=head]"), Block.UPDATE_ALL);
		level.setBlock(post.offset(4, 0, 3), Blk.of("barrel[facing=up]"), Block.UPDATE_ALL);
		level.setBlock(post.offset(0, 4, 0), Blk.of("lantern[hanging=true]"), Block.UPDATE_ALL);
		BlockPos chest = post.offset(4, 0, -3);
		level.setBlock(chest, Blocks.CHEST.defaultBlockState().setValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.HORIZONTAL_FACING, Direction.WEST), Block.UPDATE_ALL);
		if (level.getBlockEntity(chest) instanceof Container container) {
			SiteLoot.fill(container, "colosseum_post", "colosseum_post", level.getRandom());
		}
		for (int i = 0; i < 7; i++) {
			BlockPos spot = post.offset(-5, 1 + i / 4 * 2, -3 + i % 4 * 2);
			level.setBlock(spot.offset(0, 0, 0), Blk.of("white_wool"), Block.UPDATE_ALL);
			level.setBlock(spot.offset(0, 1, 0), Blk.of("red_wool"), Block.UPDATE_ALL);
		}
	}

	private static ItemStack book(String title, List<String> pages) {
		ItemStack stack = new ItemStack(Items.WRITTEN_BOOK);
		List<Filterable<Component>> text = pages.stream().map(page -> Filterable.passThrough((Component) Component.literal(page))).toList();
		stack.set(DataComponents.WRITTEN_BOOK_CONTENT, new WrittenBookContent(Filterable.passThrough(title), "unsigned", 0, text, true));
		return stack;
	}

	// what is made here

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("colosseum_hatch", "Engraved Ground", 1.0, 0, "Cream earth ruled all over with fine dark lines, as if somebody cut it with a needle.");
		kit.block("colosseum_carmine", "Carmine Ground", 1.4, 0, "Red earth printed in one flat ink. It leaves nothing on your fingers.");
		kit.block("colosseum_gilt", "Gilt Sand", 0.5, 0, "Sand the colour the printer was generous with. It comes in grains of exactly one size.");
		kit.block("colosseum_paper", "Album Paper", 1.2, 0, "Thick cream paper with a perforated edge printed along it. It will not tear along the other edges.");
		kit.ore("colosseum_perforite", "Perforite", 0, -10, 150, 0, Items.REDSTONE, "A red ore full of round bites, as if a punch had been through it. It breaks along the holes and nowhere else.");
		kit.ore("colosseum_frankiron", "Frankiron", 1, -40, 120, 0, Items.RAW_IRON, "Grey iron stamped all over with a date. The date is always the day of the games.");
		kit.ore("colosseum_gum_amber", "Gum Amber", 2, -64, 70, 2, Items.HONEYCOMB, "Clear yellow gum that never dries. It holds a stamp to paper and a thumb to a table.");
		kit.ore("colosseum_hinge_copper", "Hinge Copper", 3, -64, 30, 1, Items.RAW_COPPER, "Copper that bends in one place only. It was a hinge before it was a metal.");
		kit.part("colosseum_bill", "Tomorrow's Bill", Items.PAPER, "The bill for the games, rolled and tied with tape. It has been read aloud so often that the ink has gone soft.");
		CustomItem.of("colosseum_laurel", "Laurel", ItemKind.MATERIAL, Rarity.RARE).look(com.civilcraft.items.Look.of(Items.PAPER).model("flat/colosseum_laurel"))
			.lore("&7A crown of gilt leaves. It is awarded for answering the bill and is never worn.", "&8Paid by the arena of copy B11 and nowhere else.")
			.source(Source.EVENT).sell(Math.max(5, Math.round(450 * Math.pow(60, depth())))).register();
		registerPrize(act);

		kit.armour("colosseum_perforate", "Perforated Plate", new String[] {"Fan Crest Helm", "Arch Collar Plate", "Perforated Greaves", "Tear-Off Boots"}, 0xB8352E, 1.0,
				"Carmine plate with a row of holes along every edge, as if torn from a roll. The helm carries a fan of striped sailcloth on two little masts and cheek plates of small numbered tags. A collar of tiny arches sits at the neck.", HEALTH, 40, DEFENSE, 20)
			.two("Perforated. +40 Defense and +20 Health.", DEFENSE, 40, HEALTH, 20)
			.four("Tear Along the Line: when you are hit and have not been for fourteen seconds your plate tears along its dotted line. You mend 8% of your health, everything within four blocks is cut for 180 and you have 100 more Defense for four seconds. While you sit, sneaking, you also mend 1.5% of your health every five seconds.", STRENGTH, 40)
			.always(player -> {
				if (player.isShiftKeyDown() && Acts.every(player, "colosseum_perforate_sit", 5)) {
					Acts.heal(player, 0.015);
				}
			})
			.on(1, Kit.onHurt("Tear Along the Line", 14, "With the whole set worn, a hit after fourteen quiet seconds tears the plate along its dotted line. You mend 8% of your health, everything within four blocks is cut for 180 and you have 100 more Defense for four seconds.", (player, attacker) -> {
				if (Gear.setForm(player, "colosseum_perforate") <= 0) {
					return;
				}
				Vec3 at = player.position();
				Acts.heal(player, 0.08);
				Gear.nearby(player.level(), at, 4, Gear.enemies(player)).forEach(each -> act.strike(player, each, 180));
				act.buff(player, "colosseum_tear", 4, DEFENSE, 100);
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 4, ParticleTypes.CRIT, 40);
				Acts.sound(player, "item.book.page_turn", 1.4, 0.6);
			})).make();

		kit.gear("colosseum_franking_blade", "Franking Blade", ItemKind.SWORD, true, "A long blade with a row of square holes down its middle and a wavy line cut along the flat. It cancels what it touches.",
			List.of(Kit.click("Postmark", 60, 9, "You stamp a ring of wavy lines eight blocks ahead of you, five blocks across. A moment later everything in it is cut for 245 and slowed for three seconds.", player -> {
				Vec3 at = Acts.aim(player, 8);
				act.blast(player, at, CARMINE, 5, 14, 245, hit -> hit.forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Gear.slow(each, 50, 60);
					}
				}));
				Acts.sound(player, "block.anvil.land", 1.0, 1.5);
			})), DAMAGE, 205, STRENGTH, 80, CRIT_DAMAGE, 45, SPEED, 8);
		kit.gear("colosseum_rouletting_wheel", "Rouletting Wheel", ItemKind.DAGGER, false, "A toothed wheel on a fork, the kind that perforates a sheet of stamps in one pass. It does the same to anything else.",
			List.of(Kit.onHit("Roulette", 0, "Three hits in a row on the same target and the third one perforates it: it is cut for 330 more and slowed for two seconds.", (player, target) -> {
				UUID id = player.getUUID();
				UUID last = LAST_TARGET.put(id, target.getUUID());
				int n = target.getUUID().equals(last) ? RUN.merge(id, 1, Integer::sum) : 1;
				RUN.put(id, n);
				if (n >= 3) {
					RUN.put(id, 0);
					act.strike(player, target, 330);
					if (!Gear.resistsControl(target)) {
						Gear.slow(target, 60, 40);
					}
					Acts.sound(player, "block.chain.hit", 1.2, 1.8);
				}
			})), DAMAGE, 150, STRENGTH, 70, CRIT_CHANCE, 20, CRIT_DAMAGE, 60, SPEED, 12);
		kit.gear("colosseum_mast_pike", "Mast Pike", ItemKind.SPEAR, false, "A short mast of the awning with a striped pennant streaming from it. It was cut down to be carried and it still wants to hold something up.",
			List.of(Kit.click("Strike the Colours", 55, 10, "You run the pennant down and everything within eight blocks is hauled in to you and cut for 200.", player -> {
				Vec3 at = player.position();
				Gear.nearby(player.level(), at, 8, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 200);
					if (!Gear.resistsControl(each)) {
						Vec3 to = at.subtract(each.position()).normalize();
						each.setDeltaMovement(to.x * 1.2, 0.25, to.z * 1.2);
						each.needsSync = true;
					}
				});
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 8, ParticleTypes.CLOUD, 48);
				Acts.sound(player, "block.wool.place", 1.4, 0.6);
			})), DAMAGE, 178, STRENGTH, 85, SPEED, 10);
		kit.gear("colosseum_winch_maul", "Winch Maul", ItemKind.MACE, false, "The drum of a lift winch on a haft, with a hook on a chain. It lifts things and it is very good at putting them down.",
			List.of(Kit.click("Haul Up", 70, 12, "Everything within five blocks is hauled into the air. A second and a half later it comes down and is cut for 270.", player -> {
				Gear.nearby(player.level(), player.position(), 5, Gear.enemies(player)).forEach(each -> {
					if (!Gear.resistsControl(each)) {
						each.setDeltaMovement(0, 1.3, 0);
						each.needsSync = true;
					}
					Tasks.later(30, () -> {
						if (each.isAlive()) {
							act.strike(player, each, 270);
						}
					});
				});
				Acts.sound(player, "block.chain.place", 1.4, 0.6);
			})), DAMAGE, 215, STRENGTH, 95, DEFENSE, 15);
		kit.gear("colosseum_criers_horn", "Crier's Horn", ItemKind.STAFF, false, "A tin megaphone on a pole, banded red and cream. It was built to be heard from the back row.",
			List.of(Kit.click("Announce", 80, 14, "You read out a line. Everything in a wide cone eleven blocks ahead of you is thrown back and cut for 320.", player -> {
				Vec3 look = player.getLookAngle(), flat = new Vec3(look.x, 0, look.z).normalize(), from = player.position();
				Gear.nearby(player.level(), from, 11, Gear.enemies(player)).forEach(each -> {
					Vec3 to = each.position().subtract(from);
					if (to.lengthSqr() < 1.0E-4 || flat.dot(to.normalize()) < 0.55) {
						return;
					}
					act.strike(player, each, 320);
					if (!Gear.resistsControl(each)) {
						each.setDeltaMovement(flat.x * 1.6, 0.35, flat.z * 1.6);
						each.needsSync = true;
					}
				});
				Sfx.line(player.level(), from.add(0, 1.2, 0), from.add(flat.scale(11)).add(0, 1.2, 0), ParticleTypes.NOTE, 1.0);
				Acts.sound(player, "block.note_block.bass", 2.0, 0.5);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "colosseum_quarry_pick", "Quarry Pick", "The pick the stone cutters used on the travertine. It makes a very clean face.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "colosseum_awning_axe", "Awning Axe", "For cutting the ropes of an awning when it was time to take it in. It has taken in a great many.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "colosseum_sand_rake", "Sand Rake", "Wide as a door. It drew the long fine lines on the sand before every games and has not missed a day.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "colosseum_vine_hook", "Vine Hook", "A pruning hook for the vines on the terraces. The terraces are tidy.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "colosseum_net_line", "Net Line", "A cord and a weighted net on a reel. It was meant for something on two legs. It will take fish.", null, INTELLIGENCE, 20);

		kit.charm("colosseum_seat_token", "Seat Token", Items.PAPER, "An ivory tab with a number on it, handed out at the gate to be given back at the end. Nobody has asked for it.",
			"While you are sneaking you have 90 more Defense.", player -> {
				if (player.isShiftKeyDown()) {
					act.buff(player, "colosseum_token", 1.5, DEFENSE, 90);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("colosseum_ticket_stub", "Ticket Stub", Items.PAPER, "Torn along the dotted line and not a hair off it. The other half is wherever the games are.",
			"While you stand on sand you have 30 more Speed.", player -> {
				BlockState under = player.level().getBlockState(player.blockPosition().below());
				if (under.is(Blocks.SAND) || under.is(Blocks.SANDSTONE) || under.is(Blocks.SMOOTH_SANDSTONE) || under.is(Blocks.CUT_SANDSTONE)
					|| under.getBlock() == Blk.of("cc:colosseum_gilt").getBlock()) {
					act.buff(player, "colosseum_stub", 1.5, SPEED, 30);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("colosseum_chestnut_cone", "Cone of Chestnuts", Items.BAKED_POTATO, "Roasted, in a twist of paper striped red and cream. Sold at the gates for the games and still hot.", "Eat",
			"Heals 22% of your health and gives 30 more Speed for 20 seconds.", 25, player -> {
				Acts.heal(player, 0.22);
				act.buff(player, "colosseum_chestnut", 20, SPEED, 30);
			}, "minecraft:paper", 1, "minecraft:baked_potato", 1);
		kit.food("colosseum_posca_cup", "Cup of Posca", Items.HONEY_BOTTLE, "Sour red wine thinned with water. It is what they drank in the seats and the cup is always about half full.", "Drink",
			"Heals 10% of your health and gives 60 more Defense and 40 more Strength for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.10);
				act.buff(player, "colosseum_posca", 30, DEFENSE, 60, STRENGTH, 40);
			}, "minecraft:clay_ball", 1, "minecraft:sweet_berries", 2);
		kit.odd("colosseum_rain_check", "Rain Check", Items.PAPER, "A ticket folded once along its dotted line. It says the bearer may have this day again at a later date.",
			Kit.click("Put Off", 40, 40, "You tear the stub. For six seconds you have 600 more Defense, as everything that would have hit you is put off until tomorrow.", player -> {
				act.buff(player, "colosseum_check", 6, DEFENSE, 600);
				Sfx.circle(player.level(), player.position().add(0, 0.3, 0), 2, ParticleTypes.END_ROD, 24);
				Acts.sound(player, "item.book.page_turn", 1.4, 0.8);
			}));

		creatures(kit);
		site("colosseum_shop_row", "The Row of Shops", 4, "colosseum_usher", "colosseum_poster", "colosseum_usher");
		site("colosseum_little_temple", "The Little Temple", 3, "colosseum_poster", "colosseum_usher", "colosseum_usher");
		site("colosseum_bill_wall", "The Bill Wall", 3, "colosseum_poster", "colosseum_poster", "colosseum_usher");
		kit.loot("colosseum_shop_row", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("colosseum_chestnut_cone", 1, 3, 0.6), Loot.rare("colosseum_seat_token", 0.02));
		kit.loot("colosseum_little_temple", Loot.drop("minecraft:candle", 2, 6, 0.5), Loot.drop("colosseum_posca_cup", 1, 2, 0.5), Loot.rare("colosseum_ticket_stub", 0.02));
		kit.loot("colosseum_bill_wall", Loot.drop("minecraft:paper", 4, 10, 0.8), Loot.drop("colosseum_chestnut_cone", 1, 2, 0.4));
		kit.loot("colosseum_stamp_booth", Loot.drop("minecraft:paper", 2, 6, 0.8), Loot.drop("colosseum_chestnut_cone", 1, 2, 0.6));
		kit.loot("colosseum_post", Loot.drop("minecraft:paper", 6, 12, 0.9), Loot.drop("colosseum_posca_cup", 1, 3, 0.7), Loot.drop("colosseum_chestnut_cone", 1, 3, 0.7));
		kit.loot("colosseum_bill_yard", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("colosseum_posca_cup", 2, 4, 0.8));
	}

	/** The gladius only the arena pays, on the last day of the bill. It is registered here and not through the kit, which would give it a recipe. */
	private void registerPrize(Acts act) {
		double power = power();
		int rarity = Math.clamp(Math.round(depth() * 3) + 3, 0, Rarity.MYTHIC.ordinal());
		CustomItem.of("colosseum_victors_gladius", "Victor's Gladius", ItemKind.SWORD, Rarity.values()[rarity])
			.look(com.civilcraft.items.Look.of(Items.IRON_SWORD).model("colosseum_victors_gladius"))
			.stats(DAMAGE, (int) Math.round(230 * power), STRENGTH, (int) Math.round(100 * power), CRIT_DAMAGE, (int) Math.round(55 * Math.sqrt(power)), SPEED, 12)
			.lore("&7A short broad blade with a gilt laurel for a guard. It was handed to whoever answered the whole bill.", "&8Paid by the arena of copy B11 and nowhere else.")
			.tier(tier()).source(Source.EVENT).sell(Math.max(5, Math.round(14_000 * Math.pow(60, depth()))))
			.ability(Kit.click("Salute", 40, 20, "You raise it to the empty seats. You mend 15% of your health and have 60 more Strength for eight seconds.", player -> {
				Acts.heal(player, 0.15);
				act.buff(player, "colosseum_salute", 8, STRENGTH, 60);
				Sfx.circle(player.level(), player.position().add(0, 0.3, 0), 2.5, ParticleTypes.END_ROD, 24);
				Acts.sound(player, "block.bell.use", 1.4, 1.2);
			})).register();
		com.civilcraft.items.ItemTags.file("Copy " + label + " | " + name + ", the prizes", "colosseum_laurel", "colosseum_victors_gladius");
	}

	private void creatures(Kit kit) {
		usher = kit.creature(MobType.define("colosseum_usher", EntityTypes.ZOMBIE).name("Usher").hp(24).speed(0.9).every(100, mob -> {
			// It points the way to your seat with its lantern pole. Step off the line or be walked there.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 256) {
				Vec3 from = mob.position(), to = player.position();
				Telegraph.line((ServerLevel) mob.level(), from, to, 1.8, 30, CARMINE).onFire(() -> {
					if (player.isAlive() && near(from, to, player.position()) <= 1.6) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.06).knockback(0));
						Vec3 pull = from.subtract(player.position()).normalize();
						player.setDeltaMovement(pull.x * 1.1, 0.2, pull.z * 1.1);
						player.needsSync = true;
					}
				});
				Acts.sound(mob, "block.lantern.place", 1.2, 0.8);
			}
		}), Look.suit("colosseum_usher").withHead());
		poster = kit.creature(MobType.define("colosseum_poster", EntityTypes.HUSK).name("Bill Poster").hp(20).speed(0.95).every(90, mob -> {
			// It pastes a notice on the ground under whoever it is after. It sticks to anything that stays on it.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 144) {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 3, 32, CREAM).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 3) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.05).knockback(0));
						Acts.effect(player, MobEffects.SLOWNESS, 3, 2);
					}
				});
				Acts.sound(mob, "block.slime_block.place", 1.2, 0.7);
			}
		}), Look.suit("colosseum_poster").withHead());
		retiarius = kit.creature(MobType.define("colosseum_retiarius", EntityTypes.VINDICATOR).name("Net Fighter").hp(44).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:trident").every(70, mob -> {
				// It swings a net out over the sand where you are standing. Whoever is still there is caught and dragged to it.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 25 && player.distanceToSqr(mob) < 400) {
					Vec3 at = player.position(), from = mob.position();
					Telegraph.circle((ServerLevel) mob.level(), at, 2.6, 30, 0xC8A06A).onFire(() -> {
						if (player.isAlive() && player.position().distanceTo(at) <= 2.6) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.08).knockback(0));
							Acts.effect(player, MobEffects.SLOWNESS, 3, 4);
							Vec3 pull = from.subtract(player.position()).normalize();
							player.setDeltaMovement(pull.x * 0.9, 0.2, pull.z * 0.9);
							player.needsSync = true;
						}
					});
					Acts.sound(mob, "entity.fishing_bobber.throw", 1.2, 0.7);
				}
			}), Look.suit("colosseum_retiarius").withHead());
		local(usher, 6);
		local(poster, 4);
		hunter(retiarius);
		body = kit.creature(CopyBoss.body("colosseum_crier", "The Crier", EntityTypes.ZOMBIE, 2.4), null);
	}

	/** How far a point is from the line between two others. */
	private static double near(Vec3 a, Vec3 b, Vec3 p) {
		Vec3 ab = b.subtract(a);
		double len = ab.lengthSqr();
		double t = len < 1.0E-6 ? 0 : Math.clamp(p.subtract(a).dot(ab) / len, 0, 1);
		return a.add(ab.scale(t)).distanceTo(p);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new TheCrier(this, level, centre, participants);
	}

	/**
	 * The Crier: a tall figure in a cream robe with a carmine border, standing in the box over the gate with a scroll and reading out
	 * the bill. Each line raises something through the floor and the marks come down before it lands. At half health the last line
	 * is read and it steps down onto the sand. Its own ideas are the dotted line, which falls in a row of round marks across the
	 * sand with safe ground between them, the cone of its voice, and tomorrow, which marks the ground where each of you will be
	 * if you keep running the way you are.
	 */
	private static final class TheCrier extends CopyBoss {
		TheCrier(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("colosseum_seat_token", 0.06), rare("colosseum_ticket_stub", 0.06));
			basicAttack(pct(8), 1.8);
			move(readBill(), 1.6, 12);
			move(lanes("Cancel", CARMINE, 3.2, 14, target -> {
				Vec3 p = target.position(), a = new Vec3(1, 0, 1).normalize().scale(24), b = new Vec3(1, 0, -1).normalize().scale(24);
				return List.of(p.subtract(a), p.add(a), p.subtract(b), p.add(b));
			}), 1.5, 9);
			move(dottedLine(), 1.8, 11);
			move(announce(), 1.6, 10);
			move(circles("Tomorrow", GOLD, 3.6, 15, null, target -> {
				List<Vec3> spots = new ArrayList<>();
				for (ServerPlayer player : present()) {
					spots.add(player.position().add(player.getDeltaMovement().scale(18)));
				}
				return spots;
			}).fromPhase(2), 2.0, 14);
			phase(0.55, () -> {
				say("&6The last line of the bill is read. &fThe Crier steps down onto the sand.");
				Vec3 sand = sand();
				boss().teleportTo(sand.x, sand.y, sand.z);
				call(retiarius, 2, 10);
			});
			phase(0.3, () -> {
				say("&6The seats begin to fill. &fNobody is in them.");
				call(usher, 3, 9);
			});
		}

		private Vec3 flat(Vec3 v) {
			return new Vec3(v.x, 0, v.z);
		}

		/** The middle of the sand: five under the box and nineteen toward the gate across from it, whichever way the yard was turned when it was set down. */
		private Vec3 sand() {
			CopySites.Placed yard = CopyWorlds.sites(copy).nearestBossPlace(centre().x, centre().z);
			Vec3 way = yard == null ? Vec3.ZERO : flat(Vec3.atBottomCenterOf(yard.zone("tunnel")).subtract(centre()));
			return centre().add((way.lengthSqr() < 1 ? new Vec3(0, 0, 1) : way.normalize()).scale(19)).add(0, -5, 0);
		}

		private void raise(MobType type, Vec3 at) {
			Mob mob = Mobs.spawn(type, level(), at.add(0, 0.5, 0), owner());
			Mobs.setLevel(mob, copy.mobLevel(), MobTiers.maxHp(type.maxHp(), copy.mobLevel(), 1));
		}

		/** Three lines of the bill, one after another: a mark comes down on the sand, and then something comes up through it. */
		private Move readBill() {
			return Move.of("Read the Bill", (fight, target, windup) -> {
				Acts.sound(boss(), "block.bell.resonate", 3, 0.5);
				for (int i = 0; i < 3; i++) {
					double angle = boss().getRandom().nextDouble() * Math.PI * 2;
					Vec3 at = target.position().add(Math.cos(angle) * 7, 0, Math.sin(angle) * 7);
					MobType type = i == 2 ? retiarius : i % 2 == 0 ? usher : poster;
					Telegraph mark = Telegraph.circle(level(), at, 2.4, windup + i * 14, CARMINE);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(10), 0.9, at);
						Sfx.burst(level(), at.add(0, 0.5, 0), ParticleTypes.POOF, 14, 0.15);
						raise(type, at);
					});
				}
			});
		}

		/** A row of round marks across the sand from it toward whoever it faces, each a little after the one before. Stand between two. */
		private Move dottedLine() {
			return Move.of("Dotted Line", (fight, target, windup) -> {
				Vec3 from = boss().position(), way = flat(target.position().subtract(from));
				way = way.lengthSqr() < 1.0E-4 ? new Vec3(1, 0, 0) : way.normalize();
				for (int i = 1; i <= 8; i++) {
					Vec3 at = from.add(way.scale(i * 4.5));
					Telegraph mark = Telegraph.circle(level(), at, 2.0, windup + i * 6, CARMINE);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(13), 0.6, at);
						Sfx.circle(level(), at.add(0, 0.3, 0), 2, ParticleTypes.CRIT, 16);
					});
				}
				Acts.sound(boss(), "block.chain.place", 2, 0.8);
			});
		}

		/** The voice in a wide cone toward whoever it faces. It is marked first and then thrown. */
		private Move announce() {
			return Move.of("Announce", (fight, target, windup) -> {
				Vec3 origin = boss().position(), way = flat(target.position().subtract(origin));
				way = way.lengthSqr() < 1.0E-4 ? new Vec3(1, 0, 0) : way.normalize();
				Telegraph mark = Telegraph.cone(level(), origin, way, 52, 17, windup, CREAM);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(19), 1.5, origin);
					Acts.sound(boss(), "block.note_block.bass", 3, 0.5);
				});
				Acts.sound(boss(), "entity.horse.breathe", 2, 0.5);
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState robe = Blk.of("smooth_sandstone"), hem = Blk.of("red_terracotta"), skin = Blk.of("orange_terracotta"), hat = Blk.of("red_concrete"),
				scroll = Blk.of("white_concrete"), tin = Blk.of("light_gray_concrete"), rim = Blk.of("black_concrete");
			Body crier = Body.on(boss())
				.block(robe, 0, 0, 0, 3.6f, 4.8f, 2.8f).block(robe, 0, 4.8, 0, 3.0f, 3.4f, 2.2f)
				.block(hem, 0, 0.0, 0, 3.8f, 0.6f, 3.0f).block(hem, 0, 0, 1.45, 0.7f, 8.0f, 0.2f).block(hem, -1.6, 4.8, 0, 0.5f, 3.4f, 2.3f).block(hem, 1.6, 4.8, 0, 0.5f, 3.4f, 2.3f)
				.block(robe, -2.1, 5.0, 0.6, 1.0f, 2.8f, 1.0f).block(robe, 2.1, 5.0, 0.6, 1.0f, 2.8f, 1.0f)
				.block(skin, 0, 8.2, 0, 1.8f, 1.8f, 1.8f).block(hat, 0, 10.0, 0, 2.2f, 0.9f, 2.2f).block(hat, 0, 10.9, 0, 1.2f, 1.4f, 1.2f)
				.block(scroll, 2.0, 5.8, 1.8, 0.9f, 0.9f, 3.6f).block(hem, 2.0, 5.8, 3.7, 1.0f, 1.0f, 0.3f).block(hem, 2.0, 5.8, 0.0, 1.0f, 1.0f, 0.3f)
				.block(tin, -2.0, 6.4, 2.0, 1.3f, 1.3f, 1.6f).block(tin, -2.0, 6.4, 3.0, 2.0f, 2.0f, 0.9f).block(rim, -2.0, 6.4, 3.5, 1.4f, 1.4f, 0.2f);
			crier.start();
			onCleanup(crier::stop);
		}
	}
}
