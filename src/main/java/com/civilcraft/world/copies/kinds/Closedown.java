package com.civilcraft.world.copies.kinds;

import static com.civilcraft.stats.Stat.*;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.gather.Gathering;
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
import com.civilcraft.world.copies.Copies;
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
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.WeakHashMap;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy F8, Closedown. Subject: the dot left when the set in E8 was switched off. The land is black glass lit by one white dot in the
 * sky, and what was on is burnt faintly into it: bars of colour, a ring, rows of chairs and ground torn sideways along scan lines.
 * The one thing only this copy does is the burn. A burnt in bar acts for as long as you stand on it, mining one drops what was
 * in it, and the dot shrinks the whole time anybody is here, so every trip is a race against the dark.
 */
public final class Closedown extends Copy {
	private static final String[] PARTS = {"blank_field", "burnt_bands", "torn_picture", "chair_rows"};
	private static final int WHITE = 0xE8F4FF;
	private static final int DARK = 0x10121A;
	private static final int[] BARS = {0xE8E8E8, 0xE8D84C, 0x4CD8E8, 0x4CE860, 0xE84CE0, 0xE84C4C, 0x4C58E8};
	private static final Map<UUID, ArrayDeque<double[]>> TRAIL = new HashMap<>();
	private static final Map<UUID, int[]> HITS = new HashMap<>();
	private static final Map<UUID, Long> FED = new HashMap<>();
	private static boolean listening;
	private static Acts acts;
	private static MobType afterimage;
	private static MobType watcher;
	private static MobType body;

	public Closedown() {
		super(Letter.F, 8, "Closedown", 0x9CC8D8);
	}

	@Override
	public String subject() {
		return "the dot left when the set in E-8 was switched off";
	}

	@Override
	public String subjectPlace() {
		return "closedown_dead_set";
	}

	@Override
	public String thinPointPlace() {
		return "closedown_ring_hole";
	}

	@Override
	public String postPlace() {
		return "closedown_watch_post";
	}

