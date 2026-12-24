package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.data.JsonStore;
import com.civilcraft.core.text.Txt;
import com.civilcraft.gather.Gathering;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ItemTags;
import com.civilcraft.items.Rarity;
import com.civilcraft.items.Source;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.mobs.Loot;
import com.civilcraft.mobs.MobType;
import com.civilcraft.mobs.boss.Move;
import com.civilcraft.mobs.look.Look;
import com.civilcraft.slayer.Body;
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
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Copies;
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
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy F6, Repotted. Subject: one seed found in the marrow of E-6, species as A-6. The pot plant from Windowsill grown again out of bone:
 * pots the size of hills stand in rows with white hard plants in them and saucers of red sap between. The one thing only this copy does
 * is to grow: a seed set in the soil here grows a bone plant that fruits ore, a bigger pot makes it fruit richer ore, and one left too
 * long breaks its pot and walks. The rule that breaks what people count on: whoever stands still out of doors is taken hold of by roots.
 */
public final class Repotted extends Copy {
	private static final String[] PARTS = {"pot_rows", "cracked_pots", "sap_saucers", "pith_fields"};
	private static final int SHERD = 0xC26A3E;
	private static final int PALE = 0xEDE6D4;
	private static final int SAP = 0xD04040;
	private static final long GROW = 240_000L;
	private static final long WALK = 2_700_000L;

	/** One bone plant somebody set. The stage comes from the clock, so it goes on growing while nobody is there. */
	public static final class Plant {
		public String owner = "";
		public int x;
		public int y;
		public int z;
		public int tier;
		public long planted;
		public long watered;
		public int shown = -1;
		public int fruit;
	}

	/** Every plant on the server and who has been handed the watering can that turned up by the bed. */
	public static final class Garden {
		public List<Plant> plants = new ArrayList<>();
		public List<String> cans = new ArrayList<>();
	}

	private record Bit(int dx, int dy, int dz, boolean fruit) {
	}

	private static final JsonStore<Garden> GARDEN = JsonStore.open("repotted_garden.json", Garden.class, Garden::new);
	private static final Map<UUID, int[]> STILL = new HashMap<>();
	private static final Map<UUID, Integer> GRAFTS = new HashMap<>();
	private static final Map<UUID, BlockPos> TAGGED = new HashMap<>();
	private static boolean armed;
	private static int calls;
	private static Repotted self;
	private static Acts acts;
	private static Block boneBlock;
	private static Block soilBlock;
	private static MobType sprout;
	private static MobType crock;
	private static MobType tendril;
	private static MobType walker;
	private static MobType body;

	public Repotted() {
		super(Letter.F, 6, "Repotted", 0xE8D8C4);
	}

	@Override
	public String subject() {
		return "one seed found in the marrow of E-6. Species as A-6";
	}

	@Override
	public String subjectPlace() {
		return "repotted_the_seed";
	}

	@Override
	public String thinPointPlace() {
		return "repotted_ring_soil";
	}

	@Override
	public String postPlace() {
		return "repotted_post";
	}

