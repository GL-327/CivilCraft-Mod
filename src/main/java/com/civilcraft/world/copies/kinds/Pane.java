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
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Dresser;
import com.civilcraft.world.copies.land.Ground;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.land.Noise;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.WeakHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy A5, Pane. A reflection in a shop window. Every outline has a faint second edge a few blocks to one side, cut into the ground as
 * a pale ledge. Indoor things stand outdoors: wardrobes, standard lamps and doors with no house. City blocks, parlour rugs, mirrored
 * flats with tall sheets of glass and display terraces under hanging curtains. Somebody walks beside you, one step behind.
 * Subject: one reflection, shop not named.
 */
public final class Pane extends Copy {
	private static final String[] PARTS = {"pavement", "parlour", "silvering", "display"};
	private static final int EDGE = 0xC8E6F0;
	private static final int GHOST = 0x7C98A8;
	private static final Map<UUID, ArrayDeque<Vec3>> TRAIL = new HashMap<>();
	private static final Map<Entity, Vec3> SEEN = new WeakHashMap<>();
	private static MobType shopper;
	private static MobType lamp;
	private static MobType body;

	public Pane() {
		super(Letter.A, 5, "Pane", 0xB8D4E0);
	}

	@Override
	public String subject() {
		return "one reflection, shop not named";
	}

	@Override
	public String subjectPlace() {
		return "pane_shop_window";
	}

	@Override
	public String thinPointPlace() {
		return "pane_clear_pane";
	}

	@Override
	public String postPlace() {
		return "pane_post";
	}

