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
import net.minecraft.util.RandomSource;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

/**
 * Copy F10, Unlit. Subject: the dark at the edge of the light in E10. No light works there, so nothing is drawn until it makes a sound.
 * Footsteps outline the ground round a person, a shout throws the shape of a valley and every ore hums on a note of its own. The one
 * thing only this copy does is sounding: what you make heard is what you can see, and so is whatever hears you.
 */
public final class Unlit extends Copy {
	private static final String[] PARTS = {"hush_flats", "echo_valleys", "wire_fields", "answering_pits"};
	private static final int PALE = 0xA8B8D8;
	private static final int DEEP = 0x3A4A6A;
	private static final double[] TUNE = {0.9, 1.0, 1.2, 1.0, 0.9, 0.8, 0.9, 1.0};
	private static final String[] HUMS = {"block.note_block.bass", "block.note_block.bell", "block.amethyst_block.chime", "block.note_block.flute"};
	private static final double[] HUM_PITCH = {0.6, 0.8, 1.4, 0.7};
	private static final int[][] NEAR = {{2, 0}, {-2, 0}, {0, 2}, {0, -2}};
	/** Where each person stood a second ago, how loud they were then and for how many seconds they have been quiet. */
	private static final Map<UUID, double[]> LAST = new HashMap<>();
	private static final Map<UUID, Double> LOUD = new HashMap<>();
	private static final Map<UUID, Integer> QUIET = new HashMap<>();
	private static final Map<UUID, Long> SWEET = new HashMap<>();
	private static Map<Block, Integer> hums;
	private static MobType listener;
	private static MobType echo;
	private static MobType body;

	public Unlit() {
		super(Letter.F, 10, "Unlit", 0x5B6C8A);
	}

	@Override
	public String subject() {
		return "the dark at the edge of the light in E-10, contents not recorded";
	}

	@Override
	public String subjectPlace() {
		return "unlit_the_edge";
	}

	@Override
	public String thinPointPlace() {
		return "unlit_silent_ring";
	}

	@Override
	public String postPlace() {
		return "unlit_post";
	}

