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
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy A1, The Morning. Subject: one kitchen at ten past eight, household not named. The ground is the neighbourhood round it as
 * it looked that morning and nothing is angry: mown lawns in stripes with rockeries swollen into hills, roof ridges a whole district
 * wide, kitchen floors stood up into tiled mesas with the plugholes left in, and allotment terraces cut by hose canals. It is
 * always ten past eight. Under a roof it is warm and somebody has only just got up.
 */
public final class Morning extends Copy {
	private static final String[] PARTS = {"mown_lawns", "roof_ridges", "tile_floors", "bean_rows"};
	private static final int WARM = 0xF2C75A;
	private static final int RED = 0xC8483C;
	private static final int STEAM = 0xE8F0F4;
	private static final int TOAST = 0xD6A04A;
	private static final int DOOR = 0x8A5A3A;
	private static final Map<UUID, Deque<Vec3>> PAST = new HashMap<>();
	private static MobType leaver;
	private static MobType paperboy;
	private static MobType gnome;
	private static MobType body;

	public Morning() {
		super(Letter.A, 1, "The Morning", WARM);
	}

	@Override
	public String subject() {
		return "one kitchen at ten past eight, household not named";
	}

	@Override
	public String subjectPlace() {
		return "morning_subject_kitchen";
	}

	@Override
	public String thinPointPlace() {
		return "morning_thin_house";
	}

	@Override
	public String postPlace() {
		return "morning_post";
	}

	@Override
	public String arrival() {
		return "Ten past eight. The kettle has only just boiled and nobody is here.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("stone", "cc:wet_flag", "cc:hearth_tile");
	}

	@Override
	public String bossPlace() {
		return "morning_landing";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Lawns(seed);
	}

	/**
	 * The one thing only this copy does: a roof keeps the warmth of whoever was there a minute ago, so under one you mend a little
	 * every second. And the small wrong moments, which nobody explains: a door shut softly behind you, footsteps going off, the smell
	 * of toast. It also remembers where you stood for the last ten seconds, for the watch.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		Deque<Vec3> trail = PAST.computeIfAbsent(player.getUUID(), key -> new ArrayDeque<>());
		trail.addLast(player.position());
		while (trail.size() > 11) {
			trail.removeFirst();
		}
		boolean indoors = !level.canSeeSky(player.blockPosition());
		if (indoors) {
			Acts.heal(player, 0.01);
		}
		RandomSource random = level.getRandom();
		int roll = random.nextInt(420);
		Vec3 behind = player.position().subtract(com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(5));
		if (roll == 0) {
			Acts.sound(level, behind, "block.wooden_door.close", 0.7, 0.9);
		} else if (roll == 1) {
			Vec3 away = com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(-1);
			for (int i = 0; i < 7; i++) {
				int step = i;
				Tasks.later(i * 6, () -> Acts.sound(level, player.position().add(away.scale(3 + step * 1.6)), "block.gravel.step", 0.7 - step * 0.07, 1.0));
			}
		} else if (roll == 2 && indoors) {
			com.civilcraft.core.text.Txt.actionBar(player, "&7Toast.");
		}
	}

	/**
	 * Four kinds of ground in cells about 230 blocks across. Lawns roll and swell into rockeries. Roofs are pitched in long ridges.
	 * Tile floors stand up in stepped mesas with plugholes. Beds climb in terraces with canals cut between them.
	 */
	private static final class Lawns extends Land {
		private static final int BASE = 80;
		private final double wx, wz;
		private final BlockState turf = b("cc:striped_turf"), grass = b("grass_block"), tile = b("cc:roof_tile"), hearth = b("cc:hearth_tile"), flag = b("cc:wet_flag"),
			stone = b("stone"), bed = b("bedrock"), water = b("water"), dirt = b("dirt"), brick = b("bricks"), ridgeCap = b("stone_bricks"), black = b("polished_blackstone"),
			coarse = b("coarse_dirt"), leaves = b("oak_leaves[persistent=true]"), tin = b("red_concrete"), label = b("white_concrete"), lid = b("iron_block"), post = b("oak_fence"),
			hay = b("hay_block[axis=x]"), pumpkin = b("carved_pumpkin[facing=south]"), glass = b("light_blue_stained_glass"), bars = b("iron_bars"), sheet = b("white_wool"),
			blue = b("blue_wool"), fire = b("campfire"), barrel = b("dark_oak_planks"), pole = b("birch_fence"), vine = b("jungle_leaves[persistent=true]"), spoon = b("light_gray_concrete");

		Lawns(long seed) {
			super(seed);
			double a = Noise.unit(Noise.hash(seed, 17, 1)) * Math.PI * 2;
			wx = Math.cos(a);
			wz = Math.sin(a);
		}

		@Override
		public int seaLevel() {
			return 62;
		}