	@Override
	public String arrival() {
		return "It is only a window. Somebody is walking beside you, one step behind.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:kerb_slab", "cc:parquet", "cc:silvering");
	}

	@Override
	public String bossPlace() {
		return "pane_passage";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Frontage(seed);
	}

	/**
	 * The thing only this copy does: a second figure keeps pace beside you, one step back, drawn in light. Now and then it is wrong:
	 * a second set of footsteps, a shop bell a long way off, a notice nobody posted.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		ArrayDeque<Vec3> trail = TRAIL.computeIfAbsent(player.getUUID(), id -> new ArrayDeque<>());
		for (int i = 0; i < 10; i++) {
			Tasks.later(i * 2, () -> {
				if (!player.isAlive() || player.level() != level) {
					return;
				}
				trail.addFirst(player.position());
				while (trail.size() > 4) {
					trail.removeLast();
				}
				Vec3 old = trail.peekLast();
				double yaw = Math.toRadians(player.getYRot());
				Vec3 right = new Vec3(-Math.cos(yaw), 0, -Math.sin(yaw));
				Vec3 at = old.add(right.scale(1.1));
				for (int k = 0; k < 6; k++) {
					Sfx.burst(level, at.add(0, 0.2 + k * 0.28, 0), ParticleTypes.END_ROD, 1, 0.0);
				}
			});
		}
		if (level.getRandom().nextInt(70) == 0) {
			for (int i = 1; i <= 8; i++) {
				Tasks.later(i * 7, () -> {
					double yaw = Math.toRadians(player.getYRot());
					Vec3 side = player.position().add(-Math.cos(yaw) * 1.1, 0, -Math.sin(yaw) * 1.1);
					Acts.sound(level, side, "block.stone.step", 0.7, 0.9);
				});
			}
		}
		if (level.getRandom().nextInt(240) == 0) {
			Acts.sound(level, player.position().add(level.getRandom().nextGaussian() * 30, 0, level.getRandom().nextGaussian() * 30), "block.bell.use", 0.5, 1.9);
		}
		if (level.getRandom().nextInt(900) == 0) {
			Txt.actionBar(player, "&8Closing in five minutes.");
		}
	}

	/**
	 * Four kinds of ground in cells about 230 blocks across. Pavement is a grid of streets with city blocks standing between them at
	 * every height. Parlour rolls like a carpet and has papered walls standing in it. Silvering is flat mirror with pools and tall sheets
	 * of glass. Display climbs in terraces of velvet. Every kind is raised a second time a little to one side and lower, which is the
	 * faint second edge, and the ledge is paved in silver.
	 */
	private static final class Frontage extends Land {
		private static final int BASE = 84;
		private static final int WATER = 77;
		private final BlockState kerb = b("cc:kerb_slab"), parquet = b("cc:parquet"), silver = b("cc:silvering"), velvet = b("cc:window_velvet"), bed = b("bedrock"),
			water = b("water"), road = b("gray_concrete"), line = b("white_concrete"), curb = b("light_gray_concrete"), rug = b("red_wool"), rug2 = b("white_wool"),
			paper = b("white_terracotta"), paper2 = b("pink_terracotta"), skirting = b("dark_oak_planks"), glass = b("glass"), ghost = b("light_gray_stained_glass"),
			bars = b("iron_bars"), black = b("black_concrete"), white = b("white_concrete"), lantern = b("lantern[hanging=true]"), standing = b("lantern"), pot = b("terracotta"),
			wood = b("dark_oak_planks"), seam = b("stripped_dark_oak_log[axis=y]"), wool = b("red_wool"), brass = b("cut_copper"), chain = b("iron_chain[axis=y]"),
			sea = b("sea_lantern"), shade = b("white_stained_glass"), blue = b("light_blue_stained_glass"), stripe = b("white_wool"), post = b("smooth_stone_slab[type=top]"),
			red = b("red_concrete"), gold = b("gold_block"), log = b("birch_log[axis=y]"), leaves = b("azalea_leaves"), doorLow = b("oak_door[facing=south,half=lower,hinge=left]"),
			doorHigh = b("oak_door[facing=south,half=upper,hinge=left]");

		Frontage(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return WATER + 1;
		}

		private double baseAt(int x, int z) {
			return BASE + 8 * Noise.layers(seed ^ 2, x, z, 300, 3);
		}

		/** 0 for a city block, 1 for a street and 2 for the kerb beside it. */
		private int street(int x, int z) {
			int lx = Math.floorMod(x + 20, 64), lz = Math.floorMod(z + 20, 64);
			return lx < 9 || lz < 9 ? 1 : lx < 11 || lz < 11 ? 2 : 0;
		}

		private double own(int kind, int x, int z, double base) {
			switch (kind) {
				case 0 -> {
					int s = street(x, z);
					if (s == 1) {
						return base - 3;
					}
					if (s == 2) {
						return base - 1;
					}
					int lx = Math.floorMod(x + 20, 64), lz = Math.floorMod(z + 20, 64);
					double roll = Noise.unit(Noise.hash(seed ^ 3, Math.floorDiv(x + 20, 64), Math.floorDiv(z + 20, 64)));
					double mass = 2 + roll * roll * 34;
					if (roll > 0.55 && lx > 24 && lx < 52 && lz > 24 && lz < 52) {
						mass += 6;
					}
					return base + mass + 1.2 * Noise.at(seed ^ 4, x, z, 18);
				}
				case 1 -> {
					return base + 3 + 16 * Math.pow(0.5 + 0.5 * Noise.layers(seed ^ 21, x, z, 110, 3), 1.4);
				}
				case 2 -> {
					double p = Noise.at(seed ^ 31, x, z, 90);
					return p > 0.1 ? WATER - 3 - (p - 0.1) * 9 : WATER + 2 + 2 * Noise.layers(seed ^ 32, x, z, 40, 2);
				}
				default -> {
					double s = base + 6 + 46 * Math.pow(0.5 + 0.5 * Noise.layers(seed ^ 41, x, z, 150, 2), 1.3);
					double t = (s - base) / 4, f = Math.floor(t);
					return base + 4 * (f + Noise.step(0.55, 1.0, t - f));
				}
			}
		}

		private final class Here {
			final int kind;
			final double blend;
			final double h;
			final boolean ledge;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 230);
				kind = (int) (cell.roll(1) * 4);
				blend = Noise.step(2, 46, cell.edge());
				double base = baseAt(x, z);
				double own = own(kind, x, z, base);
				double echo = own(kind, x - 3, z - 2, base) - 3.5;
				ledge = echo > own + 0.5;
				h = Noise.mix(base, Math.max(own, echo), blend);
			}

			int top() {
				return (int) Math.round(h);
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
			c.fill(c.minY + 1, top, kerb);
			for (int y = c.minY + 2; y < top - 3; y++) {
				int m = Math.floorMod(y * 3 + (int) (c.x * 0.2 + c.z * 0.1), 29);
				if (m < 2) {
					c.set(y, silver);
				} else if (Math.floorMod(y * 2 + c.x / 7, 41) < 2) {
					c.set(y, parquet);
				}
			}
			// The reflection hall: a flat floor of silver and a ceiling that is the hills above turned upside down.
			double hall = Noise.at(seed ^ 51, c.x, c.z, 160);
			if (hall > 0.18) {
				int ceil = 50 - (int) Math.max(-4, Math.min(18, (h.h - BASE) * 0.5));
				if (ceil < top - 6) {
					boolean pillar = Math.floorMod(c.x, 30) < 3 && Math.floorMod(c.z, 30) < 3;
					if (!pillar) {
						c.fill(-2, ceil, b("air"));
					}
					c.set(-3, silver);
				}
			}
			switch (h.kind) {
				case 0 -> {
					int s = street(c.x, c.z);
					if (s == 1) {
						c.set(top, Math.floorMod(c.x + 20, 64) == 4 && Math.floorMod(c.z, 4) < 2 || Math.floorMod(c.z + 20, 64) == 4 && Math.floorMod(c.x, 4) < 2 ? line : road);
					} else if (s == 2) {
						c.set(top, curb);
					} else {
						for (int y = top - 40; y < top; y++) {
							if (Math.floorMod(y, 9) == 0) {
								c.set(y, curb);
							}
						}
						c.set(top, kerb);
					}
				}
				case 1 -> {
					c.set(top, parquet);
					Noise.Cell rg = Noise.cell(seed ^ 25, c.x, c.z, 70);
					if (rg.roll(1) < 0.4 && rg.distance() < 15) {
						c.set(top, (int) (rg.distance() / 3) % 2 == 0 ? rug : rug2);
					}
					Noise.Cell wall = Noise.cell(seed ^ 26, c.x, c.z, 95);
					if (wall.edge() < 1.6 && wall.roll(2) < 0.55 && h.blend > 0.7) {
						int tall = 16 + (int) (wall.roll(3) * 18), along = Math.floorMod(c.x * 3 + c.z * 5, 29), win = Math.floorMod(c.x * 3 + c.z * 5, 17);
						for (int k = 1; k <= tall; k++) {
							if (along < 5 && k < 10 || win < 6 && k >= 12 && k <= 16) {
								continue;
							}
							c.set(top + k, k <= 2 || k == 7 || k == tall ? skirting : Math.floorMod(c.x + c.z, 4) < 2 ? paper : paper2);
						}
					}
				}
				case 2 -> {
					c.set(top, silver);
					if (top < WATER) {
						c.fill(top + 1, WATER, water);
					}
					Noise.Cell pc = Noise.cell(seed ^ 61, c.x, c.z, 100);
					if (pc.roll(1) < 0.7 && h.blend > 0.6 && top >= WATER) {
						double ang = pc.roll(2) * Math.PI, ux = Math.cos(ang), uz = Math.sin(ang), dx = c.x - pc.x(), dz = c.z - pc.z();
						double u = dx * ux + dz * uz, v = -dx * uz + dz * ux, len = 14 + pc.roll(3) * 14;
						int tall = 36 + (int) (pc.roll(4) * 50);
						if (Math.abs(v) < 1.0 && Math.abs(u) < len) {
							for (int k = 1; k <= tall; k++) {
								boolean rim = Math.abs(u) > len - 1.5 || k > tall - 2, mullion = Math.abs(u) < 0.6;
								boolean hole = u > -6 && u < -2 && k > 10 && k < 24;
								if (!hole) {
									c.set(top + k, rim || mullion ? silver : glass);
								}
							}
						} else if (Math.abs(v - 4) < 1.0 && Math.abs(u - 3) < len - 2) {
							for (int k = 1; k <= tall * 0.8; k++) {
								c.set(top + k, k > tall * 0.8 - 2 ? silver : ghost);
							}
						}
					}
				}
				default -> {
					c.set(top, velvet);
					c.fill(top - 3, top - 1, velvet);
				}
			}
			if (h.ledge && h.kind != 2) {
				c.set(top, silver);
			}
		}

		// Things from indoors, left out.

		private void lamp(Dresser d, int x, int y, int z) {
			d.post(x, y, z, 9, bars);
			d.set(x + 1, y + 8, z, bars);
			d.set(x + 2, y + 8, z, bars);
			d.set(x + 2, y + 7, z, lantern);
			d.set(x, y + 9, z, standing);
		}

		private void shelter(Dresser d, int x, int y, int z) {
			d.post(x, y, z, 4, bars);
			d.post(x + 5, y, z, 4, bars);
			for (int i = 0; i <= 5; i++) {
				d.set(x + i, y + 4, z, post);
				d.set(x + i, y + 4, z + 1, post);
			}
			for (int i = 1; i <= 4; i++) {
				for (int j = 0; j < 4; j++) {
					d.set(x + i, y + j, z, glass);
				}
			}
			d.set(x + 2, y, z + 1, b("oak_slab[type=bottom]"));
			d.set(x + 3, y, z + 1, b("oak_slab[type=bottom]"));
		}

		/** A shop front with no shop: dark frame, a bay of glass, a striped awning and a second frame one step off. */
		private void shopfront(Dresser d, int x, int y, int z) {
			for (int i = 0; i < 9; i++) {
				for (int j = 0; j < 8; j++) {
					boolean edge = i == 0 || i == 8 || j == 0 || j == 7 || i == 4 && j > 2;
					d.set(x + i, y + j, z, edge ? black : blue);
					if (i > 0 && i < 8 && j > 0 && j < 7 && i != 4) {
						d.set(x + i + 1, y + j, z + 2, ghost);
					}
				}
			}
			for (int i = -1; i <= 9; i++) {
				for (int k = 1; k <= 3; k++) {
					d.set(x + i, y + 8 - k, z - k, Math.floorMod(i, 2) == 0 ? wool : stripe);
				}
			}
			d.set(x + 3, y, z, b("air"));
			d.set(x + 3, y + 1, z, b("air"));
			d.set(x + 3, y, z, doorLow);
			d.set(x + 3, y + 1, z, doorHigh);
		}

		private void wardrobe(Dresser d, int x, int y, int z) {
			for (int i = 0; i < 4; i++) {
				for (int j = 0; j < 9; j++) {
					for (int k = 0; k < 2; k++) {
						d.set(x + i, y + j, z + k, k == 0 && (i == 1 || i == 2) && j > 0 && j < 8 ? seam : wood);
					}
				}
			}
			d.set(x + 1, y + 4, z - 1, bars);
			d.set(x + 2, y + 4, z - 1, bars);
			for (int i = -1; i <= 4; i++) {
				d.set(x + i, y + 9, z, b("dark_oak_slab[type=bottom]"));
			}
		}

		private void sofa(Dresser d, int x, int y, int z) {
			for (int i = 0; i < 5; i++) {
				d.set(x + i, y, z, wool);
				d.set(x + i, y, z + 1, wool);
				d.set(x + i, y + 1, z + 1, wool);
				d.set(x + i, y + 2, z + 1, i == 0 || i == 4 ? wool : b("red_carpet"));
			}
			d.set(x, y + 1, z, wool);
			d.set(x + 4, y + 1, z, wool);
		}

		private void standard(Dresser d, int x, int y, int z) {
			d.post(x, y, z, 7, bars);
			d.set(x, y + 6, z, sea);
			d.disc(x, y + 7, z, 2.2, false, shade);
			d.disc(x, y + 8, z, 1.3, false, shade);
			d.disc(x, y, z, 1.4, false, black);
		}

		private void doorway(Dresser d, int x, int y, int z) {
			for (int j = 0; j < 5; j++) {
				d.set(x, y + j, z, wood);
				d.set(x + 2, y + j, z, wood);
			}
			d.set(x + 1, y + 4, z, wood);
			d.set(x + 1, y, z, doorLow);
			d.set(x + 1, y + 1, z, doorHigh);
		}

		private void chandelier(Dresser d, int x, int y, int z) {
			d.post(x, y + 28, z, 6, chain);
			d.disc(x, y + 27, z, 3.2, false, brass);
			d.disc(x, y + 27, z, 1.8, false, b("air"));
			for (int i = 0; i < 4; i++) {
				double a = i * Math.PI / 2;
				d.set((int) Math.round(x + Math.cos(a) * 3), y + 26, (int) Math.round(z + Math.sin(a) * 3), lantern);
			}
		}

		private void mannequin(Dresser d, int x, int y, int z) {
			d.disc(x, y, z, 2, false, black);
			d.post(x, y + 1, z, 4, white);
			d.blob(x, y + 6, z, 1.3, 1.9, 0.9, 0, false, white);
			d.blob(x, y + 9, z, 0.9, 1.0, 0.9, 0, false, white);
			d.beam(x + 1, y + 7, z, x + 3, y + 4, z + 1, 0.5, 0.5, white);
			d.beam(x - 1, y + 7, z, x - 3, y + 5, z, 0.5, 0.5, white);
		}

		@Override
		public void dress(Dresser d) {
			// Pavement: street lamps, shelters, post boxes and whole shop fronts with nothing behind them.
			d.scatter(0.7, 0, (x, y, z) -> lamp(d, x, y, z));
			d.scatter(0.15, 0, (x, y, z) -> shelter(d, x, y, z));
			d.scatter(0.3, 0, (x, y, z) -> {
				d.post(x, y, z, 3, red);
				d.set(x, y + 3, z, b("red_concrete_powder"));
			});
			d.scatter(0.22, 0, (x, y, z) -> shopfront(d, x, y, z));
			// Parlour: wardrobes, sofas, standard lamps, doors with no house, potted trees and chandeliers hung from nothing.
			d.scatter(0.3, 1, (x, y, z) -> wardrobe(d, x, y, z));
			d.scatter(0.3, 1, (x, y, z) -> sofa(d, x, y, z));
			d.scatter(0.7, 1, (x, y, z) -> standard(d, x, y, z));
			d.scatter(0.25, 1, (x, y, z) -> doorway(d, x, y, z));
			d.scatter(0.3, 1, (x, y, z) -> {
				d.disc(x, y, z, 1.6, false, pot);
				d.disc(x, y + 1, z, 1.6, false, pot);
				d.tree(x, y + 2, z, 6, 3.4, log, leaves);
			});
			d.scatter(0.2, 1, (x, y, z) -> chandelier(d, x, y, z));
			// Silvering: frames with a ghost frame beside them, mirrored lumps and glass shards in pairs.
			d.scatter(0.12, 2, (x, y, z) -> {
				double a = d.range(0.0, Math.PI);
				d.arch(x, y, z, a, 16, 18, 1.2, silver);
				d.arch(x + 3, y, z + 2, a, 16, 15, 0.8, ghost);
			});
			d.scatter(0.5, 2, (x, y, z) -> {
				double r = d.range(1.6, 3.2);
				d.blob(x, y + 1, z, r, r * 0.8, r, 0.3, false, silver);
				d.blob(x + 3, y, z + 2, r * 0.7, r * 0.5, r * 0.7, 0.3, true, ghost);
			});
			d.scatter(0.6, 2, (x, y, z) -> {
				int n = d.range(4, 9);
				d.spike(x, y, z, 1.0, n, d.range(-1.0, 1.0), d.range(-1.0, 1.0), glass);
				d.spike(x + 3, y, z + 2, 0.7, n - 2, d.range(-1.0, 1.0), d.range(-1.0, 1.0), ghost);
			});
			// Display: mannequins in groups, spotlights, floating curtains on rails and round daises.
			d.scatter(0.4, 3, (x, y, z) -> {
				int n = d.range(3, 5);
				for (int i = 0; i < n; i++) {
					int px = x + d.range(-5, 5), pz = z + d.range(-5, 5);
					mannequin(d, px, d.land.surface(px, pz) + 1, pz);
				}
			});
			d.scatter(0.5, 3, (x, y, z) -> {
				d.post(x, y, z, 12, black);
				d.beam(x, y + 12, z, x + 3, y + 14, z, 0.6, 0.6, black);
				d.set(x + 3, y + 13, z, lantern);
				d.set(x + 3, y + 12, z, sea);
			});
			d.scatter(0.25, 3, (x, y, z) -> {
				for (int i = -3; i <= 3; i++) {
					d.set(x + i, y + 24, z, bars);
					d.hang(x + i, y + 23, z, 14 + Math.floorMod(i, 2) * 3, wool);
				}
			});
			d.scatter(0.2, 3, (x, y, z) -> {
				d.disc(x, y, z, 6, false, velvet);
				d.disc(x, y + 1, z, 4, false, velvet);
				d.disc(x, y + 1, z, 6, false, gold);
				d.disc(x, y + 1, z, 5, false, velvet);
				d.disc(x, y + 2, z, 1.2, false, gold);
				d.post(x, y + 3, z, 2, white);
			});
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		kit.block("kerb_slab", "Kerb Slab", 1.2, 0, "Paving, cut square, laid with a gap for the rain. There is no rain here.");
		kit.block("parquet", "Parquet", 1.0, 0, "A floor made to be walked on indoors. It has been walked on outdoors a long time.");
		kit.block("silvering", "Silvering", 1.1, 1, "The backing of a mirror, without the mirror. It still shows you, a little.");
		kit.block("window_velvet", "Window Velvet", 0.6, 0, "Display cloth. Nothing has ever been laid on it for long.");
		kit.block("plate_glass", "Plate Glass", 0.4, 0, "Clear enough that people walked into it. It is kept by the window it was made for.");
		kit.ore("gleam", "Gleam", 0, -30, 130, 0, Items.AMETHYST_SHARD, "Light that hit something and went back. It left a little of itself on the way.");
		kit.ore("tain", "Tain", 1, -50, 100, 0, Items.IRON_NUGGET, "What goes on the back of the glass. Without it you see through. With it you see yourself.");
		kit.ore("bevelite", "Bevelite", 2, -64, 40, 3, Items.GLOWSTONE_DUST, "Cut at an angle so the edge catches. Every piece has been cut twice.");
		kit.ore("ghosting", "Ghosting", 3, -64, 10, 1, Items.ECHO_SHARD, "The pale copy beside a bright thing. Pick it up and the bright thing is a little dimmer.");
		kit.part("second_edge", "Second Edge", Items.AMETHYST_SHARD, "The line that sits just beside every outline. This one came away in the hand.");

		kit.armour("shopfront", "Shopfront", new String[] {"Awning Cap", "Window Plate", "Sill Greaves", "Step Boots"}, 0x3E6B58, 1.0,
				"Painted wood and plate glass in a dark green frame, with a blind rolled down the back.", DEFENSE, 40, HEALTH, 60)
			.two("Plate Glass. +40 Defense and +30 Health.", DEFENSE, 40, HEALTH, 30)
			.four("Afterimage: whatever hits you is hit back 1.5 seconds later for 450. Once every six seconds.", STRENGTH, 40)
			.on(1, Kit.onHurt("Afterimage", 6, "With the whole set worn, whatever hits you is hit back 1.5 seconds later for 450.", (player, attacker) -> {
				if (Gear.setForm(player, "shopfront") <= 0 || attacker == null) {
					return;
				}
				Tasks.later(30, () -> {
					if (attacker.isAlive() && player.isAlive()) {
						act.strike(player, attacker, 450);
						Sfx.burst(player.level(), attacker.getEyePosition(), ParticleTypes.END_ROD, 8, 0.2);
						Acts.sound(player, "block.amethyst_block.chime", 1.0, 0.7);
					}
				});
			})).winged().make();

		kit.gear("casement_blade", "Casement Blade", ItemKind.SWORD, true, "A window frame with the glass left in. Swing it and the glass swings a little after.",
			List.of(Kit.click("Two Panes", 60, 9, "Strikes the ground four blocks across in front of you for 200. A pale copy of the same strike lands in the same place a moment later for 200.", player -> {
				Vec3 at = player.position().add(com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(3.5));
				act.blast(player, at, EDGE, 4, 12, 200, hit -> Acts.sound(player, "block.glass.break", 0.8, 1.4));
				Tasks.later(20, () -> act.blast(player, at, GHOST, 4, 12, 200, hit -> Sfx.burst(player.level(), at.add(0, 1, 0), ParticleTypes.END_ROD, 12, 0.3)));
			})), DAMAGE, 205, STRENGTH, 85, CRIT_DAMAGE, 40, DEFENSE, 20);
		kit.gear("glass_cutter", "Glass Cutter", ItemKind.DAGGER, false, "A wheel of hard steel on a short handle. It scores. The glass does the rest, later.",
			List.of(Kit.click("Step Behind", 40, 6, "Steps behind the nearest enemy within twelve blocks and cuts it for 320.", player -> {
				ServerLevel level = player.level();
				List<LivingEntity> near = new ArrayList<>(Gear.nearby(level, player.position(), 12, Gear.enemies(player)));
				near.sort((a, b) -> Double.compare(a.distanceToSqr(player), b.distanceToSqr(player)));
				if (near.isEmpty()) {
					return;
				}
				LivingEntity target = near.get(0);
				Vec3 spot = target.position().subtract(com.civilcraft.slayer.Kit.flat(target.getLookAngle()).scale(1.5));
				player.teleportTo(spot.x, target.getY(), spot.z);
				act.strike(player, target, 320);
				Sfx.burst(level, spot.add(0, 1, 0), ParticleTypes.END_ROD, 10, 0.2);
				Acts.sound(player, "block.glass.break", 0.7, 1.8);
			})), DAMAGE, 150, CRIT_CHANCE, 20, SPEED, 12);
		kit.gear("peephole_bow", "Peephole Bow", ItemKind.BOW, false, "Strung across a door viewer. What it shoots is always a little behind what it hit.",
			List.of(Kit.onHit("Parallax", 0, "Whatever the arrow hits is hit again a second later by its own afterimage for 120.", (player, target) -> Tasks.later(20, () -> {
				if (target.isAlive()) {
					act.strike(player, target, 120);
					Sfx.burst(player.level(), target.getEyePosition(), ParticleTypes.END_ROD, 6, 0.2);
				}
			}))), DAMAGE, 172, STRENGTH, 70, CRIT_CHANCE, 10);
		kit.gear("roller_maul", "Roller Maul", ItemKind.MACE, false, "A shop shutter rolled up tight and put on a pole. It comes down the same way.",
			List.of(Kit.click("Shutter Down", 55, 9, "Slams the ground four and a half blocks across in front of you for 250 and slows everything caught almost to a stop for three seconds.", player -> {
				Vec3 at = player.position().add(com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(3));
				act.blast(player, at, GHOST, 4.5, 12, 250, hit -> {
					hit.forEach(each -> {
						if (!Gear.resistsControl(each)) {
							Acts.effect(each, MobEffects.SLOWNESS, 3, 3);
						}
					});
					Acts.sound(player, "block.iron_trapdoor.close", 1.4, 0.6);
				});
			})), DAMAGE, 236, STRENGTH, 95, DEFENSE, 25);
		kit.gear("vanity_mirror", "Vanity Mirror", ItemKind.STAFF, false, "Silver on one side and a handle on the other. It is very hard to look away from.",
			List.of(Kit.click("Turn the Glass", 70, 10, "Throws a flash down a lane 18 blocks long. Everything in it is cut for 140 and blinded for four seconds.", player -> {
				act.lance(player, 0xF4FBFF, 18, 1.6, 140).forEach(each -> Acts.effect(each, MobEffects.BLINDNESS, 4, 0));
				Acts.sound(player, "block.amethyst_block.resonate", 1.0, 1.8);
			})), DAMAGE, 80, INTELLIGENCE, 230);

		kit.tool(ItemKind.PICKAXE, "glazier_pick", "Glazier's Pick", "A diamond-tipped scoring pick. It finds a flaw in anything.",
			Kit.click("Look Through", 30, 20, "Gives you night vision for 15 seconds and draws a line of light to each of the eight nearest ores of this world within twelve blocks.", player -> {
				ServerLevel level = player.level();
				Set<net.minecraft.world.level.block.Block> ores = new HashSet<>();
				ores().forEach(ore -> ores.add(Blk.of("cc:" + ore.blockId()).getBlock()));
				BlockPos mid = player.blockPosition();
				List<BlockPos> found = new ArrayList<>();
				for (BlockPos each : BlockPos.betweenClosed(mid.offset(-12, -12, -12), mid.offset(12, 12, 12))) {
					if (ores.contains(level.getBlockState(each).getBlock())) {
						found.add(each.immutable());
					}
				}
				found.sort((a, b) -> Double.compare(a.distSqr(mid), b.distSqr(mid)));
				for (int i = 0; i < Math.min(8, found.size()); i++) {
					Sfx.line(level, player.getEyePosition().add(0, -0.3, 0), Vec3.atCenterOf(found.get(i)), ParticleTypes.END_ROD, 1.0);
				}
				Acts.effect(player, MobEffects.NIGHT_VISION, 15, 0);
				Acts.sound(player, "block.amethyst_block.chime", 1.0, 1.2);
			}));
		kit.tool(ItemKind.TOOL_AXE, "blind_axe", "Blind Axe", "For cutting down what hangs in a window. It folds up afterwards.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "putty_spade", "Putty Spade", "A flat blade for lifting old putty. It lifts everything else the same way.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "squeegee_hoe", "Squeegee Hoe", "One long pull and the row is clear.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "curtain_rod", "Curtain Rod", "The line runs through rings. What bites has been hung up to dry.", null, INTELLIGENCE, 20);

		kit.charm("door_chime", "Door Chime", Items.CLOCK, "It rings when somebody comes in. It rings a moment before.",
			"While an enemy is within ten blocks you have 60 more Speed.", player -> {
				if (!Gear.nearby(player.level(), player.position(), 10, Gear.enemies(player)).isEmpty()) {
					act.buff(player, "door_chime", 1, SPEED, 60);
				}
			}, HEALTH, 30, SPEED, 10);
		kit.charm("closing_sticker", "Closing Sticker", Items.NAME_TAG, "Everything must go. It has been on the glass so long the shop behind it is gone.",
			"Below half health you have 70 more Defense and 25 more Speed.", player -> {
				if (Vitals.hp(player) < Vitals.maxHp(player) * 0.5) {
					act.buff(player, "closing_sticker", 1, DEFENSE, 70, SPEED, 25);
				}
			}, HEALTH, 40, DEFENSE, 10);
		kit.food("iced_bun", "Iced Bun", Items.BREAD, "From the baker's window. The icing is set hard and the bun inside is real.", "Eat", "Heals 30% of your health and gives 40 more Strength for 20 seconds.", 25, player -> {
			Acts.heal(player, 0.3);
			act.buff(player, "iced_bun", 20, STRENGTH, 40);
		}, "minecraft:wheat", 3, "minecraft:sugar", 1);
		kit.food("tea_on_the_sill", "Tea on the Sill", Items.HONEY_BOTTLE, "Still warm. Somebody has just left the room.", "Drink",
			"Gives 60 more Intelligence and 25 more Speed for 30 seconds and puts you out if you are on fire.", 40, player -> {
				act.buff(player, "tea_on_the_sill", 30, INTELLIGENCE, 60, SPEED, 25);
				player.clearFire();
			}, "minecraft:glass_bottle", 1, "minecraft:sweet_berries", 2);
		kit.odd("fitting_curtain", "Fitting Room Curtain", Items.FEATHER, "A rail, six rings and a curtain that does not quite reach the floor. Nobody looks under it.",
			Kit.click("Step Behind the Curtain", 0, 45, "You cannot be seen for four seconds and everything within 20 blocks that was hunting you loses you.", player -> {
				ServerLevel level = player.level();
				Acts.effect(player, MobEffects.INVISIBILITY, 4, 0);
				for (LivingEntity each : Gear.nearby(level, player.position(), 20, Gear.enemies(player))) {
					if (each instanceof Mob mob && mob.getTarget() == player) {
						mob.setTarget(null);
					}
				}
				Sfx.burst(level, player.position().add(0, 1, 0), ParticleTypes.CLOUD, 12, 0.1);
				Acts.sound(player, "block.wool.break", 1.0, 0.8);
			}));

		creatures(kit);
		site("pane_showroom", "The Showroom", 4, "pane_shopper", "pane_shopper", "pane_lamp");
		site("pane_rocking_horse", "The Rocking Horse", 3, "pane_shopper", "pane_lamp", "pane_shopper");
		site("pane_gramophone", "The Gramophone", 3, "pane_lamp", "pane_shopper", "pane_lamp");
		site("pane_arcade", "The Arcade", 3, "pane_lamp", "pane_shopper", "pane_shopper");
		kit.loot("pane_showroom", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("iced_bun", 1, 3, 0.6), Loot.rare("door_chime", 0.02));
		kit.loot("pane_rocking_horse", Loot.drop("minecraft:paper", 2, 6, 0.7), Loot.drop("iced_bun", 1, 2, 0.6), Loot.drop("plate_glass", 2, 6, 0.4), Loot.rare("door_chime", 0.02));
		kit.loot("pane_gramophone", Loot.drop("minecraft:gold_nugget", 3, 12, 0.7), Loot.drop("tea_on_the_sill", 1, 2, 0.5), Loot.drop("iced_bun", 1, 1, 0.4), Loot.rare("closing_sticker", 0.02));
		kit.loot("pane_arcade", Loot.drop("minecraft:paper", 4, 12, 0.8), Loot.drop("tea_on_the_sill", 1, 2, 0.5), Loot.rare("closing_sticker", 0.02));
		kit.loot("pane_passage", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("tea_on_the_sill", 2, 4, 0.8));
		// Not placed yet: the subject site, the thin point and the post. Their tables wait here for the hooks.
		kit.loot("pane_shop_window", Loot.drop("plate_glass", 6, 14, 1.0), Loot.drop("iced_bun", 1, 2, 0.8));
		kit.loot("pane_clear_pane", Loot.drop("minecraft:paper", 2, 6, 0.9), Loot.drop("tea_on_the_sill", 1, 2, 0.5));
		kit.loot("pane_post", Loot.drop("minecraft:iron_ingot", 2, 6, 0.7), Loot.drop("tea_on_the_sill", 1, 3, 0.7), Loot.drop("iced_bun", 1, 3, 0.7));
	}

	private void creatures(Kit kit) {
		shopper = kit.creature(MobType.define("pane_shopper", EntityTypes.ZOMBIE).name("Shopper").hp(26).speed(1.0).every(10, mob -> {
			// It keeps one step behind while you walk and only comes at you once you stop.
			Player near = mob.level().getNearestPlayer(mob, 16);
			if (near instanceof ServerPlayer player) {
				Vec3 was = SEEN.put(player, player.position());
				if (was != null && was.distanceToSqr(player.position()) > 0.04) {
					mob.setTarget(null);
					Vec3 spot = player.position().subtract(com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(2.2));
					mob.getNavigation().moveTo(spot.x, spot.y, spot.z, 1.1);
				}
			}
		}), Look.suit("pane_shopper").withHead());
		lamp = kit.creature(MobType.define("pane_lamp", EntityTypes.ZOMBIE).name("Standard Lamp").hp(34).speed(0.9).every(60, mob -> {
			// It switches on and whoever is near is lit for a moment, with a second shadow.
			if (mob.getTarget() != null) {
				ServerLevel level = (ServerLevel) mob.level();
				Sfx.burst(level, mob.position().add(0, 2.4, 0), ParticleTypes.END_ROD, 8, 0.2);
				Acts.sound(mob, "block.lever.click", 1.0, 1.6);
				for (ServerPlayer each : level.players()) {
					if (each.distanceToSqr(mob) < 100) {
						Acts.effect(each, MobEffects.GLOWING, 3, 0);
					}
				}
			}
		}), Look.suit("pane_lamp").withHead());
		MobType behind = kit.creature(MobType.define("pane_behind", EntityTypes.VINDICATOR).name("The One Behind").hp(44).speed(1.1).scale(1.05).every(50, mob -> {
			// It marks where you stand and, when the mark goes off, steps in behind you whether it hit or not.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 9 && player.distanceToSqr(mob) < 576) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 at = player.position();
				Telegraph.circle(level, at, 2.4, 26, EDGE).onFire(() -> {
					if (!player.isAlive() || !mob.isAlive()) {
						return;
					}
					if (player.position().distanceTo(at) <= 2.4) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.12).knockback(0));
					}
					Vec3 spot = player.position().subtract(com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(1.6));
					mob.teleportTo(spot.x, player.getY(), spot.z);
				});
				Acts.sound(mob, "block.amethyst_block.chime", 1.0, 0.6);
			}
		}), Look.suit("pane_behind").withHead());
		local(shopper, 6);
		local(lamp, 3);
		hunter(behind);
		body = kit.creature(CopyBoss.body("pane_last_passer", "The Last Passer-by", EntityTypes.ZOMBIE, 2.8), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new LastPasser(this, level, centre, participants);
	}

	/**
	 * The Last Passer-by: whoever walked past the window on the day and was caught in it. It stays a step behind everyone, marks the
	 * place you have just left, throws a second line a beat after the first and strikes the mirror image of where you stand. Late in the
	 * fight it steps out of its own outline and there are two of it.
	 */
	private static final class LastPasser extends CopyBoss {
		LastPasser(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("closing_sticker", 0.08), rare("door_chime", 0.04));
			basicAttack(pct(10), 1.7);
			move(stepBehind(), 1.6, 11);
			move(secondEdge(), 1.8, 13);
			move(reflection(), 1.6, 12);
			move(circles("Shards", EDGE, 3, 15, Blk.of("glass"), target -> round(target.position(), 4, 5.5, boss().getRandom().nextDouble() * 6)), 1.4, 9);
			move(lanes("Passing Through", GHOST, 2.0, 18, target -> {
				List<Vec3> ends = new ArrayList<>();
				for (Vec3 each : everyone()) {
					Vec3 way = com.civilcraft.slayer.Kit.flat(each.subtract(boss().position()));
					ends.add(boss().position());
					ends.add(boss().position().add(way.scale(30)));
				}
				return ends;
			}), 1.4, 8);
			move(doubling().fromPhase(2), 2.0, 20);
			phase(0.5, () -> {
				say("&7It steps out of its own outline. It is still in it.");
				call(shopper, 2, 9);
			});
			phase(0.25, () -> {
				say("&7Two of everything. One of them is a lamp.");
				call(lamp, 2, 10);
			});
		}

		/** A mark where each person has just been standing, two blocks behind them. It lands where they were. */
		private Move stepBehind() {
			return Move.of("Step Behind", (fight, target, windup) -> {
				for (ServerPlayer each : fight.present()) {
					Vec3 at = each.position().subtract(com.civilcraft.slayer.Kit.flat(each.getLookAngle()).scale(2.2));
					Telegraph mark = Telegraph.circle(level(), at, 3, windup, EDGE);
					fight.mark(mark, () -> fight.hit(mark, pct(18), 0.7, at));
				}
				Acts.sound(boss(), "block.amethyst_block.chime", 1.5, 0.6);
			});
		}

		/** A lane at everyone and a thinner one a few blocks to the side, a beat later. The first is the safe way to stand for the second. */
		private Move secondEdge() {
			return Move.of("Second Edge", (fight, target, windup) -> {
				Vec3 from = boss().position();
				for (ServerPlayer each : fight.present()) {
					Vec3 way = com.civilcraft.slayer.Kit.flat(each.position().subtract(from)), side = new Vec3(-way.z, 0, way.x);
					for (int i = 0; i < 2; i++) {
						int n = i;
						Vec3 a = from.add(side.scale(n * 4.0)), z = a.add(way.scale(28));
						Telegraph mark = Telegraph.line(level(), a, z, n == 0 ? 2.2 : 1.6, windup + n * 18, n == 0 ? EDGE : GHOST);
						fight.mark(mark, () -> fight.hit(mark, pct(n == 0 ? 17 : 12), 0.5, a));
					}
				}
				Acts.sound(boss(), "block.glass.break", 1.5, 0.7);
			});
		}

		/** Where you stand and where your reflection stands, across the middle of the room. Both land. */
		private Move reflection() {
			return Move.of("Reflection", (fight, target, windup) -> {
				Vec3 mid = centre();
				for (ServerPlayer each : fight.present()) {
					Vec3 real = each.position(), image = mid.add(mid.subtract(real));
					for (int i = 0; i < 2; i++) {
						Vec3 at = i == 0 ? real : image;
						Telegraph mark = Telegraph.circle(level(), at, 3.2, windup + i * 10, i == 0 ? EDGE : GHOST);
						fight.mark(mark, () -> fight.hit(mark, pct(20), 0.6, at));
					}
				}
				Acts.sound(boss(), "block.amethyst_block.resonate", 1.5, 0.8);
			});
		}

		/** It and its image across the middle each throw a ring. There is a gap in the middle of each. */
		private Move doubling() {
			return Move.of("Doubling", (fight, target, windup) -> {
				Vec3 one = boss().position(), two = centre().add(centre().subtract(one));
				for (int i = 0; i < 2; i++) {
					Vec3 at = i == 0 ? one : two;
					Telegraph mark = Telegraph.ring(level(), at, 3, 9, windup + i * 12, i == 0 ? EDGE : GHOST);
					fight.mark(mark, () -> fight.hit(mark, pct(28), 0.8, at));
				}
				Acts.sound(boss(), "block.bell.resonate", 2, 1.4);
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState glass = Blk.of("light_blue_stained_glass"), ghost = Blk.of("light_gray_stained_glass"), frame = Blk.of("stripped_dark_oak_log"), silver = Blk.of("cc:silvering"),
				dark = Blk.of("black_concrete"), white = Blk.of("white_concrete"), core = Blk.of("sea_lantern"), awning = Blk.of("red_wool");
			Body fig = Body.on(boss())
				.block(dark, 0, 0.3, 0, 4.2f, 0.6f, 4.2f).block(dark, 0, 10.6, 0, 4.2f, 0.4f, 4.2f)
				.block(glass, 0, 5.5, 0, 3.8f, 10f, 3.8f)
				.block(ghost, 1.1, 5.2, -1.1, 3.8f, 10f, 3.8f)
				.block(frame, -2.0, 5.5, -2.0, 0.4f, 10.4f, 0.4f).block(frame, 2.0, 5.5, -2.0, 0.4f, 10.4f, 0.4f)
				.block(frame, -2.0, 5.5, 2.0, 0.4f, 10.4f, 0.4f).block(frame, 2.0, 5.5, 2.0, 0.4f, 10.4f, 0.4f)
				.block(silver, 0, 8.4, 0, 1.2f, 1.2f, 1.2f).block(silver, 0, 6.4, 0, 1.8f, 2.6f, 1.0f)
				.block(silver, -1.3, 6.4, 0, 0.6f, 2.6f, 0.6f).block(silver, 1.3, 6.8, 0, 0.6f, 2.2f, 0.6f)
				.block(white, -0.5, 3.6, 0, 0.8f, 3.0f, 0.8f).block(white, 0.5, 3.4, 0.6, 0.8f, 3.0f, 0.8f)
				.block(core, 0, 8.4, 0.5, 0.5f, 0.2f, 0.2f)
				.block(awning, 0, 11.2, 0, 4.6f, 0.5f, 4.6f, 45f).block(white, 0, 11.0, 0, 3.2f, 0.4f, 3.2f);
			fig.start();
			onCleanup(fig::stop);
		}
	}
}
