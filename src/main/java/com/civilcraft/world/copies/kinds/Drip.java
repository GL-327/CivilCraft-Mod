package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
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
import com.civilcraft.world.copies.Notice;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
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
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy F3, The Drip. Subject: one drop, falling from E3. The land is the inside of it: a tight skin of water that holds you if you
 * tread lightly, clear water under it with ore and lost things hanging in it, and a flat dark surface far overhead that the drop is
 * falling toward. The one thing only this copy does is to dive: break the skin and the drop is open to you, richer the deeper you
 * go, with the air running short and the skin shut over you. The surface comes nearer as notice rises and at Found it touches.
 */
public final class Drip extends Copy {
	private static final String[] PARTS = {"skin_flats", "splash_crowns", "bead_domes", "meniscus"};
	private static final int WET = 0x7CC0E8;
	private static final int DEEP = 0x3F78B8;
	private static final int GOLD = 0xFFE9A0;
	/** The nearest the surface may be at each stage of notice, in metres. */
	private static final int[] AWAY = {260, 150, 60, 0};
	private static final Map<UUID, Dive> DIVES = new HashMap<>();
	private static final Set<Long> SEEN = new HashSet<>();
	private static Acts acts;
	private static Skin land;
	private static BlockState skinState;
	private static MobType droplet;
	private static MobType glint;
	private static MobType body;

	public Drip() {
		super(Letter.F, 3, "The Drip", 0x7FC4E6);
	}

	@Override
	public String subject() {
		return "one drop, falling from E-3. Not yet landed";
	}

	@Override
	public String subjectPlace() {
		return "drip_the_drop";
	}

	@Override
	public String thinPointPlace() {
		return "drip_open_ring";
	}

	@Override
	public String postPlace() {
		return "drip_post";
	}