		private final class Here {
			int kind;
			double blend;
			double h;
			double tri;
			double shifted;
			int shaft;
			boolean canal;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 230);
				kind = (int) (cell.roll(1) * 4);
				blend = Noise.step(2, 46, cell.edge());
				double base = BASE + 6 * Noise.layers(seed ^ 2, x, z, 300, 3);
				double own;
				switch (kind) {
					case 0 -> {
						own = base + 9 * Noise.layers(seed ^ 3, x, z, 100, 3);
						Noise.Cell mound = Noise.cell(seed ^ 4, x, z, 100);
						if (mound.roll(1) < 0.55 && blend > 0.4) {
							double r = 16 + mound.roll(2) * 16, t = mound.distance() / r;
							if (t < 1) {
								double s = 1 - t * t;
								own += (24 + mound.roll(3) * 34) * s * s;
							}
						}
					}
					case 1 -> {
						double u = x * wx + z * wz;
						shifted = u + 14 * Noise.at(seed ^ 6, x, z, 80);
						double s = shifted / 48.0 - Math.floor(shifted / 48.0);
						tri = 1 - Math.abs(2 * s - 1);
						double amp = 26 + 30 * (0.5 + 0.5 * Noise.at(seed ^ 7, x, z, 140));
						own = BASE - 2 + amp * Math.min(1, tri * 1.15) + 5 * Noise.layers(seed ^ 8, x, z, 200, 2);
					}
					case 2 -> {
						Noise.Cell mesa = Noise.cell(seed ^ 11, x, z, 64);
						own = BASE - 6 + (int) (mesa.roll(1) * 5) * 9 + 1.5 * Noise.at(seed ^ 12, x, z, 30);
						Noise.Cell hole = Noise.cell(seed ^ 13, x, z, 170);
						if (hole.roll(1) < 0.35 && blend > 0.7) {
							double r = 5 + hole.roll(2) * 4, t = hole.distance() / r;
							if (t < 1) {
								shaft = (int) (34 * (1 - t * t));
							}
						}
					}
					default -> {
						double terr = Noise.layers(seed ^ 21, x, z, 170, 3);
						own = BASE + 4 + 5 * Math.floor((10 + 34 * terr) / 5.0);
						if (Noise.ridge(seed ^ 23, x, z, 70) > 0.93) {
							canal = true;
							own -= 3;
						}
					}
				}
				h = Noise.mix(base, own, blend);
			}

			int top() {
				return (int) Math.round(h) - shaft;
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
			c.fill(c.minY + 1, top, stone);
			for (int y = c.minY + 2; y < top - 3; y++) {
				if (Math.floorMod(y * 2 + (int) (c.x * 0.15 + c.z * 0.1), 19) < 3) {
					c.set(y, flag);
				}
			}
			// Cellars: passages where two slow fields cross zero, and now and then a vault.
			for (int y = -52; y < top - 8; y += 4) {
				double a = Noise.at(seed ^ 31, c.x, y, c.z, 38), b = Noise.at(seed ^ 32, c.x, y, c.z, 38);
				boolean open = Math.abs(a) < 0.06 && Math.abs(b) < 0.06 || y < 12 && Noise.at(seed ^ 34, c.x, y, c.z, 60) > 0.52;
				if (open) {
					c.fill(y, y + 3, b("air"));
				}
			}
			switch (h.kind) {
				case 0 -> {
					c.fill(top - 3, top - 1, dirt);
					boolean path = Math.abs(Noise.at(seed ^ 9, c.x, c.z, 60)) < 0.035;
					c.set(top, path ? flag : Math.floorMod(Math.floorDiv(c.x, 4), 2) == 0 ? turf : grass);
				}
				case 1 -> {
					c.fill(top - 2, top, tile);
					if (h.tri > 0.94) {
						c.set(top, ridgeCap);
					} else if (Math.floorMod((int) Math.floor(h.shifted), 4) == 0) {
						c.set(top, brick);
					}
				}
				case 2 -> {
					c.fill(top - 8, top - 1, hearth);
					c.set(top, Math.floorMod(Math.floorDiv(c.x, 4) + Math.floorDiv(c.z, 4), 2) == 0 ? hearth : black);
					if (h.shaft > 0) {
						c.fill(top + 1, top + 8, water);
					}
				}
				default -> {
					c.fill(top - 3, top - 1, dirt);
					if (h.canal) {
						c.set(top, flag);
						c.fill(top + 1, top + 2, water);
					} else {
						c.set(top, Math.floorMod(Math.floorDiv(c.x, 3), 2) == 0 ? coarse : grass);
					}
				}
			}
		}

		/** A hedge as long as a garden, clipped square. */
		private void hedge(Dresser d, int x, int z, int length, int height, boolean along) {
			for (int i = 0; i < length; i++) {
				int px = along ? x + i : x, pz = along ? z : z + i;
				int base = d.land.surface(px, pz) + 1;
				d.post(px, base, pz, height, leaves);
				d.post(px + (along ? 0 : 1), d.land.surface(px + (along ? 0 : 1), pz + (along ? 1 : 0)) + 1, pz + (along ? 1 : 0), height, leaves);
			}
		}

