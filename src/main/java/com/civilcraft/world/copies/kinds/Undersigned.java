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
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Telegraph;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyBoss;
import com.civilcraft.world.copies.Kit;
import com.civilcraft.world.copies.Letter;
import com.civilcraft.world.copies.Packs;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import java.util.ArrayDeque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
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
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

/**
 * Copy F9, The Undersigned. Subject: the signature at the foot of the order, E-9. One line of wet ink loops across bare paper for miles,
 * river and road at once, and crosses itself at knots. The copy tries to make a person from a name and only gets parts: hills that are
 * a line of shoulders, pools with a face in them, hands of paper. The one thing only this copy does is readings: stand still where the
 * line crosses itself and read the name. Each crossing reads as somebody else and opens something for that trip.
 */
public final class Undersigned extends Copy {
	private static final String[] PARTS = {"bare_paper", "shoulder_hills", "ink_pool", "paper_hands"};
	private static final String SET = "undersigned_signed";
	private static final int INK = 0x2A3A9A;
	private static final int DARK = 0x0A0E2A;
	private static final String[] NAMES = {"Alderidge", "Pelham-Wray", "Ormsby Teague", "H. Lovelock", "Thessaly Marne", "J. Ashdown", "Mr E. Pike", "Corvane", "R. Underhill",
		"Wick Marrable", "Oda Fenwick", "Tobias Rune", "S. Cardew", "Imelda Voss", "Penn", "Lark Hemsley"};
	private static final Map<UUID, long[]> STILL = new HashMap<>();
	private static final Map<UUID, Map<Long, Long>> READ = new HashMap<>();
	private static final Map<UUID, ArrayDeque<Vec3>> TRAIL = new HashMap<>();
	private static final Map<String, Long> LAST = new HashMap<>();
	private static final Map<UUID, Integer> FOLDS = new HashMap<>();
	private static long inkSeed;
	private static Acts acts;
	private static MobType hand;
	private static MobType blot;
	private static MobType namesake;
	private static MobType body;

	public Undersigned() {
		super(Letter.F, 9, "The Undersigned", 0x2A3A8A);
	}

	@Override
	public String subject() {
		return "the signature at the foot of the order, E-9. Name illegible";
	}

	@Override
	public String subjectPlace() {
		return "undersigned_the_name";
	}

	@Override
	public String thinPointPlace() {
		return "undersigned_ring_gap";
	}

	@Override
	public String postPlace() {
		return "undersigned_post";
	}

