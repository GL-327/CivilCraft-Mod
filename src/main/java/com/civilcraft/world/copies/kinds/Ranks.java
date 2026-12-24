package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.mobs.Loot;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.Mobs;
import com.civilcraft.mobs.look.Look;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Telegraph;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Archers;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyBoss;
import com.civilcraft.world.copies.CopySites;
import com.civilcraft.world.copies.CopyWorlds;
import com.civilcraft.world.copies.Kit;
import com.civilcraft.world.copies.Letter;
import com.civilcraft.world.copies.Notice;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import com.civilcraft.world.copies.piece.ClayArmy;
import com.civilcraft.world.copies.piece.ClayPits;
import com.civilcraft.world.copies.piece.Heads;
import com.civilcraft.world.copies.piece.SetPiece;
import com.civilcraft.world.copies.piece.SiteHeads;
import com.civilcraft.world.structure.SiteLoot;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.Filterable;
import net.minecraft.world.Container;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.WrittenBookContent;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LecternBlock;
import net.minecraft.world.level.block.entity.LecternBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Copy E11, The Terracotta Army. Subject: one clay figure, a kneeling archer, used as a bookend in D-11, felt on the base. A plain of
 * yellow earth cut into long pits, and in the pits the same archer some twenty thousand times, as high as a house and painted as if the
 * brush were still wet. The one thing only this copy does is the heads: every one of them turns to the nearest person. One in a few
 * hundred does not, because there is something in it, and breaking a wrong one sets the ranks round it on their feet.
 */
public final class Ranks extends Copy {
	private static final String[] PARTS = {"loess_plain", "open_pits", "spoil_gullies", "wet_clay", "great_mound"};
	/** The height of the plain. */
	public static final int BASE = 96;
	/** The land that was made last. */
	private static volatile Loess land;
	private static boolean hooked;
	private static Acts acts;
	private static MobType unfired;
	private static MobType dog;
	private static MobType risen;
	private static MobType body;
	/** Everybody whose head turns: the three pits and whoever kneels in a structure. Made once for each set of sites. */
	private static CopySites armiesOf;
	private static List<ClayArmy.Kneeling> armies = List.of();
	private static long lastSecond;
	private static long lastDusk = -1;
	/** Which colour the brush is loaded with, and where somebody in the laced armour has been standing since when. */
	private static final Map<UUID, Integer> STROKE = new HashMap<>();
	private static final Map<UUID, Stood> STOOD = new HashMap<>();

	private record Stood(Vec3 at, long since) {
	}

	public Ranks() {
		super(Letter.E, 11, "The Terracotta Army", 0xC8542E);
	}

	@Override
	public String subject() {
		return "one clay figure, a kneeling archer, used as a bookend in D-11, felt on the base";
	}