	@Override
	public String arrival() {
		return "Reading: warm and slightly damp. The nearest plant has turned round.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:repotted_sherd", "cc:repotted_bone", "cc:repotted_soil");
	}

	@Override
	public String bossPlace() {
		return "repotted_big_pot";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Pots(seed);
	}

	/**
	 * The rule here: anything that stands still for eight seconds is taken hold of by roots and cannot move for two and a half. Every
	 * fourteen seconds at most. Now and then something small goes wrong and nobody says what: a far plant turns toward you, every plant
	 * lets go of its leaves at once or a watering can is standing by a bed.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		int[] st = STILL.computeIfAbsent(player.getUUID(), key -> new int[4]);
		BlockPos at = player.blockPosition();
		boolean moved = Math.abs(at.getX() - st[2]) > 1 || Math.abs(at.getZ() - st[3]) > 1;
		st[2] = at.getX();
		st[3] = at.getZ();
		if (st[1] > 0) {
			st[1]--;
		}
		if (moved || !level.canSeeSky(at)) {
			st[0] = 0;
		} else {
			st[0]++;
		}
		if (st[0] >= 8 && st[1] == 0 && !player.isCreative() && !player.isSpectator()) {
			st[0] = 0;
			st[1] = 14;
			Acts.effect(player, MobEffects.SLOWNESS, 2.5, 7);
			Sfx.circle(level, player.position().add(0, 0.2, 0), 1.6, ParticleTypes.WHITE_ASH, 24);
			Acts.sound(player, "block.rooted_dirt.break", 1.2, 0.6);
			Txt.actionBar(player, "&7Something has taken hold of your feet.");
		}
		calls++;
		if (calls % 5 == 0) {
			can(player, level);
		}
		int roll = level.getRandom().nextInt(800);
		if (roll < 1) {
			lean(player, level);
		} else if (roll < 2) {
			bones(player, level);
		}
	}

	/** A plant a long way off turns toward you the way a pot plant turns to a window. */
	private static void lean(ServerPlayer player, ServerLevel level) {
		Vec3 toward = com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(-1);
		Vec3 spot = player.position().add(com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(36));
		int y = level.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, (int) spot.x, (int) spot.z);
		Scene scene = Scene.at(level, new Vec3(spot.x, y, spot.z)).budget(SceneVfx.Kind.COSMETIC, 4);
		BlockState bone = Blk.of("cc:repotted_bone");
		var stem = scene.add(Displays.block(bone, Xf.at(0, 0, 0).pivot(0.5f, 0.5f, 0f).scale(1.3f, 1.3f, 15f).aim(-toward.x * 0.3, 1, -toward.z * 0.3)));
		var armA = scene.add(Displays.block(bone, Xf.at(0, 7, 0).pivot(0.5f, 0.5f, 0f).scale(0.8f, 0.8f, 6f).aim(-toward.x * 0.3 + 1, 0.7, -toward.z * 0.3)));
		var armB = scene.add(Displays.block(bone, Xf.at(0, 10, 0).pivot(0.5f, 0.5f, 0f).scale(0.8f, 0.8f, 5f).aim(-toward.x * 0.3 - 1, 0.6, -toward.z * 0.3)));
		scene.lifetime(500).start();
		Tasks.later(40, () -> {
			scene.tween(stem, Xf.at(0, 0, 0).pivot(0.5f, 0.5f, 0f).scale(1.3f, 1.3f, 15f).aim(toward.x * 0.45, 1, toward.z * 0.45), 80);
			scene.tween(armA, Xf.at(toward.x * 3, 7, toward.z * 3).pivot(0.5f, 0.5f, 0f).scale(0.8f, 0.8f, 6f).aim(toward.x * 0.9 + 0.5, 0.6, toward.z * 0.9), 80);
			scene.tween(armB, Xf.at(toward.x * 4, 10, toward.z * 4).pivot(0.5f, 0.5f, 0f).scale(0.8f, 0.8f, 5f).aim(toward.x * 0.9 - 0.5, 0.6, toward.z * 0.9), 80);
			Acts.sound(level, new Vec3(spot.x, y + 6, spot.z), "block.wooden_trapdoor.open", 1.6, 0.5);
		});
	}

	/** Every plant in sight drops its leaves at once, and the leaves are small white bones. */
	private static void bones(ServerPlayer player, ServerLevel level) {
		Scene scene = Scene.at(level, player.position()).budget(SceneVfx.Kind.COSMETIC, 28);
		BlockState bone = Blk.of("bone_block");
		for (int i = 0; i < 28; i++) {
			double a = level.getRandom().nextDouble() * Math.PI * 2, r = 2 + level.getRandom().nextDouble() * 12, y = 12 + level.getRandom().nextDouble() * 6;
			double x = Math.cos(a) * r, z = Math.sin(a) * r;
			var piece = scene.add(Displays.block(bone, Xf.at(x, y, z).scale(0.2f, 0.2f, 0.6f).aim(level.getRandom().nextDouble() - 0.5, 0.2, level.getRandom().nextDouble() - 0.5)));
			Tasks.later(i % 7, () -> scene.tween(piece, Xf.at(x + 0.6, -0.8, z - 0.4).scale(0.2f, 0.2f, 0.6f).aim(0.6, 0.1, -0.4), 70));
		}
		scene.lifetime(120).start();
		Acts.sound(player, "block.moss.place", 1.0, 0.5);
		Txt.actionBar(player, "&7Every plant in sight has let go of its leaves.");
	}

	/** A watering can stands by the bed, full of something red. It was not there. Once for each person. */
	private static void can(ServerPlayer player, ServerLevel level) {
		Garden garden = GARDEN.get();
		String who = player.getUUID().toString();
		if (garden.cans.contains(who)) {
			return;
		}
		BlockPos at = player.blockPosition();
		for (int dx = -5; dx <= 5; dx++) {
			for (int dz = -5; dz <= 5; dz++) {
				for (int dy = -1; dy <= 2; dy++) {
					BlockPos bed = at.offset(dx, dy, dz);
					if (level.getBlockState(bed).is(BlockTags.BEDS) && level.getRandom().nextInt(4) == 0) {
						garden.cans.add(who);
						GARDEN.markDirty();
						ItemEntity can = new ItemEntity(level, bed.getX() + 1.5, bed.getY() + 0.6, bed.getZ() + 0.5, CustomItems.stack("repotted_can", 1));
						level.addFreshEntity(can);
						Txt.actionBar(player, "&7There is a watering can by the bed. You did not put it there. It is full of something red.");
						return;
					}
				}
			}
		}
	}

	/**
	 * Four kinds of ground in cells about 240 blocks across. Pot rows are soil furrows with intact pots standing in them: each pot flares out
	 * as it rises so there is an overhang round its foot. Cracked pots are the same with a seam of root running through the wall and
	 * ridges of bone across the ground. Sap saucers are stepped bowls like terraces with red lakes at the bottom and a pillar of bone in the
	 * middle. Pith fields are terraces of spongy bone with pockets in them.
	 */
	private static final class Pots extends Land {
		private static final int BASE = 70;
		private static final int SAPLEVEL = 71;
		private static final int GRID = 120;
		private final BlockState sherd = b("cc:repotted_sherd"), bone = b("cc:repotted_bone"), soil = b("cc:repotted_soil"), pith = b("cc:repotted_pith"), bed = b("bedrock"),
			water = b("water"), air = b("air"), stain = b("white_terracotta"), band = b("terracotta"), block = b("bone_block"), red = b("red_terracotta"), bud = b("red_stained_glass");

		Pots(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return SAPLEVEL + 1;
		}

		private record Pot(double x, double z, double rim, double foot, int rimTop, boolean cracked, double gap) {
		}

		private record Cut(int low, int inner, int top, boolean wall, boolean foot) {
		}

		private int kindAt(double x, double z) {
			return (int) (Noise.cell(seed ^ 1, x, z, 240).roll(1) * 4);
		}

		private Pot pot(int x, int z) {
			int ix = Math.floorDiv(x, GRID), iz = Math.floorDiv(z, GRID);
			double cx = (ix + 0.5) * GRID + (Noise.unit(Noise.hash(seed ^ 51, ix, iz)) - 0.5) * 14, cz = (iz + 0.5) * GRID + (Noise.unit(Noise.hash(seed ^ 52, ix, iz)) - 0.5) * 14;
			if (Math.hypot(x - cx, z - cz) > 50) {
				return null;
			}
			int kind = kindAt(cx, cz);
			if (kind > 1) {
				return null;
			}
			double rim = 30 + Noise.unit(Noise.hash(seed ^ 54, ix, iz)) * 16;
			return new Pot(cx, cz, rim, rim * 0.6, BASE + 50 + (int) (Noise.unit(Noise.hash(seed ^ 55, ix, iz)) * 40), kind == 1,
				Noise.unit(Noise.hash(seed ^ 56, ix, iz)) * Math.PI * 2);
		}

		private boolean crack(int x, int z) {
			Pot p = pot(x, z);
			if (p == null || !p.cracked) {
				return false;
			}
			double d = Math.hypot(x - p.x, z - p.z);
			return d <= p.rim + 3 && d >= p.foot * 0.4 && Math.cos(Math.atan2(z - p.z, x - p.x) - p.gap) > 0.985;
		}

		private Cut cut(int x, int z) {
			Pot p = pot(x, z);
			if (p == null || crack(x, z)) {
				return null;
			}
			double d = Math.hypot(x - p.x, z - p.z);
			if (d > p.rim + 2.5) {
				return null;
			}
			int rimTop = p.rimTop, lipLow = rimTop - 6, height = rimTop - BASE;
			if (d > p.rim) {
				return new Cut(lipLow, rimTop, rimTop, true, false);
			}
			double frac = Math.clamp((d - p.foot) / (p.rim - p.foot), 0, 1);
			int low = (int) Math.min(lipLow, BASE + Math.round(height * frac));
			boolean foot = d <= p.foot;
			if (d > p.rim - 5) {
				return new Cut(low, rimTop, rimTop, true, foot);
			}
			int soilTop = rimTop - 7 + (int) Math.round(2 * Noise.at(seed ^ 57, x, z, 14));
			int inner = (int) Math.min(soilTop, BASE + Math.round(height * (d + 5 - p.foot) / (p.rim - p.foot)));
			return new Cut(low, Math.max(inner, BASE - 1), soilTop, false, foot);
		}

		/** What one column is before any pot is set on it. */
		private final class Here {
			int kind;
			double h;
			boolean ridge;
			double t = -1;
			int ring;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 240);
				kind = (int) (cell.roll(1) * 4);
				double blend = Noise.step(2, 46, cell.edge());
				double own;
				switch (kind) {
					case 0 -> own = BASE + (Math.floorMod(z, 18) < 3 ? 2 : 0) + Math.round(1.5 * Noise.at(seed ^ 3, x, z, 20));
					case 1 -> {
						ridge = Noise.ridge(seed ^ 5, x, z, 30) > 0.9;
						own = BASE + Math.round(3 * Noise.layers(seed ^ 4, x, z, 40, 2)) + (ridge ? 4 : 0);
					}
					case 2 -> {
						double rad = 62 + cell.roll(2) * 18, tt = cell.distance() / rad;
						if (tt < 1) {
							t = tt;
							ring = (int) ((1 - tt) * 5);
							own = BASE + 4 - ring * 3;
							if (cell.distance() < 7) {
								own = BASE + 16;
							}
						} else {
							own = tt < 1.12 ? BASE + 5 * (1.12 - tt) / 0.12 : BASE;
						}
					}
					default -> {
						double q = Math.max(0, 0.5 + 0.5 * Noise.layers(seed ^ 81, x, z, 110, 3));
						own = BASE + 6 + 6 * Math.floor(34 * Math.pow(q, 1.6) / 6.0);
					}
				}
				h = Noise.mix(BASE, own, blend);
			}

			int top() {
				return (int) Math.round(h);
			}
		}

		@Override
		public int surface(int x, int z) {
			Cut cut = cut(x, z);
			return cut != null ? cut.top : new Here(x, z).top();
		}

		@Override
		public int biome(int x, int z) {
			return kindAt(x, z);
		}

		@Override
		public void column(Column c) {
			Here h = new Here(c.x, c.z);
			int top = h.top();
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top, sherd);
			for (int y = c.minY + 2; y < top - 3; y++) {
				int s = Math.floorMod(y * 2 + (int) (c.x * 0.15 + c.z * 0.1), 23);
				if (s < 3) {
					c.set(y, soil);
				} else if (Math.floorMod(y * 3 + c.x, 29) == 0) {
					c.set(y, bone);
				}
			}
			switch (h.kind) {
				case 0 -> {
					c.fill(top - 2, top, soil);
				}
				case 1 -> {
					c.fill(top - 2, top, h.ridge ? bone : sherd);
					if (!h.ridge && Noise.at(seed ^ 84, c.x, c.z, 24) > 0.4) {
						c.set(top, soil);
					}
				}
				case 2 -> {
					c.fill(top - 2, top, sherd);
					c.set(top, h.t >= 0 && h.ring >= 3 ? stain : h.t >= 0 && top > BASE + 12 ? bone : sherd);
					if (top < SAPLEVEL) {
						c.fill(top + 1, SAPLEVEL, water);
					}
				}
				default -> {
					c.fill(top - 5, top, pith);
					for (int y = -40; y < top - 6; y += 3) {
						if (Noise.at(seed ^ 31, c.x, y, c.z, 18) > 0.58) {
							c.fill(y, y + 2, air);
						}
					}
					c.set(top, Noise.at(seed ^ 85, c.x, c.z, 20) > 0.5 ? bone : pith);
				}
			}
			Cut cut = cut(c.x, c.z);
			if (cut != null) {
				int start = cut.low;
				if (cut.foot) {
					start = Math.min(top + 1, BASE);
				} else {
					c.fill(top + 1, cut.low - 1, air);
				}
				for (int y = start; y <= cut.inner; y++) {
					int rel = y - BASE;
					c.set(y, y >= cut.top - 5 ? stain : Math.floorMod(rel, 14) < 2 ? band : sherd);
				}
				if (cut.inner < cut.top) {
					c.fill(Math.max(cut.inner + 1, c.minY), cut.top, soil);
				}
				c.set(cut.top, cut.wall ? stain : Noise.at(seed ^ 58, c.x, c.z, 12) > 0.45 ? pith : soil);
			} else if (crack(c.x, c.z)) {
				c.fill(top - 2, top, bone);
			}
		}

		@Override
		public void dress(Dresser d) {
			// Pot rows: a great bone plant standing on every pot and a label in the furrows.
			d.scatter(1.0, 0, (x, y, z) -> {
				if (y > BASE + 30) {
					int h = d.range(14, 24), lx = d.range(-3, 3), lz = d.range(-3, 3);
					d.beam(x, y, z, x + lx, y + h, z + lz, 1.8, 0.8, bone);
					for (int i = 0; i < 3; i++) {
						double a = d.range(0.0, 6.28);
						int by = y + h - 3 - i * 3;
						d.beam(x + lx * (by - y) / (double) h, by, z + lz * (by - y) / (double) h, x + Math.cos(a) * 7 + lx, by + 3, z + Math.sin(a) * 7 + lz, 0.9, 0.5, bone);
						d.blob(x + Math.cos(a) * 7 + lx, by + 3.5, z + Math.sin(a) * 7 + lz, 1.4, 1.4, 1.4, 0.3, false, bud);
					}
					d.blob(x + lx, y + h + 1, z + lz, 2.6, 2.6, 2.6, 0.5, false, block);
				} else {
					int len = d.range(4, 8);
					d.post(x, y, z, len, bone);
					d.disc(x, y + len, z, 1.6, false, block);
				}
			});
			// Cracked pots: arches of root and shards standing out of the ground.
			d.scatter(0.25, 1, (x, y, z) -> d.arch(x, y - 1, z, d.range(0.0, Math.PI), d.range(14.0, 24.0), d.range(8.0, 14.0), 1.4, bone));
			d.scatter(0.5, 1, (x, y, z) -> d.spike(x, y, z, 1.6, d.range(5, 11), d.range(-0.3, 0.3), d.range(-0.3, 0.3), sherd));
			d.scatter(0.6, 1, (x, y, z) -> d.blob(x, y, z, d.range(2.0, 4.0), 1.2, d.range(2.0, 4.0), 0.4, true, pith));
			// Saucers: beads of sap standing on the clay, reeds of bone and pearls of pith.
			d.scatter(0.5, 2, (x, y, z) -> {
				double r = d.range(2.5, 4.0);
				d.blob(x, y, z, r, r * 0.8, r, 0.1, false, bud);
			});
			d.scatter(0.5, 2, (x, y, z) -> {
				int len = d.range(6, 14);
				d.post(x, y, z, len, bone);
				d.blob(x, y + len, z, 1.4, 1.4, 1.4, 0.2, false, block);
			});
			// Pith: big arches, bone trees and soft lumps.
			d.scatter(0.2, 3, (x, y, z) -> d.arch(x, y - 1, z, d.range(0.0, Math.PI), d.range(16.0, 26.0), d.range(10.0, 18.0), 1.6, bone));
			d.scatter(0.4, 3, (x, y, z) -> d.tree(x, y, z, d.range(5, 10), d.range(2.5, 4.0), bone, block));
			d.scatter(0.8, 3, (x, y, z) -> d.blob(x, y, z, d.range(2.0, 3.5), 1.4, d.range(2.0, 3.5), 0.3, false, pith));
		}
	}

	// growing

	private static BlockState fruit(int rank) {
		return Blk.of("cc:" + self.ores().get(Math.min(3, rank)).blockId());
	}

	private static boolean isFruit(BlockState state) {
		for (int i = 0; i < 4; i++) {
			if (state.getBlock() == fruit(i).getBlock()) {
				return true;
			}
		}
		return false;
	}

	private static List<Bit> shape(int stage, int tier) {
		List<Bit> out = new ArrayList<>();
		int h = stage == 0 ? 2 : 3 + stage * 2 + tier;
		for (int dy = 0; dy < h; dy++) {
			out.add(new Bit(0, dy, 0, false));
		}
		if (stage >= 2) {
			int len = 1 + tier + stage - 1;
			int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
			for (int i = 0; i < 4; i++) {
				int by = h - 2 - (i % 2) * 2;
				for (int k = 1; k <= len; k++) {
					out.add(new Bit(dirs[i][0] * k, by + k / 2, dirs[i][1] * k, false));
				}
				if (stage == 3) {
					out.add(new Bit(dirs[i][0] * len, by + len / 2 + 1, dirs[i][1] * len, true));
					if (i < tier) {
						out.add(new Bit(dirs[i][0] * (len - 1), by + (len - 1) / 2 + 1, dirs[i][1] * (len - 1), true));
					}
				}
			}
			if (stage == 3) {
				out.add(new Bit(0, h, 0, true));
			}
		}
		return out;
	}

	private static long ripeAt(Plant p) {
		return p.planted + 3 * GROW;
	}

	private static int stage(Plant p, long now) {
		return (int) Math.max(0, Math.min(3, (now - p.planted) / GROW));
	}

	private static void clear(ServerLevel level, Plant p) {
		BlockPos base = new BlockPos(p.x, p.y, p.z);
		for (int t = 0; t < 4; t++) {
			for (Bit bit : shape(3, t)) {
				BlockPos at = base.offset(bit.dx(), bit.dy(), bit.dz());
				BlockState was = level.getBlockState(at);
				if (was.getBlock() == boneBlock || isFruit(was)) {
					level.setBlock(at, Blk.of("air"), 3);
				}
			}
		}
	}

	private static void draw(ServerLevel level, Plant p, int stage) {
		clear(level, p);
		BlockPos base = new BlockPos(p.x, p.y, p.z);
		int placed = 0;
		for (Bit bit : shape(stage, p.tier)) {
			BlockPos at = base.offset(bit.dx(), bit.dy(), bit.dz());
			if (!level.getBlockState(at).isAir()) {
				continue;
			}
			level.setBlock(at, bit.fruit() ? fruit(p.tier) : Blk.of("cc:repotted_bone"), 3);
			if (bit.fruit()) {
				placed++;
			}
		}
		for (int i = 0; i < 16 && p.tier > 0; i++) {
			double a = Math.PI * 2 * i / 16;
			BlockPos at = base.offset((int) Math.round(Math.cos(a) * (1 + p.tier)), -1, (int) Math.round(Math.sin(a) * (1 + p.tier)));
			if (level.getBlockState(at).isAir() || level.getBlockState(at).getBlock() == soilBlock) {
				level.setBlock(at, Blk.of("cc:repotted_sherd"), 3);
			}
		}
		p.fruit = placed;
	}

	private static int left(ServerLevel level, Plant p) {
		BlockPos base = new BlockPos(p.x, p.y, p.z);
		int n = 0;
		for (Bit bit : shape(3, p.tier)) {
			if (bit.fruit() && isFruit(level.getBlockState(base.offset(bit.dx(), bit.dy(), bit.dz())))) {
				n++;
			}
		}
		return n;
	}

	private static Plant nearest(BlockPos pos, int range) {
		Plant best = null;
		double bd = Double.MAX_VALUE;
		for (Plant p : GARDEN.get().plants) {
			double d = pos.distSqr(new BlockPos(p.x, p.y, p.z));
			if (Math.abs(p.x - pos.getX()) <= range && Math.abs(p.z - pos.getZ()) <= range && pos.getY() >= p.y - 3 && pos.getY() <= p.y + 22 && d < bd) {
				bd = d;
				best = p;
			}
		}
		return best;
	}

	/** Brings every plant near somebody up to date and sees to the ripe ones. */
	private static void tend(MinecraftServer server) {
		Garden garden = GARDEN.get();
		if (garden.plants.isEmpty()) {
			return;
		}
		long now = System.currentTimeMillis();
		List<Plant> gone = new ArrayList<>();
		for (ServerPlayer player : server.getPlayerList().getPlayers()) {
			ServerLevel level = player.level();
			if (!(Copies.of(level) instanceof Repotted)) {
				continue;
			}
			for (Plant p : garden.plants) {
				BlockPos at = new BlockPos(p.x, p.y, p.z);
				if (gone.contains(p) || Math.abs(p.x - player.getBlockX()) > 72 || Math.abs(p.z - player.getBlockZ()) > 72 || !level.hasChunkAt(at)) {
					continue;
				}
				int stage = stage(p, now);
				if (p.shown != stage) {
					draw(level, p, stage);
					p.shown = stage;
					GARDEN.markDirty();
				} else if (stage == 3) {
					int fruits = left(level, p);
					if (p.fruit > 0 && fruits == 0) {
						p.planted = now - GROW;
						p.shown = -1;
						if (level.getRandom().nextInt(2) == 0) {
							level.addFreshEntity(new ItemEntity(level, p.x + 0.5, p.y + 0.5, p.z + 0.5, CustomItems.stack("repotted_seed", 1)));
						}
						GARDEN.markDirty();
					} else if (fruits > 0 && now - ripeAt(p) > WALK) {
						clear(level, p);
						gone.add(p);
						release(level, new Vec3(p.x + 0.5, p.y, p.z + 0.5));
						Acts.sound(level, new Vec3(p.x, p.y + 2, p.z), "block.rooted_dirt.break", 2.0, 0.5);
						for (ServerPlayer near : level.players()) {
							if (near.distanceToSqr(p.x, p.y, p.z) < 4900) {
								Txt.actionBar(near, "&7A plant has outgrown its pot. It has taken the pot with it.");
							}
						}
					}
				}
			}
		}
		if (!gone.isEmpty()) {
			garden.plants.removeAll(gone);
			GARDEN.markDirty();
		}
	}

	private static void release(ServerLevel level, Vec3 at) {
		Packs.spawn(self, walker, level, at.add(0, 0.5, 0), 1, 1);
	}

	private static String eta(Plant p, long now) {
		int stage = stage(p, now);
		if (stage >= 3) {
			return "fruiting";
		}
		long ms = ripeAt(p) - now;
		return "ripe in " + Math.max(1, ms / 60_000) + " minutes";
	}

	/** Setting a seed, watering, repotting and asking after a plant. */
	private static InteractionResult use(ServerPlayer player, ServerLevel level, InteractionHand hand, BlockPos pos) {
		ItemStack stack = player.getItemInHand(hand);
		String held = CustomItems.idOf(stack);
		Garden garden = GARDEN.get();
		long now = System.currentTimeMillis();
		BlockState target = level.getBlockState(pos);
		Plant plant = nearest(pos, 8);
		if ("repotted_seed".equals(held) && target.getBlock() == soilBlock && nearest(pos.above(), 3) == null && level.getBlockState(pos.above()).isAir()) {
			Plant p = new Plant();
			p.owner = player.getUUID().toString();
			p.x = pos.getX();
			p.y = pos.getY() + 1;
			p.z = pos.getZ();
			p.planted = now;
			garden.plants.add(p);
			if (!player.isCreative()) {
				stack.shrink(1);
			}
			draw(level, p, 0);
			p.shown = 0;
			GARDEN.markDirty();
			Txt.actionBar(player, "&7Set. It is already leaning toward you.");
			Acts.sound(player, "block.moss.place", 1.0, 0.6);
			return InteractionResult.SUCCESS;
		}
		if (plant == null || target.getBlock() != boneBlock && !isFruit(target) && target.getBlock() != soilBlock && target.getBlock() != Blk.of("cc:repotted_sherd").getBlock()) {
			return InteractionResult.PASS;
		}
		if ("repotted_can".equals(held)) {
			if (now - plant.watered < 30_000) {
				Txt.actionBar(player, "&7It is still wet.");
			} else {
				plant.watered = now;
				plant.planted -= 90_000;
				GARDEN.markDirty();
				Sfx.burst(level, new Vec3(plant.x + 0.5, plant.y + 2, plant.z + 0.5), ParticleTypes.FALLING_WATER, 30, 1.0);
				Acts.sound(player, "entity.generic.splash", 1.0, 1.4);
				Txt.actionBar(player, "&7It drinks the red and gets on.");
			}
			return InteractionResult.SUCCESS;
		}
		if ("pure_repotted_sherdstone".equals(held)) {
			int need = plant.tier + 2;
			if (plant.tier >= 3) {
				Txt.actionBar(player, "&7There is no bigger pot.");
			} else if (stack.getCount() < need && !player.isCreative()) {
				Txt.actionBar(player, "&7A bigger pot takes " + need + " Pure Sherdstone.");
			} else {
				if (!player.isCreative()) {
					stack.shrink(need);
				}
				plant.tier++;
				plant.shown = -1;
				GARDEN.markDirty();
				Acts.sound(player, "block.gravel.break", 1.2, 0.7);
				Txt.actionBar(player, "&7Moved into a bigger pot. It was not asked.");
			}
			return InteractionResult.SUCCESS;
		}
		Txt.actionBar(player, "&7Bone plant, pot " + (plant.tier + 1) + " of 4. " + eta(plant, now) + ".");
		return InteractionResult.SUCCESS;
	}

	private void hook() {
		if (armed) {
			return;
		}
		armed = true;
		UseBlockCallback.EVENT.register((player, level, hand, hit) -> {
			if (!(level instanceof ServerLevel world) || !(player instanceof ServerPlayer who) || hand != InteractionHand.MAIN_HAND || !(Copies.of(world) instanceof Repotted)) {
				return InteractionResult.PASS;
			}
			return use(who, world, hand, hit.getBlockPos());
		});
		PlayerBlockBreakEvents.AFTER.register((level, player, pos, state, entity) -> {
			if (!(level instanceof ServerLevel world) || !(player instanceof ServerPlayer who) || state.getBlock() != soilBlock || !(Copies.of(world) instanceof Repotted)
				|| world.getRandom().nextInt(10) != 0) {
				return;
			}
			Gathering.give(who, CustomItems.stack("repotted_seed", 1));
			Txt.actionBar(who, "&7Something small and hard was in the soil.");
		});
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(40, () -> tend(server)));
	}

	private void items() {
		CustomItem.of("repotted_seed", "Bone Seed", ItemKind.MATERIAL, Rarity.COMMON).look(com.civilcraft.items.Look.of(Items.BONE_MEAL).model("flat/repotted_seed"))
			.lore("&7Hard, white and warm. It was in the marrow. It is the same species.", "&8Right click Pot Soil in copy " + label + " to set it.", "&8It grows while you are away.")
			.source(Source.EVENT).sell(40).register();
		CustomItem.of("repotted_can", "Red Watering Can", ItemKind.MATERIAL, Rarity.COMMON).look(com.civilcraft.items.Look.of(Items.BUCKET).model("flat/repotted_can"))
			.lore("&7It was by the bed and you did not put it there. It is full of something red.", "&8Right click a bone plant in copy " + label + " to water it.", "&8Do not drink it.")
			.source(Source.EVENT).sell(30).register();
		ItemTags.file("Copy " + label + " | " + name + ", the garden", "repotted_seed", "repotted_can");
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		self = this;
		kit.block("repotted_sherd", "Cracked Sherd", 1.2, 0, "Terracotta. It has been dropped and it is still going.");
		kit.block("repotted_bone", "Bone Wood", 1.0, 0, "White, hard and grown, not made. It has rings.");
		kit.block("repotted_soil", "Pot Soil", 0.5, 0, "Dark and flecked with something white. Set a seed in it and keep your distance.");
		kit.block("repotted_pith", "Pith", 0.7, 0, "The soft inside of the plant. It is mostly air and mostly red.");
		kit.ore("repotted_sherdstone", "Sherdstone", 0, -20, 150, 0, Items.BRICK, "A broken piece of a pot with the pot still in it.");
		kit.ore("repotted_rootbone", "Rootbone", 1, -40, 130, 0, Items.BONE, "Root that has gone hard. It was the first thing to set.");
		kit.ore("repotted_saucer_tin", "Saucer Tin", 2, -64, 60, 0, Items.IRON_NUGGET, "What the saucer was made of before it was a lake.");
		kit.ore("repotted_pithpearl", "Pithpearl", 3, -64, 10, 2, Items.BONE_MEAL, "A pale bead from the middle of a stem. It is warm.");
		kit.part("repotted_core", "Heart of the Root Ball", Items.BONE_BLOCK, "Packed roots in the shape of the pot they came out of. It still wants a bigger one.");
		boneBlock = Blk.of("cc:repotted_bone").getBlock();
		soilBlock = Blk.of("cc:repotted_soil").getBlock();
		items();

		kit.armour("repotted_cracked", "Cracked Pot", new String[] {"Cracked Pot Helm", "Rootbound Ribs", "Shard Greaves", "Sherd Boots"}, SHERD, 1.0,
				"A pot worn upside down with the crack across it. The roots come out of the crack and grow over the rest.", STRENGTH, 50, CRIT_DAMAGE, 30)
			.two("Rootbound. +50 Defense and +20 Health.", DEFENSE, 50, HEALTH, 20)
			.four("Outgrow: when you are hit and have not been for ten seconds a root grows from the wound and mends 6% of your health. It cuts everything within three blocks for 140. With the whole set worn the roots of this place cannot hold you.", STRENGTH, 50)
			.always(player -> {
				if (player.hasEffect(MobEffects.SLOWNESS) && player.getEffect(MobEffects.SLOWNESS).getAmplifier() >= 5) {
					player.removeEffect(MobEffects.SLOWNESS);
				}
			})
			.on(1, Kit.onHurt("Outgrow", 10, "With the whole set worn, a hit after ten quiet seconds mends 6% of your health and cuts everything within three blocks for 140.", (player, attacker) -> {
				if (Gear.setForm(player, "repotted_cracked") <= 0) {
					return;
				}
				Vec3 at = player.position();
				Acts.heal(player, 0.06);
				Gear.nearby(player.level(), at, 3, Gear.enemies(player)).forEach(each -> act.strike(player, each, 140));
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 3, ParticleTypes.WHITE_ASH, 30);
				Acts.sound(player, "block.rooted_dirt.break", 1.2, 0.9);
			})).make();

		kit.gear("repotted_splitter", "Pot Splitter", ItemKind.SWORD, true, "The wall of a pot cut to an edge. It was a good pot and it split along the line it always meant to.",
			List.of(Kit.click("Split the Pot", 55, 9, "A crack runs ten blocks ahead of you and cuts everything on it for 230. What it cuts is slowed for three seconds.", player -> {
				List<LivingEntity> hit = act.lance(player, SHERD, 10, 2.5, 230);
				hit.forEach(each -> Acts.effect(each, MobEffects.SLOWNESS, 3, 3));
				Acts.sound(player, "block.rooted_dirt.break", 1.2, 0.7);
			})), DAMAGE, 205, STRENGTH, 80, CRIT_DAMAGE, 45, SPEED, 8);
		kit.gear("repotted_graft", "Graft Knife", ItemKind.DAGGER, false, "It joins one thing to another and has never once asked if they wanted to be.",
			List.of(Kit.onHit("Graft", 0, "Every third hit grafts. The target is cut for 150 and you mend 2% of your health.", (player, target) -> {
				int n = GRAFTS.merge(player.getUUID(), 1, Integer::sum);
				if (n >= 3) {
					GRAFTS.put(player.getUUID(), 0);
					act.strike(player, target, 150);
					Acts.heal(player, 0.02);
					Acts.sound(player, "entity.sheep.shear", 1.0, 1.4);
				}
			})), DAMAGE, 150, STRENGTH, 70, CRIT_CHANCE, 20, CRIT_DAMAGE, 60, SPEED, 12);
		kit.gear("repotted_trellis", "Trellis Pole", ItemKind.SPEAR, false, "Something to climb. It does not mind what.",
			List.of(Kit.click("Trellis", 60, 12, "Plants a trellis where you look, up to fourteen blocks off. For four seconds everything within four blocks is drawn toward it and cut for 60 twice a second.", player -> {
				Vec3 at = Acts.aim(player, 14);
				Acts.patch(player, at, PALE, 4.0, 80, each -> {
					act.strike(player, each, 60);
					Vec3 way = at.subtract(each.position());
					if (!Gear.resistsControl(each) && way.lengthSqr() > 0.5) {
						each.setDeltaMovement(way.normalize().scale(0.45));
						each.needsSync = true;
					}
				});
				Sfx.circle(player.level(), at.add(0, 0.5, 0), 4, ParticleTypes.WHITE_ASH, 30);
				Acts.sound(player, "block.moss.place", 1.2, 0.6);
			})), DAMAGE, 178, STRENGTH, 85, SPEED, 10);
		kit.gear("repotted_mallet", "Pot Mallet", ItemKind.MACE, false, "A pot turned over and put on a handle. It is how you get a plant out of one.",
			List.of(Kit.click("Repot", 60, 10, "Brings the pot down on the ground at your feet. Everything within four and a half blocks is cut for 280 and slowed for two seconds.", player -> {
				act.blast(player, player.position(), SHERD, 4.5, 8, 280, hit -> hit.forEach(each -> Acts.effect(each, MobEffects.SLOWNESS, 2, 4)));
				Acts.sound(player, "block.gravel.break", 1.4, 0.6);
			})), DAMAGE, 225, STRENGTH, 95, DEFENSE, 15);
		kit.gear("repotted_siphon", "Sap Siphon", ItemKind.STAFF, false, "A hollow stem on a bulb. Whatever is at the end of it gives up what it was holding.",
			List.of(Kit.click("Siphon", 50, 7, "A line twelve blocks long cuts everything on it for 120. You mend 3% of your health for each thing it cut, up to 9%.", player -> {
				List<LivingEntity> hit = act.lance(player, SAP, 12, 1.5, 120);
				if (!hit.isEmpty()) {
					Acts.heal(player, Math.min(0.09, 0.03 * hit.size()));
				}
				Acts.sound(player, "entity.generic.splash", 1, 0.8);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "repotted_bone_pick", "Bone Pick", "Made from the thing it digs.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "repotted_root_axe", "Root Axe", "Roots are the one wood that fights back.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "repotted_pot_spade", "Pot Spade", "The scoop is the shape of the hole it makes.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "repotted_furrow_hoe", "Furrow Hoe", "For the rows. Nobody is sure who plants them.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "repotted_sap_rod", "Sap Rod", "Red line on a dark cane. What bites is also red.", null, INTELLIGENCE, 20);

		kit.charm("repotted_root_tag", "Root Tag", Items.NAME_TAG, "Tied to the stem. It says what it is and who it is for.",
			"While you stand still you have 120 more Defense.", player -> {
				BlockPos now = player.blockPosition();
				BlockPos was = TAGGED.put(player.getUUID(), now);
				if (was != null && was.equals(now)) {
					act.buff(player, "repotted_tag", 3, DEFENSE, 120);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("repotted_pith_pouch", "Pith Pouch", Items.BONE_MEAL, "A bag of the soft middle. It is damp and it keeps.",
			"While anything holds you in place you mend 4% of your health every two seconds.", player -> {
				if (player.hasEffect(MobEffects.SLOWNESS) && player.getEffect(MobEffects.SLOWNESS).getAmplifier() >= 3 && Acts.every(player, "repotted_pouch", 2)) {
					Acts.heal(player, 0.04);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("repotted_pith_bread", "Pith Bread", Items.BREAD, "It rose by itself and it has not stopped.", "Eat", "Heals 30% of your health and gives 50 more Defense for 20 seconds.", 25, player -> {
			Acts.heal(player, 0.30);
			act.buff(player, "repotted_pith_bread", 20, DEFENSE, 50);
		}, "minecraft:bread", 1, "minecraft:bone_meal", 1);
		kit.food("repotted_sap_flask", "Sap Flask", Items.HONEY_BOTTLE, "Red, sweet and not from any tree you know. It lets go of you when you drink it.", "Drink",
			"Heals 10% of your health, frees you from anything holding you and gives 70 more Strength and 20 more Speed for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.1);
				player.removeEffect(MobEffects.SLOWNESS);
				act.buff(player, "repotted_sap_flask", 30, STRENGTH, 70, SPEED, 20);
			}, "minecraft:glass_bottle", 1, "minecraft:short_grass", 1);
		kit.odd("repotted_grow_bag", "Grow Bag", Items.BONE_MEAL, "Soil, a seed and a promise made on behalf of the seed.",
			Kit.click("Pot Up", 40, 20, "Brings the nearest bone plant within ten blocks on by four minutes, which is a whole stage.", player -> {
				Plant p = nearest(player.blockPosition(), 10);
				if (p == null) {
					Txt.actionBar(player, "&7Nothing here is set.");
					return;
				}
				p.planted -= GROW;
				GARDEN.markDirty();
				Sfx.burst(player.level(), new Vec3(p.x + 0.5, p.y + 1.5, p.z + 0.5), ParticleTypes.HAPPY_VILLAGER, 14, 0.8);
				Acts.sound(player, "block.moss.place", 1.2, 0.5);
			}));

		creatures(kit);
		site("repotted_bench", "The Repotting Bench", 4, "repotted_sprout", "repotted_sprout", "repotted_crock");
		site("repotted_last_pot", "The Last Pot", 3, "repotted_crock", "repotted_tendril", "repotted_sprout");
		site("repotted_tap_room", "The Tap Room", 3, "repotted_tendril", "repotted_sprout", "repotted_crock");
		site("repotted_cactus", "The Shy One", 3, "repotted_sprout", "repotted_crock", "repotted_sprout");
		site("repotted_high_chair", "The High Chair", 3, "repotted_tendril", "repotted_crock", "repotted_sprout");
		kit.loot("repotted_bench", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("repotted_pith_bread", 1, 3, 0.6), Loot.drop("repotted_seed", 1, 2, 0.6), Loot.rare("repotted_root_tag", 0.02));
		kit.loot("repotted_last_pot", Loot.drop("minecraft:string", 3, 9, 0.7), Loot.drop("repotted_sap_flask", 1, 2, 0.5), Loot.drop("repotted_seed", 1, 2, 0.5), Loot.rare("repotted_pith_pouch", 0.02));
		kit.loot("repotted_tap_room", Loot.drop("minecraft:glass_bottle", 2, 6, 0.7), Loot.drop("repotted_sap_flask", 1, 2, 0.5), Loot.drop("repotted_can", 1, 1, 0.3));
		kit.loot("repotted_cactus", Loot.drop("minecraft:red_wool", 3, 9, 0.7), Loot.drop("minecraft:sugar", 4, 12, 0.7), Loot.drop("repotted_pith_bread", 1, 3, 0.6), Loot.rare("repotted_pith_pouch", 0.02));
		kit.loot("repotted_high_chair", Loot.drop("minecraft:bone_meal", 4, 10, 0.7), Loot.drop("repotted_pith_bread", 2, 4, 0.7), Loot.drop("repotted_sap_flask", 1, 2, 0.5), Loot.rare("repotted_root_tag", 0.02));
		// What lies at the end of a climb: in the hut the arm set out, under the pillow, behind the teeth.
		kit.loot("repotted_high", Loot.drop("repotted_seed", 2, 4, 1.0), Loot.drop("repotted_sap_flask", 2, 4, 0.9), Loot.drop("raw_repotted_saucer_tin", 2, 5, 0.8), Loot.drop("raw_repotted_pithpearl", 1, 3, 0.5),
			Loot.rare("repotted_root_tag", 0.06), Loot.rare("repotted_pith_pouch", 0.06));
		kit.loot("repotted_big_pot", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("repotted_sap_flask", 2, 4, 0.8), Loot.drop("repotted_seed", 2, 4, 0.8));
		kit.loot("repotted_the_seed", Loot.drop("repotted_seed", 1, 1, 1.0), Loot.drop("repotted_pith_bread", 2, 4, 0.8));
		kit.loot("repotted_ring_soil", Loot.drop("minecraft:bone_meal", 3, 8, 0.7), Loot.drop("repotted_seed", 1, 3, 0.7));
		kit.loot("repotted_post", Loot.drop("repotted_pith_bread", 2, 4, 0.8), Loot.drop("repotted_sap_flask", 1, 3, 0.7), Loot.drop("repotted_seed", 1, 3, 0.8));
		hook();
	}

	private void creatures(Kit kit) {
		sprout = kit.creature(MobType.define("repotted_sprout", EntityTypes.ZOMBIE).name("Sprout").hp(22).speed(0.95).every(70, mob -> {
			// It marks the ground under you and then a root comes up through it and holds you there.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 9 && player.distanceToSqr(mob) < 196) {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 2.5, 36, PALE).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 2.5) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0));
						Acts.effect(player, MobEffects.SLOWNESS, 3, 5);
					}
				});
				Acts.sound(mob, "block.rooted_dirt.break", 1.2, 0.8);
			}
		}), Look.suit("repotted_sprout").withHead());
		crock = kit.creature(MobType.define("repotted_crock", EntityTypes.ZOMBIE).name("Cracked Pot").hp(30).speed(0.8).scale(1.15).every(90, mob -> {
			// It stops and splits along the crack. Whatever is close is thrown off.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 100) {
				Vec3 at = mob.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 3.5, 22, SHERD).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 3.5) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.08).knockback(0));
						Vec3 away = player.position().subtract(at).normalize();
						player.setDeltaMovement(away.x * 1.1, 0.4, away.z * 1.1);
						player.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(player));
					}
				});
				Acts.sound(mob, "block.pointed_dripstone.drip_water", 1.0, 0.5);
			}
		}), Look.suit("repotted_crock").withHead());
		tendril = kit.creature(MobType.define("repotted_tendril", EntityTypes.ZOMBIE).name("Tendril").hp(38).speed(0.6).scale(1.3).every(80, mob -> {
			// It marks you and then pulls you toward it, hard.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 25 && player.distanceToSqr(mob) < 196) {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 2.2, 26, SAP).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 2.2) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.06).knockback(0));
						Vec3 way = mob.position().subtract(player.position()).normalize();
						player.setDeltaMovement(way.x * 1.4, 0.3, way.z * 1.4);
						player.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(player));
					}
				});
				Acts.sound(mob, "entity.sheep.shear", 1.2, 0.6);
			}
		}), Look.suit("repotted_tendril").withHead());
		walker = kit.creature(MobType.define("repotted_walker", EntityTypes.VINDICATOR).name("Walker").hp(46).speed(1.0).scale(1.15).every(70, mob -> {
			// It digs a hole the size of itself and wants you in it. Everyone in the hole is held.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 256) {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 4.5, 40, SHERD).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 4.5) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.1).knockback(0));
						Acts.effect(player, MobEffects.SLOWNESS, 3, 6);
					}
				});
				Acts.sound(mob, "block.gravel.break", 1.2, 0.5);
			}
		}), Look.suit("repotted_walker").withHead());
		local(sprout, 6);
		local(crock, 4);
		local(tendril, 3);
		hunter(walker);
		body = kit.creature(CopyBoss.body("repotted_root_ball", "The Root Ball", EntityTypes.ZOMBIE, 3.0), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new RootBall(this, level, centre, participants);
	}

	/**
	 * The Root Ball: the packed roots lifted out of the biggest pot, still the shape of the pot, walking on its roots. It wants a bigger
	 * pot and digs one: each Dig In is wider than the last. Squeeze closes rings in on the middle of the pot it has made, Roots runs
	 * lines out of it, Sherds break round the target and in the second half it sits down in its new pot and sets seeds under everyone.
	 */
	private static final class RootBall extends CopyBoss {
		private int digs;

		RootBall(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("repotted_root_tag", 0.06), rare("repotted_pith_pouch", 0.06));
			basicAttack(pct(9), 1.7);
			move(digIn(), 1.8, 16);
			move(squeeze(), 1.6, 12);
			move(circles("Sherds", SHERD, 3.0, 12, Blk.of("cc:repotted_sherd"), target -> {
				List<Vec3> spots = round(target.position(), 4, 4.5, boss().getRandom().nextDouble() * 6);
				spots.add(target.position());
				return spots;
			}), 1.4, 9);
			move(lanes("Roots", PALE, 2.0, 14, target -> {
				Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(boss().position()));
				Vec3 side = new Vec3(-way.z, 0, way.x).scale(4);
				return List.of(boss().position(), boss().position().add(way.scale(28)), boss().position().add(side), boss().position().add(way.scale(28)).add(side));
			}), 1.4, 8);
			move(seeds().fromPhase(2), 1.8, 14);
			move(sitDown().fromPhase(2), 2.0, 22);
			phase(0.6, () -> {
				say("&7The roots lift. It has found where the soil is deepest.");
				call(sprout, 2, 9);
			});
			phase(0.3, () -> {
				say("&7It has made the pot big enough. It sits down in it.");
				call(tendril, 2, 9);
			});
		}

		/** It digs the ground under whoever it is facing into a bowl. Each bowl is wider than the last, to fourteen blocks. */
		private Move digIn() {
			return Move.of("Dig In", (fight, target, windup) -> {
				digs++;
				double r = Math.min(14, 5 + digs * 2.2);
				Vec3 at = target.position();
				Telegraph mark = Telegraph.circle(level(), at, r, windup, SHERD);
				Acts.sound(boss(), "block.gravel.break", 2, 0.5);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(18), 0.7, at);
					com.civilcraft.vfx.Erupt.spikes(level(), at, r, (int) (r * 1.4), Blk.of("cc:repotted_sherd"), new com.civilcraft.vfx.Erupt.Options(2.4f, 0.9f, 12, 6));
				});
			});
		}

		/** Three rings close in one after another on the boss. Stand in the gaps. */
		private Move squeeze() {
			return Move.of("Squeeze", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double r = Math.min(24, 10 + digs * 1.5);
				double[][] bands = {{r - 3, r}, {r - 8, r - 5}, {r - 13, r - 10}};
				for (int i = 0; i < bands.length; i++) {
					Telegraph mark = Telegraph.ring(level(), at, Math.max(1, bands[i][0]), bands[i][1], windup + i * 16, SHERD);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(15), 0.6, at);
						Acts.sound(boss(), "block.gravel.break", 2, 0.6);
					});
				}
			});
		}

		/** A seed is set under everyone and comes up a second later, and again a moment after that. */
		private Move seeds() {
			return Move.of("Seeds", (fight, target, windup) -> {
				List<Vec3> spots = everyone();
				for (int wave = 0; wave < 2; wave++) {
					for (int i = 0; i < spots.size(); i++) {
						Vec3 at = spots.get(i);
						Telegraph mark = Telegraph.circle(level(), at, 2.4, windup + wave * 22 + i * 6, PALE);
						fight.mark(mark, () -> {
							fight.hit(mark, pct(12), 0.5, at);
							Sfx.burst(level(), at.add(0, 1, 0), ParticleTypes.WHITE_ASH, 30, 1.0);
						});
					}
				}
			});
		}

		/** It sits down in its new pot: first the middle, then a ring round it. */
		private Move sitDown() {
			return Move.of("Sit Down", (fight, target, windup) -> {
				Vec3 at = boss().position();
				Telegraph inner = Telegraph.circle(level(), at, 9, windup, SAP);
				Telegraph outer = Telegraph.ring(level(), at, 9, 16, windup + 18, SAP);
				Acts.sound(boss(), "block.rooted_dirt.break", 3, 0.5);
				fight.mark(inner, () -> fight.hit(inner, pct(24), 0.9, at));
				fight.mark(outer, () -> {
					fight.hit(outer, pct(18), 0.6, at);
					Acts.sound(boss(), "block.bell.resonate", 3, 0.5);
				});
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState root = Blk.of("cc:repotted_bone"), pot = Blk.of("cc:repotted_sherd"), soil = Blk.of("cc:repotted_soil"), red = Blk.of("red_terracotta"),
				tip = Blk.of("bone_block"), band = Blk.of("terracotta");
			Body ball = Body.on(boss())
				.block(root, 0, 1.5, 0, 3.0f, 1.0f, 3.0f).block(root, 0, 2.5, 0, 3.8f, 1.0f, 3.8f).block(band, 0, 3.0, 0, 4.0f, 0.2f, 4.0f).block(root, 0, 3.5, 0, 4.4f, 1.0f, 4.4f)
				.block(root, 0, 4.5, 0, 4.8f, 1.0f, 4.8f).block(pot, 0, 5.3, 0, 5.4f, 0.6f, 5.4f).block(soil, 0, 5.7, 0, 4.4f, 0.3f, 4.4f)
				.block(root, 0, 7.0, 0, 0.8f, 3.0f, 0.8f).block(root, 0.9, 8.0, 0, 1.8f, 0.5f, 0.6f).block(root, -0.9, 7.6, 0, 1.6f, 0.5f, 0.6f)
				.block(red, 1.9, 8.4, 0, 0.7f, 0.7f, 0.7f).block(red, -1.8, 8.0, 0, 0.7f, 0.7f, 0.7f).block(tip, 0, 8.7, 0, 0.9f, 0.9f, 0.9f)
				.block(root, 1.4, 0.7, 1.0, 0.5f, 1.6f, 0.5f).block(root, -1.4, 0.7, 1.0, 0.5f, 1.6f, 0.5f).block(root, 1.2, 0.7, -1.2, 0.5f, 1.6f, 0.5f).block(root, -1.2, 0.7, -1.2, 0.5f, 1.6f, 0.5f)
				.block(root, 2.3, 2.2, 0.5, 0.4f, 2.8f, 0.4f).block(root, -2.3, 1.8, -0.4, 0.4f, 2.6f, 0.4f).block(root, 0.6, 1.9, 2.3, 0.4f, 2.4f, 0.4f).block(root, -0.5, 2.0, -2.3, 0.4f, 2.8f, 0.4f);
			ball.start();
			onCleanup(ball::stop);
		}
	}
}