	@Override
	public String arrival() {
		return "Reading: clear. Everything curves up at the edges and the light comes round to meet you.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:drip_lens", "cc:drip_splash");
	}

	@Override
	public String bossPlace() {
		return "drip_landing";
	}

	/** Structures hang on the skin or in the water under it, and nothing is built up under them. */
	@Override
	public boolean floats() {
		return true;
	}

	@Override
	public Land land(long seed, Ground original) {
		land = new Skin(seed);
		return land;
	}

	/** One person's time in the drop: how long they have been in it, whether the surface has touched and where they stood lately. */
	private static final class Dive {
		long last;
		int seconds;
		boolean touched;
		final Vec3[] trail = new Vec3[4];
	}

	private static BlockState skin() {
		if (skinState == null) {
			skinState = Blk.of("cc:drip_skin");
		}
		return skinState;
	}

	private static int stage(ServerPlayer player) {
		String word = Notice.word(player);
		return word.contains("Found") ? 3 : word.contains("Hunted") ? 2 : word.contains("Watched") ? 1 : 0;
	}

	/** The skin tears under anybody who runs on it. It also tears where something wants it to. Every tear is closed again by {@link #mend}. */
	private static void tear(ServerLevel level, Skin ground, Vec3 centre, int radius) {
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
		int cx = (int) Math.floor(centre.x), cz = (int) Math.floor(centre.z);
		for (int dx = -radius; dx <= radius; dx++) {
			for (int dz = -radius; dz <= radius; dz++) {
				if (dx * dx + dz * dz > radius * radius + 1) {
					continue;
				}
				int x = cx + dx, z = cz + dz;
				at.set(x, ground.surface(x, z), z);
				if (level.getBlockState(at).getBlock() == skin().getBlock()) {
					SEEN.add(at.asLong());
					level.setBlock(at, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
				}
			}
		}
	}

	/**
	 * Skin that was whole when somebody walked past it closes again once nobody is within two blocks of the hole. A hole that was
	 * never skin, the open ring of the thin point for one, is left as it is.
	 */
	private static void mend(ServerPlayer player, ServerLevel level, Skin ground) {
		if (SEEN.size() > 40000) {
			SEEN.clear();
		}
		BlockPos here = player.blockPosition();
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
		for (int dx = -7; dx <= 7; dx++) {
			for (int dz = -7; dz <= 7; dz++) {
				int x = here.getX() + dx, z = here.getZ() + dz, y = ground.surface(x, z);
				at.set(x, y, z);
				BlockState now = level.getBlockState(at);
				if (now.getBlock() == skin().getBlock()) {
					SEEN.add(at.asLong());
				} else if ((now.isAir() || !now.getFluidState().isEmpty()) && SEEN.contains(at.asLong()) && nobodyNear(level, x, y, z)) {
					level.setBlock(at, skin(), Block.UPDATE_ALL);
				}
			}
		}
	}

	private static boolean nobodyNear(ServerLevel level, int x, int y, int z) {
		for (ServerPlayer each : level.players()) {
			double dx = each.getX() - (x + 0.5), dz = each.getZ() - (z + 0.5);
			if (dx * dx + dz * dz < 4.8 && Math.abs(each.getY() - y) < 4) {
				return false;
			}
		}
		return true;
	}

	/**
	 * Once a second for each person in the drop. It counts the surface in, tears and mends the skin, thins the air under it and now
	 * and then does something small that nobody explains: every lens turns to look, a reflection a moment off, a patch of rain.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		Skin ground = land;
		if (ground == null || acts == null) {
			return;
		}
		Dive dive = DIVES.computeIfAbsent(player.getUUID(), id -> new Dive());
		long now = level.getGameTime();
		if (now - dive.last > 100) {
			dive.seconds = 0;
			dive.touched = false;
			Arrays.fill(dive.trail, null);
		}
		dive.last = now;
		dive.seconds++;
		System.arraycopy(dive.trail, 0, dive.trail, 1, dive.trail.length - 1);
		dive.trail[0] = player.position();
		int stage = stage(player);
		int away = Math.max(AWAY[stage], 480 - dive.seconds * 2);
		if (dive.seconds % 5 == 1) {
			Txt.actionBar(player, "&3The surface is &b" + away + " m &3away");
		}
		if (stage < 3) {
			dive.touched = false;
		} else if (!dive.touched) {
			dive.touched = true;
			touch(player, level, ground);
		}
		boolean suited = Gear.setForm(player, "drip_bell") > 0;
		mend(player, level, ground);
		if (player.isSprinting() && player.onGround() && !suited) {
			BlockPos under = player.blockPosition().below();
			if (level.getBlockState(under).getBlock() == skin().getBlock()) {
				tear(level, ground, Vec3.atCenterOf(under), 1);
				Txt.actionBar(player, "&bThe skin would not hold a run");
				Acts.sound(player, "block.glass.break", 0.8, 1.5);
			}
		}
		if (player.isUnderWater() && !suited) {
			int air = player.getAirSupply();
			if (air > 60) {
				player.setAirSupply(air - 10);
			}
			if (Skin.BASE - player.getBlockY() > 40 && dive.seconds % 10 == 0) {
				Acts.effect(player, MobEffects.NAUSEA, 3, 0);
			}
		}
		int roll = level.getRandom().nextInt(900);
		if (roll < 2) {
			lenses(player, level);
		} else if (roll < 4 && player.isUnderWater() && Skin.BASE - player.getBlockY() > 3 && Skin.BASE - player.getBlockY() < 40) {
			reflection(player, level);
		} else if (roll < 6 && !player.isUnderWater()) {
			rain(player, level);
		}
	}

	/** The surface touches. The splash throws whoever is standing there and the skin goes from under them. */
	private static void touch(ServerPlayer player, ServerLevel level, Skin ground) {
		Vec3 at = player.position();
		Sfx.circle(level, at.add(0, 0.3, 0), 6, ParticleTypes.SPLASH, 60);
		Sfx.burst(level, at.add(0, 2, 0), ParticleTypes.FALLING_WATER, 120, 4.0);
		Acts.sound(player, "entity.generic.splash", 2, 0.5);
		Acts.sound(player, "block.bell.resonate", 1.5, 0.4);
		tear(level, ground, at, 6);
		double turn = player.getRandom().nextDouble() * Math.PI * 2;
		player.setDeltaMovement(Math.cos(turn) * 1.1, 0.8, Math.sin(turn) * 1.1);
		player.needsSync = true;
		Acts.effect(player, MobEffects.DARKNESS, 4, 0);
		Txt.actionBar(player, "&b0 m. The surface touches");
	}

	/** Every lens in the drop turns to look at you, closer each time, and then they do not. */
	private static void lenses(ServerPlayer player, ServerLevel level) {
		Vec3 at = player.position().add(0, 1, 0);
		for (int i = 0; i < 3; i++) {
			double radius = 9 - i * 3.5;
			Tasks.later(i * 6, () -> Sfx.circle(level, at, radius, ParticleTypes.END_ROD, 24));
		}
		Acts.sound(player, "block.amethyst_block.chime", 1.4, 0.5);
		Tasks.later(40, () -> Acts.sound(player, "block.amethyst_block.chime", 1.0, 0.4));
	}

	/** Your reflection hangs on the underside of the skin: a second behind you for three seconds and then a few steps ahead. */
	private static void reflection(ServerPlayer player, ServerLevel level) {
		int skinY = Skin.BASE;
		for (int i = 0; i < 6; i++) {
			boolean ahead = i >= 3;
			Tasks.later(i * 10, () -> {
				Vec3 was = player.position();
				Vec3 way = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				Tasks.later(ahead ? 0 : 20, () -> {
					Vec3 p = ahead ? was.add(way.scale(3)) : was;
					for (int k = 0; k < 5; k++) {
						Sfx.burst(level, new Vec3(p.x, skinY - 0.15 - k * 0.4, p.z), ParticleTypes.END_ROD, 2, 0.02);
					}
				});
			});
		}
	}

	/** It rains inside the drop for five seconds, from nothing. */
	private static void rain(ServerPlayer player, ServerLevel level) {
		for (int i = 0; i < 5; i++) {
			Tasks.later(i * 20, () -> {
				Sfx.burst(level, player.position().add(0, 8, 0), ParticleTypes.FALLING_WATER, 50, 4.0);
				Acts.sound(player, "weather.rain", 0.8, 1.0);
			});
		}
	}

	/** A bubble of air four blocks across held by a skin, in the water round whoever uses it. */
	private static void bubble(ServerPlayer player) {
		ServerLevel level = player.level();
		BlockPos mid = player.blockPosition().above();
		BlockState air = Blocks.AIR.defaultBlockState();
		List<BlockPos> inside = new ArrayList<>(), shell = new ArrayList<>();
		for (int dx = -4; dx <= 4; dx++) {
			for (int dy = -4; dy <= 4; dy++) {
				for (int dz = -4; dz <= 4; dz++) {
					double d = Math.sqrt(dx * dx + dy * dy + dz * dz);
					BlockPos at = mid.offset(dx, dy, dz);
					if (d <= 4 && level.getBlockState(at).is(Blocks.WATER)) {
						if (d <= 3) {
							level.setBlock(at, air, Block.UPDATE_CLIENTS);
							inside.add(at);
						} else {
							level.setBlock(at, skin(), Block.UPDATE_CLIENTS);
							shell.add(at);
						}
					}
				}
			}
		}
		if (inside.isEmpty()) {
			return;
		}
		Acts.sound(player, "block.bubble_column.upwards_inside", 1.2, 0.8);
		Tasks.later(400, () -> {
			for (BlockPos at : inside) {
				if (level.getBlockState(at).isAir()) {
					level.setBlock(at, Blocks.WATER.defaultBlockState(), Block.UPDATE_CLIENTS);
				}
			}
			for (BlockPos at : shell) {
				if (level.getBlockState(at).getBlock() == skin().getBlock()) {
					level.setBlock(at, Blocks.WATER.defaultBlockState(), Block.UPDATE_CLIENTS);
				}
			}
		});
	}

	/**
	 * Cells about 240 blocks across, every edge a ridge where one lens meets the next. Flats are the skin, rippling out from the middle
	 * of the cell and rising round it like the side of a dish. Crowns are rings of frozen splash with teeth. Domes are beads of water
	 * standing on the skin, hollow. Menisci are the side of a drop climbing away in a curve. Under every one is the same clear water
	 * with the far wall of the drop at the bottom, and things hanging in it.
	 */
	private static final class Skin extends Land {
		static final int BASE = 90;
		private static final int CEIL = 300;
		private static final int FAR = -34;
		private static final int CELL = 240;
		private final BlockState skin = b("cc:drip_skin"), lens = b("cc:drip_lens"), splash = b("cc:drip_splash"), bead = b("cc:drip_bead"), water = b("water"),
			air = b("air"), bed = b("bedrock"), roof = b("black_stained_glass"), lamp = b("sea_lantern"), light = b("light[level=11,waterlogged=true]"),
			coin = b("gold_block"), rim = b("copper_block"), iron = b("iron_block"), glass = b("light_blue_stained_glass"),
			grit0 = b("cc:drip_beadsilver_ore"), grit1 = b("cc:drip_skinstone_ore"), grit2 = b("cc:drip_splashcrown_ore"), grit3 = b("cc:drip_fallwater_ore");

		Skin(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return BASE;
		}

		/** Everything one column needs to know about the ground there. */
		private final class Here {
			final Noise.Cell cell;
			int kind;
			double h;
			double beadD = 99;

			Here(int x, int z) {
				cell = Noise.cell(seed ^ 1, x, z, CELL);
				kind = Math.hypot(cell.x(), cell.z()) < 150 ? 0 : (int) (cell.roll(1) * 4);
				double blend = Noise.step(2, 46, cell.edge());
				double d = cell.distance(), own;
				switch (kind) {
					case 0 -> own = BASE + 12 * Noise.step(0.35, 0.85, d / 110) + 2.2 * Math.sin(d / 7.0) * Noise.step(4, 30, d) + 1.5 * Noise.at(seed ^ 4, x, z, 40);
					case 1 -> own = BASE + crown(x, z);
					case 2 -> own = BASE + dome(x, z);
					default -> own = BASE + 54 * Noise.step(0.1, 0.9, d / 112) + 4 * Noise.at(seed ^ 9, x, z, 22) * Noise.step(0.2, 0.5, d / 112);
				}
				h = Noise.mix(BASE, own, blend);
			}

			/** A ring of frozen splash round the middle of the cell, with teeth standing up out of it. */
			private double crown(int x, int z) {
				double dx = x - cell.x(), dz = z - cell.z(), d = Math.hypot(dx, dz);
				double r = 60 + cell.roll(2) * 14, tall = 40 + cell.roll(3) * 22;
				double g = Math.exp(-Math.pow((d - r) / 11.0, 2));
				int teeth = 7 + (int) (cell.roll(4) * 6);
				double tooth = Math.pow(Math.max(0, Math.cos(teeth * Math.atan2(dz, dx) + cell.roll(5) * 6.28)), 5);
				return tall * g * 0.7 + tall * 1.3 * tooth * g - 5 * (1 - Noise.step(r - 26, r - 8, d));
			}

			/** A bead of water: a hollow dome standing on the skin, the nearest of a scatter of them. */
			private double dome(int x, int z) {
				Noise.Cell near = Noise.cell(seed ^ 7, x, z, 58);
				double r = 11 + near.roll(1) * 13;
				beadD = near.distance();
				if (near.distance() >= r) {
					return 0;
				}
				double u = near.distance() / r;
				return (12 + near.roll(2) * 14) * Math.sqrt(1 - u * u);
			}

			int top() {
				return (int) Math.round(h);
			}

			/** The far wall of the drop, which rises toward the edge of the cell. */
			int far(int x, int z) {
				double edge = 1 - Noise.step(2, 70, cell.edge());
				return FAR + (int) (22 * edge * edge) + (int) Math.round(2 * Noise.at(seed ^ 12, x, z, 30));
			}
		}

		@Override
		public int surface(int x, int z) {
			return new Here(x, z).top();
		}

		@Override
		public int biome(int x, int z) {
			Noise.Cell cell = Noise.cell(seed ^ 1, x, z, CELL);
			return Math.hypot(cell.x(), cell.z()) < 150 ? 0 : (int) (cell.roll(1) * 4);
		}

		@Override
		public void column(Column c) {
			Here h = new Here(c.x, c.z);
			int top = h.top(), skinY = Math.min(top, BASE), far = h.far(c.x, c.z);
			c.set(c.minY, bed);
			c.fill(c.minY + 1, far, lens);
			c.fill(far + 1, skinY - 1, water);
			c.set(skinY, skin);
			if (top > BASE) {
				switch (h.kind) {
					case 1 -> {
						c.fill(BASE + 1, top - 1, splash);
						c.set(top, top >= BASE + 4 ? splash : skin);
					}
					case 2 -> {
						if (top > BASE + 2) {
							c.fill(BASE + 1, top - 1, air);
							c.set(top, bead);
							if (h.beadD < 2.2 && top > BASE + 4) {
								c.set(top - 1, lamp);
							}
						} else {
							c.fill(BASE + 1, top, skin);
						}
					}
					case 3 -> {
						c.fill(BASE + 1, top - 1, lens);
						c.set(top, skin);
					}
					default -> c.fill(BASE + 1, top, skin);
				}
			}
			int low = far + 3, high = skinY - 3;
			if (high > low) {
				hang(c, low, high, skinY);
			}
			c.set(CEIL, roof);
		}

		/** What hangs in the water: ore like grit that is richer the deeper it is, lost things, pockets of air under the skin and caught light. */
		private void hang(Column c, int low, int high, int skinY) {
			for (int y = low; y <= high; y++) {
				long hash = Noise.hash(seed ^ 21, c.x, y, c.z);
				double depth = Math.clamp((BASE - y) / 124.0, 0, 1);
				if (Noise.unit(hash) < 0.0007 + 0.003 * depth) {
					double pick = Noise.unit(Noise.mix(hash + 7));
					c.set(y, pick < depth * depth * depth * 0.2 ? grit3 : pick < depth * depth * 0.34 ? grit2 : pick < depth * 0.5 ? grit1 : grit0);
				}
			}
			objects(c, low, high);
			if (skinY == BASE) {
				pocket(c, low, high);
			}
			int lx = Math.floorDiv(c.x, 16), lz = Math.floorDiv(c.z, 16);
			long lh = Noise.hash(seed ^ 41, lx, lz);
			if (c.x == lx * 16 + (int) (Noise.unit(lh) * 14) + 1 && c.z == lz * 16 + (int) (Noise.unit(Noise.mix(lh + 1)) * 14) + 1) {
				for (int y = Math.floorMod((int) (lh >>> 8), 16) - 64; y <= high; y += 16) {
					if (y >= low) {
						c.set(y, light);
					}
				}
			}
		}

		/** Stones, a coin and a key, each hung in the water by itself. */
		private void objects(Column c, int low, int high) {
			int g = 44, ix = Math.floorDiv(c.x, g), iz = Math.floorDiv(c.z, g);
			long hash = Noise.hash(seed ^ 31, ix, iz);
			if (Noise.unit(hash) > 0.55) {
				return;
			}
			double cx = ix * g + 7 + Noise.unit(Noise.mix(hash + 1)) * (g - 14), cz = iz * g + 7 + Noise.unit(Noise.mix(hash + 2)) * (g - 14);
			double dx = c.x - cx, dz = c.z - cz;
			if (Math.abs(dx) > 5 || Math.abs(dz) > 5) {
				return;
			}
			int cy = -12 + (int) (Noise.unit(Noise.mix(hash + 3)) * 80);
			double kind = Noise.unit(Noise.mix(hash + 4));
			int rx = (int) Math.round(dx), rz = (int) Math.round(dz);
			for (int y = Math.max(low, cy - 14); y <= Math.min(high, cy + 14); y++) {
				int dy = y - cy;
				if (kind < 0.5) {
					double r = 2 + Noise.unit(Noise.mix(hash + 5)) * 1.8;
					if (dx * dx + dz * dz + dy * dy <= r * r) {
						c.set(y, dx * dx + dz * dz + dy * dy < 1.5 && Noise.unit(Noise.mix(hash + 6)) < 0.2 ? lamp : lens);
					}
				} else if (kind < 0.75) {
					double d2 = dx * dx + dz * dz;
					if (dy == 0 && d2 <= 21) {
						c.set(y, d2 > 14 ? rim : coin);
					}
				} else if (rz == 0) {
					boolean shaft = rx == 0 && dy >= 0 && dy <= 9;
					double ring = rx * rx + (dy - 12) * (dy - 12);
					boolean teeth = rx == 1 && (dy == 0 || dy == 2);
					if (shaft || (ring >= 5 && ring <= 12) || teeth) {
						c.set(y, iron);
					}
				}
			}
		}

		/** A pocket of air trapped under the skin, a few breaths for anybody who can find one. */
		private void pocket(Column c, int low, int high) {
			int g = 64, ix = Math.floorDiv(c.x, g), iz = Math.floorDiv(c.z, g);
			long hash = Noise.hash(seed ^ 51, ix, iz);
			if (Noise.unit(hash) > 0.6) {
				return;
			}
			double cx = ix * g + 8 + Noise.unit(Noise.mix(hash + 1)) * (g - 16), cz = iz * g + 8 + Noise.unit(Noise.mix(hash + 2)) * (g - 16);
			double dx = c.x - cx, dz = c.z - cz;
			if (Math.abs(dx) > 4 || Math.abs(dz) > 4) {
				return;
			}
			for (int y = Math.max(low, BASE - 8); y <= BASE - 1; y++) {
				double dy = y - (BASE - 4);
				if (dx * dx + dz * dz + dy * dy <= 13) {
					c.set(y, air);
				}
			}
		}

		@Override
		public void dress(Dresser d) {
			// Flats: beads of water standing on the skin and drops frozen in mid leap.
			d.scatter(0.6, 0, (x, y, z) -> d.blob(x, y, z, d.range(1.8, 3.2), 1.4, d.range(1.8, 3.2), 0.2, false, glass));
			d.scatter(0.12, 0, (x, y, z) -> d.arch(x, y - 1, z, d.range(0.0, Math.PI), d.range(14.0, 22.0), d.range(7.0, 12.0), 1.0, splash));
			// Crowns: teeth of splash and thrown spray.
			d.scatter(1.6, 1, (x, y, z) -> d.spike(x, y, z, d.range(1.2, 2.2), d.range(6, 16), d.range(-1.5, 1.5), d.range(-1.5, 1.5), splash));
			d.scatter(0.5, 1, (x, y, z) -> d.blob(x, y, z, 2.5, 1.5, 2.5, 0.4, false, splash));
			// Menisci: pebbles of bead glass on the long slope.
			d.scatter(0.8, 3, (x, y, z) -> d.patch(x, y, z, 4, 8, bead));
			d.scatter(0.2, 3, (x, y, z) -> d.spike(x, y, z, 1.4, d.range(4, 9), 0.0, 0.0, splash));
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("drip_skin", "Skin", 0.6, 0, "Water pulled tight. It holds you if you are gentle with it.");
		kit.block("drip_lens", "Far Wall", 1.4, 0, "The other side of the drop. It is clear in the middle and dark at the edges, like any lens.");
		kit.block("drip_splash", "Frozen Splash", 1.0, 0, "A crown of water caught the instant it rose. It has not been allowed to fall.");
		kit.block("drip_bead", "Bead Glass", 0.8, 2, "A small drop that kept its shape by being very sure of it.");
		kit.ore("drip_beadsilver", "Beadsilver", 0, -62, 200, 2, Items.IRON_NUGGET, "Silver in drops. It hangs in the water by itself and does not sink.");
		kit.ore("drip_skinstone", "Skinstone", 1, -62, 160, 3, Items.PRISMARINE_SHARD, "Grit from the underside of the skin. It is what the surface is trying to hold together.");
		kit.ore("drip_splashcrown", "Splashcrown", 2, -62, 230, 5, Items.QUARTZ, "White points in a ring. Somebody has counted them and there are always one too many.");
		kit.ore("drip_fallwater", "Fallwater", 3, -62, 60, 7, Items.LAPIS_LAZULI, "The part of the drop that is further along than the rest. It is blue because it is already late.");
		kit.part("drip_meniscus", "Meniscus", Items.NAUTILUS_SHELL, "The curve where water meets the glass. It climbs a little to touch whatever it is beside.");

		kit.armour("drip_bell", "Diving Bell", new String[] {"Bell Dome", "Crowned Panes", "Fall Panes", "Skin Walkers"}, 0x7FC4E6, 1.0,
				"Curved clear panes worn as a suit. The dome warps the face inside it. The splash on the shoulders has not landed.", HEALTH, 40, DEFENSE, 20)
			.two("Pressed. +40 Defense and +20 Health.", DEFENSE, 40, HEALTH, 20)
			.four("Bell: with the whole set worn the air stays in the suit and does not run short in the water, the light does not bend for you and the skin holds a run. When you are hit you gain 300 Defense for three seconds, once every eight seconds.", STRENGTH, 40)
			.always(player -> {
				if (player.isUnderWater()) {
					player.setAirSupply(player.getMaxAirSupply());
				}
			})
			.on(1, Kit.onHurt("Surface Tension", 8, "With the whole set worn, a hit gives you 300 Defense for three seconds.", (player, attacker) -> {
				if (Gear.setForm(player, "drip_bell") <= 0) {
					return;
				}
				act.buff(player, "drip_tension", 3, DEFENSE, 300);
				Sfx.circle(player.level(), player.position().add(0, 0.2, 0), 1.6, ParticleTypes.SPLASH, 24);
				Acts.sound(player, "block.glass.hit", 1.2, 1.6);
			})).make();

		kit.gear("drip_terminal", "Terminal", ItemKind.SWORD, true, "It was always on its way down. The edge is the only part that has arrived.",
			List.of(Kit.click("Terminal", 70, 9, "Leaps you up and ahead. A ring marks the ground seven blocks along your look and goes off a second later: everything within four blocks is cut for 300 and thrown out.", player -> {
				Vec3 way = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				Vec3 at = player.position().add(way.scale(7));
				Acts.leap(player, 1.0, 0.9);
				act.blast(player, at, 0x9AD8F0, 4.0, 24, 300, hit -> hit.forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Vec3 away = each.position().subtract(at).normalize();
						each.setDeltaMovement(away.x * 1.2, 0.5, away.z * 1.2);
						each.needsSync = true;
					}
				}));
				Acts.sound(player, "entity.player.splash.high_speed", 1.2, 1.4);
			})), DAMAGE, 205, STRENGTH, 80, CRIT_DAMAGE, 45, SPEED, 8);
		kit.gear("drip_skipstone", "Skipstone", ItemKind.DAGGER, false, "Flat and thrown from a very long way off. It is still skipping.",
			List.of(Kit.onHit("Skip", 1, "Each hit skips on to the three nearest other enemies within six blocks. It reaches one every fifth of a second and cuts each for 150.", (player, target) -> {
				List<LivingEntity> next = Gear.nearby(player.level(), target.position(), 6, Gear.enemies(player)).stream().filter(each -> each != target)
					.sorted(Comparator.<LivingEntity>comparingDouble(each -> each.distanceToSqr(target))).limit(3).toList();
				for (int i = 0; i < next.size(); i++) {
					LivingEntity each = next.get(i);
					Tasks.later(4 + i * 4, () -> {
						if (each.isAlive()) {
							act.strike(player, each, 150);
							Sfx.line(player.level(), target.position().add(0, 1, 0), each.position().add(0, 1, 0), ParticleTypes.SPLASH, 0.5);
							Acts.sound(each, "entity.generic.splash", 0.8, 1.7);
						}
					});
				}
			})), DAMAGE, 150, STRENGTH, 70, CRIT_CHANCE, 20, CRIT_DAMAGE, 60, SPEED, 12);
		kit.gear("drip_plumb", "Plumb Bob", ItemKind.SPEAR, false, "It hangs straight and tells you how far there is still to fall.",
			List.of(Kit.click("Plumb", 55, 7, "Drops a line on the nearest enemy within fourteen blocks. A ring marks it and goes off a second later for 280 and lifts it off the ground for a second.", player -> {
				LivingEntity mark = Gear.nearestEnemy(player, player.position(), 14);
				if (mark == null) {
					return;
				}
				Vec3 at = mark.position();
				act.blast(player, at, 0xC8E8F8, 2.6, 20, 280, hit -> hit.forEach(each -> Acts.effect(each, MobEffects.LEVITATION, 1, 1)));
				Sfx.line(player.level(), at.add(0, 14, 0), at, ParticleTypes.END_ROD, 0.5);
				Acts.sound(player, "block.chain.place", 1.2, 0.8);
			})), DAMAGE, 178, STRENGTH, 85, SPEED, 10);
		kit.gear("drip_dead_weight", "Dead Weight", ItemKind.MACE, false, "The head is a drop that has stopped waiting to fall.",
			List.of(Kit.click("Dead Weight", 60, 10, "Drives you straight down. A ring marks where you are and goes off after half a second: everything within five blocks is cut for 240 and slowed by 60% for three seconds.", player -> {
				Vec3 at = player.position();
				Acts.leap(player, 0.0, -2.2);
				act.blast(player, at, 0x4A90C0, 5.0, 10, 240, hit -> hit.forEach(each -> Gear.slow(each, 60, 60)));
				Acts.sound(player, "entity.generic.explode", 0.6, 1.8);
			})), DAMAGE, 250, STRENGTH, 100, HEALTH, 60);
		kit.gear("drip_underside", "Underside", ItemKind.STAFF, false, "It points at the other side of whatever you are looking at. There is always one.",
			List.of(Kit.click("Swap", 65, 12, "Puts you where you stood three seconds ago. Everything within three blocks of both places is cut for 150 and slowed by 30% for two seconds.", player -> {
				Dive dive = DIVES.get(player.getUUID());
				Vec3 back = dive == null ? null : dive.trail[3];
				if (back == null) {
					return;
				}
				Vec3 from = player.position();
				player.teleportTo(player.level(), back.x, back.y, back.z, Set.of(), player.getYRot(), player.getXRot(), true);
				for (Vec3 at : List.of(from, back)) {
					act.blast(player, at, 0x7CC0E8, 3.0, 8, 150, hit -> hit.forEach(each -> Gear.slow(each, 30, 40)));
				}
				Acts.sound(player, "entity.enderman.teleport", 1.0, 1.5);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "drip_pick", "Bead Pick", "It goes in clean. What comes out is round.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "drip_hatchet", "Skimmer's Hatchet", "Light enough to throw. Nobody has thrown it twice.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "drip_scoop", "Scoop", "It lifts the water and leaves the shape.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "drip_wiper", "Wiper", "A blade of rubber on a handle. It takes the wet off whatever you are working on.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "drip_line", "Fall Line", "Thread weighted at one end. It reports back how far down it went.", null, INTELLIGENCE, 20);

		kit.charm("drip_air_bead", "Air Bead", Items.SNOWBALL, "One breath, held in a skin, kept by somebody who thought you might need it.",
			"While you are under water you take back a third of your air every five seconds.", player -> {
				if (player.isUnderWater() && Acts.every(player, "drip_air_bead", 5)) {
					player.setAirSupply(Math.min(player.getMaxAirSupply(), player.getAirSupply() + 100));
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("drip_dew_loupe", "Dew Loupe", Items.SPYGLASS, "A drop on a ring. Hold it up and everything in it is upside down and very close.",
			"While you sneak everything within twelve blocks that is not on your side glows, and you have 80 more Intelligence.", player -> {
				if (player.isShiftKeyDown()) {
					act.buff(player, "drip_dew_loupe", 1, INTELLIGENCE, 80);
					Gear.nearby(player.level(), player.position(), 12, Gear.enemies(player)).forEach(each -> Acts.effect(each, MobEffects.GLOWING, 2, 0));
				}
			}, INTELLIGENCE, 30, SPEED, 10);
		kit.food("drip_dew_sweet", "Dew Sweet", Items.SUGAR, "A bead of water with a skin on it. It keeps if you do not drop it.", "Eat",
			"Heals 30% of your health and gives 50 more Defense for 25 seconds.", 25, player -> {
				Acts.heal(player, 0.3);
				act.buff(player, "drip_dew_sweet", 25, DEFENSE, 50);
			}, "minecraft:sugar", 1, "minecraft:snowball", 1);
		kit.food("drip_fall_cordial", "Fallwater Cordial", Items.HONEY_BOTTLE, "It has been falling a long time and has gone clear.", "Drink",
			"Heals 10% of your health and lets you breathe under water for a minute.", 45, player -> {
				Acts.heal(player, 0.1);
				Acts.effect(player, MobEffects.WATER_BREATHING, 60, 0);
			}, "minecraft:glass_bottle", 1, "minecraft:prismarine_crystals", 1);
		kit.odd("drip_pocket_skin", "Pocket Skin", Items.PRISMARINE_CRYSTALS, "The skin of a drop, peeled off and folded small. It wants to close over something.",
			Kit.click("Close Over", 50, 40, "Pulls a skin round you in the water: a bubble of air four blocks across holds for twenty seconds and then lets go.", Drip::bubble));

		creatures(kit);
		site("drip_gauge", "The Gauge", 4, "drip_droplet", "drip_droplet", "drip_glint");
		sunk("drip_bubble_store", "The Tumbler", 3, 40, "drip_glint", "drip_droplet");
		site("drip_tap", "The Tap", 3, "drip_droplet", "drip_glint", "drip_droplet");
		site("drip_mask", "The Mask", 3, "drip_glint", "drip_droplet", "drip_glint");
		kit.loot("drip_gauge", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("drip_dew_sweet", 1, 3, 0.6), Loot.rare("drip_air_bead", 0.02));
		kit.loot("drip_bubble_store", Loot.drop("minecraft:glass_bottle", 2, 6, 0.7), Loot.drop("drip_fall_cordial", 1, 2, 0.5), Loot.rare("drip_dew_loupe", 0.02));
		kit.loot("drip_tap", Loot.drop("minecraft:iron_ingot", 2, 7, 0.7), Loot.drop("drip_dew_sweet", 1, 3, 0.6), Loot.rare("drip_dew_loupe", 0.02));
		kit.loot("drip_mask", Loot.drop("minecraft:glass_pane", 3, 9, 0.7), Loot.drop("drip_fall_cordial", 1, 2, 0.6), Loot.rare("drip_air_bead", 0.03));
		// What lies at the end of a climb: in the ring, at the washer, where the snorkel comes out.
		kit.loot("drip_high", Loot.drop("drip_fall_cordial", 2, 5, 1.0), Loot.drop("drip_dew_sweet", 3, 6, 0.9), Loot.drop("raw_drip_fallwater", 2, 5, 0.8), Loot.drop("raw_drip_splashcrown", 2, 6, 0.8),
			Loot.rare("drip_air_bead", 0.06), Loot.rare("drip_dew_loupe", 0.06));
		kit.loot("drip_landing", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("drip_fall_cordial", 2, 4, 0.8));
		kit.loot("drip_the_drop", Loot.drop("drip_pocket_skin", 1, 1, 1.0), Loot.drop("drip_dew_sweet", 2, 4, 0.8));
		kit.loot("drip_open_ring", Loot.drop("minecraft:snowball", 3, 8, 0.7));
		kit.loot("drip_post", Loot.drop("drip_dew_sweet", 2, 4, 0.8), Loot.drop("drip_fall_cordial", 1, 3, 0.7));
	}

	private void creatures(Kit kit) {
		droplet = kit.creature(MobType.define("drip_droplet", EntityTypes.ZOMBIE).name("Droplet").hp(22).speed(0.9).every(90, mob -> {
			// It says where it will land and then lands there.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 25 && player.distanceToSqr(mob) < 400) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 at = player.position();
				Telegraph.circle(level, at, 2.5, 30, WET).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 2.5) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.06).knockback(0));
					}
					if (mob.isAlive()) {
						mob.teleportTo(at.x, at.y, at.z);
						Sfx.burst(level, at.add(0, 0.3, 0), ParticleTypes.SPLASH, 30, 0.6);
					}
				});
				Acts.sound(mob, "entity.generic.splash", 1.0, 1.6);
			}
		}), Look.suit("drip_droplet").withHead());
		glint = kit.creature(MobType.define("drip_glint", EntityTypes.ZOMBIE).name("Glint").hp(24).speed(0.7).every(110, mob -> {
			// It brings the light to a point: three rings in a line toward you, one after another.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 324) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 from = mob.position();
				Vec3 way = com.civilcraft.slayer.Kit.flat(player.position().subtract(from));
				for (int i = 1; i <= 3; i++) {
					Vec3 at = from.add(way.scale(3.5 * i));
					Telegraph.circle(level, at, 2.0, 24 + i * 8, GOLD).onFire(() -> {
						if (player.isAlive() && player.position().distanceTo(at) <= 2.0) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.05).knockback(0));
						}
						Sfx.burst(level, at.add(0, 0.5, 0), ParticleTypes.END_ROD, 12, 0.2);
					});
				}
				Acts.sound(mob, "block.beacon.activate", 1.0, 1.8);
			}
		}), Look.suit("drip_glint").withHead());
		MobType undertow = kit.creature(MobType.define("drip_undertow", EntityTypes.VINDICATOR).name("Undertow").hp(46).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:iron_axe").every(60, mob -> {
				// It marks the skin under you and then it is not there. Step off before it goes.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 9 && player.distanceToSqr(mob) < 256) {
					ServerLevel level = (ServerLevel) mob.level();
					Vec3 at = player.position();
					Telegraph.circle(level, at, 2.5, 34, DEEP).onFire(() -> {
						Skin ground = land;
						if (ground != null) {
							tear(level, ground, at, 2);
						}
						if (player.isAlive() && player.position().distanceTo(at) <= 2.5) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0));
						}
					});
					Acts.sound(mob, "block.pointed_dripstone.drip_water", 1.2, 0.6);
				}
			}), Look.suit("drip_undertow").withHead());
		local(droplet, 6);
		local(glint, 4);
		hunter(undertow);
		body = kit.creature(CopyBoss.body("drip_keeper", "What It Lands In", EntityTypes.ZOMBIE, 1.6).speed(0.25), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new Surface(this, level, centre, participants);
	}

	/**
	 * What It Lands In: the flat surface the drop has been falling toward, and the jet of water that stands up to meet it. The surface is
	 * far overhead at the start and comes down at each phase. Ripples run out from the jet, rain falls where people stand, everything is
	 * dragged to its foot, a crown of spikes rises round it one after another and a line of water falls across the floor. At the end the
	 * two touch, and for a moment there is no skin to stand on.
	 */
	private static final class Surface extends CopyBoss {
		private Body overhead;

		Surface(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("drip_pocket_skin", 0.06), rare("drip_air_bead", 0.06));
			basicAttack(pct(9), 1.7);
			move(ripples(), 1.6, 12);
			move(circles("Rain", WET, 2.8, 11, Blk.of("minecraft:water"), target -> {
				List<Vec3> spots = round(target.position(), 4, 4.5, boss().getRandom().nextDouble() * 6);
				spots.add(target.position());
				return spots;
			}), 1.4, 9);
			move(pressure(), 1.8, 14);
			move(lanes("Fall Line", DEEP, 2.0, 15, target -> {
				Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(boss().position()));
				Vec3 across = new Vec3(-way.z, 0, way.x).scale(5);
				Vec3 far = boss().position().add(way.scale(26));
				return List.of(boss().position().add(across), far.add(across), boss().position().subtract(across), far.subtract(across));
			}), 1.4, 8);
			move(crown().fromPhase(2), 1.8, 16);
			phase(0.6, () -> {
				say("&7The surface is lower. It has not been told.");
				lower(2);
				call(droplet, 2, 9);
			});
			phase(0.3, () -> {
				say("&7Light comes through it in points.");
				lower(3);
				call(glint, 2, 9);
			});
			phase(0.12, () -> {
				say("&7It is close enough to touch.");
				lower(4);
				castNext(landing());
			});
		}

		/** Bands of water go out from the jet one after another, each a little behind the one before. Stand in the gaps or move with them. */
		private Move ripples() {
			return Move.of("Ripples", (fight, target, windup) -> {
				Vec3 at = boss().position();
				for (int i = 0; i < 5; i++) {
					Telegraph mark = Telegraph.ring(level(), at, 2.5 + i * 3.5, 4.5 + i * 3.5, windup + i * 12, WET);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(15), 0.7, at);
						Acts.sound(boss(), "entity.generic.splash", 1.6, 0.8);
					});
				}
			});
		}

		/** Everything within reach is dragged to the foot of the jet, and whoever is still within five blocks of it when it lets go is struck. */
		private Move pressure() {
			return Move.of("Surface Tension", (fight, target, windup) -> {
				Vec3 at = boss().position();
				Telegraph mark = Telegraph.circle(level(), at, 5, windup, DEEP);
				fight.mark(mark, () -> {
					for (net.minecraft.server.level.ServerPlayer each : fight.present()) {
						Vec3 way = at.subtract(each.position());
						if (way.lengthSqr() > 4) {
							each.setDeltaMovement(way.normalize().scale(1.1).add(0, 0.25, 0));
							each.needsSync = true;
						}
					}
					fight.hit(mark, pct(22), 0.2, at);
					Acts.sound(boss(), "entity.generic.splash", 2, 0.5);
				});
				Acts.sound(boss(), "block.bubble_column.whirlpool_inside", 2, 0.6);
			});
		}

		/** Spikes of water stand up round the jet in a ring, one after another, and each takes whatever is on it. */
		private Move crown() {
			return Move.of("Crown", (fight, target, windup) -> {
				Vec3 at = boss().position();
				List<Vec3> spikes = round(at, 10, 11, boss().getRandom().nextDouble() * 6);
				for (int i = 0; i < spikes.size(); i++) {
					Vec3 spot = spikes.get(i);
					Telegraph mark = Telegraph.circle(level(), spot, 2.6, windup + i * 5, WET);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(13), 0.9, at);
						Sfx.burst(level(), spot.add(0, 1.5, 0), ParticleTypes.SPLASH, 30, 0.5);
						Acts.sound(boss(), "block.pointed_dripstone.drip_water", 1.6, 0.6);
					});
				}
			});
		}

		/** The surface touches the top of the jet. Everything outside its foot is struck and thrown, and the skin goes from under the whole floor. */
		private Move landing() {
			return Move.of("Landing", (fight, target, windup) -> {
				Vec3 at = boss().position();
				Telegraph mark = Telegraph.ring(level(), at, 5, 45, windup, DEEP);
				Acts.sound(boss(), "block.bell.resonate", 3, 0.4);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(34), 1.4, at);
					Sfx.burst(level(), at.add(0, 3, 0), ParticleTypes.FALLING_WATER, 200, 8.0);
					Acts.sound(boss(), "entity.generic.splash", 3, 0.5);
					Skin ground = land;
					if (ground != null) {
						for (net.minecraft.server.level.ServerPlayer each : fight.present()) {
							tear(level(), ground, each.position(), 3);
						}
					}
				});
			});
		}

		private void lower(int stage) {
			if (overhead != null) {
				overhead.stop();
			}
			overhead = build(stage);
			overhead.start();
		}

		/** The jet stands the same height every time. The surface over it is {@code 36, 26, 17 or 9} blocks up. */
		private Body build(int stage) {
			double height = new double[] {36, 26, 17, 9}[stage - 1];
			BlockState dark = Blk.of("blue_stained_glass"), wet = Blk.of("light_blue_stained_glass"), foam = Blk.of("white_concrete"), core = Blk.of("cc:drip_bead"),
				lip = Blk.of("cc:drip_splash");
			Body b = Body.on(boss())
				.block(foam, 0, 0.2, 0, 5.0f, 0.5f, 5.0f)
				.block(wet, 0, 4.25, 0, 2.4f, 7.5f, 2.4f)
				.block(core, 0, 4.0, 0, 1.0f, 4.0f, 1.0f)
				.block(wet, 0, 9.2, 0, 3.6f, 2.4f, 3.6f)
				.block(foam, 0, 10.6, 0, 2.4f, 0.4f, 2.4f);
			for (int i = 0; i < 4; i++) {
				double a = Math.PI / 2 * i + Math.PI / 4;
				b.block(lip, Math.cos(a) * 1.8, 9.4, Math.sin(a) * 1.8, 0.6f, 2.0f, 0.6f);
			}
			b.block(dark, 0, height, 0, 42.0f, 1.0f, 42.0f).block(dark, 0, height, 0, 42.0f, 1.0f, 42.0f, 45.0f)
				.block(wet, 0, height - 0.6, 0, 44.0f, 0.3f, 44.0f, 22.0f).block(wet, 0, height - 0.6, 0, 44.0f, 0.3f, 44.0f, 67.0f);
			for (int i = 0; i < 6; i++) {
				double a = Math.PI / 3 * i;
				b.block(wet, Math.cos(a) * 12, height - 1.5, Math.sin(a) * 12, 1.2f, 1.6f, 1.2f);
			}
			b.block(wet, 0, height - 2.0, 0, 1.6f, 2.4f, 1.6f);
			return b;
		}

		@Override
		protected void dress() {
			hideBody(boss());
			overhead = build(1);
			overhead.start();
			onCleanup(() -> overhead.stop());
		}
	}
}