	@Override
	public String arrival() {
		return "Reading: wet. The ink is still running and somebody has only just lifted the pen.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:undersigned_paper", "cc:undersigned_pulp", "cc:undersigned_fibre");
	}

	@Override
	public String bossPlace() {
		return "undersigned_last_page";
	}

	@Override
	public Land land(long seed, Ground original) {
		inkSeed = seed;
		return new Page(seed);
	}

	// the line

	/** Where the signature runs. Rows of it lie 300 blocks apart, each a wavy stroke with a crossed loop at its knots. Pure functions of the seed. */
	private static final class Ink {
		static final int ROW = 300;
		static final int KX = 210;

		record Knot(long key, double x, double z) {
		}

		static double centre(long seed, int row, double x) {
			double ph = Noise.unit(Noise.hash(seed ^ 91, row, 0)) * 6.283;
			return (row + 0.5) * ROW + 38 * Math.sin(x / 95.0 + ph) + 13 * Math.sin(x / 31.0 + ph * 2);
		}

		static double half(double x) {
			return 3.2 + 2.2 * (0.5 + 0.5 * Math.sin(x / 57.0));
		}

		static Knot knot(long seed, int row, int idx) {
			if (Noise.unit(Noise.hash(seed ^ 93, row, idx)) > 0.9) {
				return null;
			}
			double kx = (idx + 0.5) * KX + (Noise.unit(Noise.hash(seed ^ 92, row, idx)) - 0.5) * 50;
			return new Knot(Noise.hash(seed ^ 94, row, idx), kx, centre(seed, row, kx));
		}

		/** Distance from the edge of the ink: negative inside it. */
		static double edge(long seed, int x, int z) {
			int row = Math.floorDiv(z, ROW);
			double d = Math.abs(z - centre(seed, row, x)) - half(x);
			Knot k = knot(seed, row, Math.floorDiv(x, KX));
			if (k != null) {
				double dx = x - k.x, dz = z - k.z;
				if (Math.abs(dx) < 60 && Math.abs(dz) < 60) {
					d = Math.min(d, Math.abs(Math.hypot(dx, dz) - 20) - half(x));
					if (Math.abs(dz) < 24) {
						d = Math.min(d, Math.abs(dx) - 2.6);
					}
				}
			}
			return d;
		}

		/** The crossing within nine blocks of a spot, or null. */
		static Knot crossing(long seed, double x, double z) {
			int row = Math.floorDiv((int) Math.floor(z), ROW), idx = Math.floorDiv((int) Math.floor(x), KX);
			for (int i = idx - 1; i <= idx + 1; i++) {
				Knot k = knot(seed, row, i);
				if (k != null && Math.hypot(x - k.x, z - k.z) <= 9) {
					return k;
				}
			}
			return null;
		}
	}

	// readings and wrong moments

	private static boolean due(String key, ServerLevel level, long ticks) {
		long now = level.getGameTime();
		Long last = LAST.get(key);
		if (last != null && now - last < ticks) {
			return false;
		}
		LAST.put(key, now);
		return true;
	}

	private static String misspelt(String name) {
		if (name.length() >= 4) {
			return name.substring(0, 2) + name.charAt(3) + name.charAt(2) + name.substring(4);
		}
		return name + name.charAt(name.length() - 1);
	}

	private static void give(ServerLevel level, Vec3 at, String id, int count) {
		ItemEntity drop = new ItemEntity(level, at.x, at.y + 0.5, at.z, CustomItems.resolve(id, count));
		drop.setDeltaMovement((level.getRandom().nextDouble() - 0.5) * 0.2, 0.25, (level.getRandom().nextDouble() - 0.5) * 0.2);
		level.addFreshEntity(drop);
	}

	/** Once a second for each person. Standing still three seconds on a crossing reads it. */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		long[] still = STILL.computeIfAbsent(player.getUUID(), key -> new long[3]);
		BlockPos at = player.blockPosition();
		boolean moved = Math.abs(at.getX() - still[0]) > 1 || Math.abs(at.getZ() - still[1]) > 1;
		still[0] = at.getX();
		still[1] = at.getZ();
		Ink.Knot knot = Ink.crossing(inkSeed, player.getX(), player.getZ());
		if (moved || knot == null) {
			still[2] = 0;
		} else if (++still[2] >= 3) {
			still[2] = 0;
			read(player, level, knot);
		}
		int roll = level.getRandom().nextInt(1400);
		Vec3 here = player.position();
		if (roll < 2) {
			signAir(level, here);
		} else if (roll == 2) {
			Txt.send(player, "&7Signed in: " + misspelt(player.getName().getString()));
		} else if (roll == 3) {
			extendLine(level, here);
		}
	}

	private void read(ServerPlayer player, ServerLevel level, Ink.Knot knot) {
		Map<Long, Long> seen = READ.computeIfAbsent(player.getUUID(), key -> new HashMap<>());
		Long before = seen.get(knot.key());
		if (before != null && level.getGameTime() - before < 24000) {
			Txt.actionBar(player, "&8You have read this one. It reads the same.");
			return;
		}
		seen.put(knot.key(), level.getGameTime());
		boolean own = level.getRandom().nextInt(6) == 0;
		int pick = (int) Math.floorMod(knot.key(), NAMES.length);
		String name = own ? player.getName().getString() : NAMES[pick];
		Txt.send(player, "&7You read it as &f" + name + "&7." + (own ? " &8That is your hand." : ""));
		Acts.sound(player, "item.book.page_turn", 1.2, 0.7);
		Vec3 centre = new Vec3(knot.x(), player.getY(), knot.z());
		Sfx.burst(level, centre.add(0, 1, 0), ParticleTypes.SQUID_INK, 30, 0.3);
		int kind = Math.floorMod(knot.key() / 7, 3);
		if (own || kind == 0) {
			cache(level, centre.add(2, 0, 0), own);
		}
		if (own || kind == 1) {
			seam(level, knot, own);
		}
		if (own || kind == 2) {
			Vec3 spot = centre.add(7, 0, 0);
			Packs.spawn(this, namesake, level, spot, 1, 1);
		}
	}

	private void cache(ServerLevel level, Vec3 at, boolean own) {
		List<com.civilcraft.world.copies.Copy.Ore> ore = ores();
		give(level, at, ore.get(0).rawId(), 4 + level.getRandom().nextInt(5));
		give(level, at, ore.get(1).rawId(), 3 + level.getRandom().nextInt(3));
		give(level, at, ore.get(2).rawId(), 1 + level.getRandom().nextInt(3));
		give(level, at, "undersigned_biscuit", 1 + level.getRandom().nextInt(2));
		if (own) {
			give(level, at, ore.get(2).pureId(), 1);
			give(level, at, ore.get(3).rawId(), 2 + level.getRandom().nextInt(2));
		}
	}

	private void seam(ServerLevel level, Ink.Knot knot, boolean own) {
		BlockState gold = Blk.of("cc:undersigned_loopgold_ore"), mark = Blk.of("cc:undersigned_endmark_ore");
		int count = own ? 9 : 5;
		for (int i = 0; i < count; i++) {
			int x = (int) Math.round(knot.x() + level.getRandom().nextInt(13) - 6), z = (int) Math.round(knot.z() + level.getRandom().nextInt(13) - 6);
			if (Math.hypot(x - knot.x(), z - knot.z()) < 3) {
				continue;
			}
			int top = level.getHeight(Heightmap.Types.WORLD_SURFACE, x, z);
			BlockPos pos = new BlockPos(x, top, z);
			if (level.getBlockState(pos.below()).getFluidState().isEmpty()) {
				level.setBlockAndUpdate(pos, i % 3 == 0 ? mark : gold);
				level.setBlockAndUpdate(pos.above(), gold);
			}
		}
		Acts.sound(level, new Vec3(knot.x(), level.getHeight(Heightmap.Types.WORLD_SURFACE, (int) knot.x(), (int) knot.z()), knot.z()), "block.wool.place", 1.2, 0.6);
	}

	/** A hand of paper rises out of the ground and signs the air. */
	private static void signAir(ServerLevel level, Vec3 here) {
		double a = level.getRandom().nextDouble() * 6.28;
		Vec3 base = here.add(Math.cos(a) * 14, 0, Math.sin(a) * 14);
		Sfx.burst(level, base.add(0, 0.5, 0), ParticleTypes.WHITE_ASH, 30, 0.4);
		Acts.sound(level, base, "block.wool.place", 1.4, 0.5);
		for (int i = 0; i < 24; i++) {
			int step = i;
			Tasks.later(12 + i * 2, () -> {
				double t = step / 23.0 * 6.28;
				Vec3 p = base.add(Math.sin(t * 2) * 1.8, 5 + t * 0.35 + Math.cos(t) * 1.2, Math.cos(t) * 0.8);
				Sfx.burst(level, p, ParticleTypes.SQUID_INK, 3, 0.02);
				if (step % 8 == 0) {
					Acts.sound(level, p, "item.book.page_turn", 0.6, 1.3);
				}
			});
		}
	}

	/** The line has moved while nobody was watching: a short stub of dry ink at the edge of a river, a little longer than before. */
	private static void extendLine(ServerLevel level, Vec3 here) {
		for (int tries = 0; tries < 12; tries++) {
			double a = level.getRandom().nextDouble() * 6.28, r = 30 + level.getRandom().nextDouble() * 40;
			int x = (int) (here.x + Math.cos(a) * r), z = (int) (here.z + Math.sin(a) * r);
			double d = Ink.edge(inkSeed, x, z);
			if (d < 0.8 || d > 2.5 || !level.hasChunkAt(new BlockPos(x, 64, z))) {
				continue;
			}
			double ox = Math.cos(a + 1.5), oz = Math.sin(a + 1.5);
			BlockState dry = Blk.of("cc:undersigned_inkcrust");
			for (int i = 0; i < 8; i++) {
				int px = (int) Math.round(x + ox * i), pz = (int) Math.round(z + oz * i);
				BlockPos pos = new BlockPos(px, level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, px, pz) - 1, pz);
				if (level.getBlockState(pos).getFluidState().isEmpty() && pos.distToCenterSqr(here) > 400) {
					level.setBlockAndUpdate(pos, dry);
				}
			}
			return;
		}
	}

	// the land

	/**
	 * Paper with four moods in cells about 230 blocks across: folds, shoulders, pools with a face in them and hands. Over all of it runs the
	 * signature, a channel four blocks deep that is river in some places and a dry black road in others, with the ground flattened round it.
	 */
	private static final class Page extends Land {
		private static final int BASE = 72;
		private static final int SEA = BASE - 2;
		private final BlockState bed = b("bedrock"), pulp = b("cc:undersigned_pulp"), paper = b("cc:undersigned_paper"), crust = b("cc:undersigned_inkcrust"),
			fibre = b("cc:undersigned_fibre"), water = b("water"), wool = b("white_wool"), black = b("black_concrete"), bone = b("bone_block"), gold = b("gold_block"),
			stem = b("calcite");

		Page(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return SEA + 1;
		}

		private static double hump(double dx, double dz, double r, double h) {
			double d = (dx * dx + dz * dz) / (r * r);
			return d >= 1 ? 0 : h * Math.pow(1 - d, 1.4);
		}

		private final class Here {
			int kind;
			double h;
			boolean band;
			boolean river;
			boolean island;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 230);
				kind = (int) (cell.roll(1) * 4);
				double blend = Noise.step(2, 46, cell.edge());
				double u = x - cell.x(), v = z - cell.z();
				double own;
				switch (kind) {
					case 0 -> own = BASE + 9 * Noise.ridge(seed ^ 11, x, z, 70) + 6 * Noise.at(seed ^ 12, x, z, 40);
					case 1 -> own = BASE + Math.max(Math.max(hump(u - 52, v, 50, 52), hump(u + 52, v, 50, 52)), hump(u, v - 6, 24, 74)) + 3 * Noise.at(seed ^ 13, x, z, 18);
					case 2 -> {
						double r = 78 + cell.roll(2) * 14, t = cell.distance() / r;
						own = t < 1 ? BASE - 15 * Math.pow(1 - t * t, 0.8) : BASE;
						boolean eye = Math.hypot(u - 17, v + 12) < 6.5 || Math.hypot(u + 17, v + 12) < 6.5 || Math.hypot(u, v - 2) < 3.5;
						boolean mouth = Math.abs(Math.hypot(u, v + 6) - 22) < 2.2 && v > 6;
						if (t < 0.5 && (eye || mouth)) {
							own = BASE - 1;
							island = true;
						}
					}
					default -> {
						double pal = hump(u, v, 34, 12);
						own = BASE + pal;
						double dist = Math.hypot(u, v);
						if (dist > 20 && dist < 130) {
							double ang = Math.atan2(v, u);
							for (int f = 0; f < 5; f++) {
								double a = -Math.PI / 2 + (f - 2) * 0.33, len = new double[] {60, 74, 80, 72, 56}[f];
								double da = Math.atan2(Math.sin(ang - a), Math.cos(ang - a));
								double across = Math.abs(da) * dist, along = (dist - 24) / len;
								if (Math.abs(da) < 0.6 && along > 0 && along < 1.05 && across < 6.5 * (1.1 - 0.4 * along)) {
									own = Math.max(own, BASE + 10 + 38 * (0.3 + 0.7 * Math.min(1, along)) * (1 - Math.pow(across / 7.2, 2)));
								}
							}
						}
					}
				}
				double d = Ink.edge(seed, x, z);
				band = d < 0;
				if (band) {
					river = Noise.at(seed ^ 9, x, z, 110) > -0.1;
				}
				double flat = Noise.step(10, 40, d);
				h = Noise.mix(BASE, Noise.mix(BASE, own, flat), blend);
			}

			int top() {
				return band ? (river ? BASE - 4 : BASE - 1) : (int) Math.round(h);
			}
		}

		@Override
		public int surface(int x, int z) {
			return new Here(x, z).top();
		}

		@Override
		public int biome(int x, int z) {
			return (int) (Noise.cell(seed ^ 1, x, z, 230).roll(1) * 4);
		}

		@Override
		public void column(Column c) {
			Here h = new Here(c.x, c.z);
			int top = h.top();
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top, pulp);
			for (int y = c.minY + 2; y < top - 4; y++) {
				if (Math.floorMod(y * 5 + (int) (c.x / 9.0) + (int) (c.z / 7.0), 17) < 3) {
					c.set(y, fibre);
				}
			}
			if (h.band) {
				c.fill(top - 1, top, crust);
				if (h.river) {
					c.fill(top + 1, SEA, water);
				}
				return;
			}
			switch (h.kind) {
				case 2 -> {
					c.fill(top - 1, top, h.island ? paper : crust);
					if (top < SEA) {
						c.fill(top + 1, SEA, water);
					}
				}
				case 3 -> {
					c.fill(top - 2, top - 1, paper);
					c.set(top, fibre);
				}
				default -> {
					c.fill(top - 2, top - 1, paper);
					c.set(top, Noise.at(seed ^ 14, c.x, c.z, 9) > 0.55 ? fibre : paper);
				}
			}
		}

		@Override
		public void dress(Dresser d) {
			d.scatter(0.5, 0, (x, y, z) -> d.spike(x, y, z, 0.6, d.range(6, 14), d.range(-3.0, 3.0), d.range(-3.0, 3.0), wool));
			d.scatter(0.25, 0, (x, y, z) -> d.arch(x, y - 1, z, d.range(0.0, Math.PI), d.range(10.0, 16.0), d.range(5.0, 9.0), 1.0, bone));
			d.scatter(0.4, 0, (x, y, z) -> d.disc(x, y - 1, z, d.range(2.5, 5.5), false, crust));
			d.scatter(0.3, 1, (x, y, z) -> d.arch(x, y - 1, z, d.range(0.0, Math.PI), d.range(14.0, 22.0), d.range(8.0, 12.0), 1.8, fibre));
			d.scatter(0.4, 1, (x, y, z) -> d.disc(x, y - 1, z, d.range(2.0, 4.0), false, crust));
			d.scatter(0.3, 2, (x, y, z) -> d.post(x, y, z, d.range(8, 16), black));
			d.scatter(0.05, 2, (x, y, z) -> d.spike(x, y, z, 1.2, 12, d.range(-2.0, 2.0), 1.0, gold));
			d.scatter(0.3, 3, (x, y, z) -> d.spike(x, y, z, 1.4, d.range(8, 14), d.range(-2.0, 2.0), d.range(-2.0, 2.0), fibre));
			d.scatter(0.1, 3, (x, y, z) -> d.disc(x, y - 1, z, 2.5, false, gold));
			d.scatter(0.3, 3, (x, y, z) -> d.blob(x, y, z, 2.5, 1.2, 2.5, 0.3, false, stem));
		}
	}

	// content

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("undersigned_paper", "Bare Paper", 0.8, 0, "Fibrous and slightly damp, with a grain that runs the way somebody pressed.");
		kit.block("undersigned_pulp", "Pulp", 0.5, 0, "What the paper was before it was told to be flat.");
		kit.block("undersigned_inkcrust", "Ink Crust", 1.0, 0, "Wet ink that has stopped running. It leaves a mark on whatever sets it down.");
		kit.block("undersigned_fibre", "Paper Fibre", 0.6, 0, "Long white threads laid in a weave. They lead toward the pen.");
		kit.ore("undersigned_inkrun", "Inkrun", 0, -20, 140, 0, Items.LAPIS_LAZULI, "Ink that ran into the paper and set in a thread. It is still going the same way.");
		kit.ore("undersigned_fibrestone", "Fibrestone", 1, -40, 120, 0, Items.QUARTZ, "Paper fibres pressed until they forgot they were paper.");
		kit.ore("undersigned_loopgold", "Loopgold", 2, -64, 40, 2, Items.GOLD_NUGGET, "Gold leaf from the loop of a capital. It has not been closed.");
		kit.ore("undersigned_endmark", "Endmark", 3, -64, 0, 0, Items.COAL, "The ink at the end of a stroke where the pen was lifted. It is heavier than the rest.");
		kit.part("undersigned_dot", "Full Stop", Items.INK_SAC, "The last mark of the name. It is round and black and it is not sorry.");

		kit.armour(SET, "Countersigned", new String[] {"Nib Crest", "Signed Plates", "Inked Folds", "Wet Soles"}, 0x232F75, 1.0,
				"Paper plates soak up ink from the feet, pale at the helm and black at the boot. One line of signature runs unbroken over all of it and trails behind.", HEALTH, 25, DEFENSE, 35)
			.two("Soaked. +35 Defense and +25 Health.", DEFENSE, 35, HEALTH, 25)
			.four("Underline: the ground you cross stays inked for six seconds. Whatever stands on the line is cut for 70 each second.", STRENGTH, 40)
			.always(player -> {
				if (Gear.setForm(player, SET) <= 0) {
					return;
				}
				ServerLevel level = player.level();
				if (!due("trail_" + player.getUUID(), level, 18)) {
					return;
				}
				ArrayDeque<Vec3> trail = TRAIL.computeIfAbsent(player.getUUID(), key -> new ArrayDeque<>());
				Vec3 now = player.position();
				if (trail.isEmpty() || trail.peekLast().distanceTo(now) > 0.8) {
					trail.addLast(now);
				}
				while (trail.size() > 6) {
					trail.pollFirst();
				}
				Vec3 prev = null;
				for (Vec3 p : trail) {
					if (prev != null) {
						Sfx.line(level, prev.add(0, 0.2, 0), p.add(0, 0.2, 0), ParticleTypes.SQUID_INK, 0.6);
					}
					prev = p;
				}
				for (LivingEntity each : Gear.nearby(level, now, 14, Gear.enemies(player))) {
					for (Vec3 p : trail) {
						if (each.position().distanceTo(p) < 2.2) {
							act.strike(player, each, 70);
							break;
						}
					}
				}
			})
			.on(1, Kit.onHurt("Countersign", 15, "A hit on you is signed for. The one who landed it is cut for 120 and slowed for two seconds.", (player, attacker) -> {
				if (Gear.setForm(player, SET) <= 0) {
					return;
				}
				act.strike(player, attacker, 120);
				Acts.effect(attacker, MobEffects.SLOWNESS, 2, 2);
				Sfx.burst(player.level(), attacker.position().add(0, 1, 0), ParticleTypes.SQUID_INK, 20, 0.2);
				Acts.sound(player, "block.wool.place", 1.2, 0.6);
			})).winged().make();

		kit.gear("undersigned_flourish", "Flourish", ItemKind.SWORD, true, "One stroke from the hilt to the point with a loop in it. It will not be copied and it has been tried.",
			List.of(Kit.click("Flourish", 60, 9, "Draws a signature in front of you: five cuts in a loop across ten blocks, one after another. Each is 190 and the last, where the line crosses itself, is 300.", player -> {
				Vec3 at = player.position(), way = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				Vec3 side = new Vec3(-way.z, 0, way.x);
				for (int i = 0; i < 5; i++) {
					int step = i;
					double along = 3 + 2.2 * (i == 4 ? 2 : i), across = Math.sin((i == 4 ? 2 : i) * 1.4) * 2.8;
					Vec3 spot = at.add(way.scale(along)).add(side.scale(across));
					act.blast(player, spot, INK, 2.2, 8 + step * 6, step == 4 ? 300 : 190, hit -> {
					});
				}
				Acts.sound(player, "entity.squid.squirt", 1.2, 1.2);
			})), DAMAGE, 205, STRENGTH, 80, CRIT_DAMAGE, 45, SPEED, 8);
		kit.gear("undersigned_letter_knife", "Letter Knife", ItemKind.DAGGER, false, "It has opened a great deal of post. It is blunt about it.",
			List.of(Kit.onHit("Fold", 0, "Every third hit folds the target. It is cut for 180 and cut again for 180 a second later.", (player, target) -> {
				int n = FOLDS.merge(player.getUUID(), 1, Integer::sum);
				if (n >= 3) {
					FOLDS.put(player.getUUID(), 0);
					act.strike(player, target, 180);
					Tasks.later(20, () -> {
						if (target.isAlive()) {
							act.strike(player, target, 180);
							Acts.sound(player, "item.book.page_turn", 1.0, 0.8);
						}
					});
					Acts.sound(player, "item.book.page_turn", 1.2, 1.4);
				}
			})), DAMAGE, 150, STRENGTH, 70, CRIT_CHANCE, 20, CRIT_DAMAGE, 60, SPEED, 12);
		kit.gear("undersigned_nib", "Nib", ItemKind.SPEAR, false, "A dip pen grown to the size of a spear. It will write on anything and does.",
			List.of(Kit.click("Underline", 45, 7, "Draws a line eleven blocks ahead. Everything on it is cut for 250 and slowed for two seconds.", player -> {
				Vec3 from = player.position().add(0, 1, 0);
				Vec3 to = from.add(com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(11));
				act.lance(player, INK, 11, 1.6, 250).forEach(each -> Acts.effect(each, MobEffects.SLOWNESS, 2, 2));
				Sfx.line(player.level(), from, to, ParticleTypes.SQUID_INK, 0.4);
				Acts.sound(player, "entity.squid.squirt", 1.2, 0.8);
			})), DAMAGE, 178, STRENGTH, 85, SPEED, 10);
		kit.gear("undersigned_stamp", "Rubber Stamp", ItemKind.MACE, false, "It says what it says on everything it touches. It has only ever said one word.",
			List.of(Kit.click("Approved", 55, 10, "Slams the stamp down on the spot you look at, up to eight blocks off. Everything within four blocks is cut for 260 and held for two seconds.", player -> {
				Vec3 at = Acts.aim(player, 8);
				act.blast(player, at, 0xAA2A2A, 4, 10, 260, hit -> hit.forEach(each -> Acts.effect(each, MobEffects.SLOWNESS, 2, 6)));
				Acts.sound(player, "block.anvil.land", 1.2, 0.7);
			})), DAMAGE, 215, STRENGTH, 95, DEFENSE, 15);
		kit.gear("undersigned_blotter", "Rocker Blotter", ItemKind.STAFF, false, "It takes up everything it is rolled over, and it has been rolled over a lot.",
			List.of(Kit.click("Blot", 70, 12, "A blot spreads on the spot you look at for five seconds, five blocks wide. Everything in it is pulled toward the middle and cut for 80 twice a second.", player -> {
				Vec3 at = Acts.aim(player, 16);
				Acts.patch(player, at, 0x161C48, 5, 100, each -> {
					act.strike(player, each, 80);
					if (!Gear.resistsControl(each)) {
						Vec3 in = at.subtract(each.position()).normalize().scale(0.3);
						each.setDeltaMovement(in.x, each.getDeltaMovement().y, in.z);
						each.needsSync = true;
					}
				});
				Sfx.circle(player.level(), at.add(0, 0.4, 0), 5, ParticleTypes.SQUID_INK, 30);
				Acts.sound(player, "entity.squid.squirt", 1, 0.6);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "undersigned_hole_punch", "Hole Punch", "It takes out a neat round piece and keeps it.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "undersigned_trimmer", "Paper Trimmer", "One long blade on a hinge. It only cuts straight.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "undersigned_blotter_scoop", "Blotter Scoop", "It lifts the wet and leaves the shape.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "undersigned_ruled_edge", "Ruled Edge", "A curved edge that is somehow still ruled.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "undersigned_quill_rod", "Quill Rod", "A feather and a long line. What bites was already written down.", null, INTELLIGENCE, 20);

		kit.charm("undersigned_wax_seal", "Wax Seal", Items.DYE.red(), "Pressed once. Whatever was inside has stayed there.",
			"While you are under half health you have 80 more Defense and 40 more Strength.", player -> {
				if (player.getHealth() < player.getMaxHealth() * 0.5) {
					act.buff(player, "undersigned_wax_seal", 1.5, DEFENSE, 80, STRENGTH, 40);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("undersigned_witness_mark", "Witness Mark", Items.WRITABLE_BOOK, "Two names at the bottom. One of them is yours and it is in a hand you do not know.",
			"While another player is within six blocks you have 60 more Defense.", player -> {
				boolean near = player.level().players().stream().anyMatch(other -> other != player && !other.isSpectator() && other.distanceToSqr(player) < 36);
				if (near) {
					act.buff(player, "undersigned_witness_mark", 1.5, DEFENSE, 60);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("undersigned_biscuit", "Blotting Biscuit", Items.BREAD, "Dry, flat and absorbent. It drinks the tea before you can.", "Eat", "Heals 35% of your health and gives 40 more Strength for 20 seconds.", 25, player -> {
			Acts.heal(player, 0.35);
			act.buff(player, "undersigned_biscuit", 20, STRENGTH, 40);
		}, "minecraft:paper", 2, "minecraft:wheat", 1);
		kit.food("undersigned_tea", "Clerk's Tea", Items.HONEY_BOTTLE, "Stewed since the order was signed. It is the colour of the ink and tastes of it a little.", "Drink",
			"Heals 10% of your health and gives 60 more Intelligence and 20 more Speed for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.1);
				act.buff(player, "undersigned_tea", 30, INTELLIGENCE, 60, SPEED, 20);
			}, "minecraft:glass_bottle", 1, "minecraft:ink_sac", 1);
		kit.odd("undersigned_pen_name", "Pen Name", Items.NAME_TAG, "Signed with a name that is nobody's. It works until somebody asks.",
			Kit.click("Alias", 50, 45, "For eight seconds everything within twenty blocks forgets who you are and stops hunting you. Bosses are not fooled.", player -> {
				ServerLevel level = player.level();
				Tasks.Handle forget = Tasks.every(4, () -> Gear.nearby(level, player.position(), 20, Gear.enemies(player)).forEach(each -> {
					if (each instanceof net.minecraft.world.entity.Mob mob && !Gear.resistsControl(each) && mob.getTarget() == player) {
						mob.setTarget(null);
					}
				}));
				Tasks.later(160, forget::cancel);
				Sfx.circle(level, player.position().add(0, 0.3, 0), 3, ParticleTypes.SQUID_INK, 30);
				Acts.sound(player, "item.book.put", 1.2, 0.8);
			}));

		creatures(kit);
		site("undersigned_dip_stand", "The Dip Stand", 4, "undersigned_hand", "undersigned_hand", "undersigned_blot");
		site("undersigned_fold_hall", "The Fold Hall", 3, "undersigned_blot", "undersigned_blot", "undersigned_hand");
		site("undersigned_stamp_house", "The Stamp House", 3, "undersigned_hand", "undersigned_blot");
		kit.loot("undersigned_dip_stand", Loot.drop("minecraft:ink_sac", 3, 8, 0.7), Loot.drop("undersigned_tea", 1, 2, 0.5), Loot.rare("undersigned_wax_seal", 0.02));
		kit.loot("undersigned_fold_hall", Loot.drop("minecraft:paper", 4, 12, 0.7), Loot.drop("undersigned_biscuit", 1, 3, 0.6), Loot.rare("undersigned_witness_mark", 0.02));
		kit.loot("undersigned_stamp_house", Loot.drop("minecraft:red_dye", 2, 6, 0.6), Loot.drop("undersigned_biscuit", 1, 2, 0.5));
		kit.loot("undersigned_last_page", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("undersigned_tea", 2, 4, 0.8));
		kit.loot("undersigned_the_name", Loot.drop("undersigned_pen_name", 1, 1, 1.0), Loot.drop("undersigned_biscuit", 2, 4, 0.8));
		kit.loot("undersigned_ring_gap", Loot.drop("minecraft:ink_sac", 3, 8, 0.7));
		kit.loot("undersigned_post", Loot.drop("undersigned_biscuit", 2, 4, 0.8), Loot.drop("undersigned_tea", 1, 3, 0.7));
	}

	private void creatures(Kit kit) {
		hand = kit.creature(MobType.define("undersigned_hand", EntityTypes.ZOMBIE).name("Paper Hand").hp(24).speed(0.9).every(80, mob -> {
			// It signs the air round you: three small loops one after another. Step out of each as it closes.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 196) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 middle = player.position();
				for (int i = 0; i < 3; i++) {
					double a = i * 2.1 + mob.getRandom().nextDouble();
					Vec3 at = middle.add(Math.cos(a) * 3, 0, Math.sin(a) * 3);
					Tasks.later(i * 14, () -> Telegraph.circle(level, at, 1.8, 24, INK).onFire(() -> {
						if (player.isAlive() && player.position().distanceTo(at) <= 1.8) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.05).knockback(0));
						}
					}));
				}
				Acts.sound(mob, "item.book.page_turn", 1.2, 0.9);
			}
		}), Look.suit("undersigned_hand").withHead());
		blot = kit.creature(MobType.define("undersigned_blot", EntityTypes.ZOMBIE).name("Blot").hp(20).speed(0.6).every(90, mob -> {
			// It smears a line across the ground toward you and the line goes off a moment later.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 256) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 from = mob.position(), to = player.position();
				Telegraph.line(level, from, to, 1.6, 26, DARK).onFire(() -> {
					Vec3 now = player.position(), seg = to.subtract(from);
					double t = seg.lengthSqr() < 0.01 ? 0 : Math.clamp(now.subtract(from).dot(seg) / seg.lengthSqr(), 0, 1);
					if (player.isAlive() && now.distanceTo(from.add(seg.scale(t))) <= 1.2) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0));
						Acts.effect(player, MobEffects.SLOWNESS, 3, 1);
					}
				});
				Acts.sound(mob, "entity.squid.squirt", 1.0, 0.7);
			}
		}), Look.suit("undersigned_blot").withHead());
		namesake = kit.creature(MobType.define("undersigned_namesake", EntityTypes.VINDICATOR).name("Namesake").hp(46).speed(1.0).scale(1.05)
			.equip(EquipmentSlot.MAINHAND, "minecraft:feather")
			.drops(Loot.of(Loot.drop("raw_undersigned_endmark", 1, 3, 1.0), Loot.drop("pure_undersigned_loopgold", 1, 1, 0.5), Loot.rare("undersigned_pen_name", 0.04)))
			.every(60, mob -> {
				// It countersigns where you are standing and where you are about to be. Both go off together.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 196) {
					ServerLevel level = (ServerLevel) mob.level();
					Vec3 now = player.position(), run = player.getDeltaMovement();
					Vec3 ahead = Math.hypot(run.x, run.z) < 0.02 ? now : now.add(com.civilcraft.slayer.Kit.flat(run).scale(5));
					for (Vec3 at : List.of(now, ahead)) {
						Telegraph.circle(level, at, 2.3, 34, INK).onFire(() -> {
							if (player.isAlive() && player.position().distanceTo(at) <= 2.3) {
								Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.08).knockback(0));
							}
						});
					}
					Acts.sound(mob, "item.book.put", 1.2, 0.8);
				}
			}), Look.suit("undersigned_namesake").withHead());
		local(hand, 6);
		local(blot, 4);
		hunter(namesake);
		body = kit.creature(CopyBoss.body("undersigned_no_further_action", "No Further Action", EntityTypes.ZOMBIE, 2.8), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new NoFurtherAction(this, level, centre, participants);
	}

	/**
	 * No Further Action: the full stop at the end of the signature, a round black weight that rolls. It rolls down a lane and the ground
	 * it crossed ends a moment after, loops cut round the room, strikes through where you stand, reads every player out in turn with a
	 * second mark on the same spot and at the end the margin of the page closes in.
	 */
	private static final class NoFurtherAction extends CopyBoss {
		NoFurtherAction(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("undersigned_witness_mark", 0.06), rare("undersigned_wax_seal", 0.06));
			basicAttack(pct(9), 1.7);
			move(roll(), 1.8, 12);
			move(initial(), 1.5, 12);
			move(readOut(), 1.5, 14);
			move(circles("Full Stop", INK, 3.0, 13, Blk.of("cc:undersigned_inkcrust"), target -> {
				List<Vec3> spots = round(target.position(), 4, 4.0, boss().getRandom().nextDouble() * 6);
				spots.add(target.position());
				return spots;
			}), 1.4, 9);
			move(lanes("Strike Through", INK, 2.2, 15, target -> {
				Vec3 t = target.position();
				return List.of(t.add(-12, 0, -12), t.add(12, 0, 12), t.add(-12, 0, 12), t.add(12, 0, -12));
			}), 1.6, 10);
			move(margin().fromPhase(2), 2.0, 22);
			phase(0.6, () -> {
				say("&7The line ends here. The ground goes with it.");
				call(blot, 2, 9);
			});
			phase(0.3, () -> {
				say("&7Somebody has begun to sign again.");
				call(hand, 2, 9);
			});
		}

		/** It rolls down a lane toward somebody and the ground behind it ends: the same lane is struck again a second later. */
		private Move roll() {
			return Move.of("Roll", (fight, target, windup) -> {
				Vec3 from = boss().position();
				Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(from));
				double reach = 28;
				Vec3 to = from.add(way.scale(reach));
				while (reach > 8 && Math.hypot(to.x - centre().x, to.z - centre().z) > 25) {
					reach -= 2;
					to = from.add(way.scale(reach));
				}
				Vec3 end = to;
				Telegraph first = Telegraph.line(level(), from, end, 3.4, windup, INK);
				fight.mark(first, () -> {
					fight.hit(first, pct(20), 1.0, from);
					boss().teleportTo(end.x, boss().getY(), end.z);
					Acts.sound(boss(), "block.anvil.land", 2, 0.5);
				});
				Telegraph after = Telegraph.line(level(), from, end, 3.4, windup + 40, DARK);
				fight.mark(after, () -> {
					fight.hit(after, pct(16), 0.4, from);
					Sfx.line(level(), from.add(0, 0.5, 0), end.add(0, 0.5, 0), ParticleTypes.SQUID_INK, 0.5);
				});
			});
		}

		/** A capital letter written round the boss in one loop: eight marks, each a moment after the last. */
		private Move initial() {
			return Move.of("Initial", (fight, target, windup) -> {
				Vec3 at = boss().position();
				List<Vec3> spots = round(at, 8, 9, boss().getRandom().nextDouble() * 6);
				for (int i = 0; i < spots.size(); i++) {
					Vec3 spot = spots.get(i);
					Telegraph mark = Telegraph.circle(level(), spot, 2.6, windup + i * 8, INK);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(12), 0.6, spot);
						Sfx.burst(level(), spot.add(0, 0.5, 0), ParticleTypes.SQUID_INK, 14, 0.2);
					});
				}
			});
		}

		/** Everyone is read out in turn where they stand. The same spot is marked again a second after and catches those who stayed. */
		private Move readOut() {
			return Move.of("Read Out", (fight, target, windup) -> {
				List<Vec3> spots = everyone();
				for (int i = 0; i < spots.size(); i++) {
					Vec3 at = spots.get(i);
					for (int pass = 0; pass < 2; pass++) {
						Telegraph mark = Telegraph.circle(level(), at, 3.0, windup + i * 14 + pass * 28, pass == 0 ? INK : DARK);
						fight.mark(mark, () -> {
							fight.hit(mark, pct(11), 0.5, at);
							Acts.sound(boss(), "item.book.put", 2, 0.6);
						});
					}
				}
			});
		}

		/** The margin of the page closes in: only the middle of the room is left. */
		private Move margin() {
			return Move.of("Margin", (fight, target, windup) -> {
				Vec3 at = centre();
				Telegraph mark = Telegraph.ring(level(), at, 12, 34, windup, DARK);
				Acts.sound(boss(), "entity.squid.squirt", 3, 0.5);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(24), 0.6, at);
					Acts.sound(boss(), "block.bell.resonate", 3, 0.5);
				});
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState inkB = Blk.of("black_concrete"), wetB = Blk.of("blue_concrete"), shine = Blk.of("white_concrete"), crust = Blk.of("cc:undersigned_inkcrust");
			Body dot = Body.on(boss())
				.block(inkB, 0, 1.8, 0, 3.6f, 2.4f, 2.4f).block(inkB, 0, 1.8, 0, 2.4f, 3.6f, 2.4f).block(inkB, 0, 1.8, 0, 2.4f, 2.4f, 3.6f)
				.block(wetB, 0, 1.8, 0, 3.2f, 3.2f, 3.2f).block(shine, -0.9, 2.9, -1.4, 0.7f, 0.7f, 0.3f)
				.block(crust, -3.8, 0.2, 0, 4.4f, 0.3f, 0.9f).block(crust, -6.6, 0.2, 0.3, 2.2f, 0.3f, 0.6f);
			dot.start();
			onCleanup(dot::stop);
		}
	}
}