	@Override
	public String arrival() {
		return "Reading: nothing. Something nearby has stopped to listen.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:unlit_hush_stone", "cc:unlit_coil_slate", "cc:unlit_static_grit");
	}

	@Override
	public String bossPlace() {
		return "unlit_doorway";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Dark(seed);
	}

	/**
	 * Draws the ground round a place as faint outlines: a point at every edge and a few on the flat, up to a reach that grows with how loud
	 * the sound was. The outlines fade after a couple of seconds. Nothing else in the copy can be seen.
	 */
	static void draw(ServerLevel level, Vec3 at, double loud) {
		double reach = Math.min(28, 3 + 3.2 * loud);
		int cx = (int) Math.floor(at.x), cz = (int) Math.floor(at.z), span = (int) Math.ceil(reach);
		RandomSource random = level.getRandom();
		int left = 240;
		for (int dx = -span; dx <= span && left > 0; dx += 2) {
			for (int dz = -span; dz <= span && left > 0; dz += 2) {
				if (dx * dx + dz * dz > reach * reach) {
					continue;
				}
				int x = cx + dx + random.nextInt(2), z = cz + dz + random.nextInt(2);
				int h = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
				int low = h;
				for (int[] n : NEAR) {
					low = Math.min(low, level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x + n[0], z + n[1]));
				}
				if (low < h) {
					for (int y = Math.max(low, h - 6); y < h && left > 0; y++, left--) {
						level.sendParticles(ParticleTypes.END_ROD, x + 0.5, y + 0.5, z + 0.5, 1, 0, 0, 0, 0);
					}
				} else if (random.nextInt(5) == 0) {
					level.sendParticles(ParticleTypes.END_ROD, x + 0.5, h + 0.15, z + 0.5, 1, 0, 0, 0, 0);
					left--;
				}
			}
		}
	}

	/** The keeper has no body that can be seen. It is a handset, and it is only drawn when it speaks. */
	static void handset(ServerLevel level, Vec3 at) {
		Vec3 top = at.add(0, 4.2, 0);
		Sfx.line(level, top.add(-3, 0, 0), top.add(3, 0, 0), ParticleTypes.END_ROD, 0.5);
		Sfx.circle(level, top.add(-3, -1.2, 0), 1.2, ParticleTypes.END_ROD, 12);
		Sfx.circle(level, top.add(3, -1.2, 0), 1.2, ParticleTypes.END_ROD, 12);
	}

	private static boolean heard(ServerPlayer player) {
		return LOUD.getOrDefault(player.getUUID(), 0.0) >= 0.5;
	}

	/** After a shout the same voice comes back from behind. */
	private static void answer(ServerPlayer player) {
		if (player.level().getRandom().nextInt(3) != 0) {
			return;
		}
		Tasks.later(25, () -> {
			Vec3 behind = player.position().subtract(com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(7));
			Acts.sound(player.level(), behind, "entity.villager.ambient", 1.4, 0.5);
		});
	}

	/**
	 * Every second: how loud the person was since the last. Walking draws the ground a few blocks round, sprinting more and sneaking
	 * almost nothing, and standing still draws nothing at all but for a faint breath now and then. Anyone near adds a quarter. Felt
	 * swallows it. Every ore within nine blocks hums on its own note, and now and then something small goes wrong and nobody says what.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		UUID id = player.getUUID();
		Vec3 here = player.position();
		double[] last = LAST.computeIfAbsent(id, key -> new double[] {here.x, here.z});
		double moved = Math.hypot(here.x - last[0], here.z - last[1]);
		last[0] = here.x;
		last[1] = here.z;
		boolean hushed = level.getBlockState(player.blockPosition().below()).getBlock() == Blk.of("cc:unlit_dead_felt").getBlock();
		double loud = moved < 0.6 ? 0 : player.isShiftKeyDown() ? 0.25 : player.isSprinting() ? 1.7 : 1.0;
		if (loud > 0 && SWEET.getOrDefault(id, 0L) > level.getGameTime()) {
			loud *= 1.5;
		}
		int friends = 0;
		for (ServerPlayer other : level.players()) {
			if (other != player && other.distanceToSqr(player) < 400) {
				friends++;
			}
		}
		loud *= 1 + 0.25 * Math.min(3, friends);
		if (hushed) {
			loud = 0;
		}
		LOUD.put(id, loud);
		QUIET.put(id, loud < 0.3 ? QUIET.getOrDefault(id, 0) + 1 : 0);
		if (loud > 0) {
			draw(level, here, loud);
		} else if (!hushed && Acts.every(player, "unlit_breath", 5)) {
			draw(level, here, 0);
		}
		hum(player, level);
		int roll = level.getRandom().nextInt(900);
		if (roll < 1) {
			// The hold music from far off. Eight bars and then nothing.
			Vec3 far = here.add(level.getRandom().nextBoolean() ? 42 : -42, 0, level.getRandom().nextBoolean() ? 30 : -30);
			for (int i = 0; i < TUNE.length; i++) {
				double pitch = TUNE[i];
				Tasks.later(i * 12, () -> Acts.sound(level, far, "block.note_block.chime", 1.4, pitch));
			}
		} else if (roll < 2) {
			// For one moment everything is drawn at once and there are people standing all through it.
			draw(level, here, 8);
			RandomSource random = level.getRandom();
			for (int i = 0; i < 14; i++) {
				double a = random.nextDouble() * Math.PI * 2, r = 6 + random.nextDouble() * 20;
				int x = (int) Math.floor(here.x + Math.cos(a) * r), z = (int) Math.floor(here.z + Math.sin(a) * r);
				int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
				Sfx.line(level, new Vec3(x + 0.5, y, z + 0.5), new Vec3(x + 0.5, y + 1.6, z + 0.5), ParticleTypes.END_ROD, 0.25);
				level.sendParticles(ParticleTypes.END_ROD, x + 0.5, y + 1.85, z + 0.5, 4, 0.12, 0.1, 0.12, 0);
			}
		}
	}

	/** Each ore sounds its own note at its own place, so mining here is listening for one and digging toward it. */
	private void hum(ServerPlayer player, ServerLevel level) {
		if (!Acts.every(player, "unlit_hum", 2)) {
			return;
		}
		if (hums == null) {
			Map<Block, Integer> found = new HashMap<>();
			int n = 0;
			for (Copy.Ore ore : ores()) {
				found.put(Blk.of("cc:" + ore.blockId()).getBlock(), n++);
			}
			hums = found;
		}
		BlockPos from = player.blockPosition();
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
		int heard = 0;
		for (int dx = -9; dx <= 9 && heard < 3; dx++) {
			for (int dz = -9; dz <= 9 && heard < 3; dz++) {
				for (int dy = -9; dy <= 9 && heard < 3; dy++) {
					if (dx * dx + dy * dy + dz * dz > 81) {
						continue;
					}
					at.set(from.getX() + dx, from.getY() + dy, from.getZ() + dz);
					Integer note = hums.get(level.getBlockState(at).getBlock());
					if (note != null) {
						Vec3 spot = Vec3.atCenterOf(at);
						Acts.sound(level, spot, HUMS[note % HUMS.length], 0.7, HUM_PITCH[note % HUM_PITCH.length]);
						level.sendParticles(ParticleTypes.NOTE, spot.x, spot.y + 0.7, spot.z, 1, 0, 0, 0, 1);
						heard++;
					}
				}
			}
		}
	}

	/**
	 * Four kinds of ground in cells about 220 blocks across. Flats are low hush stone with thin cracks. Valleys are sharp ridges with
	 * honeycombed echo caves in their walls. Wire fields climb in terraces of eight. Pits are wide bowls lined with felt and ringed by a lip.
	 */
	private static final class Dark extends Land {
		private static final int BASE = 84;
		private final BlockState hush = b("cc:unlit_hush_stone"), felt = b("cc:unlit_dead_felt"), slate = b("cc:unlit_coil_slate"), grit = b("cc:unlit_static_grit"), bed = b("bedrock"),
			air = b("air"), pole = b("stripped_dark_oak_log[axis=y]"), bars = b("iron_bars"), copper = b("copper_block"), tile = b("deepslate_tiles"), wool = b("black_wool"),
			ear = b("sculk_sensor"), sculk = b("sculk");

		Dark(long seed) {
			super(seed);
		}

		@Override
		public int seaLevel() {
			return 0;
		}

		private final class Here {
			int kind;
			double h;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 220);
				kind = (int) (cell.roll(1) * 4);
				double blend = Noise.step(2, 50, cell.edge());
				double own;
				switch (kind) {
					case 0 -> own = BASE + 6 * Noise.layers(seed ^ 3, x, z, 80, 3) - (Math.abs(Noise.at(seed ^ 4, x, z, 40)) < 0.035 ? 3 : 0);
					case 1 -> own = BASE - 10 + 85 * Math.pow(Noise.ridge(seed ^ 11, x, z, 120), 1.4) + 6 * Noise.at(seed ^ 12, x, z, 18);
					case 2 -> own = BASE + 8 * Math.round(2 + 2 * Noise.layers(seed ^ 21, x, z, 100, 2));
					default -> {
						Noise.Cell pit = Noise.cell(seed ^ 31, x, z, 110);
						double t = pit.distance() / (40 + 12 * pit.roll(2));
						own = t < 1 ? BASE - 34 * (1 - t * t) : t < 1.25 ? BASE + 10 * Math.sin(Math.PI * (t - 1) / 0.25) : BASE;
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
			return new Here(x, z).top();
		}

		@Override
		public int biome(int x, int z) {
			return (int) (Noise.cell(seed ^ 1, x, z, 220).roll(1) * 4);
		}

		@Override
		public void column(Column c) {
			Here h = new Here(c.x, c.z);
			int top = h.top();
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top, slate);
			for (int y = c.minY + 2; y < top - 4; y++) {
				if (Math.floorMod(y * 2 + (int) ((c.x + c.z) / 7.0), 17) < 4) {
					c.set(y, hush);
				}
			}
			if (h.kind == 1) {
				// Echo caves where two slow fields cross zero.
				for (int y = -40; y < top - 10; y += 4) {
					double a = Noise.at(seed ^ 61, c.x, y, c.z, 34), b = Noise.at(seed ^ 62, c.x, y, c.z, 34);
					if (Math.abs(a) < 0.07 && Math.abs(b) < 0.07) {
						c.fill(y, y + 3, air);
					}
				}
			}
			switch (h.kind) {
				case 0 -> {
					c.fill(top - 3, top - 1, hush);
					c.set(top, Noise.at(seed ^ 41, c.x, c.z, 12) > 0.55 ? slate : hush);
				}
				case 1 -> {
					c.fill(top - 2, top - 1, slate);
					c.set(top, Noise.at(seed ^ 42, c.x, c.z, 9) > 0.5 ? hush : slate);
				}
				case 2 -> {
					c.fill(top - 2, top - 1, hush);
					c.set(top, grit);
				}
				default -> {
					c.fill(top - 3, top - 1, felt);
					c.set(top, felt);
				}
			}
		}

		@Override
		public void dress(Dresser d) {
			// Flats: telephone poles with a crossbar and slack wire between the arms of neighbours.
			d.scatter(0.5, 0, (x, y, z) -> {
				int len = d.range(10, 18);
				d.post(x, y, z, len, pole);
				d.beam(x - 2, y + len, z, x + 2, y + len, z, 0.6, 0.6, pole);
			});
			d.scatter(0.25, 0, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(10.0, 18.0), d.range(5.0, 9.0), 0.8, bars));
			// Valleys: spikes of slate and arches of it over the floor.
			d.scatter(0.4, 1, (x, y, z) -> d.spike(x, y, z, d.range(2.0, 4.0), d.range(10, 24), d.range(-1.0, 1.0), d.range(-1.0, 1.0), slate));
			d.scatter(0.3, 1, (x, y, z) -> d.arch(x, y - 1, z, d.range(0.0, Math.PI), d.range(16.0, 24.0), d.range(8.0, 16.0), 1.6, slate));
			// Wire fields: rows of tall poles and dead bells of copper.
			d.scatter(0.8, 2, (x, y, z) -> {
				int len = d.range(12, 20);
				d.post(x, y, z, len, pole);
				d.beam(x - 3, y + len, z, x + 3, y + len, z, 0.6, 0.6, pole);
				d.set(x - 3, y + len + 1, z, copper);
				d.set(x + 3, y + len + 1, z, copper);
			});
			d.scatter(0.3, 2, (x, y, z) -> d.blob(x, y, z, 1.6, 2.2, 1.6, 0.2, false, copper));
			// Pits: heaps of black wool and the ears of the place standing in them.
			d.scatter(0.3, 3, (x, y, z) -> d.blob(x, y, z, d.range(3.0, 5.0), 1.4, d.range(3.0, 5.0), 0.4, false, wool));
			d.scatter(0.5, 3, (x, y, z) -> d.set(x, y, z, ear));
			d.scatter(0.4, 3, (x, y, z) -> d.blob(x, y - 1, z, 2.5, 1.0, 2.5, 0.3, false, sculk));
			d.scatter(0.1, 3, (x, y, z) -> d.blob(x, y, z, 2.0, 3.0, 2.0, 0.3, false, tile));
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		kit.block("unlit_hush_stone", "Hush Stone", 1.4, 0, "Dense and cold. Things dropped on it make less noise than they should.");
		kit.block("unlit_dead_felt", "Dead Felt", 0.6, 0, "It swallows sound. Stand on it and nothing you do is heard.");
		kit.block("unlit_coil_slate", "Coil Slate", 1.6, 0, "Layered like a spool. If you split it the layers hum on the way apart.");
		kit.block("unlit_static_grit", "Static Grit", 0.8, 0, "Fine grey sand that crackles underfoot and never quite stops.");
		kit.ore("unlit_murmurite", "Murmurite", 0, -40, 150, 0, Items.AMETHYST_SHARD, "A low note, always on. It sounds like somebody talking in the next room.");
		kit.ore("unlit_ringback", "Ringback", 1, -50, 120, 0, Items.COPPER_INGOT, "It rings after the call has ended. Put it down and it keeps going for a while.");
		kit.ore("unlit_hearsilver", "Hearsilver", 2, -64, 60, 0, Items.QUARTZ, "Pale and bright. It chimes when something is looking for it.");
		kit.ore("unlit_hushgold", "Hushgold", 3, -64, 10, 0, Items.GOLD_NUGGET, "The note is so faint you only hear it by stopping. Then it is all you hear.");
		kit.part("unlit_receiver", "The Receiver", Items.GOLD_NUGGET, "The handset. It is warm. Every hole in it is open and the cord goes nowhere.");

		kit.armour("unlit_hearer", "Hearer", new String[] {"Blind Cowl", "Bell Coat", "Felt Leggings", "Muffled Boots"}, 0x5B6C8A, 1.0,
				"A cowl with no opening for the eyes. A shell cup over each ear and a fringe of bells that hangs behind to the knee.", HEALTH, 30, INTELLIGENCE, 30)
			.two("Padded. +30 Defense and +40 Intelligence.", DEFENSE, 30, INTELLIGENCE, 40)
			.four("Carillon: while you walk the coat rings every two seconds. The ground within ten blocks is drawn and everything there that is not looking for you is cut for 90 and glows. Stand still and the coat goes quiet and you have 120 more Defense.", STRENGTH, 40)
			.always(player -> {
				if (heard(player)) {
					if (Acts.every(player, "unlit_carillon", 2)) {
						ServerLevel level = player.level();
						Vec3 at = player.position();
						draw(level, at, 3);
						Acts.sound(player, "block.bell.use", 0.6, 1.7);
						Gear.nearby(level, at, 10, Gear.enemies(player)).forEach(each -> {
							if (!(each instanceof Mob mob) || mob.getTarget() != player) {
								act.strike(player, each, 90);
								Acts.effect(each, MobEffects.GLOWING, 2, 1);
							}
						});
					}
				} else {
					act.buff(player, "unlit_hush", 2, DEFENSE, 120);
				}
			})
			.on(1, Kit.onHurt("Muffle", 12, "With the whole set worn, a hit after twelve quiet seconds makes everything within twelve blocks lose its target for four seconds.", (player, attacker) -> {
				if (Gear.setForm(player, "unlit_hearer") <= 0) {
					return;
				}
				Vec3 at = player.position();
				Gear.nearby(player.level(), at, 12, Gear.enemies(player)).forEach(each -> {
					if (each instanceof Mob mob && !Gear.resistsControl(each)) {
						mob.setTarget(null);
						mob.getNavigation().stop();
						Acts.effect(each, MobEffects.SLOWNESS, 4, 3);
					}
				});
				LOUD.put(player.getUUID(), 0.0);
				Sfx.circle(player.level(), at.add(0, 0.3, 0), 6, ParticleTypes.ASH, 40);
				Acts.sound(player, "block.wool.place", 1.4, 0.6);
			})).winged().make();

		kit.gear("unlit_tuning_fork", "Tuning Fork", ItemKind.SWORD, true, "Flat, long and cold. It has one note and it is a good one.",
			List.of(Kit.click("Strike A", 60, 9, "Rings the fork where you look. The note draws the land round it and everything within four blocks is cut for 240, slowed and made to glow for three seconds.", player -> {
				Vec3 at = Acts.aim(player, 14);
				draw(player.level(), at, 3);
				act.blast(player, at, PALE, 4, 6, 240, hit -> hit.forEach(each -> {
					Acts.effect(each, MobEffects.GLOWING, 3, 1);
					Acts.effect(each, MobEffects.SLOWNESS, 3, 2);
				}));
				Acts.sound(player, "block.note_block.bell", 1.6, 1.0);
			})), DAMAGE, 205, STRENGTH, 80, CRIT_DAMAGE, 45, SPEED, 8);
		kit.gear("unlit_hush_pin", "Hush Pin", ItemKind.DAGGER, false, "A pin dressed in felt to the last finger's width. It makes no sound going in.",
			List.of(Kit.onHit("Unheard", 0, "A hit on something that has not noticed you is cut for 260 more.", (player, target) -> {
				if (target instanceof Mob mob && mob.getTarget() != player) {
					act.strike(player, target, 260);
					Acts.sound(player, "block.wool.hit", 1.0, 0.6);
				}
			})), DAMAGE, 150, STRENGTH, 70, CRIT_CHANCE, 25, CRIT_DAMAGE, 70, SPEED, 14);
		kit.gear("unlit_antenna", "Antenna", ItemKind.SPEAR, false, "Five joints and a ball on the end. It finds a signal by being pointed at it.",
			List.of(Kit.click("Reception", 45, 6, "A narrow lance runs fourteen blocks ahead. Everything on it is cut for 220 and glows for three seconds and the end of it draws the land.", player -> {
				Vec3 look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				List<LivingEntity> hit = act.lance(player, PALE, 14, 1.6, 220);
				hit.forEach(each -> Acts.effect(each, MobEffects.GLOWING, 3, 1));
				draw(player.level(), player.position().add(look.scale(12)), 2.2);
				Acts.sound(player, "block.note_block.pling", 1.4, 1.5);
			})), DAMAGE, 178, STRENGTH, 85, SPEED, 10);
		kit.gear("unlit_cable_axe", "Cable Axe", ItemKind.AXE, false, "A lineman's hatchet. It was made to cut a wire and it is not particular about which.",
			List.of(Kit.click("Cut the Line", 55, 8, "Everything within six blocks in front of you is cut for 250. What it was following is cut too: it loses its target and is slowed for three seconds.", player -> {
				Vec3 at = player.position(), look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				Gear.nearby(player.level(), at, 6, Gear.enemies(player)).stream().filter(each -> each.position().subtract(at).normalize().dot(look) > 0.3).forEach(each -> {
					act.strike(player, each, 250);
					if (each instanceof Mob mob && !Gear.resistsControl(each)) {
						mob.setTarget(null);
						Acts.effect(each, MobEffects.SLOWNESS, 3, 3);
					}
				});
				Sfx.burst(player.level(), at.add(look.scale(3)).add(0, 1, 0), ParticleTypes.SWEEP_ATTACK, 3, 1.2);
				Acts.sound(player, "block.chain.break", 1.2, 0.9);
			})), DAMAGE, 215, STRENGTH, 95, DEFENSE, 15);
		kit.gear("unlit_megaphone", "Megaphone", ItemKind.STAFF, false, "It opens wider than it has any need to. Whatever goes in comes out larger and a little late.",
			List.of(Kit.click("Hail", 70, 14, "A shout throws the shape of the land out to twenty blocks for a few seconds. Everything within twelve blocks in front is cut for 160 and glows. Everything within twenty four turns to look for you.", player -> {
				ServerLevel level = player.level();
				Vec3 at = player.position(), look = com.civilcraft.slayer.Kit.flat(player.getLookAngle());
				draw(level, at, 6);
				Gear.nearby(level, at, 24, Gear.enemies(player)).forEach(each -> {
					if (each.position().subtract(at).normalize().dot(look) > 0.3 && each.distanceTo(player) <= 12) {
						act.strike(player, each, 160);
						Acts.effect(each, MobEffects.GLOWING, 4, 1);
					}
					if (each instanceof Mob mob && !Gear.resistsControl(each)) {
						mob.setTarget(player);
					}
				});
				Acts.sound(player, "entity.breeze.wind_burst", 1.6, 0.6);
				answer(player);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "unlit_sounding_pick", "Sounding Pick", "Tap and listen. It is a good pick and a better ear.", null, STRENGTH, 14);
		kit.tool(ItemKind.TOOL_AXE, "unlit_line_axe", "Line Axe", "For taking poles down. The wire comes with them.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "unlit_muffled_spade", "Muffled Spade", "Wrapped at the edge. The ground does not notice it.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "unlit_cord_hook", "Cord Hook", "Pulls in slack. Most of what it finds is slack.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "unlit_cord_rod", "Cord Rod", "A coiled lead on a cane. What bites rings first.", null, INTELLIGENCE, 20);

		kit.charm("unlit_wax_plug", "Wax Plug", Items.CLAY_BALL, "Two small cones, softened in the hand and fitted. The world is a long way off.",
			"After four quiet seconds you have 140 more Defense until you are heard.", player -> {
				if (QUIET.getOrDefault(player.getUUID(), 0) >= 4) {
					act.buff(player, "unlit_plug", 1.5, DEFENSE, 140);
				}
			}, HEALTH, 40, STRENGTH, 15);
		kit.charm("unlit_dial_tone", "Dial Tone", Items.HEAVY_CORE, "A brass disc with ten notches. It hums one steady note and never says why.",
			"Every six seconds it draws the land within four blocks even when you stand still. Everything there glows for two seconds.", player -> {
				if (Acts.every(player, "unlit_dial", 6)) {
					draw(player.level(), player.position(), 0.5);
					Gear.nearby(player.level(), player.position(), 8, Gear.enemies(player)).forEach(each -> Acts.effect(each, MobEffects.GLOWING, 2, 1));
					Acts.sound(player, "block.note_block.pling", 0.5, 0.5);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.food("unlit_cough_sweet", "Cough Sweet", Items.SUGAR, "Dark purple and tastes of nothing. It clears the throat in one go.", "Eat",
			"Heals 25% of your health. For thirty seconds your steps draw half as much land again.", 25, player -> {
				Acts.heal(player, 0.25);
				SWEET.put(player.getUUID(), player.level().getGameTime() + 600);
			}, "minecraft:sugar", 1, "minecraft:bone_meal", 1);
		kit.food("unlit_cold_tea", "Cold Tea", Items.HONEY_BOTTLE, "Left by the phone to cool. Somebody was meant to come back for it.", "Drink",
			"Heals 15% of your health and gives 60 more Intelligence and 30 more Defense for 40 seconds.", 40, player -> {
				Acts.heal(player, 0.15);
				act.buff(player, "unlit_tea", 40, INTELLIGENCE, 60, DEFENSE, 30);
			}, "minecraft:glass_bottle", 1, "minecraft:sugar", 1);
		kit.odd("unlit_hand_bell", "Hand Bell", Items.BELL, "A school bell. It is very loud and it has never once been rung gently.",
			Kit.click("Ring Out", 50, 30, "Rings once. The land draws out to twenty blocks and everything within twenty blocks turns to look for you. Everything within five blocks is cut for 120.", player -> {
				ServerLevel level = player.level();
				Vec3 at = player.position();
				draw(level, at, 5.5);
				Gear.nearby(level, at, 20, Gear.enemies(player)).forEach(each -> {
					if (each.distanceTo(player) <= 5) {
						act.strike(player, each, 120);
					}
					if (each instanceof Mob mob && !Gear.resistsControl(each)) {
						mob.setTarget(player);
					}
				});
				Acts.sound(player, "block.bell.use", 2.4, 0.7);
				Acts.sound(player, "block.bell.resonate", 2.0, 0.6);
				answer(player);
			}));

		creatures(kit);
		site("unlit_call_box", "The Call Boxes", 4, "unlit_listener", "unlit_listener", "unlit_echo");
		site("unlit_tape_hut", "The Tape Hut", 3, "unlit_echo", "unlit_echo", "unlit_listener");
		// Subject site, thin point and post: unlit_the_edge, unlit_silent_ring and unlit_post.
		kit.loot("unlit_call_box", Loot.drop("minecraft:iron_nugget", 3, 8, 0.7), Loot.drop("unlit_cough_sweet", 1, 3, 0.6), Loot.rare("unlit_wax_plug", 0.02));
		kit.loot("unlit_tape_hut", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("unlit_cold_tea", 1, 2, 0.5), Loot.rare("unlit_dial_tone", 0.02));
		kit.loot("unlit_doorway", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("unlit_cold_tea", 2, 4, 0.8));
		kit.loot("unlit_the_edge", Loot.drop("unlit_hand_bell", 1, 1, 1.0), Loot.drop("unlit_cough_sweet", 2, 4, 0.8));
		kit.loot("unlit_silent_ring", Loot.drop("minecraft:string", 3, 8, 0.7));
		kit.loot("unlit_post", Loot.drop("unlit_cough_sweet", 2, 4, 0.8), Loot.drop("unlit_cold_tea", 1, 3, 0.7));
	}

	private void creatures(Kit kit) {
		listener = kit.creature(MobType.define("unlit_listener", EntityTypes.ZOMBIE).name("Listener").hp(26).speed(0.85).every(10, mob -> {
			// It goes still when you do and comes at once when you are heard.
			if (mob.getTarget() instanceof ServerPlayer player) {
				if (heard(player)) {
					Acts.effect(mob, MobEffects.SPEED, 0.8, 2);
					if (mob.getRandom().nextInt(4) == 0) {
						draw((ServerLevel) mob.level(), mob.position(), 0.3);
					}
				} else if (player.distanceToSqr(mob) > 9) {
					mob.getNavigation().stop();
					Acts.effect(mob, MobEffects.SLOWNESS, 0.6, 6);
				}
			}
		}), Look.suit("unlit_listener").withHead());
		echo = kit.creature(MobType.define("unlit_echo", EntityTypes.ZOMBIE).name("Echo").hp(20).speed(0.8).every(70, mob -> {
			// It rings where you were a moment ago. The note says where. Be somewhere else when it ends.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && player.distanceToSqr(mob) < 324) {
				ServerLevel level = (ServerLevel) mob.level();
				Vec3 at = player.position();
				Acts.sound(level, at, "block.note_block.bell", 1.8, 1.3);
				Sfx.circle(level, at.add(0, 0.3, 0), 2.5, ParticleTypes.END_ROD, 16);
				Tasks.later(40, () -> {
					if (mob.isAlive() && player.isAlive() && player.position().distanceTo(at) <= 2.5) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0));
					}
				});
			}
		}), Look.suit("unlit_echo").withHead());
		MobType caller = kit.creature(MobType.define("unlit_caller", EntityTypes.VINDICATOR).name("Caller").hp(46).speed(1.0).scale(1.1)
			.equip(EquipmentSlot.MAINHAND, "minecraft:iron_axe").every(100, mob -> {
				// A bell sounds eight blocks behind you. A moment later it is standing there.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 144 && player.distanceToSqr(mob) < 1600) {
					ServerLevel level = (ServerLevel) mob.level();
					Vec3 behind = player.position().subtract(com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(8));
					Acts.sound(level, behind, "block.bell.use", 1.8, 0.6);
					Tasks.later(30, () -> {
						if (mob.isAlive() && player.isAlive()) {
							mob.teleportTo(behind.x, behind.y, behind.z);
							draw(level, behind, 1.0);
						}
					});
				}
			}), Look.suit("unlit_caller").withHead());
		local(listener, 6);
		local(echo, 4);
		hunter(caller);
		body = kit.creature(CopyBoss.body("unlit_pickup", "Someone Picks Up", EntityTypes.ZOMBIE, 2.8), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new Pickup(this, level, centre, participants);
	}

	/**
	 * Someone Picks Up: whatever answers at the doorway. It is a sound with a shape and the shape is only drawn when it makes a sound, so
	 * the fight is listening. Rings go out in time with its notes, the voice comes from the wrong end of the line, a tune of eight notes
	 * plays round the floor and at the end it falls silent and does the worst of it with nothing to hear.
	 */
	private static final class Pickup extends CopyBoss {
		Pickup(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("unlit_dial_tone", 0.06), rare("unlit_wax_plug", 0.06));
			basicAttack(pct(9), 1.7);
			move(hello(), 1.8, 11);
			move(crossed(), 1.6, 12);
			move(hold(), 1.5, 13);
			move(circles("Static", PALE, 3.5, 12, null, target -> {
				List<Vec3> spots = round(target.position(), 5, 5, boss().getRandom().nextDouble() * 6);
				spots.add(target.position());
				return spots;
			}), 1.4, 9);
			move(lanes("Line Noise", DEEP, 2.2, 14, target -> {
				Vec3 at = boss().position(), way = com.civilcraft.slayer.Kit.flat(target.position().subtract(at));
				Vec3 side = new Vec3(-way.z, 0, way.x);
				return List.of(at, at.add(way.scale(30)), at.add(side.scale(-14)), at.add(side.scale(14)));
			}), 1.4, 8);
			move(deadAir().fromPhase(2), 2.0, 22);
			phase(0.6, () -> {
				say("&7Somebody else has picked up. They are not saying anything either.");
				call(echo, 2, 9);
			});
			phase(0.3, () -> {
				say("&7The line goes quiet. Something is still breathing on it.");
				call(listener, 2, 9);
			});
		}

		/** Three rings go out one after the other and each is a note higher. Be in the gap when it passes. */
		private Move hello() {
			return Move.of("Hello?", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double[][] bands = {{2, 6}, {7.5, 11.5}, {13, 17}};
				handset(level(), at);
				Acts.sound(boss(), "block.note_block.bell", 2, 0.6);
				for (int i = 0; i < bands.length; i++) {
					double pitch = 0.8 + i * 0.25;
					Telegraph mark = Telegraph.ring(level(), at, bands[i][0], bands[i][1], windup + i * 22, PALE);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(15), 0.8, at);
						Acts.sound(boss(), "block.note_block.bell", 2.2, pitch);
						draw(level(), at, 4);
					});
				}
			});
		}

		/** The voice comes from the other end of the line. The note is there and so is the hit and so is one on you. */
		private Move crossed() {
			return Move.of("Crossed Line", (fight, target, windup) -> {
				Vec3 near = target.position(), mid = boss().position();
				Vec3 far = mid.add(mid.subtract(near));
				handset(level(), mid);
				Telegraph a = Telegraph.circle(level(), near, 3.2, windup, PALE);
				Telegraph b = Telegraph.circle(level(), far, 3.2, windup, PALE);
				fight.mark(a, () -> fight.hit(a, pct(16), 0.6, near));
				fight.mark(b, () -> {
					fight.hit(b, pct(16), 0.6, far);
					draw(level(), far, 3);
				});
				Acts.sound(level(), far, "block.bell.use", 2.4, 0.7);
			});
		}

		/** Eight notes of hold music, one place for each, and the place goes off as its note sounds. Stay close in or well out. */
		private Move hold() {
			return Move.of("Please Hold", (fight, target, windup) -> {
				Vec3 at = boss().position();
				List<Vec3> spots = round(at, 8, 8.5, boss().getRandom().nextDouble() * 6);
				handset(level(), at);
				for (int i = 0; i < spots.size(); i++) {
					Vec3 spot = spots.get(i);
					double pitch = TUNE[i];
					Telegraph mark = Telegraph.circle(level(), spot, 3.4, windup + i * 9, DEEP);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(13), 0.5, spot);
						Acts.sound(level(), spot, "block.note_block.chime", 1.8, pitch);
					});
				}
			});
		}

		/** The line goes dead. Everybody is marked where they stand and then marked again where they stood. */
		private Move deadAir() {
			return Move.of("Dead Air", (fight, target, windup) -> {
				List<Vec3> spots = everyone();
				for (Vec3 at : spots) {
					Telegraph first = Telegraph.circle(level(), at, 4.2, windup, DEEP);
					Telegraph second = Telegraph.circle(level(), at, 4.2, windup + 30, DEEP);
					fight.mark(first, () -> fight.hit(first, pct(12), 0.4, at));
					fight.mark(second, () -> {
						fight.hit(second, pct(20), 0.8, at);
						Acts.sound(boss(), "block.bell.resonate", 3, 0.4);
					});
				}
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState shell = Blk.of("gray_concrete"), cord = Blk.of("black_concrete"), brass = Blk.of("copper_block"), dial = Blk.of("cc:unlit_static_grit");
			Body set = Body.on(boss())
				.block(shell, -3.0, 4.2, 0, 1.6f, 1.6f, 2.2f).block(shell, 3.0, 4.2, 0, 1.6f, 1.6f, 2.2f).block(shell, 0, 5.2, 0, 6.6f, 0.9f, 1.4f)
				.block(brass, -3.0, 3.2, 0, 1.0f, 0.5f, 1.6f).block(brass, 3.0, 3.2, 0, 1.0f, 0.5f, 1.6f)
				.block(cord, 0, 1.6, 0, 0.5f, 3.4f, 0.5f).block(cord, 0.4, 0.4, 0.6, 0.5f, 0.5f, 3.0f).block(dial, 0, 0.3, 0, 2.4f, 0.6f, 2.4f);
			set.start();
			onCleanup(set::stop);
		}
	}
}