		@Override
		public void dress(Dresser d) {
			// Lawns: hedges, fruit trees, a sprinkler going round and a washing line with the sheets out.
			d.scatter(0.3, 0, (x, y, z) -> hedge(d, x, z, d.range(6, 12), d.range(3, 4), d.random.nextBoolean()));
			d.scatter(0.2, 0, (x, y, z) -> d.tree(x, y, z, d.range(4, 6), 3.2, b("cherry_log"), b("cherry_leaves[persistent=true]")));
			d.scatter(0.12, 0, (x, y, z) -> {
				d.post(x, y, z, 2, bars);
				for (int i = 0; i < 6; i++) {
					double a = i * Math.PI / 3 + d.range(0.0, 0.5);
					d.beam(x, y + 2, z, x + Math.cos(a) * 5, y, z + Math.sin(a) * 5, 0.4, 0.4, glass);
				}
			});
			d.scatter(0.1, 0, (x, y, z) -> {
				d.post(x, y, z, 7, pole);
				d.post(x + 12, d.land.surface(x + 12, z) + 1, z, 7, pole);
				d.beam(x, y + 6, z, x + 12, d.land.surface(x + 12, z) + 7, z, 0.4, 0.4, sheet);
				for (int i = 2; i < 11; i += 4) {
					int px = x + i, py = y + 6 + (d.land.surface(x + 12, z) - y) * i / 12;
					d.post(px, py - 3, z, 3, i % 3 == 0 ? blue : sheet);
					d.post(px + 1, py - 3, z, 3, i % 3 == 0 ? blue : sheet);
				}
			});
			// Roofs: chimney stacks with the fire lit, and aerials all pointing the same way.
			d.scatter(0.14, 1, (x, y, z) -> {
				int height = d.range(10, 24);
				for (int i = 0; i < 3; i++) {
					for (int j = 0; j < 3; j++) {
						d.post(x + i, y - 3, z + j, height, brick);
					}
				}
				d.set(x + 1, y - 3 + height, z + 1, fire);
				d.post(x, y - 3 + height, z, 1, b("terracotta"));
				d.post(x + 2, y - 3 + height, z + 2, 1, b("terracotta"));
			});
			d.scatter(0.22, 1, (x, y, z) -> {
				d.post(x, y, z, 11, bars);
				for (int i = 0; i < 4; i++) {
					d.beam(x - 3 + i * 0.4, y + 10 - i * 2, z, x + 3 - i * 0.4, y + 10 - i * 2, z, 0.3, 0.3, bars);
				}
			});
			d.scatter(0.3, 1, (x, y, z) -> d.spike(x, y, z, 0.9, d.range(3, 6), wx, wz, brick));
			// Tile floors: tins and jars as tall as towers, and spoons stood up in arches.
			d.scatter(0.2, 2, (x, y, z) -> {
				double r = d.range(2.5, 5.0);
				int height = d.range(7, 16);
				for (int i = 0; i < height; i++) {
					d.disc(x, y + i, z, r, false, i % 6 == 2 || i % 6 == 3 ? label : tin);
				}
				d.disc(x, y + height, z, r + 0.6, false, lid);
				d.disc(x, y + height + 1, z, 1.2, false, lid);
			});
			d.scatter(0.1, 2, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(12.0, 18.0), d.range(7.0, 13.0), 1.4, spoon));
			d.scatter(0.5, 2, (x, y, z) -> d.spike(x, y, z, 0.8, d.range(2, 5), d.range(-1.0, 1.0), d.range(-1.0, 1.0), label));
			// Beds: bean poles in threes, scarecrows and butts.
			d.scatter(0.4, 3, (x, y, z) -> {
				for (int i = 0; i < 3; i++) {
					double a = i * 2.1;
					d.spike(x + (int) Math.round(Math.cos(a) * 2), y, z + (int) Math.round(Math.sin(a) * 2), 0.5, 10, -Math.cos(a) * 1.8, -Math.sin(a) * 1.8, pole);
				}
				d.blob(x, y + 8, z, 2.2, 2.6, 2.2, 0.4, true, vine);
			});
			d.scatter(0.06, 3, (x, y, z) -> {
				d.post(x, y, z, 6, post);
				d.beam(x - 3, y + 4, z, x + 3, y + 4, z, 0.7, 0.7, hay);
				d.set(x, y + 7, z, pumpkin);
			});
			d.scatter(0.14, 3, (x, y, z) -> {
				for (int i = 0; i < 5; i++) {
					d.disc(x, y + i, z, 2.3, false, barrel);
				}
				d.disc(x, y + 4, z, 1.6, false, water);
			});
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		kit.block("striped_turf", "Striped Turf", 0.8, 0, "Cut in stripes. The stripes were the whole point.");
		kit.block("roof_tile", "Roof Tile", 1.4, 0, "Laid in courses. Warm on the side the sun is on and it is always that side.");
		kit.block("hearth_tile", "Hearth Tile", 1.2, 0, "Cream and black like a kitchen floor. Somebody has gone over it with a mop.");
		kit.block("wet_flag", "Wet Flag", 1.1, 1, "Paving that has just been hosed. It dries in no time and then it is wet again.");
		kit.ore("kettle_tin", "Kettle Tin", 0, -20, 140, 0, Items.IRON_NUGGET, "Dull grey and warm to the hand. It is the metal of things that boil.");
		kit.ore("steamglass", "Steamglass", 1, -40, 120, 0, Items.QUARTZ, "Glass that has been breathed on. It stays that way however you wipe it.");
		kit.ore("marmalade_amber", "Marmalade Amber", 2, -64, 40, 3, Items.GOLD_NUGGET, "Set in a jar for years and never opened. The peel is still in it.");
		kit.ore("dewsilver", "Dewsilver", 3, -64, 0, 1, Items.SUGAR, "What is left on the grass before anyone has walked on it. Nobody has walked on it.");
		kit.part("stopped_minute_hand", "Minute Hand of Ten Past", Items.STICK, "It has been pointing at the two for as long as there has been a two. It is very sure.");

