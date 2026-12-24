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
import com.civilcraft.vfx.Beam;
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
import java.util.ArrayList;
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
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy A3, Low Tide. Subject: one tide, going out. It went out at a quarter past four and kept going. Wet sand runs to the horizon
 * with channels and pools left in it, sea stacks stand about with their waists worn thin, banks of kelp lie in heaps and a shelf of
 * rock steps up in terraces, every pool on it holding more than it should. The sea is always one more walk away: its sound sits
 * forty-eight blocks ahead of you on the same bearing wherever you stand, and walking that way makes you quicker.
 */
public final class LowTide extends Copy {
	private static final String[] PARTS = {"wet_flats", "barnacle_stacks", "wrack_banks", "pool_shelf"};
	private static final int FOAM = 0xDDEEF0;
	private static final int SEA = 0x4E8C9C;
	private static final Map<UUID, Vec3> LAST = new HashMap<>();
	private static final Map<UUID, Rest> RESTS = new HashMap<>();
	private static final Map<UUID, Long> HEARD = new HashMap<>();
	private static MobType comber;
	private static MobType sidler;
	private static MobType body;

	/** Where somebody last stood still, since when, and when the armour last mended them. */
	private static final class Rest {
		Vec3 at;
		long since;
		long mended;
	}

	public LowTide() {
		super(Letter.A, 3, "Low Tide", 0x9CC4C0);
	}

	@Override
	public String subject() {
		return "one tide, going out";
	}

	@Override
	public String subjectPlace() {
		return "lowtide_last_wave";
	}

	@Override
	public String thinPointPlace() {
		return "lowtide_sea_hollow";
	}

	@Override
	public String postPlace() {
		return "lowtide_post";
	}

