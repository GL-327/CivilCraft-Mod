package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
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
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy A6, Windowsill. Subject: one pot plant. All the ground there is sits in terracotta pots the size of hills that flare out over
 * the sill, with saucers for lakes. The sill is flaking white paint with cracks between the boards and the sun stands low at a window
 * nobody can see. The one thing only this copy does is to take root: stand still in the open and you grow.
 */
public final class Windowsill extends Copy {
	private static final String[] PARTS = {"sill_boards", "pot_hills", "saucer_lakes", "loam_beds"};
	private static final int WET = 0x7CC0E8;
	private static final int DEEP = 0x4A90C0;
	private static final Map<UUID, int[]> ROOTS = new HashMap<>();
	private static final Map<UUID, Integer> SNIPS = new HashMap<>();
	private static Acts acts;
	private static MobType cutting;
	private static MobType drip;
	private static MobType body;

	public Windowsill() {
		super(Letter.A, 6, "Windowsill", 0xC8693E);
	}

	@Override
	public String subject() {
		return "one pot plant";
	}

	@Override
	public String subjectPlace() {
		return "windowsill_the_plant";
	}

	@Override
	public String thinPointPlace() {
		return "windowsill_empty_pot";
	}

	@Override
	public String postPlace() {
		return "windowsill_post";
	}