		kit.armour("housecoat", "Housecoat", new String[] {"Tea Cosy", "Housecoat", "Pyjama Trousers", "Slippers"}, 0xE0B04A, 1.0,
				"A dressing gown still warm from the radiator. The cosy fits any head and the slippers have been worn down on one side by somebody else.", HEALTH, 60, DEFENSE, 12)
			.two("Cosy. +30 Health and +25 Defense.", HEALTH, 30, DEFENSE, 25)
			.four("Back to Ten Past: a hit that would leave you under a third of your health is taken again, a little more kindly. You mend a quarter of your health and everything within five blocks is pushed away. It happens once every 40 seconds. Under a roof you are also 25 harder to hurt.", STRENGTH, 30)
			.always(player -> {
				if (Acts.every(player, "housecoat_warm", 10) && !player.level().canSeeSky(player.blockPosition())) {
					act.buff(player, "housecoat_warm", 1.5, DEFENSE, 25);
				}
			})
			.on(1, Kit.onHurt("Back to Ten Past", 40, "With the whole set worn, a hit that leaves you under a third of your health mends you by a quarter and pushes everything within five blocks away.", (player, from) -> {
				if (Gear.setForm(player, "housecoat") <= 0 || Vitals.hp(player) > Vitals.maxHp(player) * 0.34) {
					return;
				}
				Acts.heal(player, 0.25);
				Gear.nearby(player.level(), player.position(), 5, Gear.enemies(player)).forEach(each -> {
					if (!Gear.resistsControl(each)) {
						Vec3 away = each.position().subtract(player.position()).multiply(1, 0, 1).normalize();
						each.setDeltaMovement(away.x * 1.1, 0.3, away.z * 1.1);
						each.needsSync = true;
					}
				});
				Sfx.circle(player.level(), player.position().add(0, 0.3, 0), 5, ParticleTypes.CAMPFIRE_COSY_SMOKE, 30);
				Acts.sound(player, "block.bell.use", 1.2, 1.4);
			})).winged().make();