	@Override
	public String arrival() {
		return "Reading: dry. Clay, fresh paint and a great deal of attention.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:ranks_loess", "cc:ranks_old_soil", "cc:ranks_marl");
	}

	@Override
	public String bossPlace() {
		return "ranks_far_end";
	}

	/** Every pit has one at its far end, and some pits are short. All of them stand at set spots, since most of the country is pit. */
	@Override
	public int bossRooms() {
		return 0;
	}

	@Override
	public int bossSink() {
		return ClayArmy.DEPTH;
	}

	@Override
	public List<Stand> bossStands() {
		Loess l = land;
		if (l == null) {
			return List.of();
		}
		List<Stand> ends = new ArrayList<>();
		for (int[] at : Loess.SHORT) {
			ends.add(new Stand(bossPlace(), l.x + at[0], l.z + at[1], at[2]));
		}
		ends.add(new Stand(bossPlace(), l.x, l.pit.south - ClayArmy.LENGTH - ClayArmy.PASSAGE - Loess.END / 2, 0));
		return ends;
	}

	@Override
	public List<Stand> stands() {
		Loess l = land;
		return l == null ? List.of() : List.of(new Stand("ranks_lookout", l.moundX, l.moundZ, 0));
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Loess(seed);
	}

	@Override
	public BlockPos arrivalHint() {
		Loess l = land;
		return l == null ? null : new BlockPos(l.x, 0, l.z);
	}

	// the land

	/**
	 * The plain. It is level round the pits and goes up in old field terraces and down in gullies with straight sides further out. The mound
	 * stands south east of the doorway: four sides, a step half way up them and a flat top, with cypresses on it in rows.
	 */
	static final class Loess extends Land {
		/** The short pits: where the middle of each keeper's place is from the way in, and how it is turned. */
		static final int[][] SHORT = {{-262, 118, 3}, {24, 262, 2}, {408, 40, 1}};
		/** How long the keeper's place is from its open end to the wall it faces. */
		static final int END = 81;
		static final int MOUND = 125;
		static final int MOUND_TOP = 28;
		static final int MOUND_HIGH = 76;
		/** How far from the pits the clay pans begin, as {@link #away} counts it. */
		private static final double PANS = 0.6;
		private static final int DRY = Integer.MIN_VALUE;
		/** How far a pan with water in it keeps from a structure. */
		private static final int CLEAR = 3;
		/** How high the ground lies round the pan of each cell, or {@link #DRY} where it has none. */
		private final Map<Long, Integer> brims = new ConcurrentHashMap<>();
		/** Whether the pan of each cell has any water in it. */
		private final Map<Long, Boolean> full = new ConcurrentHashMap<>();
		/** Null for a plain with nothing on it. */
		private volatile CopySites sites;
		private final BlockState bed = b("bedrock"), loess = b("cc:ranks_loess"), old = b("cc:ranks_old_soil"), marl = b("cc:ranks_marl"), rammed = b("cc:ranks_rammed"),
			slip = b("cc:ranks_slip"), grass = b("grass_block"), water = b("water"), tuft = b("short_dry_grass"), tall = b("bush"), log = b("dark_oak_log"),
			persimmon = b("acacia_leaves[persistent=true]"), fruit = b("orange_wool"), cypress = b("dark_oak_leaves[persistent=true]"), bark = b("spruce_log"),
			hay = b("hay_block");
		private final ClayArmy.Palette palette = new ClayArmy.Palette(loess, old, rammed, slip, b("cc:ranks_paving"));
		/** Where people step out. */
		final int x;
		final int z;
		final int moundX;
		final int moundZ;
		final ClayArmy.Pit pit;
		final ClayPits.Dug dug;
		final ClayPits.Deep deep;
		private final List<SetPiece> pieces;
		private volatile List<Nook> nooks;

		Loess(long seed) {
			super(seed);
			int[] at = SetPiece.spot(seed, 14, 60, 400);
			x = at[0];
			z = at[1];
			moundX = x + 200;
			moundZ = z + 165;
			pit = new ClayArmy.Pit(seed, x, z, BASE, palette);
			dug = new ClayPits.Dug(seed, x - 132, z + 128, BASE, palette);
			deep = new ClayPits.Deep(seed, x + 272, z - 150, BASE, palette);
			pieces = List.of(ClayArmy.pit(pit), dug.piece(), deep.piece());
			land = this;
		}

		@Override
		public int seaLevel() {
			return 0;
		}

		@Override
		public List<SetPiece> pieces() {
			return pieces;
		}

		/** How far from anything that wants level ground: 0 beside a pit, 1 well away. */
		private double away(int x, int z) {
			double near = Math.hypot(x - this.x, z - this.z) - 60;
			for (SetPiece piece : pieces) {
				near = Math.min(near, piece.outside(x, z));
			}
			for (int[] at : SHORT) {
				near = Math.min(near, Math.hypot(x - this.x - at[0], z - this.z - at[1]) - END * 0.75);
			}
			return Noise.step(40, 300, near);
		}

		/** How much of a gully a column is in, from 0 to 1. */
		private double gully(int x, int z) {
			double bend = 26 * Noise.at(seed ^ 8, x, z, 90);
			return Noise.step(0.80, 0.90, Noise.ridge(seed ^ 7, x + bend, z - bend, 330));
		}

		/** How high the mound stands over the plain here. */
		private double mound(int x, int z) {
			double dx = Math.abs(x - moundX), dz = Math.abs(z - moundZ), far = Math.max(Math.max(dx, dz), 0.76 * (dx + dz));
			if (far >= MOUND) {
				return 0;
			}
			double up = Math.clamp((MOUND - far) / (MOUND - MOUND_TOP), 0, 1);
			// A step half way up, where the beaters stopped for a year.
			return MOUND_HIGH * (up < 0.5 ? up * 1.08 : up < 0.6 ? 0.54 : 0.54 + (up - 0.6) * 1.15);
		}

		@Override
		public void stands(CopySites sites) {
			this.sites = sites;
		}

		/** The clay pan a column is in: how deep it is there and how high the ground round it lies. */
		private record Pan(int deep, int brim, Noise.Cell cell, double wide) {
		}

		/** Null for a column that is in none. They lie where the ground is wet and level, one to a cell. */
		private Pan pan(int x, int z) {
			Noise.Cell cell = Noise.cell(seed ^ 12, x, z, 70);
			double wide = 8 + 9 * cell.roll(3), far = Math.hypot(x - cell.x(), (z - cell.z()) * 1.3);
			if (far >= wide) {
				return null;
			}
			int brim = brims.computeIfAbsent(cell.id(), id -> brim(cell, wide));
			return brim == DRY ? null : new Pan(far < wide - 2 ? 3 : 1, brim, cell, wide);
		}

		/** A structure clears the columns it stands in, and water beside them would be left open on that side. So a pan that comes that far has dried up. */
		private boolean full(Pan pan) {
			CopySites near = sites;
			return near == null || full.computeIfAbsent(pan.cell.id(), id -> {
				double px = pan.cell.x(), pz = pan.cell.z(), reach = pan.wide + CLEAR;
				return near.near((int) px, (int) pz, 130).stream().noneMatch(each -> px + reach > each.x() && px - reach < each.x() + each.width()
					&& pz + reach > each.z() && pz - reach < each.z() + each.depth());
			});
		}

		/** All of a pan goes by the lowest ground round it. If each column went by its own, the water would lie in steps and run off. */
		private int brim(Noise.Cell cell, double wide) {
			if (wet((int) cell.x(), (int) cell.z()) < 0.16) {
				return DRY;
			}
			int low = Integer.MAX_VALUE, high = Integer.MIN_VALUE;
			for (int i = 0; i < 9; i++) {
				double turn = i * Math.PI / 4, out = i < 8 ? wide : 0;
				int x = (int) Math.round(cell.x() + Math.cos(turn) * out), z = (int) Math.round(cell.z() + Math.sin(turn) * out / 1.3);
				double away = away(x, z);
				if (away < PANS || mound(x, z) > 0) {
					return DRY;
				}
				int y = dry(x, z, away);
				low = Math.min(low, y);
				high = Math.max(high, y);
			}
			return high - low > 3 ? DRY : low;
		}

		private double wet(int x, int z) {
			return Noise.at(seed ^ 11, x, z, 420);
		}

		private int own(int x, int z) {
			double away = away(x, z);
			Pan pan = away > PANS ? pan(x, z) : null;
			return pan == null ? dry(x, z, away) : pan.brim - pan.deep;
		}

		/** The ground without the pans in it. */
		private int dry(int x, int z, double away) {
			double y = BASE + 1.3 * Noise.layers(seed ^ 3, x, z, 80, 2);
			if (away > 0) {
				double high = (24 * Noise.layers(seed ^ 5, x, z, 460, 3) + 13) / 6, step = Math.floor(high);
				high = 6 * (step + Noise.step(0.7, 1, high - step));
				y += away * (high - (30 + 16 * Noise.at(seed ^ 6, x, z, 200)) * gully(x, z));
			}
			return (int) Math.round(y + mound(x, z));
		}

		@Override
		public int surface(int x, int z) {
			int y = own(x, z);
			for (SetPiece piece : pieces) {
				y = piece.surface(x, z, y);
			}
			return y;
		}

		@Override
		public int biome(int x, int z) {
			if (mound(x, z) > 1) {
				return 4;
			}
			if (SetPiece.anyCovers(pieces, x, z)) {
				return 1;
			}
			double away = away(x, z);
			return away * gully(x, z) > 0.3 ? 2 : away > 0.45 && wet(x, z) > 0.12 ? 3 : 0;
		}

		/** How far a column is from the middle of the nearest track: from the doorway to the second pit, to the mound and to the deepest pit. */
		private double track(int px, int pz) {
			double dx = px - x, dz = pz - z;
			if (dx < -80 || dx > 210 || dz < -170 || dz > 140) {
				return 99;
			}
			dx += 2.5 * Noise.at(seed ^ 15, px, pz, 30);
			return Math.min(Math.min(segment(dx, dz, 0, 17, -66, 84), segment(dx, dz, 0, 17, 100, 92)), segment(dx, dz, 60, 57, 190, -140));
		}

		private static double segment(double px, double pz, double ax, double az, double bx, double bz) {
			double t = Math.clamp(((px - ax) * (bx - ax) + (pz - az) * (bz - az)) / ((bx - ax) * (bx - ax) + (bz - az) * (bz - az)), 0, 1);
			return Math.hypot(px - ax - t * (bx - ax), pz - az - t * (bz - az));
		}

		@Override
		public void column(Column c) {
			int top = own(c.x, c.z);
			c.set(c.minY, bed);
			int deepest = Math.min(top - 46, BASE - 58);
			c.fill(c.minY + 1, deepest, marl);
			for (int y = deepest + 1; y < top; y++) {
				c.set(y, ClayArmy.soil(seed, c.x, c.z, BASE - y, palette));
			}
			double away = away(c.x, c.z), mound = mound(c.x, c.z), cut = away * gully(c.x, c.z);
			boolean green = mound > 1 || cut < 0.2 && Noise.at(seed ^ 9, c.x, c.z, 46) + 0.5 * Noise.at(seed ^ 10, c.x, c.z, 11) > (away > 0.45 && wet(c.x, c.z) > 0.12 ? -0.45 : 0.05);
			c.set(top, green ? grass : loess);
			double track = track(c.x, c.z);
			if (track < 2.6) {
				c.set(top, track < 1.4 || Noise.unit(Noise.hash(seed, c.x, c.z, 4)) < 0.7 ? rammed : loess);
			}
			Pan pan = away > PANS ? pan(c.x, c.z) : null;
			if (pan != null) {
				c.set(top, slip);
				if (pan.deep == 3) {
					c.set(top - 1, slip);
					if (full(pan)) {
						c.fill(top + 1, top + 2, water);
					}
				}
			}
		}

		@Override
		public void dress(Dresser d) {
			for (int biome : new int[] {0, 3, 4}) {
				d.scatter(biome == 3 ? 5 : 2.4, biome, (px, py, pz) -> tufts(d, px, py, pz));
			}
			d.scatter(0.34, 0, (px, py, pz) -> persimmon(d, px, py, pz));
			d.scatter(0.5, 3, (px, py, pz) -> persimmon(d, px, py, pz));
			if (Math.max(Math.abs(d.x0 + 8 - moundX), Math.abs(d.z0 + 8 - moundZ)) < MOUND + 8) {
				d.scatter(300, 4, (px, py, pz) -> {
					// In rows, nine apart, as somebody planted them. Enough tries for two in three, and the rest have died since.
					if (Math.floorMod(px - moundX, 9) == 4 && Math.floorMod(pz - moundZ, 9) == 4 && d.get(px, py - 1, pz).is(grass.getBlock()) && track(px, pz) > 5) {
						int high = d.range(9, 14);
						d.blob(px, py + high * 0.5 + 1, pz, 1.6, high * 0.5 + 0.5, 1.6, 0.12, true, cypress);
						d.post(px, py - 1, pz, high - 1, bark);
					}
				});
			}
			d.scatter(0.05, 0, (px, py, pz) -> {
				if (d.get(px, py - 1, pz).is(grass.getBlock())) {
					d.blob(px, py, pz, 1.6, 1.5, 1.6, 0.1, true, hay);
				}
			});
			d.scatter(1.6, 3, (px, py, pz) -> {
				if (d.get(px, py - 1, pz).is(slip.getBlock()) || d.get(px, py - 1, pz).is(grass.getBlock()) && d.random.nextInt(4) == 0) {
					d.post(px, py, pz, d.range(1, 3), b("bamboo[leaves=small]"));
				}
			});
		}

		private void tufts(Dresser d, int px, int py, int pz) {
			for (int i = 0; i < 7; i++) {
				int tx = px + d.range(-5, 5), tz = pz + d.range(-5, 5);
				if (!d.reaches(tx, tz)) {
					continue;
				}
				int ty = d.top(tx, tz) + 1;
				if (d.get(tx, ty - 1, tz).is(grass.getBlock())) {
					d.soft(tx, ty, tz, d.random.nextInt(9) == 0 ? tall : tuft);
				}
			}
		}

		/** A low crooked tree with its fruit still on it. */
		private void persimmon(Dresser d, int px, int py, int pz) {
			if (!d.get(px, py - 1, pz).is(grass.getBlock()) || track(px, pz) < 6) {
				return;
			}
			int trunk = d.range(3, 5);
			d.tree(px, py, pz, trunk, d.range(2.3, 3.2), log, persimmon);
			for (int i = 0; i < 9; i++) {
				int fx = px + d.range(-3, 3), fy = py + trunk + d.range(-2, 1), fz = pz + d.range(-3, 3);
				if (d.reaches(fx, fz) && d.get(fx, fy, fz).is(persimmon.getBlock())) {
					d.set(fx, fy, fz, fruit);
				}
			}
		}
	}

	// once a second

	/** Everything the copy does by itself, once a second for each person in it. With nobody there, none of it happens. */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		Loess l = land;
		if (l == null) {
			return;
		}
		Heads heads = heads(level, l);
		long now = level.getGameTime();
		if (now - lastSecond >= 20 || now < lastSecond) {
			lastSecond = now;
			FarBookend.idols(level, armiesOf);
			dusk(level, heads, l);
		}
		nooks(player, level, l);
		hotWind(player, level, l);
		evening(player, level, l);
		if (level.getBlockState(player.blockPosition()).is(Blocks.CARPET.green())) {
			// Felt is quicker to walk on than stone, and there is a run of it along the top of one wall.
			Acts.effect(player, MobEffects.SPEED, 2, 1);
		}
		int roll = level.getRandom().nextInt(1500);
		if (roll < 2) {
			heads.lean(player, 5, 14);
		} else if (roll < 5) {
			slide(player, level);
		}
	}

	/** The heads of the four armies, kept going a while longer. */
	private Heads heads(ServerLevel level, Loess l) {
		CopySites sites = CopyWorlds.sites(this);
		if (armiesOf != sites) {
			armiesOf = sites;
			armies = List.of(l.pit, l.dug, l.deep, new SiteHeads(sites));
		}
		return Heads.wake(level, armies);
	}

	/** The heads turn after whoever only looks on as well. */
	@Override
	public void beheld(ServerPlayer player, ServerLevel level) {
		if (land != null) {
			heads(level, land);
			FarBookend.idols(level, armiesOf);
		}
	}

	/** At dusk every head turns to the far end of the pit at once, holds and turns back. */
	private static void dusk(ServerLevel level, Heads heads, Loess l) {
		long time = level.getOverworldClockTime(), day = Math.floorDiv(time, 24000L), hour = Math.floorMod(time, 24000L);
		if (hour < 12600 || hour > 12900 || day == lastDusk) {
			return;
		}
		lastDusk = day;
		heads.lookAt(new Vec3(l.x + 0.5, BASE + 4, l.pit.south - ClayArmy.LENGTH - 60), 150);
		for (ServerPlayer player : level.players()) {
			Acts.sound(level, player.position().add(0, 0, -8), "block.grindstone.use", 1.8, 0.5);
			Tasks.later(152, () -> {
				if (player.level() == level) {
					Acts.sound(level, player.position().add(0, 0, -8), "block.grindstone.use", 1.8, 0.55);
				}
			});
		}
	}

	/** Gold dust in the corridors while the sun is low, all of it going the same way. */
	private static void evening(ServerPlayer player, ServerLevel level, Loess l) {
		long hour = Math.floorMod(level.getOverworldClockTime(), 24000L);
		if (hour < 11200 || hour > 13000 || player.getY() > BASE + 6 || l.pit.u(player.getBlockZ()) < 0) {
			return;
		}
		Vec3 here = player.position();
		for (int i = 0; i < 9; i++) {
			level.sendParticles(player, new DustParticleOptions(i % 3 == 0 ? 0xFFE08A : 0xF2B04A, 0.8f), false, true, here.x + level.getRandom().nextInt(41) - 20,
				here.y + 1 + level.getRandom().nextInt(8), here.z + level.getRandom().nextInt(41) - 20, 1, 0.1, 0.1, 0.8, 0.0);
		}
	}

	/** A square of felt slides out from under somebody and goes off across the ground on its own. */
	private static void slide(ServerPlayer player, ServerLevel level) {
		List<BlockPos> near = new ArrayList<>();
		for (ClayArmy.Kneeling army : armies) {
			army.heads(player.getBlockX(), player.getBlockZ(), 18, head -> {
				BlockPos foot = head.below(Archers.HEAD_LAYER);
				if (head.closerToCenterThan(player.position(), 18) && !head.closerToCenterThan(player.position(), 6) && Archers.isLegs(level.getBlockState(foot.above()))) {
					near.add(foot);
				}
			});
		}
		if (near.isEmpty()) {
			return;
		}
		BlockPos foot = near.get(level.getRandom().nextInt(near.size()));
		int step = level.getRandom().nextBoolean() ? 1 : -1;
		Scene scene = Scene.at(level, Vec3.atBottomCenterOf(foot)).budget(SceneVfx.Kind.COSMETIC, 1).javaOnly();
		var cloth = scene.add(Displays.block(Blk.of("green_wool"), Xf.at(0, 0.08, 0).scale(4.9f, 0.03f, 4.9f).pivot(0.5f, 0.5f, 0.5f)));
		// Four figures along, where it goes in under somebody else.
		scene.at(2, () -> scene.tween(cloth, Xf.at(0, 0.08, step * 4 * ClayArmy.STEP).scale(4.9f, 0.03f, 4.9f).pivot(0.5f, 0.5f, 0.5f), 150));
		scene.every(20, () -> Acts.sound(level, Vec3.atCenterOf(foot).add(0, 0, step * scene.age() / 5.0), "block.wool.step", 0.7, 0.6));
		scene.lifetime(156).start();
	}

	/** Hot air comes up out of the hole in the deepest pit, with sand in it that is from nowhere here. */
	private static void hotWind(ServerPlayer player, ServerLevel level, Loess l) {
		BlockPos hole = l.deep.hole();
		if (!hole.closerToCenterThan(player.position(), 40)) {
			return;
		}
		Vec3 middle = Vec3.atCenterOf(hole);
		for (int i = 0; i < 16; i++) {
			int dx = level.getRandom().nextInt(27) - 13, dz = level.getRandom().nextInt(27) - 13;
			if (ClayPits.level(dx, dz)) {
				level.sendParticles(player, ParticleTypes.WHITE_ASH, false, true, middle.x + dx, middle.y + 2.4, middle.z + dz - 10, 6, 0.3, 0.6, 0.3, 0.02);
				level.sendParticles(player, new DustParticleOptions(0xF6EED8, 1.2f), false, true, middle.x + dx, middle.y + 2.8, middle.z + dz - 10, 2, 0.2, 0.9, 0.2, 0.0);
			}
		}
		if (Acts.every(player, "ranks_wind", 4)) {
			Acts.sound(level, middle, "entity.breeze.idle_ground", 1.2, 0.5);
		}
	}

	// what was left lying about

	/** A corner where the people sent here left something: the ground it covers, what is in its boxes and what is in its book. */
	private record Nook(BlockPos low, int wide, int high, int deep, String loot, String title, List<String> pages) {
	}

	private static List<Nook> nooks(Loess l) {
		if (l.nooks == null) {
			List<Nook> made = new ArrayList<>();
			made.add(new Nook(l.pit.at(ClayArmy.SUBJECT - 3, ClayArmy.MIDDLE - 5, 1), 11, 2, 3, "ranks_subject", "The First One", List.of(
				"This is the one. It is as long as a hand and it was holding up nine books in D-11.",
				"Bookends come in pairs. We asked. Nobody could say where the other half had got to.",
				"The copying made the rest. They are all this one. The ribbon is tied the same way on every one of them, and it is tied badly.",
				"Stand here and turn round. That is what they are looking at.")));
			made.add(new Nook(l.dug.post(), 26, 12, 18, "ranks_post", "Beam Log", List.of(
				"DAY 1. Rain. The red is running. We start on a roof.",
				"DAY 4. First bay roofed. Nobody can say which of us noticed first that they had turned round.",
				"DAY 9. They watch us work and do nothing else. Cook finds it restful.",
				"DAY 22. They do not all turn. One in two or three hundred looks straight ahead whatever you do. Tapped one. He is hollow, and there was something in him.",
				"DAY 23. Tapped the one beside him by mistake. Do not do that.",
				"DAY 26. Rain on the beds. We have roofed every pit in the country and nobody thought of us. Sent for umbrellas.",
				"DAY 31. Last beam is in. It still rains on the ones nobody has dug up.")));
			for (ClayArmy.Prop prop : l.pit.props()) {
				BlockPos low = l.pit.at(prop.u(), prop.v(), 1);
				List<String> pages = switch (prop.spec()) {
					case ClayArmy.HEADS -> List.of("HEADS, SPARE. Five. They came off when a roof did. We have put them on the bench so that they can see.",
						"Moved the bench to face the wall. In the morning they were facing the door. The bench was facing the wall.");
					case ClayArmy.PAINT -> List.of("Do not touch up the paint. It is not old. It is not going to be old.",
						"RED is still wet on this one. It was wet when we came.");
					case ClayArmy.BEAMS -> List.of("BEAMS LAID 4112. BEAMS LEFT OVER 40. We have been over the drawing twice. There is nowhere for them to go.");
					default -> List.of("ROTA. Monday soup. Tuesday soup. Nobody can eat with them looking.",
						"Turned the table round so we had our backs to them. That was worse.");
				};
				made.add(new Nook(low, ClayArmy.PROP_WIDE, 8, ClayArmy.PROP_DEEP, "ranks_lane", prop.spec().equals(ClayArmy.MESS) ? "Rota" : "A Note", pages));
			}
			l.nooks = List.copyOf(made);
		}
		return l.nooks;
	}

	/** Puts the book on the stand and fills the boxes the first time somebody comes near. A changed block under the floor remembers it. */
	private static void nooks(ServerPlayer player, ServerLevel level, Loess l) {
		for (Nook nook : nooks(l)) {
			BlockPos end = nook.low.offset(nook.wide - 1, nook.high - 1, nook.deep - 1), sign = nook.low.below(3);
			if (Math.abs(player.getX() - nook.low.getX() - nook.wide / 2.0) > 28 || Math.abs(player.getZ() - nook.low.getZ() - nook.deep / 2.0) > 28 || !level.hasChunksAt(nook.low, end)
				|| level.getBlockState(sign).is(Blocks.PACKED_MUD)) {
				continue;
			}
			level.setBlock(sign, Blocks.PACKED_MUD.defaultBlockState(), Block.UPDATE_CLIENTS);
			for (BlockPos at : BlockPos.betweenClosed(nook.low, end)) {
				BlockState state = level.getBlockState(at);
				if (state.is(Blocks.LECTERN) && level.getBlockEntity(at) instanceof LecternBlockEntity block) {
					block.setBook(book(nook.title, nook.pages));
					level.setBlock(at.immutable(), state.setValue(LecternBlock.HAS_BOOK, true), Block.UPDATE_ALL);
				} else if ((state.is(Blocks.BARREL) || state.is(Blocks.CHEST)) && level.getBlockEntity(at) instanceof Container box && box.isEmpty()) {
					SiteLoot.fill(box, nook.loot, nook.loot, level.getRandom());
				}
			}
		}
	}

	private static ItemStack book(String title, List<String> pages) {
		ItemStack stack = new ItemStack(Items.WRITTEN_BOOK);
		List<Filterable<Component>> text = pages.stream().map(page -> Filterable.passThrough((Component) Component.literal(page))).toList();
		stack.set(DataComponents.WRITTEN_BOOK_CONTENT, new WrittenBookContent(Filterable.passThrough(title), "unsigned", 0, text, true));
		return stack;
	}

	// breaking one

	/** The small one and the far one stay where they are. */
	private static boolean mayBreak(ServerPlayer player, ServerLevel level, BlockPos pos, BlockState state) {
		if (Archers.isBookend(state)) {
			Txt.actionBar(player, "&7You pick it up, look at it and put it back. Something might fall over.");
			return false;
		}
		if (Archers.is(state) && FarBookend.isBody(CopyWorlds.sites(Copies.of(level)), pos)) {
			Txt.actionBar(player, "&7It does not even look round.");
			return false;
		}
		return true;
	}

	/**
	 * A figure goes to pieces whole, whichever part of him is hit. One that never turned has something in him. Any other was looking at
	 * whoever did it, and so was everybody beside him, and they get up.
	 */
	private static void broken(ServerPlayer player, ServerLevel level, BlockPos pos, BlockState state) {
		BlockPos foot = Archers.foot(level, pos, state);
		if (foot == null) {
			return;
		}
		boolean still = armies.stream().anyMatch(army -> army.stillAt(foot.getX(), foot.getZ()));
		take(level, foot, true);
		Acts.sound(level, Vec3.atCenterOf(foot.above(2)), "block.decorated_pot.shatter", 1.6, 0.7);
		if (still) {
			SimpleContainer inside = new SimpleContainer(27);
			SiteLoot.fill(inside, "ranks_hollow", "ranks_hollow", level.getRandom());
			for (int i = 0; i < inside.getContainerSize(); i++) {
				if (!inside.getItem(i).isEmpty()) {
					level.addFreshEntity(new ItemEntity(level, foot.getX() + 0.5, foot.getY() + 1.2, foot.getZ() + 0.5, inside.getItem(i).copy()));
				}
			}
			Acts.sound(level, Vec3.atCenterOf(foot), "block.vault.open_shutter", 1.4, 0.8);
			Txt.actionBar(player, "&6Hollow. Somebody put this in him and closed him up again.");
			return;
		}
		List<BlockPos> beside = new ArrayList<>();
		for (ClayArmy.Kneeling army : armies) {
			army.heads(foot.getX(), foot.getZ(), 12, head -> {
				BlockPos other = head.below(Archers.HEAD_LAYER);
				if (Math.abs(other.getY() - foot.getY()) < 4 && Archers.isLegs(level.getBlockState(other.above())) && Archers.isHead(level.getBlockState(head)) && !army.stillAt(head.getX(), head.getZ())
					&& level.getBlockState(other.offset(2, 1, 0)).isAir() | level.getBlockState(other.offset(-2, 1, 0)).isAir()) {
					beside.add(other);
				}
			});
		}
		beside.sort(java.util.Comparator.comparingDouble(other -> other.distSqr(foot)));
		int up = level.getEntitiesOfClass(net.minecraft.world.entity.Mob.class, new AABB(foot).inflate(32), mob -> Mobs.isTyped(mob) && mob.getBbHeight() > 5).size();
		List<BlockPos> rising = beside.subList(0, Math.min(Math.max(0, 6 - up), Math.min(beside.size(), 3 + level.getRandom().nextInt(2))));
		if (rising.isEmpty()) {
			return;
		}
		Notice.raise(player, 0.5);
		Txt.actionBar(player, "&cHe was not hollow. The ones beside him get up.");
		Acts.sound(level, Vec3.atCenterOf(foot), "block.grindstone.use", 2, 0.5);
		for (int i = 0; i < rising.size(); i++) {
			BlockPos other = rising.get(i);
			Tasks.later(12 + i * 7, () -> rise(level, other, player));
		}
	}

	/** Takes a figure away block by block, with the dust of whatever colour each part was painted. */
	private static void take(ServerLevel level, BlockPos foot, boolean broken) {
		int quarter = Archers.quarter(level, foot);
		for (int layer = 0; layer < Archers.HEIGHT; layer++) {
			for (int dx = -1; dx <= 1; dx++) {
				for (int dz = -1; dz <= 1; dz++) {
					BlockPos at = foot.offset(dx, layer, dz);
					BlockState now = level.getBlockState(at);
					if (Archers.cell(dx, layer, dz, quarter) != null && (Archers.is(now) || layer == 0 && now.isAir() && level.getBlockState(at.below()).canOcclude())) {
						level.setBlock(at, layer == 0 ? Blocks.CARPET.green().defaultBlockState() : Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
					}
				}
			}
			level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Archers.clay(layer)), foot.getX() + 0.5, foot.getY() + layer + 0.5, foot.getZ() + 0.5, broken ? 40 : 10, 0.7, 0.3, 0.7, 0.05);
		}
	}

	private static void rise(ServerLevel level, BlockPos foot, ServerPlayer player) {
		if (!Archers.isLegs(level.getBlockState(foot.above()))) {
			return;
		}
		take(level, foot, false);
		var mob = Mobs.spawn(risen, level, Vec3.atBottomCenterOf(foot).add(0, 0.1, 0));
		if (!player.isCreative() && !player.isSpectator()) {
			mob.setTarget(player);
		}
		Acts.sound(level, Vec3.atCenterOf(foot), "block.grindstone.use", 1.6, 0.6);
		Acts.sound(level, Vec3.atCenterOf(foot), "block.decorated_pot.step", 2, 0.5);
	}

	// content

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		Archers.register();
		if (!hooked) {
			hooked = true;
			Heads.hook();
			PlayerBlockBreakEvents.BEFORE.register((world, player, pos, state, entity) -> !(world instanceof ServerLevel level) || !(player instanceof ServerPlayer who)
				|| !(Copies.of(level) instanceof Ranks) || mayBreak(who, level, pos, state));
			PlayerBlockBreakEvents.AFTER.register((world, player, pos, state, entity) -> {
				if (world instanceof ServerLevel level && player instanceof ServerPlayer who && Archers.is(state) && Copies.of(level) instanceof Ranks) {
					broken(who, level, pos, state);
				}
			});
		}
		kit.block("ranks_loess", "Loess", 0.7, 0, "Yellow earth the wind brought. It has never had anything in it but what was put there.");
		kit.block("ranks_old_soil", "Old Soil", 0.8, 0, "The red band between two winds. Somebody's field, once, for a very long time.");
		kit.block("ranks_marl", "Marl", 2.2, 0, "What loess turns into when it has been sat on for long enough.");
		kit.block("ranks_rammed", "Rammed Earth", 1.6, 0, "Earth beaten down a hand at a time until it stopped being earth. The marks of the rammer are still in it.");
		kit.block("ranks_slip", "Slip", 0.6, 0, "Wet grey clay, smoothed over with the flat of a hand. It takes a fingerprint and gives it back.");
		kit.block("ranks_paving", "Pit Paving", 1.8, 0, "Bricks laid flat, two along and two across. Nobody was ever meant to see them.");
		kit.ore("ranks_loessite", "Loessite", 0, -10, 70, 0, Items.RAW_COPPER, "Yellow stone in a round lump, like an egg. There is a smaller one inside it, and you can hear it.");
		kit.ore("ranks_rankstone", "Rankstone", 1, -40, 60, 0, Items.RAW_IRON, "It breaks into upright pieces of one height. They fall over in order.");
		kit.ore("ranks_feltsilver", "Feltsilver", 2, -64, 40, 0, Items.RAW_IRON, "Silver with a nap on it. Drop some on stone and wait for the noise. There is no noise.");
		kit.ore("ranks_glazecopper", "Glazecopper", 3, -64, 20, 2, Items.RAW_COPPER, "Copper that has been through a kiln by itself. Green where it ran and red where it pooled.");
		kit.part("ranks_trigger", "Bronze Trigger", Items.COPPER_INGOT, "The part of a bow that lets go. It fits in the hand of every figure here, and nobody has the rest of it.");

		armour(kit, act);
		weapons(kit, act);

		kit.tool(ItemKind.PICKAXE, "ranks_trench_pick", "Trench Pick", "A pick with one point and a chisel behind it, for earth that has set. The handle has been worn into the shape of a hand that is not yours.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "ranks_beam_adze", "Beam Adze", "The blade goes across and not along. It has squared four thousand beams and somebody has cut a notch for each.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "ranks_long_trowel", "Long Trowel", "A pointing trowel on a spade's handle. You can dig a trench with it or clean an ear.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "ranks_millet_hoe", "Millet Hoe", "A wide iron blade for a field of millet. The field was on top of all this the whole time.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "ranks_plumb_rod", "Plumb Rod", "A string with a lead weight on the end of it, for finding out which way is down. It also catches fish.", null, INTELLIGENCE, 20);

		kit.charm("ranks_small_archer", "Small Archer", Items.BRICK, "One the size of a thumb. Put him down any way you like. He is looking at somebody.",
			"The nearest enemy within 24 blocks glows, seen or not. While one does you have 45 more Crit Damage.", player -> {
				LivingEntity near = Gear.nearestEnemy(player, player.position(), 24);
				if (near != null) {
					Acts.effect(near, MobEffects.GLOWING, 1.5, 0);
					act.buff(player, "ranks_small_archer", 1.5, CRIT_DAMAGE, 45);
				}
			}, CRIT_CHANCE, 5, STRENGTH, 15);
		kit.charm("ranks_red_cord", "Red Cord", Items.STRING, "The cord the plates are laced with. The knot in it is tied badly. It has not come undone.",
			"While you are below half of your health you have 110 more Defense.", player -> {
				if (player.getHealth() < player.getMaxHealth() / 2) {
					act.buff(player, "ranks_red_cord", 1.5, DEFENSE, 110);
				}
			}, HEALTH, 40, DEFENSE, 12);
		kit.food("ranks_clay_chicken", "Clay Chicken", Items.COOKED_CHICKEN, "A chicken baked in a lump of clay. You break the clay off with a hammer. It is not a figure, and somebody has checked.", "Eat",
			"Heals 28% of your health and gives 70 more Defense for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.28);
				act.buff(player, "ranks_clay_chicken", 30, DEFENSE, 70);
			}, "minecraft:chicken", 2);
		kit.food("ranks_millet_cake", "Millet Cake", Items.COOKIE, "Flat, yellow and dry. Two of them have kept a man on a scaffold since breakfast.", "Eat",
			"Heals 10% of your health and gives 40 more Strength and 10 more Speed for 40 seconds.", 25, player -> {
				Acts.heal(player, 0.10);
				act.buff(player, "ranks_millet_cake", 40, STRENGTH, 40, SPEED, 10);
			}, "minecraft:wheat", 3);
		kit.odd("ranks_felt_square", "Square of Felt", Items.CARPET.pick(net.minecraft.world.item.DyeColor.GREEN), "It was under one of them. He is still there. It is not clear how you came to have it.",
			Kit.click("Slide", 30, 9, "The felt goes under your feet and off the way you are looking, with you on it, for two and a half seconds. Sneak to step off.", player -> glide(player)));

		creatures(kit);
		sites(kit);
	}

	private static void armour(Kit kit, Acts act) {
		kit.armour("ranks_laced", "Laced Clay", new String[] {"Topknot Cap", "Laced Coat", "Laced Skirt", "Felt Soles"}, 0xB4402C, 1.0,
				"Small plates of painted clay laced together with red cord, row over row. They are still wet to look at. A flat slab runs down the back, straight and smooth, the back of a bookend. Under each boot is a square of green felt.",
				HEALTH, 40, DEFENSE, 20)
			.two("Laced. +50 Defense and +15 Strength.", DEFENSE, 50, STRENGTH, 15)
			.four("Bookend. Stand still for a second and a half and until you move you have 140 more Defense and mend 2% of your health every three seconds. The felt keeps you quiet: whatever is after you from more than ten blocks away loses you.", HEALTH, 60)
			.always(player -> {
				Vec3 at = player.position();
				long now = player.level().getGameTime();
				Stood stood = STOOD.get(player.getUUID());
				if (stood == null || stood.at.distanceToSqr(at) > 0.01 || now < stood.since) {
					STOOD.put(player.getUUID(), new Stood(at, now));
				} else if (now - stood.since >= 30) {
					act.buff(player, "ranks_laced_still", 1.5, DEFENSE, 140);
					if (Acts.every(player, "ranks_laced_mend", 3)) {
						Acts.heal(player, 0.02);
					}
				}
				if (Acts.every(player, "ranks_felt_soles", 2)) {
					for (Mob mob : player.level().getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(32), each -> each.getTarget() == player && each.distanceToSqr(player) > 100)) {
						if (com.civilcraft.mobs.boss.BossFight.of(mob) == null) {
							mob.setTarget(null);
							mob.getNavigation().stop();
						}
					}
				}
			})
			.on(1, Kit.onHurt("Leans Back", 12, "With the whole set worn, a hit makes the slab push back. Everything within five blocks is thrown away from you and cut for 150.", (player, attacker) -> {
				if (Gear.setForm(player, "ranks_laced") <= 0) {
					return;
				}
				Vec3 at = player.position();
				Gear.nearby(player.level(), at, 5, Gear.enemies(player)).forEach(each -> act.strike(player, each, 150));
				Acts.pull(player, at, 6, -1.1);
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 4, new DustParticleOptions(0xC8542E, 1.4f), 34);
				Acts.sound(player, "block.decorated_pot.shatter", 1.2, 0.6);
			})).winged().make();
	}

	private static void weapons(Kit kit, Acts act) {
		kit.gear("ranks_unheld_bow", "The Bow Nobody Holds", ItemKind.BOW, true, "Every figure here has his hands ready for it. It fits. Several thousand heads turn when you string it.",
			List.of(Kit.swing("Whole Rank", 55, 8, "The rank behind you lets go. Five arrows come down in a row across where you look, within 30 blocks. Each hits everything within two and a half blocks for 240.", player -> {
				ServerLevel level = player.level();
				Vec3 at = Acts.aim(player, 30), way = player.getLookAngle().multiply(1, 0, 1);
				way = way.lengthSqr() < 1.0E-4 ? new Vec3(0, 0, 1) : way.normalize();
				Vec3 side = new Vec3(-way.z, 0, way.x);
				for (int i = -2; i <= 2; i++) {
					Vec3 spot = at.add(side.scale(i * 3.6));
					act.blast(player, spot, 0xC8542E, 2.5, 16 + Math.abs(i) * 3, 240, hits -> { });
					Tasks.later(10 + Math.abs(i) * 3, () -> Sfx.line(level, spot.add(side.scale(0.5)).add(0, 12, 0), spot, ParticleTypes.CRIT, 0.7));
				}
				Acts.sound(player, "entity.arrow.shoot", 1.6, 0.5);
			})), DAMAGE, 205, STRENGTH, 90, CRIT_CHANCE, 20, CRIT_DAMAGE, 70);
		kit.gear("ranks_straight_sword", "Straight Sword", ItemKind.SWORD, false, "Bronze, longer than it ought to be and straight as a rule. It came out of the ground sharp. Nobody has asked it why.",
			List.of(Kit.click("Fall In", 55, 9, "A cut fourteen blocks long. Everything it crosses is cut for 260 and pulled into line in front of you.", player -> {
				Vec3 from = player.position(), look = player.getLookAngle().multiply(1, 0, 1), way = look.lengthSqr() < 1.0E-4 ? new Vec3(0, 0, 1) : look.normalize();
				act.lance(player, 0xE0A048, 14, 4, 260).forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Vec3 line = from.add(way.scale(each.position().subtract(from).dot(way))).subtract(each.position()).multiply(1, 0, 1);
						each.setDeltaMovement(line.scale(0.42).add(0, 0.18, 0));
						each.needsSync = true;
					}
				});
				Acts.sound(player, "item.trident.throw", 1.2, 0.7);
			})), DAMAGE, 200, STRENGTH, 85, CRIT_DAMAGE, 45, SPEED, 6);
		kit.gear("ranks_dagger_axe", "Dagger Axe", ItemKind.SPEAR, false, "A blade set across the end of a pole, for reaching round whatever somebody is hiding behind.",
			List.of(Kit.click("Reach Round", 50, 8, "Hooks everything in front of you within seven blocks, cuts it for 1.8 times your hit and drags it to your feet.", player -> {
				Vec3 to = player.position();
				Acts.sweep(player, 0xC98A3A, 7, 70, 1.8, 0).forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Vec3 way = to.subtract(each.position()).multiply(1, 0, 1);
						each.setDeltaMovement(way.scale(0.34).add(0, 0.24, 0));
						each.needsSync = true;
					}
				});
				Acts.sound(player, "block.chain.hit", 1.2, 0.8);
			})), DAMAGE, 195, STRENGTH, 90, CRIT_CHANCE, 15, DEFENSE, 15);
		kit.gear("ranks_rammer", "Rammer", ItemKind.MACE, false, "A post with two handles, for turning earth into rammed earth. Eighty strokes to a hand's depth. The walls here are ten hands high and three thousand long.",
			List.of(Kit.click("Three of Eighty", 70, 11, "Three strokes on the ground in front of you, half a second apart. Each hits everything within three and a half blocks for 190, and the last throws it up.", player -> {
				Vec3 at = Acts.aim(player, 5);
				BlockState earth = Blk.of("cc:ranks_rammed");
				for (int i = 0; i < 3; i++) {
					boolean last = i == 2;
					act.eruption(player, at, 0xC9A05A, 3.5, 6 + i * 10, 190, earth, hits -> {
						Acts.sound(player.level(), at, "block.mud_bricks.break", 1.6, last ? 0.5 : 0.7);
						if (last) {
							hits.stream().filter(each -> !Gear.resistsControl(each)).forEach(each -> {
								each.setDeltaMovement(each.getDeltaMovement().add(0, 0.8, 0));
								each.needsSync = true;
							});
						}
					});
				}
			})), DAMAGE, 210, STRENGTH, 90, DEFENSE, 25);
		kit.gear("ranks_brush", "Painter's Brush", ItemKind.STAFF, false, "A brush as long as you are. It has four colours in it and they come out in the same order every time.",
			List.of(Kit.click("Next Colour", 45, 5, "Each stroke is the next colour, four blocks wide where you look, within 20. Red hits for 340. Green hits for 180 and mends 6% of your health. Purple hits for 180 and slows for four seconds. Black hits for 240 and weakens for five.",
				player -> stroke(player, act))), DAMAGE, 84, INTELLIGENCE, 224);
	}

	private static void stroke(ServerPlayer player, Acts act) {
		int turn = Math.floorMod(STROKE.merge(player.getUUID(), 1, Integer::sum) - 1, 4), colour = new int[] {0xC03A2C, 0x2E8A6A, 0x6A3C9C, 0x3A3842}[turn];
		Vec3 at = Acts.aim(player, 20);
		act.blast(player, at, colour, 4, 10, new double[] {340, 180, 180, 240}[turn], hits -> {
			if (turn == 1) {
				Acts.heal(player, 0.06);
			}
			hits.forEach(each -> {
				if (turn == 2 && !Gear.resistsControl(each)) {
					Gear.slow(each, 50, 80);
				} else if (turn == 3) {
					Acts.effect(each, MobEffects.WEAKNESS, 5, 0);
				}
			});
			Sfx.circle(player.level(), at.add(0, 0.2, 0), 3.4, new DustParticleOptions(colour, 2.2f), 40);
			Sfx.circle(player.level(), at.add(0, 0.3, 0), 1.8, new DustParticleOptions(colour, 2.2f), 20);
		});
		Sfx.line(player.level(), player.getEyePosition().add(player.getLookAngle()), at, new DustParticleOptions(colour, 1.6f), 0.5);
		Acts.sound(player, "item.brush.brushing.generic", 1.6, 0.8);
	}

	private static void glide(ServerPlayer player) {
		Vec3 look = player.getLookAngle().multiply(1, 0, 1), way = (look.lengthSqr() < 1.0E-4 ? new Vec3(0, 0, 1) : look.normalize()).scale(0.92);
		Scene cloth = Scene.on(player).budget(SceneVfx.Kind.COSMETIC, 1);
		cloth.add(Displays.block(Blk.of("green_carpet"), Xf.at(0, 0.03, 0).scale(1.9f, 1, 1.9f).pivot(0.5f, 0, 0.5f)));
		cloth.lifetime(54).start();
		boolean[] off = {false};
		for (int i = 0; i < 50; i += 2) {
			Tasks.later(1 + i, () -> {
				off[0] |= !player.isAlive() || player.isShiftKeyDown() || player.hasDisconnected();
				if (off[0]) {
					cloth.stop();
					return;
				}
				player.setDeltaMovement(way.x, player.onGround() ? 0.0 : player.getDeltaMovement().y, way.z);
				player.connection.send(new ClientboundSetEntityMotionPacket(player));
			});
		}
		Acts.sound(player, "block.wool.step", 1.4, 0.6);
	}

	private void creatures(Kit kit) {
		unfired = kit.creature(MobType.define("ranks_unfired", EntityTypes.ZOMBIE).name("Unfired").hp(28).speed(0.8).every(110, mob -> {
			// It throws a handful of itself. The grey ring is where it lands. Step out of it, or your feet stick.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 400) {
				Vec3 at = player.position();
				ServerLevel level = (ServerLevel) mob.level();
				Telegraph.circle(level, at, 2.4, 28, 0xA6A39A).onFire(() -> {
					level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blk.of("cc:ranks_slip")), at.x, at.y + 0.3, at.z, 30, 1, 0.2, 1, 0.1);
					Acts.sound(level, at, "block.mud.place", 1.4, 0.7);
					if (player.isAlive() && player.level() == level && player.position().distanceTo(at) <= 2.4) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.05).knockback(0));
						Acts.effect(player, MobEffects.SLOWNESS, 3, 2);
					}
				});
				Acts.sound(mob, "block.mud.break", 1.2, 0.7);
			}
		}), Look.suit("ranks_unfired").withHead());
		dog = kit.creature(MobType.define("ranks_kiln_dog", EntityTypes.WOLF).name("Kiln Dog").hp(20).speed(1.1).hunts().every(90, mob -> {
			// It was fired with the draught open and it still has the heat in it. The line is the way it runs. Get off it.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 9 && player.distanceToSqr(mob) < 256) {
				Vec3 from = mob.position(), to = from.add(player.position().subtract(from).normalize().scale(10));
				ServerLevel level = (ServerLevel) mob.level();
				Telegraph.line(level, from, to, 1.8, 24, 0xE8743C).onFire(() -> {
					if (!mob.isAlive()) {
						return;
					}
					Vec3 way = to.subtract(mob.position()).multiply(1, 0, 1);
					mob.setDeltaMovement(way.normalize().scale(1.5).add(0, 0.15, 0));
					Sfx.line(level, from.add(0, 0.4, 0), to.add(0, 0.4, 0), ParticleTypes.SMALL_FLAME, 0.7);
					if (player.isAlive() && player.level() == level && near(from, to, player.position()) <= 1.4) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.06).knockback(0.7));
						player.setRemainingFireTicks(Math.max(player.getRemainingFireTicks(), 40));
					}
				});
				Acts.sound(mob, "block.fire.ambient", 1.2, 1.4);
			}
		}), Look.wolf("ranks_kiln_dog"));
		risen = kit.creature(MobType.define("ranks_risen", EntityTypes.ZOMBIE).name("Standing Archer").hp(44).speed(0.75).scale(3.0).every(80, mob -> {
			// He draws a bow he has not got. The line is where the arrow would be. It is there all the same.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 900) {
				Vec3 from = mob.position(), to = from.add(player.position().subtract(from).normalize().scale(Math.min(30, player.distanceTo(mob) + 6)));
				ServerLevel level = (ServerLevel) mob.level();
				Telegraph.line(level, from, to, 1.6, 30, 0xEADFC4).onFire(() -> {
					if (!mob.isAlive()) {
						return;
					}
					Sfx.line(level, from.add(0, 4, 0), to.add(0, 0.6, 0), ParticleTypes.CRIT, 0.6);
					Acts.sound(level, from, "entity.arrow.shoot", 1.6, 0.5);
					if (player.isAlive() && player.level() == level && near(from, to, player.position()) <= 1.3) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.08).knockback(0.6));
					}
				});
				mob.swingForAttack(InteractionHand.MAIN_HAND);
				Acts.sound(mob, "item.crossbow.loading_middle", 1.4, 0.5);
			}
		}), Look.suit("ranks_risen").withHead());
		MobType mender = kit.creature(MobType.define("ranks_mender", EntityTypes.VINDICATOR).name("The Mender").hp(48).speed(1.0).scale(1.25).every(75, mob -> {
			// He has come about a breakage. The ring round you is where he means to put you back together. Leave it before it closes.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 256) {
				Vec3 at = player.position();
				ServerLevel level = (ServerLevel) mob.level();
				Telegraph.ring(level, at, 1.6, 4.2, 30, 0xE0A048).onFire(() -> {
					Sfx.circle(level, at.add(0, 0.3, 0), 3, new DustParticleOptions(0xF0C060, 1.6f), 30);
					Acts.sound(level, at, "item.honeycomb.wax_on", 1.4, 0.7);
					double away = player.position().distanceTo(at);
					if (player.isAlive() && player.level() == level && away >= 1.4 && away <= 4.3) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.10).knockback(0));
						Acts.effect(player, MobEffects.SLOWNESS, 3, 1);
					}
				});
				Acts.sound(mob, "item.brush.brushing.generic", 1.4, 0.6);
			}
		}), Look.suit("ranks_mender").withHead());
		local(unfired, 6);
		local(dog, 4);
		hunter(mender);
		body = kit.creature(CopyBoss.body("ranks_far_bookend", "The Far Bookend", EntityTypes.ZOMBIE, 15).speed(0.0), null);
	}

	/** How far a point is from the line between two others. */
	private static double near(Vec3 a, Vec3 b, Vec3 p) {
		Vec3 ab = b.subtract(a);
		double len = ab.lengthSqr();
		double t = len < 1.0E-6 ? 0 : Math.clamp(p.subtract(a).dot(ab) / len, 0, 1);
		return a.add(ab.scale(t)).distanceTo(p);
	}

	private void sites(Kit kit) {
		site("ranks_giant_head", "The Large Head", 3, "ranks_unfired", "ranks_unfired", "ranks_kiln_dog");
		site("ranks_dragon_kiln", "The Long Kiln", 3, "ranks_kiln_dog", "ranks_kiln_dog", "ranks_unfired");
		sunk("ranks_sunken_yard", "The Yard Below", 3, 19, "ranks_unfired", "ranks_kiln_dog");
		site("ranks_leaning_house", "The Leaning House", 3, "ranks_unfired", "ranks_unfired");
		kit.loot("ranks_giant_head", Loot.drop("minecraft:clay_ball", 6, 20, 0.8), Loot.drop("ranks_millet_cake", 1, 3, 0.6), Loot.drop("minecraft:green_dye", 2, 6, 0.4), Loot.rare("ranks_small_archer", 0.02));
		kit.loot("ranks_dragon_kiln", Loot.drop("minecraft:charcoal", 3, 9, 0.8), Loot.drop("ranks_clay_chicken", 1, 2, 0.6), Loot.drop("minecraft:brick", 4, 14, 0.6), Loot.rare("ranks_red_cord", 0.02));
		kit.loot("ranks_sunken_yard", Loot.drop("minecraft:wheat", 4, 12, 0.7), Loot.drop("ranks_millet_cake", 2, 4, 0.7), Loot.drop("minecraft:string", 2, 6, 0.5), Loot.rare("ranks_red_cord", 0.02));
		kit.loot("ranks_leaning_house", Loot.drop("minecraft:paper", 3, 9, 0.8), Loot.drop("minecraft:book", 1, 3, 0.6), Loot.drop("minecraft:green_carpet", 1, 4, 0.5), Loot.rare("ranks_small_archer", 0.02));
		kit.loot("ranks_lookout", Loot.drop("ranks_millet_cake", 1, 3, 0.8), Loot.drop("minecraft:paper", 2, 6, 0.7), Loot.drop("minecraft:apple", 1, 4, 0.5));
		kit.loot("ranks_far_end", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("ranks_clay_chicken", 2, 4, 0.8), Loot.drop("minecraft:copper_ingot", 6, 16, 0.8));
		kit.loot("ranks_subject", Loot.drop("ranks_millet_cake", 2, 4, 0.9), Loot.drop("minecraft:book", 1, 2, 0.8), Loot.drop("ranks_felt_square", 1, 1, 0.5), Loot.drop("minecraft:copper_ingot", 2, 6, 0.8));
		kit.loot("ranks_post", Loot.drop("ranks_clay_chicken", 1, 3, 0.8), Loot.drop("ranks_millet_cake", 2, 5, 0.8), Loot.drop("minecraft:lantern", 1, 3, 0.5), Loot.drop("minecraft:paper", 2, 8, 0.6));
		kit.loot("ranks_lane", Loot.drop("ranks_millet_cake", 1, 3, 0.6), Loot.drop("minecraft:red_dye", 2, 6, 0.4), Loot.drop("minecraft:clay_ball", 4, 12, 0.5), Loot.drop("minecraft:string", 1, 4, 0.4));
		kit.loot("ranks_hollow", Loot.drop("raw_ranks_rankstone", 3, 8, 0.7), Loot.drop("raw_ranks_feltsilver", 2, 6, 0.6), Loot.drop("raw_ranks_glazecopper", 2, 5, 0.5), Loot.drop("minecraft:copper_ingot", 4, 12, 0.7),
			Loot.drop("ranks_trigger", 1, 1, 0.25), Loot.rare("ranks_small_archer", 0.08));
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new FarBookend(this, body, unfired, risen, level, centre, participants);
	}
}