	@Override
	public String arrival() {
		return "Reading: dark. One point of light, and it is less than it was.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:closedown_dark_glass", "cc:closedown_afterglow");
	}

	@Override
	public String bossPlace() {
		return "closedown_front_room";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Tube(seed);
	}

	// the dot

	/**
	 * How much of the dot is left. It starts full whenever the copy has been empty for a minute and loses everything over twenty
	 * minutes. Everybody in the copy shares it. Standing on afterglow or a burnt in bar is standing in light, so the dark skips you there.
	 */
	private static final class Dot {
		static final long SPAN = 24_000;
		private static final Map<ServerLevel, long[]> OPEN = new WeakHashMap<>();

		private Dot() {
		}

		/** The copy's clock: start, last seen, what has been given back and the stage already announced. */
		static long[] touch(ServerLevel level) {
			long now = level.getGameTime();
			long[] s = OPEN.get(level);
			if (s == null || now - s[1] > 1200 || now < s[0]) {
				s = new long[] {now, now, 0, 0};
				OPEN.put(level, s);
			}
			s[1] = now;
			return s;
		}

		static double fraction(ServerLevel level) {
			long[] s = OPEN.get(level);
			if (s == null) {
				return 1;
			}
			long gone = level.getGameTime() - s[0] - s[2];
			if (gone < 0) {
				s[2] = level.getGameTime() - s[0];
				gone = 0;
			}
			return Math.max(0, 1 - (double) gone / SPAN);
		}

		static void grow(ServerLevel level, double share) {
			long[] s = OPEN.get(level);
			if (s != null) {
				s[2] += (long) (share * SPAN);
			}
		}

		static void shrink(ServerLevel level, double share) {
			long[] s = OPEN.get(level);
			if (s != null) {
				s[2] -= (long) (share * SPAN);
			}
		}

		static int stage(double fraction) {
			return fraction > 0.75 ? 0 : fraction > 0.5 ? 1 : fraction > 0.25 ? 2 : fraction > 0.08 ? 3 : 4;
		}
	}

	private static Block block(String id) {
		return Blk.of("cc:" + id).getBlock();
	}

	/** 1 for a warm burnt bar, 2 for a cool one, 3 for afterglow and 0 for anything else. */
	private static int lit(BlockState state) {
		Block b = state.getBlock();
		return b == block("closedown_burn_warm") ? 1 : b == block("closedown_burn_cool") ? 2 : b == block("closedown_afterglow") ? 3 : 0;
	}

	private static boolean inDark(ServerPlayer player) {
		Long until = FED.get(player.getUUID());
		return until == null || until < player.level().getGameTime();
	}

	/**
	 * Once a second for each person. The dot dims by stages: past the first quarter the dark begins to close in, further on it slows
	 * and weakens, and at the end it blinds. The bars and the afterglow keep it off. Standing on a burnt in bar acts as the same bar
	 * did when it was a picture. Now and then something small goes wrong and nobody says what.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		long[] clock = Dot.touch(level);
		double fraction = Dot.fraction(level);
		int stage = Dot.stage(fraction);
		if (stage > clock[3]) {
			String line = switch (stage) {
				case 1 -> "&7The dot is a little smaller.";
				case 2 -> "&7The dot is half of what it was.";
				case 3 -> "&8The dot is a pinprick.";
				default -> "&8The dot has gone.";
			};
			for (ServerPlayer each : level.players()) {
				Txt.actionBar(each, line);
			}
			Acts.sound(level, player.position(), "block.lever.click", 1, 0.5);
		}
		clock[3] = stage;
		int under = lit(level.getBlockState(player.blockPosition().below()));
		if (under == 1 && acts != null) {
			acts.buff(player, "closedown_warm", 3, STRENGTH, 40, SPEED, 15);
			Sfx.burst(level, player.position().add(0, 0.1, 0), ParticleTypes.FLAME, 2, 0.02);
		} else if (under == 2 && acts != null) {
			acts.buff(player, "closedown_cool", 3, DEFENSE, 60);
			if (Acts.every(player, "closedown_cool_mend", 5)) {
				Acts.heal(player, 0.01);
			}
		}
		if (under == 0 && stage >= 2 && inDark(player)) {
			if (stage == 2) {
				Acts.effect(player, MobEffects.DARKNESS, 3, 1);
			} else if (stage == 3) {
				Acts.effect(player, MobEffects.DARKNESS, 3, 1);
				Acts.effect(player, MobEffects.SLOWNESS, 3, 1);
				Acts.effect(player, MobEffects.WEAKNESS, 3, 1);
			} else {
				Acts.effect(player, MobEffects.BLINDNESS, 3, 1);
				Acts.effect(player, MobEffects.SLOWNESS, 3, 2);
				Acts.effect(player, MobEffects.WEAKNESS, 3, 2);
			}
		}
		wrong(player, level);
	}

	private void wrong(ServerPlayer player, ServerLevel level) {
		ArrayDeque<double[]> trail = TRAIL.computeIfAbsent(player.getUUID(), key -> new ArrayDeque<>());
		trail.addLast(new double[] {player.getX(), player.getY(), player.getZ(), player.getYRot()});
		double[] old = trail.size() > 60 ? trail.removeFirst() : null;
		int roll = level.getRandom().nextInt(500);
		Vec3 here = player.position();
		if (roll < 2) {
			// A set clicks somewhere and the dot is a little bigger for a second.
			Acts.sound(level, here.add(8, 2, 0), "block.lever.click", 1.2, 0.6);
			Acts.sound(level, here.add(8, 2, 0), "block.beacon.activate", 0.5, 2.0);
			Acts.effect(player, MobEffects.NIGHT_VISION, 1.5, 1);
		} else if (roll < 4) {
			// Somebody on a sofa shifts their weight.
			Vec3 at = here.add(level.getRandom().nextGaussian() * 1.5 + 2, 0, level.getRandom().nextGaussian() * 1.5 - 2);
			Acts.sound(level, at, "block.wool.step", 1.0, 0.6);
			Tasks.later(8, () -> Acts.sound(level, at, "block.wool.place", 0.8, 0.5));
			Tasks.later(30, () -> Acts.sound(level, at, "entity.player.breath", 0.6, 0.7));
		} else if (roll < 6 && old != null) {
			// Your outline is burnt into the ground where you stood a minute ago, facing the other way.
			double yaw = Math.toRadians(old[3] + 180);
			Vec3 face = new Vec3(-Math.sin(yaw), 0, Math.cos(yaw)), side = new Vec3(face.z, 0, -face.x);
			Vec3 at = new Vec3(old[0], old[1] + 0.08, old[2]);
			for (int i = 0; i < 6; i++) {
				Tasks.later(i * 20, () -> {
					Sfx.circle(level, at.add(face.scale(0.15)), 0.26, ParticleTypes.ELECTRIC_SPARK, 10);
					Sfx.line(level, at.add(side.scale(0.5)).add(face.scale(-0.25)), at.add(side.scale(-0.5)).add(face.scale(-0.25)), ParticleTypes.ELECTRIC_SPARK, 0.12);
					Sfx.line(level, at.add(face.scale(-0.25)), at.add(face.scale(-0.95)), ParticleTypes.ELECTRIC_SPARK, 0.12);
					Sfx.line(level, at.add(side.scale(0.5)).add(face.scale(-0.25)), at.add(side.scale(0.55)).add(face.scale(-0.8)), ParticleTypes.ELECTRIC_SPARK, 0.12);
					Sfx.line(level, at.add(side.scale(-0.5)).add(face.scale(-0.25)), at.add(side.scale(-0.55)).add(face.scale(-0.8)), ParticleTypes.ELECTRIC_SPARK, 0.12);
				});
			}
		}
	}

	// the land

	/**
	 * Four kinds of ground in cells about 240 blocks across. The blank field is glass dunes with long lit streaks and tall black crags.
	 * Burnt bands are seven bars of colour that step up and fall away in cliffs, with a sunk ring burnt into the middle of the cell.
	 * The torn picture is hills sheared sideways along every third scan line. Chair rows are terraces with a burnt line along each
	 * edge. The shapes are worked out from the seed alone so the land that lays a burnt bar and the code that pays out for mining one
	 * always agree.
	 */
	private static final class Tube extends Land {
		private static final int BASE = 88;
		private static final int CELL = 240;
		private final BlockState glass = b("cc:closedown_dark_glass"), glow = b("cc:closedown_afterglow"), warm = b("cc:closedown_burn_warm"), cool = b("cc:closedown_burn_cool"),
			bed = b("bedrock"), shard = b("black_stained_glass"), rod = b("lightning_rod"), cable = b("copper_block"), tint = b("tinted_glass"), seat = b("dark_oak_stairs[facing=east]"),
			back = b("dark_oak_planks"), lamp = b("sea_lantern"), bar = b("iron_bars");

		Tube(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return 0;
		}

		/** What one column is: its kind, how high, what is burnt into it and whether it holds afterglow. */
		private record Spot(int kind, int top, int burn, boolean glows) {
		}

		/** 0 for none, 1 for a warm burnt bar and 2 for a cool one. */
		static int shape(long seed, int x, int z) {
			return spot(seed, x, z).burn;
		}

		static Spot spot(long seed, int x, int z) {
			Noise.Cell cell = Noise.cell(seed ^ 1, x, z, CELL);
			int kind = (int) (cell.roll(1) * 4);
			double blend = Noise.step(2, 40, cell.edge());
			double own;
			int burn = 0;
			boolean glows = false;
			switch (kind) {
				case 0 -> {
					own = BASE + 14 * (0.5 + 0.5 * Noise.layers(seed ^ 11, x, z, 90, 3)) + 3 * Noise.at(seed ^ 12, x, z, 18) + 62 * Math.pow(Noise.ridge(seed ^ 14, x, z, 150), 5);
					glows = Math.floorMod(z, 37) < 2 && Noise.at(seed ^ 13, x, z, 60) > -0.1;
				}
				case 1 -> {
					int barIndex = Math.floorDiv(x, 34);
					own = BASE + 8 + 5 * Math.floorMod(barIndex, 4);
					if (Math.floorMod(x, 34) < 2) {
						own -= 3;
					} else {
						burn = Math.floorMod(barIndex, 2) == 0 ? 1 : 2;
					}
					double ring = Math.abs(cell.distance() - 55);
					if (ring < 3) {
						own = BASE + 4;
						burn = 2;
					} else if (cell.distance() < 52) {
						own = BASE + 6 + 2 * Noise.at(seed ^ 15, x, z, 20);
						burn = ring < 6 ? 1 : 0;
						glows = burn == 0 && Noise.at(seed ^ 16, x, z, 16) > 0.2;
					}
				}
				case 2 -> {
					int shift = (int) (Noise.unit(Noise.hash(seed ^ 21, Math.floorDiv(z, 3), 0)) * 14);
					own = BASE + 6 + 34 * Math.pow(Math.max(0, 0.5 + 0.5 * Noise.layers(seed ^ 22, x + shift, z, 70, 3)), 1.5);
					glows = Noise.at(seed ^ 23, x + shift, z, 9) > 0.35;
				}
				default -> {
					int row = Math.floorDiv(z, 10);
					own = BASE + 3 + 6 * Math.floorMod(row, 3) + (Math.floorMod(row, 7) == 0 ? 10 : 0);
					if (Math.floorMod(z, 10) == 0) {
						burn = 2;
					}
					glows = Math.floorMod(z, 10) == 9 && Math.floorMod(x, 6) < 3;
				}
			}
			return new Spot(kind, (int) Math.round(Noise.mix(BASE, own, blend)), blend > 0.5 ? burn : 0, glows);
		}

		@Override
		public int surface(int x, int z) {
			return spot(seed, x, z).top;
		}

		@Override
		public int biome(int x, int z) {
			return (int) (Noise.cell(seed ^ 1, x, z, CELL).roll(1) * 4);
		}

		@Override
		public void column(Column c) {
			Spot s = spot(seed, c.x, c.z);
			int top = s.top;
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top, glass);
			// Thin dark seams a few blocks down where the ground was stacked scan line on scan line.
			for (int y = c.minY + 2; y < top - 3; y += 5) {
				if (Math.floorMod(y + c.z, 9) == 0) {
					c.set(y, glow);
				}
			}
			if (s.burn != 0) {
				c.fill(top - 1, top, s.burn == 1 ? warm : cool);
			} else if (s.glows) {
				c.fill(top - 1, top, glow);
			}
		}

		@Override
		public void dress(Dresser d) {
			// Blank field: masts with a rod on the end, and the odd shard of black glass leaning out of the ground.
			d.scatter(0.12, 0, (x, y, z) -> {
				int h = d.range(14, 30);
				d.post(x, y, z, h, bar);
				d.post(x, y + h, z, 3, rod);
			});
			d.scatter(0.35, 0, (x, y, z) -> d.spike(x, y, z, d.range(2.0, 4.0), d.range(8, 22), d.range(-3.0, 3.0), d.range(-3.0, 3.0), shard));
			d.scatter(0.5, 0, (x, y, z) -> d.blob(x, y, z, d.range(2.0, 4.0), 0.8, d.range(2.0, 4.0), 0.3, true, glow));
			// Bands: loops of cable between the bars and tubes of tinted glass standing on their ends.
			d.scatter(0.25, 1, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(14.0, 26.0), d.range(6.0, 12.0), 0.9, cable));
			d.scatter(0.3, 1, (x, y, z) -> d.post(x, y, z, d.range(5, 11), tint));
			// Torn picture: slabs thrown over at a lean, with a few lit grains caught on them.
			d.scatter(0.45, 2, (x, y, z) -> d.spike(x, y, z, d.range(3.0, 6.0), d.range(12, 30), d.range(-6.0, 6.0), 0.0, shard));
			d.scatter(0.6, 2, (x, y, z) -> d.blob(x, y + 1, z, d.range(1.5, 3.0), 1.0, d.range(1.5, 3.0), 0.5, false, glow));
			// Chair rows: every chair faces the dot.
			d.scatter(1.6, 3, (x, y, z) -> {
				d.set(x, y, z, seat);
				d.set(x - 1, y, z, back);
				d.set(x - 1, y + 1, z, back);
			});
			d.scatter(0.1, 3, (x, y, z) -> {
				d.post(x, y, z, 4, bar);
				d.set(x, y + 4, z, lamp);
			});
		}
	}

	// the content

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("closedown_dark_glass", "Cold Glass", 1.4, 0, "Black glass that was warm a minute ago.");
		kit.block("closedown_afterglow", "Afterglow", 1.0, 5, "Lit by the dot a moment ago. It has not worked out that it can stop.");
		kit.block("closedown_burn_warm", "Warm Bar", 1.2, 3, "A bar of colour burnt into the glass. Stand on it and your feet remember the programme.");
		kit.block("closedown_burn_cool", "Cool Bar", 1.2, 2, "The other half of the picture. It was a night scene and nobody got to the end of it.");
		kit.ore("closedown_dotsilver", "Dotsilver", 0, -20, 150, 2, Items.IRON_NUGGET, "Beads of white that stayed behind when the picture went. Each was the middle of something.");
		kit.ore("closedown_burnstone", "Burnstone", 1, -40, 130, 1, Items.CHARCOAL, "Glass with a ghost in it. Turn it over and the ghost turns over too.");
		kit.ore("closedown_humcopper", "Humcopper", 2, -64, 50, 0, Items.COPPER_INGOT, "Copper that hums at the pitch the room used to. Hold it to an ear and it stops.");
		kit.ore("closedown_tubeglass", "Tubeglass", 3, -64, 10, 3, Items.PRISMARINE_CRYSTALS, "The glass of the tube itself. Things seen through it are a little greener and a little later.");
		kit.part("closedown_standby_light", "Standby Light", Items.REDSTONE, "The small red light that stays on after the set is off. It was the last thing in the room that was awake.");

		kit.armour("closedown_tube", "Screenglass", new String[] {"Tube Visor", "Burn-in Plate", "Lead Wraps", "Plug Boots"}, 0x5C7F8E, 1.0,
				"Curved dark glass across the chest and face with a faint picture burnt into it. A cord runs down the back and drags a plug along the ground.", HEALTH, 40, DEFENSE, 20)
			.two("Warmed up. +40 Defense and +20 Health.", DEFENSE, 40, HEALTH, 20)
			.four("Afterimage: when you are hit and have not been for eight seconds a bright copy of you stays where you stood for three seconds. Anything that touches it is cut for 220. You also mend 1% of your health every five seconds, 3% on a burnt in bar.", STRENGTH, 40)
			.always(player -> {
				if (Acts.every(player, "closedown_glow", 5)) {
					int under = lit(player.level().getBlockState(player.blockPosition().below()));
					Acts.heal(player, under == 1 || under == 2 ? 0.03 : 0.01);
				}
			})
			.on(1, Kit.onHurt("Afterimage", 8, "With the whole set worn, a hit after eight quiet seconds leaves a bright copy of you for three seconds. Whatever touches it is cut for 220.", (player, attacker) -> {
				if (Gear.setForm(player, "closedown_tube") <= 0) {
					return;
				}
				ServerLevel level = player.level();
				Vec3 at = player.position();
				Tasks.Handle guard = Tasks.every(5, () -> {
					Sfx.circle(level, at.add(0, 0.1, 0), 0.7, ParticleTypes.END_ROD, 8);
					Sfx.burst(level, at.add(0, 1.0, 0), ParticleTypes.ELECTRIC_SPARK, 4, 0.1);
					Gear.nearby(level, at, 1.8, Gear.enemies(player)).forEach(each -> act.strike(player, each, 220));
				});
				Tasks.later(60, guard::cancel);
				Acts.sound(player, "block.beacon.deactivate", 1.2, 1.8);
			})).winged().make();

		kit.gear("closedown_off_switch", "Off Switch", ItemKind.SWORD, true, "A broad plate with one rocker in it. It has been pressed so many times that it only goes one way.",
			List.of(Kit.click("Cut to Black", 70, 10, "Marks a dark disc five blocks wide on the spot you look at. A second later it goes off: everything in it is cut for 300 and blinded for two seconds.", player -> {
				Vec3 at = Acts.aim(player, 14);
				act.blast(player, at, DARK, 5, 20, 300, hit -> hit.forEach(each -> Acts.effect(each, MobEffects.BLINDNESS, 2, 1)));
				Acts.sound(player, "block.lever.click", 1.4, 0.5);
			})), DAMAGE, 205, STRENGTH, 80, CRIT_DAMAGE, 50, SPEED, 6);
		kit.gear("closedown_contrast_dial", "Contrast Dial", ItemKind.DAGGER, false, "A knurled wheel with a blade where the numbers stop. Everything is a little too bright and a little too black.",
			List.of(Kit.onHit("Contrast", 0, "Every third hit flares. Everything within three blocks of the target is cut for 170 and glows for three seconds.", (player, target) -> {
				int[] n = HITS.computeIfAbsent(player.getUUID(), key -> new int[1]);
				if (++n[0] >= 3) {
					n[0] = 0;
					Sfx.burst(player.level(), target.position().add(0, 1, 0), ParticleTypes.END_ROD, 20, 0.3);
					Gear.nearby(player.level(), target.position(), 3, Gear.enemies(player)).forEach(each -> {
						act.strike(player, each, 170);
						Acts.effect(each, MobEffects.GLOWING, 3, 1);
					});
					Acts.sound(player, "block.beacon.power_select", 1.2, 1.9);
				}
			})), DAMAGE, 150, STRENGTH, 70, CRIT_CHANCE, 22, CRIT_DAMAGE, 62, SPEED, 12);
		kit.gear("closedown_rabbit_ears", "Rabbit Ears", ItemKind.SPEAR, false, "Two telescopic rods on a weighted base, pulled out to full length and bent a little by whoever last tried to get a picture.",
			List.of(Kit.click("Reception", 55, 8, "Two lances go out ahead of you half a second apart, twelve blocks long. The first cuts for 210 and the second for 160.", player -> {
				for (int i = 0; i < 2; i++) {
					double dmg = i == 0 ? 210 : 160, pitch = i == 0 ? 1.4 : 1.8;
					Tasks.later(i * 10, () -> {
						act.lance(player, WHITE, 12, 1.4, dmg);
						Acts.sound(player, "block.amethyst_block.resonate", 1.2, pitch);
					});
				}
			})), DAMAGE, 180, STRENGTH, 85, SPEED, 10);
		kit.gear("closedown_mains_axe", "Mains Axe", ItemKind.AXE, false, "A fire axe with the plug still on its cable. The plug has been pulled many times. The cable has not come out of the wall.",
			List.of(Kit.click("Pull the Plug", 60, 9, "Everything within eight blocks is dragged in to you. A moment later everything within four and a half blocks is cut for 150 and slowed for three seconds.", player -> {
				Vec3 at = player.position();
				Acts.pull(player, at, 8, 1.1);
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 8, ParticleTypes.ELECTRIC_SPARK, 40);
				Tasks.later(10, () -> Gear.nearby(player.level(), at, 4.5, Gear.enemies(player)).forEach(each -> {
					act.strike(player, each, 150);
					Acts.effect(each, MobEffects.SLOWNESS, 3, 2);
				}));
				Acts.sound(player, "block.respawn_anchor.deplete", 1.2, 1.6);
			})), DAMAGE, 218, STRENGTH, 95, DEFENSE, 15);
		kit.gear("closedown_remote", "The Remote", ItemKind.STAFF, false, "Forty buttons and one that works. Most of them have been pressed until the labels are gone.",
			List.of(Kit.click("Mute", 70, 12, "A hush lies on the spot you look at for five seconds, five blocks wide. Whatever stands in it is slowed hard and cut for 60 twice a second.", player -> {
				Vec3 at = Acts.aim(player, 16);
				Acts.patch(player, at, 0x8890A0, 5, 100, each -> {
					act.strike(player, each, 60);
					Acts.effect(each, MobEffects.SLOWNESS, 2, 4);
				});
				Sfx.circle(player.level(), at.add(0, 0.5, 0), 5, ParticleTypes.SMOKE, 30);
				Acts.sound(player, "block.sculk_sensor.clicking_stop", 1.4, 0.7);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "closedown_tube_pick", "Tube Pick", "A pick with a glass head. It rings once on every stone and then goes quiet, as if listening.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "closedown_cable_chopper", "Cable Chopper", "It takes a cable out at the wall and leaves the plug where it is.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "closedown_ash_scoop", "Ash Scoop", "For taking up what is left on the screen after the picture has gone.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "closedown_raster_rake", "Raster Rake", "Eleven teeth, each one a line. It leaves the ground in rows that are very slightly the wrong width.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "closedown_aerial_rod", "Aerial Rod", "An aerial on a reel. It picks up what is down there and does not say which channel.", null, INTELLIGENCE, 20);

		kit.charm("closedown_spare_fuse", "Spare Fuse", Items.REDSTONE_TORCH, "Three amps. It was in the plug the whole time.",
			"While the dot is under half you have 70 more Defense.", player -> {
				if (Dot.fraction(player.level()) < 0.5) {
					act.buff(player, "closedown_fuse", 1, DEFENSE, 70);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("closedown_tuning_ring", "Tuning Ring", Items.ENDER_EYE, "A knob taken off a dial. It was never quite on a channel.",
			"While you stand on a burnt in bar you have 25 more Speed.", player -> {
				int under = lit(player.level().getBlockState(player.blockPosition().below()));
				if (under == 1 || under == 2) {
					act.buff(player, "closedown_tuning", 1, SPEED, 25);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.food("closedown_late_supper", "Late Supper", Items.BREAD, "Left on a tray by the set. It is still warm and has been for some time.", "Eat",
			"Heals 35% of your health. For 90 seconds the dark does not close in on you.", 25, player -> {
				Acts.heal(player, 0.35);
				FED.put(player.getUUID(), player.level().getGameTime() + 1800);
			}, "minecraft:bowl", 1, "minecraft:baked_potato", 1);
		kit.food("closedown_cold_cocoa", "Cold Cocoa", Items.HONEY_BOTTLE, "A mug with a skin on it. Nobody has touched the skin.", "Drink",
			"Heals 12% of your health and gives 60 more Intelligence and 20 more Speed for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.12);
				act.buff(player, "closedown_cocoa", 30, INTELLIGENCE, 60, SPEED, 20);
			}, "minecraft:glass_bottle", 1, "minecraft:cocoa_beans", 1);
		kit.odd("closedown_vertical_hold", "Vertical Hold", Items.CLOCK, "The knob on the back that stops the picture rolling. It turns a little further every time.",
			Kit.click("Vertical Hold", 40, 90, "The dot grows by a quarter for everyone in the copy and the picture steadies. It begins to shrink again at once.", player -> {
				ServerLevel level = player.level();
				if (!(Copies.of(level) instanceof Closedown)) {
					Txt.actionBar(player, "&7The picture holds. It was not rolling.");
					return;
				}
				Dot.touch(level);
				Dot.grow(level, 0.25);
				for (ServerPlayer each : level.players()) {
					Txt.actionBar(each, "&7The picture steadies.");
				}
				Sfx.sphere(level, player.position().add(0, 1, 0), 2.5, ParticleTypes.END_ROD, 40);
				Acts.sound(player, "block.beacon.activate", 1.4, 1.5);
			}));

		creatures(kit);
		site("closedown_sofa_row", "The Sofa Row", 4, "closedown_afterimage", "closedown_afterimage", "closedown_watcher");
		site("closedown_aerial", "The Aerial", 3, "closedown_watcher", "closedown_watcher", "closedown_afterimage");
		site("closedown_shopfront", "The Shopfront", 3, "closedown_afterimage", "closedown_watcher", "closedown_afterimage");
		// Subject, thin point and post are structures of their own: closedown_dead_set, closedown_ring_hole, closedown_watch_post.
		kit.loot("closedown_sofa_row", Loot.drop("closedown_late_supper", 1, 3, 0.6), Loot.drop("closedown_cold_cocoa", 1, 2, 0.5), Loot.rare("closedown_spare_fuse", 0.02));
		kit.loot("closedown_aerial", Loot.drop("minecraft:copper_ingot", 3, 8, 0.7), Loot.drop("closedown_cold_cocoa", 1, 2, 0.5), Loot.rare("closedown_tuning_ring", 0.02));
		kit.loot("closedown_shopfront", Loot.drop("minecraft:glass_bottle", 2, 6, 0.7), Loot.drop("closedown_late_supper", 1, 2, 0.5), Loot.rare("closedown_spare_fuse", 0.02));
		kit.loot("closedown_front_room", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("closedown_late_supper", 2, 4, 0.8));
		kit.loot("closedown_dead_set", Loot.drop("closedown_vertical_hold", 1, 1, 1.0), Loot.drop("closedown_late_supper", 2, 4, 0.8));
		kit.loot("closedown_ring_hole", Loot.drop("minecraft:glass_bottle", 3, 8, 0.7));
		kit.loot("closedown_watch_post", Loot.drop("closedown_late_supper", 2, 4, 0.8), Loot.drop("closedown_cold_cocoa", 1, 3, 0.7));

		if (!listening) {
			listening = true;
			PlayerBlockBreakEvents.AFTER.register((world, player, pos, state, entity) -> {
				if (player instanceof ServerPlayer digger && world instanceof ServerLevel level && Copies.of(level) instanceof Closedown) {
					emptied(digger, level, pos.getX(), pos.getZ(), lit(state));
				}
			});
		}
	}

	/**
	 * Mining a burnt in shape drops what was in it. Only ground this copy laid counts, so putting a bar down and breaking it again pays nothing.
	 * A warm bar held supper and white beads. A cool one held ore.
	 */
	private static void emptied(ServerPlayer player, ServerLevel level, int x, int z, int kind) {
		if ((kind != 1 && kind != 2) || Tube.shape(level.getSeed(), x, z) != kind) {
			return;
		}
		var random = level.getRandom();
		if (kind == 1) {
			if (random.nextInt(2) == 0) {
				Gathering.give(player, CustomItems.stack("closedown_late_supper", 1));
			}
			if (random.nextInt(3) == 0) {
				Gathering.give(player, CustomItems.stack("closedown_cold_cocoa", 1));
			}
			Gathering.give(player, CustomItems.stack("raw_closedown_dotsilver", 1 + random.nextInt(3)));
		} else {
			Gathering.give(player, CustomItems.stack("raw_closedown_burnstone", 1 + random.nextInt(3)));
			if (random.nextInt(2) == 0) {
				Gathering.give(player, CustomItems.stack("raw_closedown_humcopper", 1 + random.nextInt(2)));
			}
			if (random.nextInt(12) == 0) {
				Gathering.give(player, CustomItems.stack("raw_closedown_tubeglass", 1));
			}
		}
		Sfx.burst(level, new Vec3(x + 0.5, player.getY() + 0.5, z + 0.5), ParticleTypes.ELECTRIC_SPARK, 14, 0.3);
		Acts.sound(player, "block.respawn_anchor.charge", 0.8, 1.9);
	}

	private void creatures(Kit kit) {
		afterimage = kit.creature(MobType.define("closedown_afterimage", EntityTypes.ZOMBIE).name("Afterimage").hp(24).speed(0.95).every(70, mob -> {
			// The picture jumps. It was over there and now it is behind you.
			if (mob.getTarget() instanceof ServerPlayer player && mob.distanceToSqr(player) > 25 && mob.distanceToSqr(player) < 400) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				Vec3 to = player.position().subtract(look.scale(2.5));
				Sfx.burst(level, mob.position().add(0, 1, 0), ParticleTypes.ELECTRIC_SPARK, 14, 0.3);
				mob.teleportTo(to.x, to.y, to.z);
				Sfx.burst(level, to.add(0, 1, 0), ParticleTypes.ELECTRIC_SPARK, 14, 0.3);
				Acts.sound(mob, "block.lever.click", 1.2, 1.5);
			}
		}), Look.suit("closedown_afterimage").withHead());
		watcher = kit.creature(MobType.define("closedown_watcher", EntityTypes.ZOMBIE).name("Watcher").hp(26).speed(0.7).every(100, mob -> {
			// It marks a line between you and itself and then looks along it. Step off.
			if (mob.getTarget() instanceof ServerPlayer player && mob.distanceToSqr(player) > 36 && mob.distanceToSqr(player) < 576) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 from = mob.position().add(0, 0.6, 0), to = player.position().add(0, 0.6, 0);
				Telegraph.line(level, from, to, 1.4, 30, WHITE).onFire(() -> {
					if (player.isAlive() && near(from, to, player.position().add(0, 0.6, 0)) <= 1.6) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0));
					}
					Beam.fire(level, from, to, new Beam.Options(WHITE, 0.4f, 6, true));
				});
				Acts.sound(mob, "block.beacon.ambient", 1.2, 1.7);
			}
		}), Look.suit("closedown_watcher").withHead());
		MobType dimmer = kit.creature(MobType.define("closedown_dimmer", EntityTypes.VINDICATOR).name("Dimmer").hp(46).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:iron_axe").every(50, mob -> {
				// It closes a circle of dark on you. Each time one lands the dot is a little smaller.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 9 && player.distanceToSqr(mob) < 196) {
					ServerLevel level = (ServerLevel) mob.level();
					Vec3 at = player.position();
					Telegraph.circle(level, at, 2.6, 36, DARK).onFire(() -> {
						if (player.isAlive() && player.position().distanceTo(at) <= 2.6) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.09).knockback(0));
							Acts.effect(player, MobEffects.DARKNESS, 3, 1);
						}
						Dot.shrink(level, 0.015);
					});
					Acts.sound(mob, "block.respawn_anchor.deplete", 1.2, 1.4);
				}
			}), Look.suit("closedown_dimmer").withHead());
		local(afterimage, 6);
		local(watcher, 4);
		hunter(dimmer);
		body = kit.creature(CopyBoss.body("closedown_last_viewer", "The Last Viewer", EntityTypes.ZOMBIE, 2.6), null);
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
		return new LastViewer(this, level, centre, participants);
	}

	/**
	 * The Last Viewer: it sits in its armchair in the dark with its back to you and watches the dot. It does not want the dot blocked. It
	 * turns up the sound in rings, runs scan lines across the room, freezes the picture on everybody, marches bars of colour towards the dot
	 * and at the end puts the light out. Stand between it and the dot and it gets up: it is sturdier in the chair and softer on its feet.
	 */
	private static final class LastViewer extends CopyBoss {
		private final Move rise;
		private long standUntil;
		private long nextRise;

		LastViewer(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("closedown_vertical_hold", 0.06), rare("closedown_spare_fuse", 0.06));
			basicAttack(pct(9), 1.7);
			rise = getUp();
			move(turnUp(), 1.6, 11);
			move(scanLine(), 1.5, 13);
			move(circles("Freeze Frame", WHITE, 3.0, 13, null, target -> {
				List<Vec3> spots = everyone();
				spots = new java.util.ArrayList<>(spots);
				spots.addAll(round(target.position(), 4, 5.5, boss().getRandom().nextDouble() * 6));
				return spots;
			}), 1.5, 10);
			move(colourBars(), 1.8, 14);
			move(dim().fromPhase(2), 2.0, 22);
			phase(0.6, () -> {
				say("&7The set clicks. Something is added to the picture.");
				call(afterimage, 2, 9);
			});
			phase(0.3, () -> {
				say("&7The dot is smaller than it was a minute ago.");
				call(watcher, 2, 9);
			});
		}

		private boolean standing() {
			return level().getGameTime() < standUntil;
		}

		/** Somebody is in the way: close in front of it, on the dot's side, within a narrow cone. */
		private boolean blocked() {
			Vec3 at = boss().position();
			for (ServerPlayer player : present()) {
				double dx = player.getX() - at.x, dz = player.getZ() - at.z;
				if (dx > 2 && dx < 20 && Math.abs(dz) < dx * 0.35 + 1.5) {
					return true;
				}
			}
			return false;
		}

		@Override
		protected double damageTakenScale() {
			return standing() ? 1.25 : 0.8;
		}

		@Override
		protected void tickBody() {
			super.tickBody();
			long now = level().getGameTime();
			if (now % 10 != 0) {
				return;
			}
			if (!standing()) {
				Acts.effect(boss(), MobEffects.SLOWNESS, 1, 7);
				if (now >= nextRise && blocked()) {
					nextRise = now + 20 * 25;
					castNext(rise);
				}
			}
		}

		/** It gets up: three rings go out one after another and it walks for fourteen seconds. */
		private Move getUp() {
			return Move.of("Get Up", (fight, target, windup) -> {
				Vec3 at = boss().position();
				standUntil = level().getGameTime() + 20 * 14;
				say("&7It has turned its head. Something is in the way.");
				double[][] bands = {{2, 6}, {8, 12}, {14, 18}};
				for (int i = 0; i < bands.length; i++) {
					Telegraph mark = Telegraph.ring(level(), at, bands[i][0], bands[i][1], windup + i * 12, WHITE);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(20), 0.9, at);
						Acts.sound(boss(), "block.respawn_anchor.deplete", 2, 0.6);
					});
				}
			}).windup(1.5).cooldown(10);
		}

		/** Three bands of sound go out from the chair with quiet ground between them. */
		private Move turnUp() {
			return Move.of("Turn Up", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double[][] bands = {{3, 7}, {10, 14}, {17, 21}};
				for (int i = 0; i < bands.length; i++) {
					Telegraph mark = Telegraph.ring(level(), at, bands[i][0], bands[i][1], windup + i * 14, DARK);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(16), 0.8, at);
						Acts.sound(boss(), "block.note_block.bass", 2, 0.5);
					});
				}
			});
		}

		/** Six lanes laid across the room one after another, top to bottom, the way a picture is drawn. */
		private Move scanLine() {
			return Move.of("Scan Line", (fight, target, windup) -> {
				Vec3 at = boss().position();
				for (int i = 0; i < 6; i++) {
					double z = at.z - 12.5 + i * 5;
					Vec3 from = new Vec3(at.x - 16, at.y, z), to = new Vec3(at.x + 16, at.y, z);
					Telegraph mark = Telegraph.line(level(), from, to, 2.2, windup + i * 7, WHITE);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(12), 0.5, from);
						Beam.fire(level(), from.add(0, 0.6, 0), to.add(0, 0.6, 0), new Beam.Options(WHITE, 0.7f, 8, true));
					});
				}
			});
		}

		/** Seven bars of colour, each three wide, laid in a row on the dot's side of the chair and fired from near to far. */
		private Move colourBars() {
			return Move.of("Colour Bars", (fight, target, windup) -> {
				Vec3 at = boss().position();
				for (int i = 0; i < BARS.length; i++) {
					double x = at.x + 4 + i * 4.2;
					Vec3 from = new Vec3(x, at.y, at.z - 14), to = new Vec3(x, at.y, at.z + 14);
					int colour = BARS[i];
					Telegraph mark = Telegraph.line(level(), from, to, 3.0, windup + i * 8, colour);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(11), 0.5, from);
						Beam.fire(level(), from.add(0, 0.6, 0), to.add(0, 0.6, 0), new Beam.Options(colour, 0.9f, 8, true));
						Acts.sound(boss(), "block.note_block.chime", 1.6, 0.9);
					});
				}
			});
		}

		/** The light goes out all but a small ring round the chair, and the dot shrinks. */
		private Move dim() {
			return Move.of("Dim", (fight, target, windup) -> {
				Vec3 at = boss().position();
				Telegraph mark = Telegraph.ring(level(), at, 6.0, 28, windup, DARK);
				Acts.sound(boss(), "block.respawn_anchor.charge", 3, 0.5);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(26), 0.6, at);
					Dot.shrink(level(), 0.06);
					Acts.sound(boss(), "block.lever.click", 3, 0.5);
				});
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState chair = Blk.of("red_terracotta"), chairDark = Blk.of("brown_terracotta"), wood = Blk.of("dark_oak_planks"), skin = Blk.of("black_concrete"),
				screenGlow = Blk.of("light_blue_stained_glass"), shine = Blk.of("white_concrete"), cord = Blk.of("black_stained_glass");
			// Seen from behind: a tall chair back with the top of a head over it, and a light on the far side that is not from the room.
			Body viewer = Body.on(boss())
				.block(chair, 0, 1.4, 0.6, 3.6f, 2.8f, 0.8f).block(chairDark, 0, 3.0, 0.6, 3.8f, 0.4f, 1.0f)
				.block(chair, -1.9, 1.4, -0.4, 0.7f, 1.8f, 2.6f).block(chair, 1.9, 1.4, -0.4, 0.7f, 1.8f, 2.6f)
				.block(chairDark, 0, 0.7, -0.4, 3.1f, 1.0f, 2.4f).block(wood, -1.7, 0.2, 0.6, 0.4f, 0.4f, 0.4f).block(wood, 1.7, 0.2, 0.6, 0.4f, 0.4f, 0.4f)
				.block(skin, 0, 3.6, 0.5, 1.5f, 1.4f, 1.2f).block(skin, 0, 4.0, 0.5, 0.9f, 0.5f, 0.8f)
				.block(screenGlow, 0, 3.7, -0.4, 1.6f, 0.2f, 0.2f).block(shine, 0, 3.7, -0.6, 2.4f, 0.12f, 0.12f)
				.block(cord, -2.3, 0.3, 1.4, 0.3f, 0.3f, 2.8f);
			viewer.start();
			onCleanup(viewer::stop);
		}
	}
}