		kit.gear("bread_knife", "Bread Knife", ItemKind.SWORD, true, "Long, thin and cheerful. It goes through a crust the way a rumour goes through a street.",
			List.of(Kit.click("Saw Through", 55, 7, "Three quick cuts across the five blocks in front of you, 85 each, with the back of the blade finishing on the third for 120 more.", player -> {
				ServerLevel level = player.level();
				Vec3 at = player.position(), way = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				for (int i = 0; i < 3; i++) {
					int cut = i;
					Tasks.later(i * 4, () -> {
						Gear.nearby(level, at, 5, Gear.enemies(player)).stream().filter(each -> each.position().subtract(at).normalize().dot(way) > 0.2).forEach(each -> {
							act.strike(player, each, cut == 2 ? 205 : 85);
						});
						Sfx.burst(level, at.add(way.scale(2.5)).add(0, 1.1, 0), ParticleTypes.SWEEP_ATTACK, 1, 0.1);
						Acts.sound(level, at, "item.axe.scrape", 1, 1.4 + cut * 0.2);
					});
				}
			})), DAMAGE, 205, STRENGTH, 85, CRIT_DAMAGE, 50, SPEED, 10);
		kit.gear("clothes_prop", "Clothes Prop", ItemKind.SPEAR, false, "A pole with a notch in it, for propping up a line of washing. It props up other things as well.",
			List.of(Kit.click("Hang Out", 50, 7, "Lifts a lane 18 blocks long. Everything in it takes 300 and is pegged to the spot, slowed hard for three seconds.", player -> {
				ServerLevel level = player.level();
				Vec3 eye = player.getEyePosition().add(0, -0.4, 0), end = eye.add(player.getLookAngle().scale(18));
				Gear.along(player, eye, end, 1.1).forEach(each -> {
					act.strike(player, each, 300);
					Acts.effect(each, MobEffects.SLOWNESS, 3, 5);
				});
				com.civilcraft.vfx.Beam.fire(level, eye, end, new com.civilcraft.vfx.Beam.Options(0xF4F0E4, 0.2f, 8, true));
				Acts.sound(player, "block.wool.place", 1, 0.8);
			})), DAMAGE, 178, STRENGTH, 85, SPEED, 10);
		kit.gear("peg_bow", "Peg Bow", ItemKind.BOW, false, "Strung with washing line. Every arrow goes out with a peg on it.",
			List.of(Kit.onHit("Pegged", 0, "A struck enemy is pegged for three seconds: slowed and glowing. A pegged enemy that is hit again takes 160 more and the peg comes off.", (player, target) -> {
				if (target.hasEffect(MobEffects.GLOWING)) {
					act.strike(player, target, 160);
					target.removeEffect(MobEffects.GLOWING);
					Sfx.burst(player.level(), target.getEyePosition(), ParticleTypes.CLOUD, 5, 0.3);
					Acts.sound(player, "block.wool.break", 1, 1.3);
				} else {
					Acts.effect(target, MobEffects.GLOWING, 3, 1);
					Acts.effect(target, MobEffects.SLOWNESS, 3, 1);
				}
			})), DAMAGE, 172, STRENGTH, 75, CRIT_CHANCE, 12);
		kit.gear("rolling_pin", "Rolling Pin", ItemKind.MACE, false, "Floured to the handles. It flattens most arguments.",
			List.of(Kit.click("Roll Out", 55, 8, "Rolls a lane 10 blocks long and three wide in front of you. Everything in it takes 260 and is carried to the far end, flattened.", player -> {
				ServerLevel level = player.level();
				Vec3 eye = player.position().add(0, 0.5, 0), look = com.civilcraft.slayer.Kit.flat(player.getLookAngle()), end = eye.add(look.scale(10));
				Gear.along(player, eye, end, 1.6).forEach(each -> {
					act.strike(player, each, 260);
					if (!Gear.resistsControl(each)) {
						each.setDeltaMovement(look.x * 1.3, 0.1, look.z * 1.3);
						each.needsSync = true;
					}
				});
				for (int i = 1; i <= 10; i++) {
					Sfx.burst(level, eye.add(look.scale(i)), ParticleTypes.POOF, 2, 0.3);
				}
				Acts.sound(player, "block.gravel.break", 1.2, 0.6);
			})), DAMAGE, 240, STRENGTH, 100, DEFENSE, 25);
		kit.gear("watering_can", "Watering Can", ItemKind.STAFF, false, "Brass rose, tin body, a handle worn bright. It has never been empty.",
			List.of(Kit.click("Shower", 70, 12, "Rain falls for four seconds on a circle of six blocks where you point. Enemies in it are slowed and cut for 60 twice a second. You mend 1% a second while you stand in it.", player -> {
				ServerLevel level = player.level();
				Vec3 at = Acts.aim(player, 14);
				Telegraph.circle(level, at, 6, 20, STEAM);
				Tasks.Handle rain = Tasks.every(10, () -> {
					Gear.nearby(level, at, 6, Gear.enemies(player)).forEach(each -> {
						act.strike(player, each, 60);
						Acts.effect(each, MobEffects.SLOWNESS, 2, 2);
					});
					if (player.position().distanceTo(at) < 6) {
						Acts.heal(player, 0.005);
					}
					Sfx.circle(level, at.add(0, 4, 0), 5, ParticleTypes.FALLING_WATER, 30);
				});
				Tasks.later(80, rain::cancel);
				Acts.sound(player, "weather.rain", 1, 1.0);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "poker_pick", "Poker Pick", "The poker, with ideas above its station.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "chopping_axe", "Chopping Axe", "Does the sticks for the morning fire and has never been asked for more.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "scuttle_shovel", "Scuttle Shovel", "The tin one. Everything it lifts is still faintly warm.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "weeding_hook", "Weeding Hook", "It gets the whole root and a little of the neighbour's.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "hose_rod", "Hose Rod", "The line is a length of green hose. What bites is surprised to be wet.", null, INTELLIGENCE, 20);

		kit.charm("back_door_key", "Back Door Key", Items.TRIPWIRE_HOOK, "From under the pot by the step. Everybody knows it is there.",
			"Under a roof you have 60 more Defense.", player -> {
				if (!player.level().canSeeSky(player.blockPosition())) {
					act.buff(player, "back_door_key", 1, DEFENSE, 60);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("sugar_lump", "Sugar Lump", Items.SUGAR, "One for the tea. It is held out on a flat palm for something that is not there.",
			"For three seconds in every ten you have 40 more Speed.", player -> {
				if (player.tickCount % 200 < 60) {
					act.buff(player, "sugar_lump", 1, SPEED, 40);
				}
			}, HEALTH, 20, SPEED, 5);
		kit.food("fresh_loaf", "Fresh Loaf", Items.BREAD, "Out of the oven a minute ago. The crust crackles for as long as you hold it.", "Eat", "Heals 40% of your health and gives 40 more Defense for 20 seconds.", 25, player -> {
			Acts.heal(player, 0.4);
			act.buff(player, "fresh_loaf", 20, DEFENSE, 40);
		}, "minecraft:wheat", 3, "minecraft:sugar", 1);
		kit.food("pot_of_tea", "Pot of Tea", Items.HONEY_BOTTLE, "Stewed exactly as long as it should be. There are two cups out.", "Drink",
			"Gives 60 more Intelligence and 20 more Speed for 30 seconds and puts you out if you are on fire.", 40, player -> {
				act.buff(player, "pot_of_tea", 30, INTELLIGENCE, 60, SPEED, 20);
				player.clearFire();
			}, "minecraft:dried_kelp", 2, "minecraft:glass_bottle", 1);
		kit.odd("stopped_watch", "Ten Past", Items.CLOCK, "A pocket watch from the drawer in the kitchen. Wind it and it stays at ten past, but it can take you back to it.",
			Kit.click("Put Back", 0, 40, "Puts you where you stood ten seconds ago and mends 15% of your health. If it has not been ten seconds yet it takes you to where you started.", player -> {
				Deque<Vec3> trail = PAST.get(player.getUUID());
				if (trail == null || trail.isEmpty()) {
					return;
				}
				Vec3 then = trail.peekFirst();
				Sfx.circle(player.level(), player.position().add(0, 0.3, 0), 1.5, ParticleTypes.CAMPFIRE_COSY_SMOKE, 12);
				player.teleportTo(then.x, then.y, then.z);
				Acts.heal(player, 0.15);
				Acts.sound(player, "block.note_block.bell", 1.2, 1.3);
			}));

		creatures(kit);
		site("morning_bakery", "The Bakery", 4, "morning_leaver", "morning_leaver", "morning_gnome");
		site("morning_egg", "The Boiled Egg", 3, "morning_leaver", "morning_paperboy", "morning_gnome");
		site("morning_front_door", "The Front Door", 3, "morning_paperboy", "morning_leaver", "morning_gnome");
		site("morning_garden", "The Back Garden", 3, "morning_gnome", "morning_paperboy", "morning_leaver");
		kit.loot("morning_bakery", Loot.drop("fresh_loaf", 1, 3, 0.7), Loot.drop("minecraft:wheat", 3, 8, 0.8), Loot.rare("sugar_lump", 0.02));
		kit.loot("morning_egg", Loot.drop("minecraft:egg", 2, 8, 0.8), Loot.drop("fresh_loaf", 1, 2, 0.6), Loot.drop("pot_of_tea", 1, 1, 0.4), Loot.rare("sugar_lump", 0.02));
		kit.loot("morning_front_door", Loot.drop("minecraft:milk_bucket", 1, 1, 0.5), Loot.drop("fresh_loaf", 1, 2, 0.6), Loot.drop("minecraft:string", 2, 6, 0.6), Loot.rare("back_door_key", 0.03));
		kit.loot("morning_garden", Loot.drop("minecraft:carrot", 3, 8, 0.7), Loot.drop("pot_of_tea", 1, 2, 0.5), Loot.rare("back_door_key", 0.02));
		kit.loot("morning_subject_kitchen", Loot.drop("fresh_loaf", 2, 4, 1.0), Loot.drop("pot_of_tea", 2, 3, 1.0), Loot.rare("stopped_watch", 1.0));
		kit.loot("morning_landing", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("pot_of_tea", 2, 4, 0.8));
	}

	private void creatures(Kit kit) {
		leaver = kit.creature(MobType.define("morning_leaver", EntityTypes.ZOMBIE).name("Leaver").hp(24).speed(0.9).every(10, mob -> {
			// Somebody on the way out. It walks off from anyone who comes near and the air stays warm where it was.
			ServerLevel level = (ServerLevel) mob.level();
			Player near = level.getNearestPlayer(mob, 9);
			if (near != null) {
				Vec3 away = mob.position().subtract(near.position()).multiply(1, 0, 1);
				if (away.lengthSqr() > 0.01) {
					Vec3 to = mob.position().add(away.normalize().scale(8));
					mob.getNavigation().moveTo(to.x, to.y, to.z, 1.0);
				}
				mob.setTarget(null);
			}
			Sfx.burst(level, mob.position().add(0, 0.2, 0), ParticleTypes.CAMPFIRE_COSY_SMOKE, 1, 0.1);
		}), Look.suit("morning_leaver").withHead());
		paperboy = kit.creature(MobType.define("morning_paperboy", EntityTypes.STRAY).name("Paperboy").hp(22).equip(EquipmentSlot.MAINHAND, "minecraft:bow").every(70, mob -> {
			// It posts the paper from a distance, and the paper lands where you were when it left its hand.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 400) {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 2.4, 24, TOAST).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) < 2.4) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.06).knockback(0));
					}
				});
				Acts.sound(mob, "entity.snowball.throw", 1, 0.8);
			}
		}), Look.suit("morning_paperboy").withHead());
		gnome = kit.creature(MobType.define("morning_gnome", EntityTypes.ZOMBIE).name("Gnome").hp(28).speed(1.3).scale(0.7).every(4, mob -> {
			// It only moves when nobody is looking at it. Nobody has seen it arrive anywhere.
			if (mob.getTarget() instanceof ServerPlayer player) {
				Vec3 to = mob.getEyePosition().subtract(player.getEyePosition()).normalize();
				if (player.getLookAngle().dot(to) > 0.8 && player.hasLineOfSight(mob)) {
					mob.getNavigation().stop();
					mob.setDeltaMovement(0, mob.getDeltaMovement().y, 0);
				}
			}
		}), Look.suit("morning_gnome").withHead());
		MobType caller = kit.creature(MobType.define("morning_caller", EntityTypes.VINDICATOR).name("Early Caller").hp(44).speed(1.1).scale(1.1).every(40, mob -> {
			// It knocks three times where you are standing. Whoever is still there at the third has opened the door.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 900) {
				Vec3 at = player.position();
				ServerLevel level = (ServerLevel) mob.level();
				for (int i = 0; i < 3; i++) {
					boolean last = i == 2;
					Telegraph.circle(level, at, 2.6, 24 + i * 14, last ? RED : DOOR).onFire(() -> {
						Acts.sound(level, at, "block.wooden_door.close", 1.2, last ? 0.6 : 1.0);
						if (last && player.isAlive() && player.position().distanceTo(at) < 2.6) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.11).knockback(0));
						}
					});
				}
				Acts.sound(mob, "entity.villager.ambient", 1.2, 0.8);
			}
		}), Look.suit("morning_caller").withHead().withShell("morning_caller").raised(1.0));
		local(leaver, 6);
		local(gnome, 3);
		local(paperboy, 4);
		hunter(caller);
		body = kit.creature(CopyBoss.body("morning_ten_past", "Ten Past", EntityTypes.ZOMBIE, 2.8), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new TenPast(this, level, centre, participants);
	}

	/**
	 * Ten Past: the alarm clock off the landing table, which went off at ten past eight and has not been told it can stop. It rings
	 * the floor in pulses, pops toast under people, slams doors down the hall, boils over and drops the snooze button. When it is
	 * half spent the hands come off and sweep the floor: the minute hand far, the hour hand short and the two nearly in a line.
	 */
	private static final class TenPast extends CopyBoss {
		TenPast(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("sugar_lump", 0.06), rare("back_door_key", 0.05));
			basicAttack(pct(9), 1.7);
			move(alarm(), 1.5, 11);
			move(circles("Toast Pops", TOAST, 2.6, 16, Blk.of("cc:hearth_tile"), target -> {
				List<Vec3> spots = new ArrayList<>();
				for (Vec3 each : everyone()) {
					spots.add(each);
					spots.add(each.add(boss().getRandom().nextGaussian() * 3, 0, boss().getRandom().nextGaussian() * 3));
				}
				return spots;
			}), 1.4, 9);
			move(lanes("Door Slam", DOOR, 2.0, 18, target -> {
				List<Vec3> ends = new ArrayList<>();
				double turn = boss().getRandom().nextDouble() * Math.PI;
				for (int i = 0; i < 4; i++) {
					double a = turn + i * Math.PI / 2;
					ends.add(boss().position());
					ends.add(boss().position().add(Math.cos(a) * 32, 0, Math.sin(a) * 32));
				}
				return ends;
			}), 1.6, 10);
			move(circles("Steam Vents", STEAM, 3.5, 16, Blk.of("white_concrete"), target -> round(boss().position(), 6, 13, boss().getRandom().nextDouble() * 6)), 1.5, 12);
			move(snooze(), 1.8, 13);
			move(quarterPast().fromPhase(2), 2.0, 16);
			phase(0.5, () -> {
				say("&7It is ten past. It was ten past before. It is ten past again.");
				call(paperboy, 2, 9);
			});
		}

		/** The floor rings out in three pulses over the same ground, so the quiet in between is the place to stand. */
		private Move alarm() {
			return Move.of("Alarm", (fight, target, windup) -> {
				Vec3 at = boss().position();
				for (int i = 0; i < 3; i++) {
					Telegraph mark = Telegraph.ring(level(), at, 6, 13, windup + i * 16, i == 1 ? WARM : RED);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(14), 0.7, at);
						Acts.sound(boss(), "block.bell.use", 2, 1.5);
					});
				}
			});
		}

		/** The button is a very large button. */
		private Move snooze() {
			return Move.of("Snooze Button", (fight, target, windup) -> {
				Vec3 at = boss().position();
				Telegraph mark = Telegraph.circle(level(), at, 8, windup + 10, WARM);
				Acts.sound(boss(), "block.note_block.bass", 2, 0.5);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(26), 1.0, at);
					Acts.sound(boss(), "block.anvil.land", 1.5, 0.7);
				});
			});
		}

		/** Both hands come off and sweep. At ten past they are nearly one line, so the line is what to leave. Ten minutes on they have turned. */
		private Move quarterPast() {
			return Move.of("Quarter Past", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double turn = boss().getRandom().nextDouble() * Math.PI * 2;
				for (int pass = 0; pass < 2; pass++) {
					double a = turn + pass * 1.1;
					Vec3 way = new Vec3(Math.cos(a), 0, Math.sin(a));
					for (Vec3 end : new Vec3[] {at.add(way.scale(30)), at.add(way.scale(-20))}) {
						Telegraph mark = Telegraph.line(level(), at, end, 2.4, windup + pass * 24, RED);
						fight.mark(mark, () -> {
							fight.hit(mark, pct(22), 0.6, at);
							Acts.sound(boss(), "block.note_block.hat", 2, 1.5);
						});
					}
				}
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState red = Blk.of("red_concrete"), face = Blk.of("white_concrete"), black = Blk.of("black_concrete"), gold = Blk.of("waxed_copper_block"), iron = Blk.of("iron_block"),
				brown = Blk.of("brown_concrete"), pink = Blk.of("pink_wool"), cream = Blk.of("bone_block"), lit = Blk.of("shroomlight");
			Body clock = Body.on(boss())
				.block(brown, -1.0, 0.7, 0, 0.9f, 1.4f, 0.9f).block(brown, 1.0, 0.7, 0, 0.9f, 1.4f, 0.9f)
				.block(pink, -1.0, 0.15, 0.35, 1.2f, 0.3f, 1.6f).block(pink, 1.0, 0.15, 0.35, 1.2f, 0.3f, 1.6f)
				.block(red, 0, 3.2, 0, 4.8f, 3.6f, 2.4f).block(cream, 0, 3.2, 1.0, 4.9f, 0.3f, 0.4f)
				.block(face, 0, 3.3, 1.22, 3.8f, 3.0f, 0.12f)
				.block(black, 0, 4.55, 1.32, 0.14f, 0.4f, 0.06f).block(black, 0, 2.05, 1.32, 0.14f, 0.4f, 0.06f)
				.block(black, 1.7, 3.3, 1.32, 0.4f, 0.14f, 0.06f).block(black, -1.7, 3.3, 1.32, 0.4f, 0.14f, 0.06f)
				.block(black, 0.3, 3.65, 1.34, 0.32f, 0.32f, 0.06f).block(black, 0.62, 3.95, 1.34, 0.32f, 0.32f, 0.06f).block(black, 0.94, 4.15, 1.34, 0.32f, 0.32f, 0.06f)
				.block(black, -0.3, 3.0, 1.34, 0.3f, 0.3f, 0.06f).block(black, -0.58, 2.75, 1.34, 0.3f, 0.3f, 0.06f)
				.block(gold, 0, 3.3, 1.36, 0.3f, 0.3f, 0.08f)
				.block(lit, -1.9, 1.8, 1.22, 0.4f, 0.3f, 0.1f).block(lit, -1.3, 1.8, 1.22, 0.4f, 0.3f, 0.1f)
				.block(iron, -1.5, 5.4, 0, 1.7f, 0.5f, 1.7f).block(gold, -1.5, 5.85, 0, 1.3f, 0.5f, 1.3f).block(iron, -1.5, 6.25, 0, 0.3f, 0.5f, 0.3f)
				.block(iron, 1.5, 5.4, 0, 1.7f, 0.5f, 1.7f).block(gold, 1.5, 5.85, 0, 1.3f, 0.5f, 1.3f).block(iron, 1.5, 6.25, 0, 0.3f, 0.5f, 0.3f)
				.block(iron, 0, 5.5, 0, 0.15f, 1.0f, 0.15f).block(iron, 0, 6.1, 0, 0.7f, 0.18f, 0.18f, 20f)
				.block(black, 2.55, 3.2, 0, 0.3f, 1.8f, 1.6f).block(black, -2.55, 3.2, 0, 0.3f, 1.8f, 1.6f)
				.block(red, 0, 5.1, 0, 3.0f, 0.4f, 1.6f);
			clock.start();
			onCleanup(clock::stop);
		}
	}
}