	@Override
	public String arrival() {
		return "Reading: warm. Somebody has just been past with a watering can.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:pot_clay", "cc:sill_paint", "cc:potting_soil");
	}

	@Override
	public String bossPlace() {
		return "windowsill_saucer_floor";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Sill(seed);
	}

	/**
	 * Standing still in the open takes root: every three seconds is a stack, to five, and each is 25 Defense. Moving drops two at once.
	 * Now and then something small goes wrong and nobody says what: a tap on glass, a patch of rain with no cloud, a window opened a crack.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		int[] root = ROOTS.computeIfAbsent(player.getUUID(), key -> new int[4]);
		BlockPos at = player.blockPosition();
		boolean moved = Math.abs(at.getX() - root[2]) > 1 || Math.abs(at.getZ() - root[3]) > 1;
		root[2] = at.getX();
		root[3] = at.getZ();
		if (moved) {
			root[1] = 0;
			root[0] = Math.max(0, root[0] - 2);
		} else if (level.canSeeSky(at)) {
			root[1]++;
			if (root[1] >= 3) {
				root[1] = 0;
				if (root[0] < 5) {
					root[0]++;
					Sfx.burst(level, player.position().add(0, 0.2, 0), ParticleTypes.HAPPY_VILLAGER, 6, 0.4);
					Acts.sound(player, "block.moss.place", 1, 0.8 + root[0] * 0.1);
				}
			}
		}
		if (root[0] > 0 && acts != null) {
			acts.buff(player, "windowsill_rooted", 3.5, DEFENSE, 25 * root[0]);
		}
		int roll = level.getRandom().nextInt(600);
		Vec3 here = player.position();
		if (roll < 2) {
			Acts.sound(level, here.add(0, 2.5, 0), "block.glass.hit", 1.2, 1.1);
		} else if (roll < 3) {
			Vec3 spot = here.add(level.getRandom().nextGaussian() * 6 + 10, 0, level.getRandom().nextGaussian() * 6);
			for (int i = 0; i < 4; i++) {
				Tasks.later(i * 20, () -> {
					Sfx.burst(level, spot.add(0, 7, 0), ParticleTypes.FALLING_WATER, 40, 3.0);
					Acts.sound(level, spot, "weather.rain", 0.8, 1.0);
				});
			}
		} else if (roll < 4) {
			Acts.sound(level, here.add(-6, 3, 0), "block.wooden_trapdoor.open", 1.0, 0.7);
			Sfx.burst(level, here.add(-5, 2, 0), ParticleTypes.CLOUD, 12, 0.6);
		}
	}

	/**
	 * Four kinds of ground in cells about 230 blocks across. Boards are painted planks laid at three heights with a crack between each.
	 * Pot hills are a flat sill with pots standing on it: each flares out as it rises so there is an overhang round its foot, and inside
	 * the rim is a bed of soil. Saucers are wide shallow dishes with water in them and a ring where the pot stood. Loam is heaped
	 * potting soil with worm tunnels in it.
	 */
	private static final class Sill extends Land {
		private static final int BASE = 80;
		private static final int WATER = 81;
		private static final int GRID = 130;
		private final BlockState clay = b("cc:pot_clay"), paint = b("cc:sill_paint"), soil = b("cc:potting_soil"), perlite = b("cc:perlite"), bed = b("bedrock"), water = b("water"),
			air = b("air"), planks = b("birch_planks"), stain = b("white_terracotta"), band = b("terracotta"), moss = b("moss_block"), rooted = b("rooted_dirt"),
			button = b("white_concrete"), thread = b("black_concrete"), copper = b("copper_block"), clip = b("iron_block"), dust = b("light_gray_wool"), stake = b("bamboo_planks"),
			tag = b("white_concrete"), leafy = b("orange_terracotta"), bead = b("light_blue_stained_glass"), root = b("mangrove_roots"), stem = b("mushroom_stem"),
			cap = b("brown_mushroom_block");

		Sill(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return WATER + 1;
		}

		private record Pot(double x, double z, double rim, double foot, int rimTop) {
		}

		private record Cut(int low, int inner, int top, boolean wall, boolean foot) {
		}

		private Pot pot(int x, int z) {
			int ix = Math.floorDiv(x, GRID), iz = Math.floorDiv(z, GRID);
			double cx = (ix + 0.5) * GRID + (Noise.unit(Noise.hash(seed ^ 51, ix, iz)) - 0.5) * 30, cz = (iz + 0.5) * GRID + (Noise.unit(Noise.hash(seed ^ 52, ix, iz)) - 0.5) * 30;
			if (Math.hypot(x - cx, z - cz) > 51 || (int) (Noise.cell(seed ^ 1, cx, cz, 230).roll(1) * 4) != 1) {
				return null;
			}
			double rim = 34 + Noise.unit(Noise.hash(seed ^ 54, ix, iz)) * 14;
			return new Pot(cx, cz, rim, rim * 0.58, BASE + 60 + (int) (Noise.unit(Noise.hash(seed ^ 55, ix, iz)) * 40));
		}

		/** Where a pot's clay starts and stops in this column and where its soil ends, or null when no pot is here. */
		private Cut cut(int x, int z) {
			Pot p = pot(x, z);
			if (p == null) {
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
			int soilTop = rimTop - 8 + (int) Math.round(2 * Noise.at(seed ^ 57, x, z, 14));
			int inner = (int) Math.min(soilTop, BASE + Math.round(height * (d + 5 - p.foot) / (p.rim - p.foot)));
			return new Cut(low, Math.max(inner, BASE - 1), soilTop, false, foot);
		}

		/** Everything one column needs to know about the ground there before any pot is set on it. */
		private final class Here {
			int kind;
			double h;
			double t = -1;
			boolean crack;
			boolean ring;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 230);
				kind = (int) (cell.roll(1) * 4);
				double blend = Noise.step(2, 46, cell.edge());
				double own;
				switch (kind) {
					case 0 -> {
						own = BASE + (int) (Noise.unit(Noise.hash(seed ^ 3, Math.floorDiv(x, 14), 0)) * 3);
						if (Math.floorMod(x, 14) == 0) {
							crack = true;
							own -= 4;
						} else if (Noise.at(seed ^ 4, x, z, 18) > 0.45) {
							own += 1;
						}
						Noise.Cell mark = Noise.cell(seed ^ 5, x, z, 110);
						ring = mark.roll(1) < 0.5 && Math.abs(mark.distance() - 9) < 1.2;
					}
					case 1 -> own = BASE;
					case 2 -> {
						double r = 62 + cell.roll(2) * 18, tt = cell.distance() / r;
						if (tt < 1) {
							t = tt;
							own = BASE + 5 - 13 * (1 - tt * tt);
							if (cell.distance() < 11) {
								own = Math.max(own, BASE + 3);
							}
						} else {
							own = tt < 1.12 ? BASE + 5 * (1.12 - tt) / 0.12 : BASE;
						}
					}
					default -> own = BASE + 5 + 30 * Math.pow(Math.max(0, 0.5 + 0.5 * Noise.layers(seed ^ 81, x, z, 110, 3)), 1.6) + 2 * Noise.at(seed ^ 83, x, z, 20);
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
			return (int) (Noise.cell(seed ^ 1, x, z, 230).roll(1) * 4);
		}

		@Override
		public void column(Column c) {
			Here h = new Here(c.x, c.z);
			int top = h.top();
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top, clay);
			for (int y = c.minY + 2; y < top - 3; y++) {
				int s = Math.floorMod(y * 2 + (int) (c.x * 0.15 + c.z * 0.1), 23);
				if (s < 3) {
					c.set(y, soil);
				} else if (Math.floorMod(y * 3 + c.x, 31) == 0) {
					c.set(y, perlite);
				}
			}
			if (h.kind == 3) {
				// Worm tunnels where two slow fields cross zero.
				for (int y = -40; y < top - 8; y += 4) {
					double a = Noise.at(seed ^ 31, c.x, y, c.z, 38), b = Noise.at(seed ^ 32, c.x, y, c.z, 38);
					if (Math.abs(a) < 0.06 && Math.abs(b) < 0.06) {
						c.fill(y, y + 3, air);
					}
				}
			}
			switch (h.kind) {
				case 0, 1 -> {
					c.fill(top - 3, top - 1, planks);
					c.set(top, h.crack ? soil : h.ring ? clay : paint);
				}
				case 2 -> {
					c.fill(top - 2, top, clay);
					c.set(top, h.t >= 0.88 ? stain : h.t >= 0 && h.t < 0.3 ? stain : clay);
					if (top < WATER) {
						c.fill(top + 1, WATER, water);
					}
				}
				default -> {
					c.fill(top - 3, top, soil);
					double r = Noise.ridge(seed ^ 82, c.x, c.z, 16);
					c.set(top, r > 0.93 ? perlite : Noise.at(seed ^ 84, c.x, c.z, 24) > 0.5 ? rooted : soil);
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
					c.set(y, y >= cut.top - 5 ? stain : Math.floorMod(rel, 14) < 2 ? band : clay);
				}
				if (cut.inner < cut.top) {
					c.fill(Math.max(cut.inner + 1, c.minY), cut.top, soil);
				}
				c.set(cut.top, cut.wall ? stain : Noise.at(seed ^ 58, c.x, c.z, 12) > 0.45 ? moss : soil);
			}
		}

		@Override
		public void dress(Dresser d) {
			// Boards: things that fell behind the sill. Buttons, coins, paper clips and dust.
			d.scatter(0.22, 0, (x, y, z) -> {
				double r = d.range(4.0, 8.0);
				d.disc(x, y, z, r, false, button);
				d.disc(x, y + 1, z, r - 0.8, false, button);
				for (int i = 0; i < 4; i++) {
					double a = Math.PI / 2 * i + 0.8;
					d.set((int) Math.round(x + Math.cos(a) * r * 0.35), y + 1, (int) Math.round(z + Math.sin(a) * r * 0.35), thread);
				}
			});
			d.scatter(0.2, 0, (x, y, z) -> {
				d.disc(x, y, z, d.range(3.5, 5.5), false, copper);
			});
			d.scatter(0.15, 0, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(10.0, 16.0), d.range(5.0, 8.0), 0.9, clip));
			d.scatter(0.6, 0, (x, y, z) -> d.blob(x, y + 1, z, d.range(2.0, 4.0), 2, d.range(2.0, 4.0), 0.4, true, dust));
			// Pots: plant labels stood in the soil and dry leaves lying about.
			d.scatter(0.9, 1, (x, y, z) -> {
				int len = d.range(5, 9);
				d.post(x, y, z, len, stake);
				d.disc(x, y + len, z, 1.6, false, tag);
			});
			d.scatter(0.7, 1, (x, y, z) -> d.blob(x, y, z, d.range(3.0, 5.0), 0.8, d.range(2.0, 4.0), 0.3, false, leafy));
			// Saucers: beads of water standing on the clay and pebbles of perlite.
			d.scatter(0.5, 2, (x, y, z) -> {
				double r = d.range(2.5, 4.0);
				d.blob(x, y, z, r, r * 0.8, r, 0.1, false, bead);
			});
			d.scatter(0.6, 2, (x, y, z) -> d.blob(x, y, z, 2, 1.6, 2, 0.3, false, perlite));
			// Loam: arches of root, hanging roots and mushrooms.
			d.scatter(0.2, 3, (x, y, z) -> d.arch(x, y - 1, z, d.range(0.0, Math.PI), d.range(14.0, 24.0), d.range(8.0, 16.0), 1.4, root));
			d.scatter(0.5, 3, (x, y, z) -> d.tree(x, y, z, d.range(4, 9), d.range(2.5, 4.0), stem, cap));
			d.scatter(0.8, 3, (x, y, z) -> d.blob(x, y, z, d.range(2.0, 3.5), 1.4, d.range(2.0, 3.5), 0.3, false, perlite));
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("pot_clay", "Pot Clay", 1.2, 0, "Baked once and evenly by something that got it right the first time.");
		kit.block("sill_paint", "Sill Paint", 0.9, 0, "White, flaking and still smelling a little of the day it was done.");
		kit.block("potting_soil", "Potting Soil", 0.5, 0, "Dark and light and slightly damp. It has been sieved for you.");
		kit.block("perlite", "Perlite", 0.8, 0, "White pebbles that are mostly air. They are in the soil so that the roots can breathe.");
		kit.ore("potsherd", "Potsherd", 0, -20, 140, 0, Items.BRICK, "A broken piece of pot. Every piece is the corner of something.");
		kit.ore("greenglaze", "Greenglaze", 1, -40, 120, 0, Items.EMERALD, "The glaze on the one good pot. It ran in the kiln and set in drips.");
		kit.ore("feedstone", "Feedstone", 2, -64, 40, 3, Items.GLOWSTONE_DUST, "Plant food, set hard. It is bright green in the dark and it is not for eating.");
		kit.ore("limescale", "Limescale", 3, -64, 0, 1, Items.BONE_MEAL, "What the water leaves when it has gone. It rings the rim of everything here.");
		kit.part("can_rose", "Rose of the Can", Items.GOLD_NUGGET, "The sprinkler head. Every hole in it is a little too big.");

		kit.armour("repotter", "Repotter", new String[] {"Pot Helm", "Saucer Collar", "Apron Wraps", "Clay Clogs"}, 0xC4693C, 1.0,
				"A pot worn upside down with a sprig out of the hole. The saucer sits on the shoulders. The vines hang behind.", HEALTH, 40, DEFENSE, 20)
			.two("Glazed. +40 Defense and +20 Health.", DEFENSE, 40, HEALTH, 20)
			.four("Overflow: when you are hit and have not been for twelve seconds the saucer spills. Everything within four blocks is thrown back and cut for 160. You also mend 1.5% of your health every five seconds, 3% in water.", STRENGTH, 40)
			.always(player -> {
				if (Acts.every(player, "repotter_drink", 5)) {
					Acts.heal(player, player.isInWater() ? 0.03 : 0.015);
				}
			})
			.on(1, Kit.onHurt("Overflow", 12, "With the whole set worn, a hit after twelve quiet seconds throws everything within four blocks back and cuts it for 160.", (player, attacker) -> {
				if (Gear.setForm(player, "repotter") <= 0) {
					return;
				}
				Vec3 at = player.position();
				Gear.nearby(player.level(), at, 4, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 160);
					if (!Gear.resistsControl(each)) {
						Vec3 away = each.position().subtract(at).normalize();
						each.setDeltaMovement(away.x * 1.2, 0.35, away.z * 1.2);
						each.needsSync = true;
					}
				});
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 4, ParticleTypes.FALLING_WATER, 40);
				Acts.sound(player, "block.pointed_dripstone.drip_water", 1.4, 0.7);
			})).winged().make();

		kit.gear("trowel", "Gardener's Trowel", ItemKind.SWORD, true, "Cranked at the neck so that the hand clears the soil. It has never once been put back.",
			List.of(Kit.click("Transplant", 60, 9, "Steps nine blocks ahead. Everything within three and a half blocks of where you land is cut for 240 and set down in the place you left.", player -> {
				Vec3 from = player.position();
				if (!Acts.blink(player, 9)) {
					return;
				}
				act.blast(player, player.position(), 0xC4693C, 3.5, 6, 240, hit -> hit.forEach(each -> {
					if (!Gear.resistsControl(each)) {
						each.teleportTo(from.x, from.y, from.z);
						each.needsSync = true;
					}
				}));
				Acts.sound(player, "block.rooted_dirt.break", 1.2, 0.8);
			})), DAMAGE, 205, STRENGTH, 80, CRIT_DAMAGE, 45, SPEED, 8);
		kit.gear("secateurs", "Secateurs", ItemKind.DAGGER, false, "They close on anything. They have been checked.",
			List.of(Kit.onHit("Prune", 0, "Every fourth hit shears. Everything within three and a half blocks of the target is cut for 190.", (player, target) -> {
				int n = SNIPS.merge(player.getUUID(), 1, Integer::sum);
				if (n >= 4) {
					SNIPS.put(player.getUUID(), 0);
					Gear.nearby(player.level(), target.position(), 3.5, Gear.enemies(player)).forEach(each -> act.strike(player, each, 190));
					Acts.sound(player, "entity.sheep.shear", 1.2, 1.2);
				}
			})), DAMAGE, 150, STRENGTH, 70, CRIT_CHANCE, 20, CRIT_DAMAGE, 60, SPEED, 12);
		kit.gear("seed_dibber", "Seed Dibber", ItemKind.SPEAR, false, "A stick for making a hole. It does this well and has no other idea.",
			List.of(Kit.click("Dibble", 45, 6, "Three holes are marked ahead of you at four eight and twelve blocks. Each goes off for 210 and slows what it catches for three seconds.", player -> {
				Vec3 way = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				for (int i = 1; i <= 3; i++) {
					Vec3 at = player.position().add(way.scale(4 * i));
					act.blast(player, at, 0x8E4624, 2.2, 8 + i * 8, 210, hit -> hit.forEach(each -> Acts.effect(each, MobEffects.SLOWNESS, 3, 2)));
				}
				Acts.sound(player, "block.gravel.break", 1.2, 0.8);
			})), DAMAGE, 178, STRENGTH, 85, SPEED, 10);
		kit.gear("billhook", "Billhook", ItemKind.AXE, false, "It takes a hedge down in one season and has opinions about the next.",
			List.of(Kit.click("Hedge Trim", 55, 8, "Two broad cuts in front of you, a half second apart. The first is 230 and the second is 170. Both cover a six block cone.", player -> {
				Vec3 at = player.position(), look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				for (int i = 0; i < 2; i++) {
					double dmg = i == 0 ? 230 : 170;
					Tasks.later(i * 10, () -> {
						Gear.nearby(player.level(), at, 6, Gear.enemies(player)).stream()
							.filter(each -> each.position().subtract(at).normalize().dot(look) > 0.3).forEach(each -> act.strike(player, each, dmg));
						Sfx.burst(player.level(), at.add(look.scale(3)).add(0, 1, 0), ParticleTypes.SWEEP_ATTACK, 3, 1.2);
						Acts.sound(player, "item.axe.strip", 1.2, 0.9);
					});
				}
			})), DAMAGE, 215, STRENGTH, 95, DEFENSE, 15);
		kit.gear("mister", "Mister", ItemKind.STAFF, false, "A spray bottle on a stick. It was set to Fine Mist. Nobody has found the dial.",
			List.of(Kit.click("Fine Mist", 70, 12, "A cloud of mist lies on the spot you look at for six seconds, five and a half blocks wide. Whatever stands in it is cut for 70 twice a second and glows.", player -> {
				Vec3 at = Acts.aim(player, 16);
				Acts.patch(player, at, 0x9ED8F4, 5.5, 120, each -> {
					act.strike(player, each, 70);
					Acts.effect(each, MobEffects.GLOWING, 2, 1);
				});
				Sfx.circle(player.level(), at.add(0, 0.5, 0), 5, ParticleTypes.CLOUD, 30);
				Acts.sound(player, "entity.generic.splash", 1, 1.6);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "pot_pick", "Pot Pick", "A potter's pick for the dry bits.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "lopper", "Lopper", "Long handles. Takes the whole branch and not the tip.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "bulb_spade", "Bulb Spade", "It is square so the hole is too.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "sill_rake", "Sill Rake", "A small sickle for a very small lawn.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "string_rod", "String Rod", "Plant string on a cane. What bites was already wet.", null, INTELLIGENCE, 20);

		kit.charm("seed_packet", "Seed Packet", Items.WHEAT_SEEDS, "Sow in spring. Keep moist. Thin to the strongest.",
			"While you are in water you mend 2% of your health every five seconds.", player -> {
				if (player.isInWater() && Acts.every(player, "seed_packet", 5)) {
					Acts.heal(player, 0.02);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("spare_saucer", "Spare Saucer", Items.FLOWER_POT, "It came with the pot. It never fit it.",
			"While you sneak you have 90 more Defense.", player -> {
				if (player.isShiftKeyDown()) {
					act.buff(player, "spare_saucer", 1, DEFENSE, 90);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("cress_wrap", "Cress Wrap", Items.BREAD, "Grown on a windowsill. It is the only thing that has ever been.", "Eat", "Heals 35% of your health and gives 40 more Defense for 20 seconds.", 25, player -> {
			Acts.heal(player, 0.35);
			act.buff(player, "cress_wrap", 20, DEFENSE, 40);
		}, "minecraft:bread", 1, "minecraft:short_grass", 1);
		kit.food("rooting_water", "Rooting Water", Items.HONEY_BOTTLE, "A jar of tap water that has stood a week. It is clear and faintly green.", "Drink",
			"Heals 10% of your health and gives 60 more Intelligence and 20 more Speed for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.1);
				act.buff(player, "rooting_water", 30, INTELLIGENCE, 60, SPEED, 20);
			}, "minecraft:glass_bottle", 1, "minecraft:bone_meal", 1);
		kit.odd("care_label", "Care Label", Items.STICK, "Water weekly. Do not move. It is in the writing of the person who left.",
			Kit.click("Do Not Move", 50, 30, "Stakes a label in the ground. Everything within seven blocks is held where it stands for four seconds and cut for 90.", player -> {
				ServerLevel level = player.level();
				Vec3 at = player.position();
				List<LivingEntity> near = Gear.nearby(level, at, 7, Gear.enemies(player));
				near.forEach(each -> act.strike(player, each, 90));
				Tasks.Handle hold = Tasks.every(4, () -> near.forEach(each -> {
					if (each.isAlive() && !Gear.resistsControl(each)) {
						each.setDeltaMovement(0, Math.min(0, each.getDeltaMovement().y), 0);
						each.needsSync = true;
					}
				}));
				Tasks.later(80, hold::cancel);
				Sfx.circle(level, at.add(0, 0.3, 0), 7, ParticleTypes.HAPPY_VILLAGER, 40);
				Acts.sound(player, "block.moss.place", 1.2, 0.7);
			}));

		creatures(kit);
		site("windowsill_seed_shelf", "The Seed Shelf", 4, "windowsill_cutting", "windowsill_cutting", "windowsill_drip");
		site("windowsill_cress_heads", "The Cress Heads", 3, "windowsill_cutting", "windowsill_drip", "windowsill_cutting");
		site("windowsill_snow_globe", "The Snow Globe", 3, "windowsill_drip", "windowsill_cutting", "windowsill_drip");
		site("windowsill_jam_jar", "The Jam Jar", 3, "windowsill_drip", "windowsill_drip", "windowsill_cutting");
		// Subject site, thin point and post: written as structures, hooks to come. windowsill_the_plant, windowsill_empty_pot, windowsill_post.
		kit.loot("windowsill_seed_shelf", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("cress_wrap", 1, 3, 0.6), Loot.rare("seed_packet", 0.02));
		kit.loot("windowsill_cress_heads", Loot.drop("cress_wrap", 1, 3, 0.8), Loot.drop("minecraft:egg", 2, 6, 0.6), Loot.drop("minecraft:wheat_seeds", 3, 9, 0.6), Loot.rare("seed_packet", 0.02));
		kit.loot("windowsill_snow_globe", Loot.drop("minecraft:snowball", 4, 16, 0.8), Loot.drop("cress_wrap", 1, 2, 0.5), Loot.drop("rooting_water", 1, 1, 0.4), Loot.rare("spare_saucer", 0.02));
		kit.loot("windowsill_jam_jar", Loot.drop("minecraft:glass_bottle", 2, 6, 0.7), Loot.drop("rooting_water", 1, 2, 0.5), Loot.rare("spare_saucer", 0.02));
		kit.loot("windowsill_saucer_floor", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("rooting_water", 2, 4, 0.8));
		kit.loot("windowsill_the_plant", Loot.drop("care_label", 1, 1, 1.0), Loot.drop("cress_wrap", 2, 4, 0.8));
		kit.loot("windowsill_empty_pot", Loot.drop("minecraft:bone_meal", 3, 8, 0.7));
		kit.loot("windowsill_post", Loot.drop("cress_wrap", 2, 4, 0.8), Loot.drop("rooting_water", 1, 3, 0.7));
	}

	private void creatures(Kit kit) {
		cutting = kit.creature(MobType.define("windowsill_cutting", EntityTypes.ZOMBIE).name("Cutting").hp(22).speed(0.9).every(60, mob -> {
			// It stops, drops a root and mends a little. Then it pulls free and carries on.
			if (mob.getTarget() != null && mob.getRandom().nextInt(3) == 0) {
				Sfx.burst((ServerLevel) mob.level(), mob.position().add(0, 0.5, 0), ParticleTypes.HAPPY_VILLAGER, 6, 0.4);
				mob.setDeltaMovement(0, 0, 0);
				mob.heal(3f);
			}
		}), Look.suit("windowsill_cutting").withHead());
		drip = kit.creature(MobType.define("windowsill_drip", EntityTypes.ZOMBIE).name("Drip").hp(20).speed(0.8).every(100, mob -> {
			// It leaves a puddle that goes off a moment later. Step out of it.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 144) {
				Vec3 at = mob.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 3, 30, WET).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) <= 3) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.06).knockback(0));
					}
				});
				Acts.sound(mob, "block.pointed_dripstone.drip_water", 1.2, 0.8);
			}
		}), Look.suit("windowsill_drip").withHead());
		MobType pruner = kit.creature(MobType.define("windowsill_pruner", EntityTypes.VINDICATOR).name("Pruner").hp(46).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:iron_axe").every(50, mob -> {
				// It marks the circle it is about to close on you and then closes it. Walk out.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 196) {
					Vec3 at = player.position();
					Telegraph.circle((ServerLevel) mob.level(), at, 2.5, 36, DEEP).onFire(() -> {
						if (player.isAlive() && player.position().distanceTo(at) <= 2.5) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.09).knockback(0));
						}
					});
					Acts.sound(mob, "entity.sheep.shear", 1.2, 0.8);
				}
			}), Look.suit("windowsill_pruner").withHead());
		local(cutting, 6);
		local(drip, 4);
		hunter(pruner);
		body = kit.creature(CopyBoss.body("windowsill_can", "The Can", EntityTypes.ZOMBIE, 2.8), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new TheCan(this, level, centre, participants);
	}

	/**
	 * The Can: the watering can that comes round once a week. It sprinkles in rings, pours down a lane, tips a wave across the saucer,
	 * waters every player in turn and at the end floods all but the ground right beside it. Nothing it does is meant to hurt.
	 */
	private static final class TheCan extends CopyBoss {
		TheCan(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("spare_saucer", 0.06), rare("seed_packet", 0.06));
			basicAttack(pct(9), 1.7);
			move(tip(), 1.6, 11);
			move(weekly(), 1.5, 12);
			move(circles("Sprinkle", WET, 3.5, 12, Blk.of("minecraft:water"), target -> {
				List<Vec3> spots = round(target.position(), 5, 4.5, boss().getRandom().nextDouble() * 6);
				spots.add(target.position());
				return spots;
			}), 1.4, 9);
			move(lanes("Spout", WET, 2.0, 14, target -> {
				Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(boss().position()));
				return List.of(boss().position(), boss().position().add(way.scale(28)));
			}), 1.4, 8);
			move(flood().fromPhase(2), 2.0, 22);
			phase(0.6, () -> {
				say("&7The can tilts a little further. It has not noticed.");
				call(drip, 2, 9);
			});
			phase(0.3, () -> {
				say("&7Something small has taken root in the wet.");
				call(cutting, 2, 9);
			});
		}

		/** Two rings of water go out one after the other with dry ground between them. */
		private Move tip() {
			return Move.of("Tip", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double[][] bands = {{3, 7}, {10, 14}};
				for (int i = 0; i < bands.length; i++) {
					Telegraph mark = Telegraph.ring(level(), at, bands[i][0], bands[i][1], windup + i * 18, WET);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(18), 0.8, at);
						Acts.sound(boss(), "entity.generic.splash", 2, 0.6);
					});
				}
			});
		}

		/** Everybody is watered in turn, a second apart, where they are standing when their turn comes. */
		private Move weekly() {
			return Move.of("Weekly", (fight, target, windup) -> {
				List<Vec3> spots = everyone();
				for (int i = 0; i < spots.size(); i++) {
					Vec3 at = spots.get(i);
					Telegraph mark = Telegraph.circle(level(), at, 3.5, windup + i * 20, DEEP);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(14), 0.5, at);
						Sfx.burst(level(), at.add(0, 4, 0), ParticleTypes.FALLING_WATER, 40, 1.5);
					});
				}
			});
		}

		/** The whole saucer floods except the ground right round the can. */
		private Move flood() {
			return Move.of("Overwater", (fight, target, windup) -> {
				Vec3 at = boss().position();
				Telegraph mark = Telegraph.ring(level(), at, 7.5, 28, windup, DEEP);
				Acts.sound(boss(), "entity.generic.splash", 3, 0.5);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(26), 0.6, at);
					Acts.sound(boss(), "block.bell.resonate", 3, 0.5);
				});
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			net.minecraft.world.level.block.state.BlockState tin = Blk.of("light_gray_concrete"), band = Blk.of("orange_terracotta"), rim = Blk.of("iron_block"), wet = Blk.of("light_blue_stained_glass"),
				rose = Blk.of("cc:perlite"), dark = Blk.of("black_concrete");
			Body can = Body.on(boss())
				.block(tin, 0, 1.6, 0, 3.4f, 3.2f, 3.4f).block(band, 0, 1.2, 0, 3.5f, 0.5f, 3.5f).block(band, 0, 2.6, 0, 3.5f, 0.3f, 3.5f)
				.block(rim, 0, 3.3, 0, 3.6f, 0.3f, 3.6f).block(wet, 0, 3.4, 0, 3.0f, 0.15f, 3.0f).block(dark, 0, 3.52, 0, 1.4f, 0.1f, 1.4f)
				.block(tin, 2.1, 2.2, 0, 1.4f, 0.5f, 0.6f).block(tin, 3.0, 3.0, 0, 1.4f, 0.5f, 0.6f).block(tin, 3.8, 3.6, 0, 1.0f, 0.5f, 0.5f)
				.block(rose, 4.5, 4.0, 0, 0.5f, 1.4f, 1.4f).block(dark, 4.78, 4.0, 0, 0.1f, 0.2f, 0.2f)
				.block(tin, -1.9, 2.6, 0, 0.4f, 3.0f, 0.5f).block(tin, -1.2, 4.4, 0, 1.6f, 0.4f, 0.5f).block(tin, -0.6, 3.6, 0, 0.4f, 1.6f, 0.5f);
			can.start();
			onCleanup(can::stop);
		}
	}
}