	@Override
	public String arrival() {
		return "Reading: ebbing. The sea is a short way ahead.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:barnacle_rock", "cc:pool_stone", "cc:wet_sand");
	}

	@Override
	public String bossPlace() {
		return "lowtide_slack_mark";
	}

	/** The dock is cut into the sea bed, with the top of its last terrace level with the sand. */
	@Override
	public int bossSink() {
		return 4;
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Shore(seed);
	}

	private static boolean wet(LivingEntity who) {
		return who.isInWater() || who.level().getBlockState(who.blockPosition().below()).is(Blk.of("cc:wet_sand").getBlock());
	}

	/** Seconds somebody has been standing still. */
	private static double stillFor(ServerPlayer player) {
		long now = Tasks.tick();
		Rest rest = RESTS.computeIfAbsent(player.getUUID(), key -> new Rest());
		Vec3 at = player.position();
		if (rest.at == null || rest.at.distanceToSqr(at) > 0.04) {
			rest.at = at;
			rest.since = now;
		}
		return (now - rest.since) / 20.0;
	}

	/**
	 * The one thing only this copy does. The sea is always one more walk away, so its sound is put 48 blocks ahead of you on the
	 * bearing it left by, and anyone who walks that way in the open is carried along a little. Now and then something small goes
	 * wrong: a ship's horn is answered from behind you, and a line of wet footprints leads off toward the sea and stops at your feet.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		Shore.Dir way = Shore.dirOf(level.getSeed());
		Vec3 now = player.position();
		Vec3 was = LAST.put(player.getUUID(), now);
		if (level.getRandom().nextInt(3) == 0) {
			Acts.sound(level, now.add(way.x * 48, 0, way.z * 48), "block.water.ambient", 0.7, 0.6);
		}
		if (was != null && acts != null) {
			Vec3 step = now.subtract(was).multiply(1, 0, 1);
			double len = step.length();
			if (len > 2.5 && len < 40 && (step.x * way.x + step.z * way.z) / len > 0.6 && level.canSeeSky(player.blockPosition())) {
				acts.buff(player, "lowtide_ebb", 3, SPEED, 25);
			}
		}
		if (level.getRandom().nextInt(240) == 0) {
			Acts.sound(level, now.add(way.x * 70, 12, way.z * 70), "item.goat_horn.sound.4", 3, 0.5);
			Tasks.later(90, () -> Acts.sound(level, now.add(-way.x * 70, 12, -way.z * 70), "item.goat_horn.sound.4", 2, 0.45));
		}
		if (level.getRandom().nextInt(300) == 1) {
			for (int i = 1; i <= 8; i++) {
				Vec3 at = now.add(way.x * i * 2 + -way.z * (i % 2 == 0 ? 0.3 : -0.3), 0.1, way.z * i * 2 + way.x * (i % 2 == 0 ? 0.3 : -0.3));
				Tasks.later(i * 6, () -> Sfx.burst(level, at, ParticleTypes.SPLASH, 3, 0.2));
			}
		}
	}

	private Acts acts;

	/**
	 * Four kinds of ground in cells about 240 blocks across. Flats lie at one level, rippled across the way the sea went, cut by
	 * channels that still hold water and dotted with pools. Stacks are pillars stood in a rock platform with their waists worn in.
	 * Banks heap up kelp into hills with gullies between. The shelf rises in terraces six blocks high with a pool dug into many.
	 */
	private static final class Shore extends Land {
		private static final int FLAT = 72;
		private static final int WATER = 69;
		private final double wx, wz;
		private final BlockState sand = b("cc:wet_sand"), barnacle = b("cc:barnacle_rock"), wrack = b("cc:wrack_mat"), pool = b("cc:pool_stone"), bed = b("bedrock"), water = b("water"),
			air = b("air"), planks = b("spruce_planks"), dark = b("dark_oak_planks"), rail = b("stripped_spruce_log[axis=x]"), mast = b("spruce_log[axis=y]"), sail = b("white_wool"),
			shell = b("calcite"), white = b("white_concrete"), red = b("red_concrete"), dried = b("dried_kelp_block"), fan = b("dead_tube_coral_fan"), coralA = b("dead_brain_coral_block"),
			coralB = b("dead_bubble_coral_block"), chair = b("spruce_stairs[facing=east]"), pickle = b("sea_pickle[pickles=3,waterlogged=false]");

		record Dir(double x, double z) {
		}

		static Dir dirOf(long seed) {
			double a = Noise.unit(Noise.hash(seed, 3, 1)) * Math.PI * 2;
			return new Dir(Math.cos(a), Math.sin(a));
		}

		Shore(long seed) {
			super(seed);
			Dir d = dirOf(seed);
			wx = d.x;
			wz = d.z;
		}

		@Override
		public int seaLevel() {
			return WATER + 1;
		}

		private final class Here {
			int kind;
			double blend;
			double h;
			int pond = -1;
			int plate;
			double stackT = 2;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 240);
				kind = (int) (cell.roll(1) * 4);
				blend = Noise.step(2, 50, cell.edge());
				double base = FLAT + 5 * Noise.layers(seed ^ 2, x, z, 320, 3);
				double across = x * wx + z * wz;
				double own;
				switch (kind) {
					case 0 -> {
						own = base - 1 + 1.2 * Noise.layers(seed ^ 3, x, z, 40, 2) + 0.9 * Math.sin(across / 4.5 + 3 * Noise.at(seed ^ 4, x, z, 70))
							+ 7 * Math.pow(Noise.ridge(seed ^ 5, x, z, 170), 3);
						double ch = Noise.ridge(seed ^ 6, x, z, 95);
						Noise.Cell p = Noise.cell(seed ^ 7, x, z, 24);
						double r = 2.5 + p.roll(2) * 3.5;
						if (ch > 0.8 && blend > 0.4) {
							own = Noise.mix(own, WATER - 1 - (ch - 0.8) * 14, Noise.step(0.8, 0.88, ch));
							pond = WATER;
						} else if (p.roll(1) < 0.4 && p.distance() < r && blend > 0.6) {
							double t = p.distance() / r;
							own = Math.min(own, base - 1) - 3 - 2 * (1 - t * t);
							pond = (int) Math.round(base) - 3;
						}
					}
					case 1 -> {
						Noise.Cell s = Noise.cell(seed ^ 11, x, z, 44);
						double flat = base + 3 + 3 * Noise.layers(seed ^ 12, x, z, 30, 2);
						plate = (int) Math.round(flat);
						own = flat;
						if (s.roll(1) < 0.6) {
							double r = 5 + s.roll(2) * 7, t = s.distance() / r;
							double height = 26 + s.roll(3) * 60;
							if (t < 1.0) {
								stackT = t;
							}
							own = Noise.mix(flat, flat + height * (1 - 0.25 * t * t), Noise.step(1.0, 0.8, t));
						}
					}
					case 2 -> {
						own = base + 5 + 22 * Math.pow(0.5 + 0.5 * Noise.layers(seed ^ 21, x, z, 110, 3), 1.4) + 3 * Math.sin(across / 7 + 2 * Noise.at(seed ^ 22, x, z, 50));
						own -= 14 * Math.pow(Noise.ridge(seed ^ 23, x, z, 75), 2.5);
					}
					default -> {
						double raw = base + 3 + 30 * (0.5 + 0.5 * Noise.layers(seed ^ 31, x, z, 170, 3));
						double q = Math.floor(raw / 6) * 6, frac = (raw - q) / 6;
						own = q + 6 * Noise.step(0.75, 1.0, frac);
						double n = Noise.at(seed ^ 33, x, z, 22);
						if (frac < 0.6 && n > 0.3) {
							own = q - 2 - Math.min(4, (n - 0.3) * 8);
							pond = (int) q - 1;
						}
					}
				}
				h = Noise.mix(base, own, blend);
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
			return (int) (Noise.cell(seed ^ 1, x, z, 240).roll(1) * 4);
		}

		@Override
		public void column(Column c) {
			Here h = new Here(c.x, c.z);
			int top = h.top();
			c.set(c.minY, bed);
			c.fill(c.minY + 1, top, barnacle);
			for (int y = c.minY + 2; y < top - 3; y++) {
				int band = Math.floorMod(Math.floorDiv(y, 6) + (int) (c.x * 0.05 + c.z * 0.07), 8);
				if (band == 0) {
					c.set(y, wrack);
				} else if (band == 1) {
					c.set(y, pool);
				} else if (band == 2) {
					c.set(y, sand);
				}
			}
			// Drains: tunnels where two slow fields cross zero, the way the water went out.
			for (int y = -52; y < top - 8; y += 4) {
				double p = Noise.at(seed ^ 41, c.x, y, c.z, 38), q = Noise.at(seed ^ 42, c.x, y, c.z, 38);
				if (Math.abs(p) < 0.06 && Math.abs(q) < 0.06) {
					c.fill(y, y + 3, air);
				}
			}
			switch (h.kind) {
				case 0 -> {
					if (h.pond >= 0) {
						c.fill(top - 1, top, sand);
						c.fill(top + 1, h.pond, water);
					} else {
						c.fill(top - 3, top, sand);
						if (Noise.at(seed ^ 8, c.x, c.z, 30) > 0.55) {
							c.set(top, wrack);
						}
					}
				}
				case 1 -> {
					if (top <= h.plate + 3) {
						c.fill(top - 2, top, sand);
					} else {
						for (int y = h.plate; y < top; y++) {
							if (Math.floorMod((y >> 2) + Math.floorDiv(c.x, 40), 4) == 0) {
								c.set(y, pool);
							}
						}
						// The waist: the sea has been at the foot of it for a very long time.
						if (h.stackT > 0.58 && top > h.plate + 24) {
							c.fill(h.plate + 9, h.plate + 15, air);
						}
					}
				}
				case 2 -> {
					c.fill(top - 2, top, wrack);
					c.set(top - 3, sand);
				}
				default -> {
					c.fill(top - 2, top, pool);
					if (h.pond >= 0) {
						c.fill(top - 1, top, sand);
						c.fill(top + 1, h.pond, water);
					}
				}
			}
		}

		/** A boat on its keel, leaning over, with the mast still up. */
		private void boat(Dresser d, int x, int y, int z, int length, int beam, double lean, boolean alongX) {
			BlockState hull = d.random.nextInt(3) == 0 ? dark : planks;
			for (int i = 0; i < length; i++) {
				double t = (i + 0.5) / length;
				int w = t > 0.2 && t < 0.7 ? beam : Math.max(1, (int) Math.round(beam * (0.4 + 0.6 * Math.min(t / 0.2, (1 - t) / 0.3))));
				for (int k = -w; k <= w; k++) {
					int dy = (int) Math.round(Math.abs(k) * 0.7 + lean * k);
					int px = alongX ? x + i : x + k, pz = alongX ? z + k : z + i;
					d.set(px, y + dy, pz, hull);
					if (Math.abs(k) == w) {
						d.set(px, y + dy + 1, pz, rail);
					}
				}
			}
			int mx = alongX ? x + (int) (length * 0.4) : x, mz = alongX ? z : z + (int) (length * 0.4);
			int top = y + beam * 3 + 4;
			d.beam(mx, y + 1, mz, alongX ? mx : mx + lean * 3, top, alongX ? mz + lean * 3 : mz, 0.5, 0.5, mast);
			d.beam(mx, top - 1, mz, mx + 2, top - 4, mz + 1, 0.5, 0.5, sail);
		}

		@Override
		public void dress(Dresser d) {
			// Flats: boats left leaning, red and white tide poles, groynes and the odd heap of shell.
			d.scatter(0.3, 0, (x, y, z) -> boat(d, x, y, z, d.range(8, 13), d.range(2, 3), d.range(-0.7, 0.7), d.random.nextBoolean()));
			d.scatter(0.14, 0, (x, y, z) -> {
				int h = d.range(8, 14);
				for (int i = 0; i < h; i++) {
					d.set(x, y + i, z, (i / 2) % 2 == 0 ? white : red);
				}
			});
			d.scatter(0.05, 0, (x, y, z) -> {
				for (int i = 0; i < 5; i++) {
					int px = (int) Math.round(x + wx * i * 2.5), pz = (int) Math.round(z + wz * i * 2.5);
					d.post(px, d.land.surface(px, pz) + 1, pz, 3 + (i % 3 == 0 ? 2 : 0), mast);
				}
			});
			d.scatter(0.6, 0, (x, y, z) -> d.blob(x, y, z, d.range(1.5, 3.0), 0.8, d.range(1.5, 3.0), 0.3, true, shell));
			// Stacks: barnacle spikes, arches left over the sand and limpets on every ledge.
			d.scatter(0.5, 1, (x, y, z) -> d.spike(x, y, z, d.range(0.8, 1.6), d.range(3, 8), d.range(-1.5, 1.5), d.range(-1.5, 1.5), barnacle));
			d.scatter(0.06, 1, (x, y, z) -> d.arch(x, y, z, d.range(0.0, Math.PI), d.range(14.0, 22.0), d.range(9.0, 15.0), 2.0, barnacle));
			d.scatter(0.9, 1, (x, y, z) -> d.patch(x, y, z, 4, 6, fan));
			// Banks: drying racks hung with kelp, heaps of weed and a beached boat now and then.
			d.scatter(0.25, 2, (x, y, z) -> {
				int w = d.range(4, 7);
				d.post(x, y, z, 4, mast);
				d.post(x + w, y, z, 4, mast);
				d.beam(x, y + 4, z, x + w, y + 4, z, 0.5, 0.5, rail);
				for (int i = 1; i < w; i += 2) {
					d.hang(x + i, y + 3, z, d.range(2, 3), dried);
				}
			});
			d.scatter(0.6, 2, (x, y, z) -> d.blob(x, y, z, d.range(3.0, 6.0), d.range(1.5, 3.0), d.range(3.0, 6.0), 0.35, true, wrack));
			d.scatter(0.1, 2, (x, y, z) -> boat(d, x, y, z, d.range(8, 12), 2, d.range(-0.6, 0.6), d.random.nextBoolean()));
			// Shelf: too much in every pool. Pickles, coral heaped up and the odd deckchair.
			d.scatter(1.4, 3, (x, y, z) -> {
				for (int i = 0; i < d.range(1, 4); i++) {
					d.set(x + d.range(-2, 2), y, z + d.range(-2, 2), d.random.nextBoolean() ? coralA : coralB);
				}
				d.set(x + d.range(-2, 2), y, z + d.range(-2, 2), pickle);
			});
			d.scatter(0.5, 3, (x, y, z) -> d.post(x, y, z, d.range(2, 6), coralA));
			d.scatter(0.12, 3, (x, y, z) -> d.set(x, y, z, chair));
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		acts = act;
		kit.block("wet_sand", "Wet Sand", 0.7, 0, "Sand that has not dried in living memory. It keeps the shape of your foot and gives it back later.");
		kit.block("barnacle_rock", "Barnacle Rock", 1.6, 0, "Every inch of it is a small white door. All of them are shut.");
		kit.block("wrack_mat", "Wrack Mat", 0.8, 0, "Kelp laid down in sheets and pressed flat. It is still a little wet.");
		kit.block("pool_stone", "Pool Stone", 1.3, 0, "Smoothed by water that was here until just now.");
		kit.ore("shellite", "Shellite", 0, -20, 140, 0, Items.CLAY_BALL, "Pearl grey. It is what the shells were made of before they were shells.");
		kit.ore("kelpglass", "Kelpglass", 1, -40, 120, 0, Items.PRISMARINE_CRYSTALS, "Green and clear, and it sways a little when nothing is moving it.");
		kit.ore("ambergris", "Ambergris", 2, -64, 40, 2, Items.GOLD_NUGGET, "Washed up so many times that it has become a stone. It smells of the whole afternoon.");
		kit.ore("lowlight", "Lowlight", 3, -64, 0, 6, Items.GLOW_INK_SAC, "What the pools glow with after dark. It is the only thing here that remembers the moon.");
		kit.part("slack_clapper", "Clapper of the Slack Water", Items.BELL, "The tongue of a bell that rang once, at the turn. It is still ringing at a pitch you cannot hear.");

		kit.armour("keelback", "Keelback", new String[] {"Hull Cowl", "Strake Plate", "Rib Greaves", "Bilge Boots"}, 0x6A4A34, 1.0,
				"A small boat worn upside down. Clinker planks, a tarred frame and a lamp in the prow.", HEALTH, 60, DEFENSE, 25)
			.two("Tarred. +40 Defense and +60 Health.", DEFENSE, 40, HEALTH, 60)
			.four("Keel Down: stand still for three seconds and you have 160 more Defense and mend 1% of your health every second until you move.", DEFENSE, 20)
			.always(player -> {
				if (Gear.setForm(player, "keelback") <= 0) {
					return;
				}
				if (stillFor(player) >= 3) {
					act.buff(player, "keelback_still", 1.5, DEFENSE, 160);
					Rest rest = RESTS.get(player.getUUID());
					long now = Tasks.tick();
					if (rest != null && now - rest.mended >= 20) {
						rest.mended = now;
						Acts.heal(player, 0.01);
					}
				}
			})
			.on(1, Kit.onHurt("Bilge", 12, "Whenever you are hurt you pump the bilge and mend 3% of your health. It can only be done once in twelve seconds.", (player, from) -> {
				if (Gear.setForm(player, "keelback") > 0) {
					Acts.heal(player, 0.03);
					Acts.sound(player, "block.bubble_column.upwards_ambient", 1, 0.8);
				}
			})).winged().make();

		kit.gear("winkle_pick", "Winkle Pick", ItemKind.DAGGER, false, "A bent pin for getting small things out of small shells. It will do for other things.",
			List.of(Kit.click("Prise", 35, 5, "Stabs the nearest enemy within four blocks for 320. If it stands in water or on wet sand it is taken out of its shell and is cut for 200 more.", player -> {
				ServerLevel level = player.level();
				Gear.nearby(level, player.position(), 4, Gear.enemies(player)).stream().min(java.util.Comparator.comparingDouble(each -> each.distanceToSqr(player))).ifPresent(each -> {
					act.strike(player, each, wet(each) ? 520 : 320);
					Sfx.burst(level, each.getEyePosition(), ParticleTypes.SPLASH, 8, 0.3);
					Acts.sound(player, "entity.item.pickup", 1, 0.6);
				});
			})), DAMAGE, 150, STRENGTH, 70, CRIT_CHANCE, 20, CRIT_DAMAGE, 70);
		kit.gear("boathook", "Boathook", ItemKind.SPEAR, false, "For bringing things alongside. It has never once pushed anything away.",
			List.of(Kit.click("Haul In", 50, 7, "A lane 16 blocks long. Everything in it is cut for 250 and hauled in to your feet.", player -> {
				ServerLevel level = player.level();
				Vec3 eye = player.getEyePosition().add(0, -0.4, 0), look = player.getLookAngle(), end = eye.add(look.scale(16));
				Gear.along(player, eye, end, 1.1).forEach(each -> {
					act.strike(player, each, 250);
					if (!Gear.resistsControl(each)) {
						Vec3 in = player.position().subtract(each.position()).multiply(1, 0, 1).normalize();
						each.setDeltaMovement(in.x * 1.4, 0.25, in.z * 1.4);
						each.needsSync = true;
					}
				});
				Beam.fire(level, eye, end, new Beam.Options(FOAM, 0.2f, 8, true));
				Acts.sound(player, "entity.fishing_bobber.retrieve", 1, 0.8);
			})), DAMAGE, 180, STRENGTH, 80, DEFENSE, 20);
		kit.gear("ebb_anchor", "Ebb Anchor", ItemKind.MACE, true, "Held by the ring. It has been waiting for something to hold on to.",
			List.of(Kit.click("Drop Anchor", 55, 8, "Drops the anchor six blocks round for 260 and drags everything caught in it to the middle. Whatever is still in the middle a second later is cut for 300.", player -> {
				Vec3 at = player.position().add(com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(3));
				ServerLevel level = player.level();
				act.blast(player, at, SEA, 6, 12, 260, hit -> {
					hit.forEach(each -> {
						if (!Gear.resistsControl(each)) {
							Vec3 in = at.subtract(each.position()).multiply(1, 0, 1);
							each.setDeltaMovement(in.x * 0.35, 0.1, in.z * 0.35);
							each.needsSync = true;
						}
					});
					Sfx.burst(level, at, ParticleTypes.SPLASH, 30, 0.8);
					Acts.sound(level, at, "block.chain.break", 1.4, 0.5);
					Tasks.later(20, () -> Gear.nearby(level, at, 2.5, Gear.enemies(player)).forEach(each -> act.strike(player, each, 300)));
				});
			})), DAMAGE, 205, STRENGTH, 100, DEFENSE, 35);
		kit.gear("driftbow", "Driftbow", ItemKind.BOW, false, "Strung with a hawser. What it hits does not so much fall as get drawn away.",
			List.of(Kit.onHit("Undertow", 0, "A struck enemy is dragged four blocks toward you a second later and cut for 150, or for 260 if it is in water.", (player, target) -> {
				Tasks.later(20, () -> {
					if (!target.isAlive()) {
						return;
					}
					if (!Gear.resistsControl(target)) {
						Vec3 in = player.position().subtract(target.position()).multiply(1, 0, 1).normalize();
						target.setDeltaMovement(in.x * 1.1, 0.2, in.z * 1.1);
						target.needsSync = true;
					}
					act.strike(player, target, target.isInWater() ? 260 : 150);
					Sfx.burst(player.level(), target.getEyePosition(), ParticleTypes.SPLASH, 6, 0.3);
				});
			})), DAMAGE, 170, STRENGTH, 70, CRIT_CHANCE, 15);
		kit.gear("tide_ladle", "Tide Ladle", ItemKind.STAFF, false, "It holds the whole of the sea. It spills a little at a time.",
			List.of(Kit.click("Spill", 60, 10, "Picks the three nearest enemies within 22 blocks. A pool forms under each and a second later it comes up for 300.", player -> {
				ServerLevel level = player.level();
				Gear.nearby(level, player.position(), 22, Gear.enemies(player)).stream().sorted(java.util.Comparator.comparingDouble(each -> each.distanceToSqr(player))).limit(3).forEach(each -> {
					Vec3 at = each.position();
					act.blast(player, at, SEA, 3, 24, 300, hit -> {
						Sfx.burst(level, at, ParticleTypes.SPLASH, 20, 0.6);
						Acts.sound(level, at, "entity.dolphin.splash", 1.2, 0.8);
					});
				});
				Acts.sound(player, "item.bucket.empty", 1, 0.8);
			})), DAMAGE, 84, INTELLIGENCE, 215);

		kit.tool(ItemKind.PICKAXE, "limpet_pick", "Limpet Pick", "It holds to the rock the way the original owners did.",
			Kit.click("Tide Dowsing", 30, 20, "Taps the ground. The six nearest ores of this world within twelve blocks splash, the nearer the louder.", player -> {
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
				for (int i = 0; i < Math.min(6, found.size()); i++) {
					BlockPos at = found.get(i);
					double d = Math.sqrt(at.distSqr(mid));
					Vec3 centre = Vec3.atCenterOf(at);
					Tasks.later(i * 3, () -> {
						Acts.sound(level, centre, "entity.dolphin.splash", Math.max(0.2, 1.4 - d / 10), 0.8 + d / 30);
						Sfx.burst(level, centre, ParticleTypes.SPLASH, 6, 0.4);
					});
				}
			}));
		kit.tool(ItemKind.TOOL_AXE, "driftwood_axe", "Driftwood Axe", "Cuts what the sea has already softened.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "sand_spade", "Sand Spade", "The hole it digs fills up with exactly what you took out.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "wrack_rake", "Wrack Rake", "For combing the weed into rows. The rows are very straight.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "tide_line", "Tide Line", "It pays out a very long way. Something has always already taken the other end.", null, INTELLIGENCE, 20);

		kit.charm("limpet_ring", "Limpet Ring", Items.PRISMARINE_CRYSTALS, "It will not come off. You have stopped minding.",
			"While you stand on wet sand you have 90 more Defense.", player -> {
				if (player.level().getBlockState(player.blockPosition().below()).is(Blk.of("cc:wet_sand").getBlock())) {
					act.buff(player, "limpet_ring", 1.5, DEFENSE, 90);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.charm("ear_shell", "Shell at the Ear", Items.NAUTILUS_SHELL, "It does not sound like the sea. It sounds like the sea being about to.",
			"Every ten seconds you hear the sea once, and for three seconds you have 80 more Speed and 30 more Strength.", player -> {
				long now = Tasks.tick();
				Long last = HEARD.get(player.getUUID());
				if (last == null || now - last >= 200) {
					HEARD.put(player.getUUID(), now);
					act.buff(player, "ear_shell", 3, SPEED, 80, STRENGTH, 30);
					Acts.sound(player, "block.water.ambient", 0.8, 0.6);
				}
			}, STRENGTH, 25, SPEED, 5);
		kit.charm("tide_gauge", "Tide Gauge", Items.CLOCK, "Reading: mean low water. The needle has not moved in a year and does not seem worried.",
			"In water you have 100 more Speed and 60 more Defense.", player -> {
				if (player.isInWater()) {
					act.buff(player, "tide_gauge", 1.5, SPEED, 100, DEFENSE, 60);
				}
			}, HEALTH, 40, DEFENSE, 15);
		kit.food("periwinkle_skewer", "Winkle Skewer", Items.COOKED_COD, "A pin through a dozen small shells. Each one is worse than the last and you eat them all politely.", "Eat",
			"Heals 25% of your health and gives 40 more Defense and 25 more Speed for 25 seconds.", 25, player -> {
				Acts.heal(player, 0.25);
				act.buff(player, "periwinkle_skewer", 25, DEFENSE, 40, SPEED, 25);
			}, "minecraft:cod", 1, "minecraft:stick", 1);
		kit.food("pool_pickle", "Pool Pickle", Items.DRIED_KELP, "Pickled in a rock pool. Some of the pool is still in the jar.", "Eat",
			"Heals 40% of your health and gives 80 more Health and 30 more Strength for 30 seconds.", 40, player -> {
				Acts.heal(player, 0.4);
				act.buff(player, "pool_pickle", 30, HEALTH, 80, STRENGTH, 30);
			}, "minecraft:dried_kelp", 2, "minecraft:glass_bottle", 1);
		kit.odd("hermit_shell", "Hermit Shell", Items.NAUTILUS_SHELL, "Somebody else's. They have not been back for it.",
			Kit.click("Pull In", 0, 45, "Climb in. For four seconds you have 600 more Defense, and everything within eight blocks that was after you forgets what it was doing.", player -> {
				ServerLevel level = player.level();
				act.buff(player, "hermit_shell", 4, DEFENSE, 600);
				for (LivingEntity each : Gear.nearby(level, player.position(), 8, Gear.enemies(player))) {
					if (each instanceof Mob mob && mob.getTarget() == player) {
						mob.setTarget(null);
					}
				}
				Sfx.burst(level, player.position().add(0, 1, 0), ParticleTypes.SPLASH, 20, 0.6);
				Acts.sound(player, "block.conduit.deactivate", 1, 0.8);
			}));

		creatures(kit);
		site("lowtide_boatyard", "The Boatyard", 4, "lowtide_beachcomber", "lowtide_beachcomber", "lowtide_sidler");
		site("lowtide_pier_end", "The Pier End", 3, "lowtide_sidler", "lowtide_beachcomber", "lowtide_beachcomber");
		site("lowtide_deck_chair", "The Deck Chair", 3, "lowtide_beachcomber", "lowtide_sidler", "lowtide_beachcomber");
		site("lowtide_ice_cream", "The Dropped Ice Cream", 3, "lowtide_beachcomber", "lowtide_sidler", "lowtide_beachcomber");
		site("lowtide_pool_garden", "The Pool Garden", 3, "lowtide_sidler", "lowtide_sidler", "lowtide_beachcomber");
		kit.loot("lowtide_boatyard", Loot.drop("minecraft:string", 3, 8, 0.7), Loot.drop("periwinkle_skewer", 1, 3, 0.6), Loot.rare("limpet_ring", 0.02));
		kit.loot("lowtide_pier_end", Loot.drop("minecraft:paper", 3, 9, 0.7), Loot.drop("pool_pickle", 1, 2, 0.5), Loot.rare("ear_shell", 0.02));
		kit.loot("lowtide_deck_chair", Loot.drop("minecraft:string", 2, 6, 0.7), Loot.drop("periwinkle_skewer", 1, 2, 0.6), Loot.drop("pool_pickle", 1, 1, 0.4), Loot.rare("ear_shell", 0.02));
		kit.loot("lowtide_ice_cream", Loot.drop("minecraft:cocoa_beans", 3, 9, 0.7), Loot.drop("minecraft:sugar", 2, 8, 0.7), Loot.drop("pool_pickle", 1, 1, 0.4), Loot.rare("ear_shell", 0.02));
		kit.loot("lowtide_pool_garden", Loot.drop("minecraft:dried_kelp", 4, 12, 0.8), Loot.drop("minecraft:prismarine_shard", 2, 6, 0.6), Loot.rare("hermit_shell", 0.01));
		kit.loot("lowtide_last_wave", Loot.drop("tide_gauge", 1, 1, 1.0), Loot.drop("periwinkle_skewer", 1, 2, 0.8));
		kit.loot("lowtide_sea_hollow", Loot.drop("minecraft:paper", 2, 5, 0.8), Loot.drop("minecraft:iron_ingot", 2, 6, 0.6));
		kit.loot("lowtide_post", Loot.drop("pool_pickle", 1, 2, 0.8), Loot.drop("minecraft:iron_ingot", 3, 8, 0.7));
		kit.loot("lowtide_slack_mark", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("pool_pickle", 2, 4, 0.8));
	}

	private void creatures(Kit kit) {
		comber = kit.creature(MobType.define("lowtide_beachcomber", EntityTypes.ZOMBIE).name("Beachcomber").hp(26).speed(0.8).every(40, mob -> {
			// It stoops for something small and forgets what it was doing.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 16 && mob.getRandom().nextInt(3) == 0) {
				mob.setTarget(null);
				Acts.sound(mob, "entity.item.pickup", 0.8, 0.7);
			}
		}), Look.suit("lowtide_beachcomber").withHead());
		sidler = kit.creature(MobType.define("lowtide_sidler", EntityTypes.ZOMBIE).name("Sidler").hp(30).speed(1.0).scale(0.85).every(60, mob -> {
			// It never comes straight on. It sidesteps round you and pinches where you were.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 144) {
				Vec3 off = player.position().subtract(mob.position());
				Vec3 side = new Vec3(-off.z, 0, off.x).normalize().scale((mob.tickCount / 60) % 2 == 0 ? 0.5 : -0.5);
				mob.setDeltaMovement(side.x, 0.12, side.z);
				if (off.lengthSqr() < 25) {
					Vec3 at = player.position();
					Telegraph.circle((ServerLevel) mob.level(), at, 2.5, 24, SEA).onFire(() -> {
						if (player.isAlive() && player.position().distanceTo(at) < 2.5) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.08).knockback(0));
						}
					});
					Acts.sound(mob, "entity.turtle.shamble", 1, 0.8);
				}
			}
		}), Look.suit("lowtide_sidler").withHead());
		MobType wader = kit.creature(MobType.define("lowtide_wader", EntityTypes.VINDICATOR).name("Wader").hp(46).speed(1.0).scale(1.2)
			.equip(EquipmentSlot.MAINHAND, "minecraft:iron_shovel").every(50, mob -> {
				// It lifts the lamp, which is the warning. A second and a half later the oar goes round.
				if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 100) {
					Vec3 at = mob.position();
					Telegraph.ring((ServerLevel) mob.level(), at, 2, 7, 30, SEA).onFire(() -> {
						double d = player.position().distanceTo(at);
						if (player.isAlive() && d >= 2 && d <= 7) {
							Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.12).knockback(0));
						}
					});
					Acts.sound(mob, "block.lantern.place", 1.2, 0.7);
				}
			}), Look.suit("lowtide_wader").withHead().withShell("lowtide_wader").raised(1.0));
		local(comber, 6);
		local(sidler, 5);
		hunter(wader);
		body = kit.creature(CopyBoss.body("lowtide_slack_water", "Slack Water", EntityTypes.ZOMBIE, 2.8), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new SlackWater(this, level, centre, participants);
	}

	/**
	 * Slack Water: the moment between the tide going out and coming in, which is the only part of the tide that is left. It rings the
	 * floor in a ring the water has left, drags everyone to the edge and strikes the edge, marches a set of waves across the dock,
	 * returns to every place a person stood and, at the end, floods everything except one small island that it chooses.
	 */
	private static final class SlackWater extends CopyBoss {
		SlackWater(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("hermit_shell", 0.06), rare("periwinkle_skewer", 0.2));
			basicAttack(pct(10), 1.7);
			move(ebb(), 1.6, 12);
			move(setOfWaves(), 1.8, 13);
			move(slack(), 1.5, 11);
			move(circles("Backwash", FOAM, 3, 18, Blk.of("cc:wet_sand"), target -> {
				Vec3 way = com.civilcraft.slayer.Kit.flat(target.position().subtract(boss().position()));
				List<Vec3> spots = new ArrayList<>();
				for (int k = 1; k <= 4; k++) {
					spots.add(boss().position().add(way.scale(5.5 * k)));
				}
				return spots;
			}), 1.4, 9);
			move(lanes("Rip Current", SEA, 2.2, 20, target -> {
				List<Vec3> ends = new ArrayList<>();
				for (Vec3 each : everyone()) {
					Vec3 way = com.civilcraft.slayer.Kit.flat(each.subtract(boss().position()));
					ends.add(boss().position());
					ends.add(boss().position().add(way.scale(30)));
				}
				return ends;
			}), 1.4, 8);
			move(flood().fromPhase(2), 2.0, 22);
			phase(0.6, () -> {
				say("&7The water draws back a little further. Then something comes back in it.");
				call(sidler, 2, 9);
			});
			phase(0.3, () -> {
				say("&bThe tide turns. It has been waiting to.");
				call(comber, 3, 9);
			});
		}

		/** The water leaves the middle. Everyone is drawn out to the rim and the rim is struck. The only safe place is where it came from. */
		private Move ebb() {
			return Move.of("Ebb", (fight, target, windup) -> {
				Vec3 at = boss().position();
				for (int t = 0; t < windup; t += 4) {
					fight.after(t, () -> {
						for (ServerPlayer player : fight.present()) {
							Vec3 way = player.position().subtract(at).multiply(1, 0, 1);
							double d = way.length();
							if (d > 1 && d < 24) {
								player.setDeltaMovement(player.getDeltaMovement().add(way.normalize().scale(0.18)));
								player.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(player));
							}
						}
						Sfx.circle(level(), at.add(0, 0.5, 0), 6, ParticleTypes.SPLASH, 24);
					});
				}
				Telegraph mark = Telegraph.ring(level(), at, 14, 30, windup + 4, SEA);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(24), 1.0, at);
					Acts.sound(boss(), "entity.dolphin.splash", 2, 0.5);
				});
			});
		}

		/** Seven waves march across the dock in a line, one after another, so the place to stand is the one the last wave has left. */
		private Move setOfWaves() {
			return Move.of("Set of Waves", (fight, target, windup) -> {
				double a = boss().getRandom().nextDouble() * Math.PI * 2;
				Vec3 way = new Vec3(Math.cos(a), 0, Math.sin(a)), side = new Vec3(-way.z, 0, way.x), mid = centre();
				for (int i = 0; i < 7; i++) {
					for (int j = -1; j <= 1; j++) {
						Vec3 at = mid.add(way.scale(-18 + i * 6)).add(side.scale(j * 9));
						Telegraph mark = Telegraph.circle(level(), at, 4.5, windup + i * 12, i % 2 == 0 ? FOAM : SEA);
						fight.mark(mark, () -> fight.hit(mark, pct(14), 0.6, at));
					}
				}
			});
		}

		/** It goes still for a moment. Then the water comes back to every place anyone was standing when it stopped. */
		private Move slack() {
			return Move.of("Slack", (fight, target, windup) -> {
				for (ServerPlayer player : fight.present()) {
					Vec3 at = player.position();
					Telegraph mark = Telegraph.circle(level(), at, 3.5, windup + 30, SEA);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(26), 0.6, at);
						Acts.sound(boss(), "block.bell.use", 2, 0.5);
					});
				}
			});
		}

		/** The tide turns and covers everything except one small island, put somewhere near the middle. */
		private Move flood() {
			return Move.of("The Flood", (fight, target, windup) -> {
				Vec3 safe = centre().add((boss().getRandom().nextDouble() - 0.5) * 24, 0, (boss().getRandom().nextDouble() - 0.5) * 24);
				Telegraph mark = Telegraph.ring(level(), safe, 5, 38, windup, SEA);
				Acts.sound(boss(), "entity.dolphin.splash", 3, 0.4);
				fight.mark(mark, () -> {
					fight.hit(mark, pct(28), 0.6, safe);
					Acts.sound(boss(), "block.bell.resonate", 3, 0.5);
				});
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState glass = Blk.of("light_blue_stained_glass"), deep = Blk.of("cyan_stained_glass"), foam = Blk.of("white_concrete"), core = Blk.of("sea_lantern"),
				hull = Blk.of("dark_oak_planks"), rail = Blk.of("stripped_spruce_log[axis=z]"), brass = Blk.of("waxed_exposed_cut_copper"), weed = Blk.of("cc:wrack_mat");
			Body wave = Body.on(boss())
				.block(weed, 0, 0.2, 0, 3.8f, 0.3f, 3.8f).block(hull, 0, 0.9, 0.2, 2.6f, 0.8f, 4.0f).block(rail, 0, 1.4, 0.2, 2.8f, 0.2f, 4.2f)
				.block(core, 0, 4.6, 0, 0.8f, 5.0f, 0.8f).block(brass, 0, 3.4, 1.6, 1.0f, 1.2f, 1.0f).block(core, 0, 2.6, 1.6, 0.3f, 0.5f, 0.3f);
			for (int i = 0; i < 7; i++) {
				double y = 1.6 + i * 1.0, z = 0.12 * i * i * 0.55 - 0.4;
				wave.block(i % 2 == 0 ? glass : deep, 0, y, z, 3.4f - i * 0.2f, 1.0f, 2.2f);
			}
			for (int i = -2; i <= 2; i++) {
				wave.block(foam, i * 0.7, 8.4 - Math.abs(i) * 0.3, 2.5, 0.9f, 0.6f, 0.9f);
			}
			wave.block(foam, 0, 8.9, 1.6, 2.4f, 0.4f, 1.4f).block(weed, -1.9, 3.0, -1.0, 0.5f, 2.6f, 0.5f).block(weed, 1.9, 2.4, 1.0, 0.5f, 3.0f, 0.5f)
				.block(rail, -2.6, 4.0, 0, 0.3f, 5.0f, 0.3f).block(rail, 2.6, 4.0, 0, 0.3f, 5.0f, 0.3f);
			wave.start();
			onCleanup(wave::stop);
		}
	}
}
