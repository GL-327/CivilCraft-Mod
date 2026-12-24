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
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Copy A2, Welcome To. Subject: one village welcome sign, contractor not named. Roads wind over verges, cuttings and tunnels, stand
 * on viaducts and spiral up hills in hairpins, and every fingerpost points the same way, to a village that is always two miles off.
 * Walking a road pays: each two miles of tarmac is a good road. Nothing here wants anybody dead.
 */
public final class WelcomeTo extends Copy {
	private static final String[] PARTS = {"verge_lands", "viaducts", "halts", "switchbacks"};
	private static final int AMBER = 0xFFB030;
	private static final int SIGN = 0x2E8A58;
	private static final int STOP = 0xD03030;
	private static final double MILE = 300;
	private static final int TRAIL = 11;
	private static final Map<UUID, ArrayDeque<Vec3>> TRAILS = new HashMap<>();
	private static final Map<UUID, double[]> WALKED = new HashMap<>();
	private static final Map<UUID, Vec3> STILL = new HashMap<>();
	private static final Map<UUID, long[]> SIGNAL = new HashMap<>();
	private static final Map<UUID, int[]> HITS = new HashMap<>();
	private static Block road;
	private static MobType hitcher;
	private static MobType cone;
	private static MobType marshal;
	private static MobType body;

	public WelcomeTo() {
		super(Letter.A, 2, "Welcome To", 0x3E9A62);
	}

	@Override
	public String subject() {
		return "one village welcome sign, contractor not named";
	}

	@Override
	public String subjectPlace() {
		return "welcome_sign_lay_by";
	}

	@Override
	public String thinPointPlace() {
		return "welcome_the_gap";
	}

	@Override
	public String postPlace() {
		return "welcome_shelter_post";
	}

	private static Block road() {
		if (road == null) {
			road = Blk.of("cc:tarmac").getBlock();
		}
		return road;
	}

	private static boolean onRoad(ServerPlayer player) {
		return player.level().getBlockState(player.blockPosition().below()).is(road());
	}

	/** True when somebody has not moved since the last time they were asked. */
	private static boolean still(ServerPlayer player) {
		Vec3 now = player.position(), before = STILL.put(player.getUUID(), now);
		return before != null && before.distanceToSqr(now) < 0.04;
	}

	@Override
	public String arrival() {
		return "Ennisbury, 2 miles. The sign says so. It will say so again in a moment.";
	}

	@Override
	public List<String> biomes() {
		return List.of(PARTS);
	}

	@Override
	public List<String> rock() {
		return List.of("cc:hardcore", "cc:tarmac");
	}

	@Override
	public String bossPlace() {
		return "welcome_roundabout";
	}

	@Override
	public Land land(long seed, Ground original) {
		return new Roads(seed);
	}

	/**
	 * Once a second for each person. Two miles of road walked is a good road. A bus pulls in somewhere behind you and nobody gets off, and
	 * now and then a crossing a long way off beeps for somebody who is not there. The last ten seconds of where you stood are kept for the Ticket Stub.
	 */
	@Override
	public void breathe(ServerPlayer player, ServerLevel level) {
		UUID id = player.getUUID();
		Vec3 here = player.position();
		ArrayDeque<Vec3> trail = TRAILS.computeIfAbsent(id, key -> new ArrayDeque<>());
		Vec3 last = trail.peekLast();
		trail.addLast(here);
		while (trail.size() > TRAIL) {
			trail.removeFirst();
		}
		if (last != null && player.onGround() && onRoad(player)) {
			double[] walked = WALKED.computeIfAbsent(id, key -> new double[1]);
			walked[0] += Math.min(14, Math.hypot(here.x - last.x, here.z - last.z));
			if (walked[0] >= MILE) {
				walked[0] = 0;
				Txt.actionBar(player, "&7Ennisbury. 2 miles.");
				Acts.sound(player, "block.bell.use", 0.8, 1.5);
				acts.buff(player, "good_road", 60, SPEED, 25, DEFENSE, 40);
			}
		}
		RandomSource random = level.getRandom();
		if (random.nextInt(170) == 0) {
			double a = random.nextDouble() * Math.PI * 2;
			Vec3 at = here.add(Math.cos(a) * 30, 0, Math.sin(a) * 30);
			Acts.sound(level, at, "block.bell.use", 1.4, 1.4);
			Tasks.later(40, () -> Acts.sound(level, at, "block.note_block.bass", 1.6, 0.5));
			Tasks.later(70, () -> Acts.sound(level, at, "block.piston.extend", 1.4, 0.7));
			Tasks.later(110, () -> Acts.sound(level, at, "block.piston.contract", 1.4, 0.7));
			Tasks.later(130, () -> Acts.sound(level, at, "block.note_block.bass", 1.6, 0.45));
		}
		if (random.nextInt(260) == 0) {
			double a = random.nextDouble() * Math.PI * 2;
			Vec3 at = here.add(Math.cos(a) * 22, 0, Math.sin(a) * 22);
			for (int i = 0; i < 6; i++) {
				Tasks.later(i * 8, () -> Acts.sound(level, at, "block.note_block.pling", 1.2, 1.9));
			}
		}
	}

	private Acts acts;

	/**
	 * Four kinds of ground in cells about 240 blocks across. Roads follow the zero lines of two slow fields and cross wherever those cross. Where
	 * a road is far below the hill it runs in a tunnel, where it is far above the valley it stands on piers, and between those it cuts or banks. Verge
	 * lands roll between hedges. Viaducts lift every road 30 blocks over a valley. Halts are flat depots. Switchbacks are cones with a road wound up them.
	 */
	private static final class Roads extends Land {
		private static final int BASE = 76;
		private static final int WATER = 60;
		private static final double PITCH = 20;
		private final double wx, wz;
		private final BlockState tarmac = b("cc:tarmac"), verge = b("cc:verge"), hardcore = b("cc:hardcore"), bed = b("bedrock"), water = b("water"), line = b("white_concrete"),
			kerb = b("smooth_stone"), liner = b("stone_bricks"), pier = b("gray_concrete"), leaves = b("oak_leaves[persistent=true]"), black = b("black_concrete"),
			hang = b("lantern[hanging=true]"), lantern = b("lantern"), air = b("air"), orange = b("orange_concrete"), white = b("white_concrete"), grey = b("gray_concrete"),
			pale = b("light_gray_concrete"), green = b("green_concrete"), red = b("red_concrete"), glass = b("light_gray_stained_glass"), bars = b("iron_bars"),
			slab = b("smooth_stone_slab[type=top]"), bench = b("spruce_slab[type=bottom]"), log = b("stripped_spruce_log[axis=y]"), ladder = b("ladder[facing=south]");

		record Dir(double x, double z) {
		}

		static Dir dirOf(long seed) {
			double a = Noise.unit(Noise.hash(seed, 2, 1)) * Math.PI * 2;
			return new Dir(Math.cos(a), Math.sin(a));
		}

		Roads(long seed) {
			super(seed);
			Dir d = dirOf(seed);
			wx = d.x;
			wz = d.z;
		}

		@Override
		public int seaLevel() {
			return WATER + 1;
		}

		/** How many blocks a spot is from the middle of the nearest road of one field, or 99 when it is a long way off. */
		private double lineDist(long s, int x, int z) {
			double n = Noise.at(s, x, z, 230);
			if (Math.abs(n) > 0.14) {
				return 99;
			}
			double nx = Noise.at(s, x + 3, z, 230), nz = Noise.at(s, x, z + 3, 230);
			return Math.abs(n) / (Math.hypot(nx - n, nz - n) / 3 + 0.0008);
		}

		/** Everything one column needs to know about the ground there. */
		private final class Here {
			int kind;
			double blend;
			double base;
			double terrain;
			double dist = 99;
			double roadY;
			boolean hedge;
			boolean viaduct;
			boolean tunnel;
			int top;

			Here(int x, int z) {
				Noise.Cell cell = Noise.cell(seed ^ 1, x, z, 240);
				kind = (int) (cell.roll(1) * 4);
				blend = Noise.step(2, 46, cell.edge());
				base = BASE + 10 * Noise.layers(seed ^ 2, x, z, 300, 3);
				double own;
				switch (kind) {
					case 0 -> {
						own = base + 4 + 40 * Math.pow(0.5 + 0.5 * Noise.layers(seed ^ 3, x, z, 150, 3), 1.7);
						hedge = Noise.cell(seed ^ 5, x, z, 30).edge() < 1.3 && Noise.at(seed ^ 6, x, z, 18) < 0.5;
					}
					case 1 -> own = base - 12 + 12 * Noise.layers(seed ^ 11, x, z, 90, 3) - 12 * Noise.ridge(seed ^ 12, x, z, 130);
					case 2 -> own = BASE - 2;
					default -> {
						double r = cell.distance(), reach = 120 + 40 * cell.roll(2), peak = 70 + 40 * cell.roll(3);
						own = base + (r < reach ? peak * Math.pow(1 - Math.max(r, 10) / reach, 1.25) : 0);
						if (blend > 0.45) {
							double turn = Math.atan2(z - cell.z(), x - cell.x()) / (Math.PI * 2);
							double r0 = PITCH * (Math.round(r / PITCH + turn) - turn);
							if (r0 > 12 && r0 < reach) {
								dist = Math.abs(r - r0);
								roadY = Noise.mix(base, base + peak * Math.pow(1 - r0 / reach, 1.25), blend);
							}
						}
					}
				}
				terrain = Noise.mix(base, own, blend);
				if (dist == 99 && (kind != 3 || blend <= 0.45)) {
					dist = Math.min(lineDist(seed ^ 9, x, z), lineDist(seed ^ 10, x, z));
					double slow = BASE + 7 * Noise.layers(seed ^ 4, x, z, 260, 2);
					roadY = switch (kind) {
						case 1 -> slow + 30 * blend;
						case 2 -> Noise.mix(slow, BASE - 2, blend);
						default -> slow;
					};
				}
				double diff = roadY - terrain;
				if (dist < 4.5) {
					if (diff > 9) {
						viaduct = true;
						top = (int) Math.round(roadY);
					} else if (-diff > 14) {
						tunnel = true;
						top = (int) Math.round(terrain);
					} else {
						top = (int) Math.round(roadY);
					}
				} else if (dist < 12 && diff <= 9 && -diff <= 14) {
					top = (int) Math.round(Noise.mix(roadY, terrain, Noise.step(4.5, 12, dist)));
				} else {
					top = (int) Math.round(terrain) + (hedge && dist > 8 ? 3 : 0);
				}
			}
		}

		@Override
		public int surface(int x, int z) {
			return new Here(x, z).top;
		}

		@Override
		public int biome(int x, int z) {
			return (int) (Noise.cell(seed ^ 1, x, z, 240).roll(1) * 4);
		}

		private BlockState roadSurface(Here h, int x, int z) {
			if (h.dist < 0.6 && Math.floorMod(x + z, 10) < 5) {
				return line;
			}
			if (h.dist > 3.0 && h.dist < 3.5) {
				return line;
			}
			return h.dist >= 3.5 ? kerb : tarmac;
		}

		private BlockState skin(Here h, int x, int z) {
			if (h.kind == 2) {
				if (Noise.at(seed ^ 15, x, z, 6) > 0.5) {
					return black;
				}
				boolean bay = Math.floorMod(x, 6) == 0 && Math.floorMod(z, 16) < 10 || Math.floorMod(z, 16) == 0;
				return bay ? line : tarmac;
			}
			return verge;
		}

		@Override
		public void column(Column c) {
			Here h = new Here(c.x, c.z);
			int top = h.top, ground = (int) Math.round(h.terrain);
			c.set(c.minY, bed);
			c.fill(c.minY + 1, h.viaduct ? ground : top, hardcore);
			for (int y = -40; y < ground - 10; y += 4) {
				double a = Noise.at(seed ^ 31, c.x, y, c.z, 34), d = Noise.at(seed ^ 32, c.x, y, c.z, 34);
				if (Math.abs(a) < 0.05 && Math.abs(d) < 0.05) {
					c.fill(y, y + 2, air);
				}
			}
			if (h.viaduct) {
				c.fill(top - 3, top - 1, hardcore);
				c.set(top, roadSurface(h, c.x, c.z));
				if (h.dist > 3.9) {
					c.set(top + 1, bars);
				}
				if (h.dist > 2.2 && Math.floorMod(c.x * 5 + c.z * 3, 36) < 4) {
					c.fill(ground + 1, top - 4, pier);
				}
				if (ground < WATER) {
					c.fill(ground + 1, WATER, water);
				}
				return;
			}
			if (h.tunnel) {
				c.fill(top - 2, top, verge);
				int floor = (int) Math.round(h.roadY);
				if (h.dist < 3.6) {
					c.fill(floor + 1, floor + 5, air);
					c.set(floor, roadSurface(h, c.x, c.z));
					if (h.dist < 0.8 && Math.floorMod(c.x + c.z, 14) == 0) {
						c.set(floor + 5, hang);
					}
				} else {
					c.fill(floor, floor + 6, liner);
				}
				c.set(floor + 6, liner);
				return;
			}
			if (h.dist < 4.5) {
				c.set(top, roadSurface(h, c.x, c.z));
				c.fill(top - 3, top - 1, hardcore);
				return;
			}
			BlockState skin = skin(h, c.x, c.z);
			c.fill(top - 2, top - 1, h.kind == 2 ? hardcore : verge);
			c.set(top, skin);
			if (h.hedge && h.dist > 8) {
				c.fill(top + 1, top + 2, leaves);
			}
			if (top < WATER) {
				c.fill(top + 1, WATER, water);
			}
		}

		@Override
		public void dress(Dresser d) {
			// Lamps a little back from the kerb, along every road.
			d.scatter(6, -1, (x, y, z) -> {
				Here h = new Here(x, z);
				if (h.dist < 5 || h.dist > 7 || h.tunnel) {
					return;
				}
				d.post(x, y, z, 6, bars);
				d.set(x, y + 6, z, lantern);
			});
			// Fingerposts. Every arm on every one points the same way, whatever the road does.
			d.scatter(0.7, -1, (x, y, z) -> {
				Here h = new Here(x, z);
				if (h.dist < 5 || h.tunnel) {
					return;
				}
				d.post(x, y, z, 6, log);
				for (int i = 0; i < 3; i++) {
					int ay = y + 5 - i * 2, len = 5 - i;
					for (int k = 1; k <= len; k++) {
						d.set((int) Math.round(x + wx * k), ay, (int) Math.round(z + wz * k), k % 2 == 0 ? black : white);
					}
					d.set((int) Math.round(x + wx * (len + 1)), ay, (int) Math.round(z + wz * (len + 1)), red);
				}
			});
			// Bus stops on the verge: a glass back, a bench and a flag.
			d.scatter(8, -1, (x, y, z) -> {
				Here h = new Here(x, z);
				if (h.dist < 5 || h.dist > 8 || h.tunnel || h.hedge) {
					return;
				}
				d.disc(x, y - 1, z, 4.5, false, kerb);
				for (int dx = -2; dx <= 2; dx++) {
					for (int dz = -1; dz <= 1; dz++) {
						d.set(x + dx, y + 3, z + dz, slab);
					}
					d.set(x + dx, y, z - 1, glass);
					d.set(x + dx, y + 1, z - 1, glass);
					if (dx > -2 && dx < 2) {
						d.set(x + dx, y, z, bench);
					}
				}
				for (int dx = -2; dx <= 2; dx += 4) {
					for (int dz = -1; dz <= 1; dz += 2) {
						d.post(x + dx, y, z + dz, 3, grey);
					}
				}
				d.post(x + 4, y, z - 1, 6, bars);
				for (int a = -1; a <= 1; a++) {
					for (int e = -1; e <= 1; e++) {
						d.set(x + 4 + a, y + 7 + e, z - 1, a == 0 && e == 0 ? white : red);
					}
				}
			});
			// Cones as tall as houses, in stripes.
			d.scatter(0.25, 0, (x, y, z) -> {
				int height = d.range(10, 18);
				d.disc(x, y, z, 5, false, black);
				for (int i = 0; i < height; i++) {
					d.disc(x, y + 1 + i, z, 4.2 * (1 - i / (double) height) + 0.6, false, i % 5 < 2 ? white : orange);
				}
			});
			// Gantries over nothing in particular.
			d.scatter(0.06, -1, (x, y, z) -> {
				Here h = new Here(x, z);
				if (h.dist < 6 || h.tunnel) {
					return;
				}
				d.post(x - 6, y, z, 12, grey);
				d.post(x + 6, y, z, 12, grey);
				for (int i = -6; i <= 6; i++) {
					for (int j = 9; j <= 12; j++) {
						d.set(x + i, y + j, z, j == 9 || j == 12 || Math.abs(i) == 6 ? white : green);
					}
					if (i % 2 == 0 && Math.abs(i) < 6) {
						d.set(x + i, y + 11, z, white);
					}
				}
			});
			// Halts: bollards by the dozen and the odd multi-storey with a ladder up the corner.
			d.scatter(3, 2, (x, y, z) -> {
				d.post(x, y, z, 2, white);
				d.set(x, y + 2, z, red);
			});
			d.scatter(0.15, 2, (x, y, z) -> {
				int floors = d.range(3, 5);
				for (int f = 0; f <= floors; f++) {
					int fy = y - 1 + f * 6;
					for (int dx = -8; dx <= 8; dx++) {
						for (int dz = -6; dz <= 6; dz++) {
							d.set(x + dx, fy, z + dz, (dx + dz) % 5 == 0 ? grey : pale);
							if (f > 0 && (Math.abs(dx) == 8 || Math.abs(dz) == 6)) {
								d.set(x + dx, fy + 1, z + dz, kerb);
							}
						}
					}
					if (f < floors) {
						for (int dx = -8; dx <= 8; dx += 8) {
							for (int dz = -6; dz <= 6; dz += 12) {
								d.post(x + dx, fy + 1, z + dz, 5, pale);
							}
						}
					}
				}
				for (int yy = y; yy <= y - 1 + floors * 6; yy++) {
					d.set(x - 8, yy, z - 5, ladder);
				}
				d.set(x, y + floors * 6, z, lantern);
			});
		}
	}

	@Override
	protected void content(Kit kit) {
		Acts act = kit.acts();
		this.acts = act;
		kit.block("tarmac", "Tarmac", 1.2, 0, "Warm underfoot in a place with no sun on it. Somebody keeps repainting the lines.");
		kit.block("verge", "Verge", 0.7, 0, "Grass cut to the length of a rule. Nobody has been seen cutting it.");
		kit.block("hardcore", "Hardcore", 1.6, 0, "Broken brick under everything, laid to take the weight of a road that was never finished.");
		kit.block("welcome_board", "Welcome Board", 1.0, 2, "Green with a white edge and a name on it. You can read the name. You will not remember it.");
		kit.ore("roadstud", "Roadstud", 0, -30, 150, 0, Items.QUARTZ, "A reflector sunk in the road. It still catches the light of cars that are not coming.");
		kit.ore("fare_brass", "Fare Brass", 1, -50, 130, 0, Items.RAW_GOLD, "Coin brass from a ticket machine. It tastes of fares and nothing was ever bought with it.");
		kit.ore("lamp_amber", "Lamp Amber", 2, -64, 60, 4, Items.GLOWSTONE_DUST, "The orange of a street lamp that has just come on, and the hum, kept.");
		kit.ore("green_man", "Green Man Glass", 3, -64, 20, 6, Items.EMERALD, "The green of a crossing light. Everybody waits for it. It is said to come after the red.");
		kit.part("two_miles_plate", "Two Miles Plate", Items.IRON_NUGGET, "Enamel off a milepost. It says 2. It has said 2 since the road was laid.");

		kit.armour("fingerpost", "Fingerpost", new String[] {"Roadname Board", "Post and Arms", "Bollard Greaves", "Footing Boots"}, 0xD0D0C6, 1.0,
				"A signpost worn: a board over the head, three arms across the breast and more folded out behind. They all point the same way.", STRENGTH, 40, SPEED, 8)
			.two("Signposted. +25 Speed and +20 Strength.", SPEED, 25, STRENGTH, 20)
			.four("Right of Way: on a road you are 30 faster and have 60 more Defense. Every fourth hit you land turns the target's neighbours round: everything within five blocks of it forgets you for three seconds.", STRENGTH, 40)
			.always(player -> {
				if (onRoad(player)) {
					act.buff(player, "fingerpost_road", 1.5, SPEED, 30, DEFENSE, 60);
				}
			})
			.on(1, Kit.onHit("Right of Way", 0, "With the whole set worn, every fourth hit turns the target's neighbours away from you for three seconds.", (player, target) -> {
				if (Gear.setForm(player, "fingerpost") <= 0) {
					return;
				}
				int[] hits = HITS.computeIfAbsent(player.getUUID(), key -> new int[1]);
				if (++hits[0] < 4) {
					return;
				}
				hits[0] = 0;
				forget(player, Gear.nearby(player.level(), target.position(), 5, Gear.enemies(player)), 60);
				Acts.sound(player, "block.bell.use", 1, 0.8);
			})).winged().make();

		kit.gear("fingerboard", "Fingerboard", ItemKind.SWORD, true, "One arm of a fingerpost with the point kept sharp. It still says which way.",
			List.of(Kit.click("Wrong Way", 60, 9, "A lane 16 blocks long cuts for 300. Everything in it turns round and forgets you for four seconds.", player -> {
				ServerLevel level = player.level();
				Vec3 eye = player.getEyePosition().add(0, -0.4, 0), look = player.getLookAngle(), end = eye.add(look.scale(16));
				List<LivingEntity> hit = Gear.along(player, eye, end, 1.2);
				hit.forEach(each -> {
					act.strike(player, each, 300);
					if (!Gear.resistsControl(each)) {
						each.setYRot(each.getYRot() + 180);
						each.needsSync = true;
					}
				});
				forget(player, hit, 80);
				Sfx.line(level, eye, end, ParticleTypes.END_ROD, 0.8);
				Acts.sound(player, "block.anvil.land", 0.8, 1.6);
			})), DAMAGE, 205, STRENGTH, 85, CRIT_DAMAGE, 40, SPEED, 10);
		kit.gear("lollipop", "Lollipop", ItemKind.SPEAR, false, "Stop on one face and go on the other. It means both, and the crossing is never clear.",
			List.of(Kit.click("Stop", 50, 8, "Everything within 11 blocks in front of you is cut for 210 and nearly stopped for three seconds.", player -> {
				ServerLevel level = player.level();
				Vec3 look = com.civilcraft.slayer.Kit.flat(player.getLookAngle()), at = player.position();
				for (LivingEntity each : Gear.nearby(level, at, 11, Gear.enemies(player))) {
					Vec3 off = each.position().subtract(at);
					if (off.lengthSqr() > 0.01 && off.normalize().dot(look) > 0.5) {
						act.strike(player, each, 210);
						Acts.effect(each, MobEffects.SLOWNESS, 3, 6);
					}
				}
				Sfx.burst(level, at.add(look.scale(4)).add(0, 1, 0), ParticleTypes.CLOUD, 24, 0.3);
				Acts.sound(player, "block.bell.use", 1.2, 0.6);
			})), DAMAGE, 176, STRENGTH, 85, DEFENSE, 20);
		kit.gear("catseye_bow", "Cat's Eye Bow", ItemKind.BOW, false, "Studded with reflectors down the limbs. Whatever it is pointed at looks back.",
			List.of(Kit.onHit("Cat's Eyes", 0, "A struck enemy glows for six seconds. Hit it again while it glows and the arrow cuts a further 150.", (player, target) -> {
				if (target.hasEffect(MobEffects.GLOWING)) {
					act.strike(player, target, 150);
					Sfx.burst(player.level(), target.getEyePosition(), ParticleTypes.CRIT, 8, 0.4);
				}
				Acts.effect(target, MobEffects.GLOWING, 6, 1);
			})), DAMAGE, 170, STRENGTH, 75, CRIT_CHANCE, 14);
		kit.gear("sleeping_policeman", "Sleeping Policeman", ItemKind.MACE, false, "A speed hump with a handle. It has never once been woken.",
			List.of(Kit.click("Speed Hump", 55, 8, "Three humps rise in a line ahead of you at about 3, 7 and 10 blocks. They cut for 150, 190 and 240 and throw up what they catch.", player -> {
				Vec3 look = com.civilcraft.slayer.Kit.flat(player.getLookAngle()), start = player.position();
				for (int i = 1; i <= 3; i++) {
					Vec3 at = start.add(look.scale(3.4 * i));
					double damage = 110 + i * 40 + (i == 3 ? 10 : 0);
					Tasks.later(i * 6, () -> act.blast(player, at, AMBER, 2.8, 8, damage, hit -> hit.forEach(each -> {
						if (!Gear.resistsControl(each)) {
							each.setDeltaMovement(0, 0.9, 0);
							each.needsSync = true;
						}
					})));
				}
				Acts.sound(player, "block.piston.extend", 1.2, 0.5);
			})), DAMAGE, 238, STRENGTH, 100, DEFENSE, 25);
		kit.gear("signal_staff", "The Signal", ItemKind.STAFF, false, "A traffic signal on a pole. It goes red, then amber, then green. Nobody has seen it skip one.",
			List.of(Kit.click("Red, Amber, Green", 40, 1.5, "Three clicks in turn. Red: everything within 12 blocks is slowed hard for four seconds and glows. Amber, within eight seconds: whatever still glows is cut for 160. Green, within eight seconds of that: it is cut for 420 and you are 40 faster for five seconds.", player -> {
				ServerLevel level = player.level();
				long now = Tasks.tick();
				long[] state = SIGNAL.computeIfAbsent(player.getUUID(), key -> new long[2]);
				if (now > state[1]) {
					state[0] = 0;
				}
				Vec3 at = player.position();
				switch ((int) state[0]) {
					case 0 -> {
						for (LivingEntity each : Gear.nearby(level, at, 12, Gear.enemies(player))) {
							act.strike(player, each, 80);
							Acts.effect(each, MobEffects.SLOWNESS, 4, 4);
							Acts.effect(each, MobEffects.GLOWING, 10, 1);
						}
						Telegraph.circle(level, at, 12, 10, STOP);
						state[0] = 1;
					}
					case 1 -> {
						for (LivingEntity each : Gear.nearby(level, at, 14, Gear.enemies(player))) {
							if (each.hasEffect(MobEffects.GLOWING)) {
								act.strike(player, each, 160);
							}
						}
						Telegraph.circle(level, at, 14, 10, AMBER);
						state[0] = 2;
					}
					default -> {
						for (LivingEntity each : Gear.nearby(level, at, 16, Gear.enemies(player))) {
							if (each.hasEffect(MobEffects.GLOWING)) {
								act.strike(player, each, 420);
							}
						}
						act.buff(player, "signal_go", 5, SPEED, 40);
						Telegraph.circle(level, at, 16, 10, 0x40E070);
						state[0] = 0;
					}
				}
				state[1] = now + 160;
				Acts.sound(player, "block.note_block.pling", 1.2, 0.8 + 0.4 * state[0]);
			})), DAMAGE, 84, INTELLIGENCE, 224);

		kit.tool(ItemKind.PICKAXE, "kerb_pick", "Kerb Pick", "For lifting kerbstones. It works just as well on everything else.", null, STRENGTH, 12);
		kit.tool(ItemKind.TOOL_AXE, "hedge_axe", "Hedge Axe", "Takes the hedge back to where the council said it should be.", null, STRENGTH, 12);
		kit.tool(ItemKind.SHOVEL, "grit_spade", "Grit Spade", "For salt in a winter that has not come.", null, DEFENSE, 14);
		kit.tool(ItemKind.HOE, "verge_scythe", "Verge Scythe", "Cuts the verge. The verge was cut already.", null, HEALTH, 22);
		kit.tool(ItemKind.FISHING_ROD, "drain_rod", "Drain Rod", "Meant for the gutter. What bites is surprised as well.", null, INTELLIGENCE, 20);

		kit.charm("bus_pass", "Bus Pass", Items.PAPER, "Valid in zones one to nowhere. Nobody has ever asked to see it.",
			"On a road you have 60 more Speed.", player -> {
				if (onRoad(player)) {
					act.buff(player, "bus_pass", 1, SPEED, 60);
				}
			}, SPEED, 10, HEALTH, 30);
		kit.charm("queue_ticket", "Queue Ticket", Items.PAPER, "Now serving number you. It has been your number for some time.",
			"While you stand still you have 90 more Defense and 30 more Intelligence.", player -> {
				if (still(player)) {
					act.buff(player, "queue_ticket", 1, DEFENSE, 90, INTELLIGENCE, 30);
				}
			}, HEALTH, 30, DEFENSE, 10);
		kit.food("station_pasty", "Station Pasty", Items.BREAD, "Warm from a counter nobody works at. It is the right kind of warm.", "Eat", "Heals 35% of your health and gives 40 more Defense for 20 seconds.", 25, player -> {
			Acts.heal(player, 0.35);
			act.buff(player, "station_pasty", 20, DEFENSE, 40);
		}, "minecraft:wheat", 3, "minecraft:potato", 1);
		kit.food("lay_by_tea", "Lay-by Tea", Items.HONEY_BOTTLE, "Strong enough to hold the spoon up. The mug says Ennisbury on it.", "Drink",
			"Gives 35 more Speed and 25 more Strength for 40 seconds. It is still hot.", 40, player -> act.buff(player, "lay_by_tea", 40, SPEED, 35, STRENGTH, 25),
			"minecraft:glass_bottle", 1, "minecraft:sugar", 1);
		kit.odd("ticket_stub", "Ticket Stub", Items.PAPER, "Half of a return. The half you kept is for going back.",
			Kit.click("Return", 30, 40, "Takes you back to where you stood ten seconds ago. It only remembers ground in this copy.", player -> {
				ArrayDeque<Vec3> trail = TRAILS.get(player.getUUID());
				Vec3 back = trail == null ? null : trail.peekFirst();
				if (back == null || trail.size() < 3) {
					Txt.actionBar(player, "&7Nothing to go back to yet.");
					return;
				}
				player.teleportTo(back.x, back.y, back.z);
				Acts.sound(player, "block.note_block.chime", 1, 0.7);
			}));

		creatures(kit);
		site("welcome_bus_station", "The Bus Station", 4, "welcome_hitchhiker", "welcome_hitchhiker", "welcome_cone");
		site("welcome_flat_tyre", "The Flat Tyre", 3, "welcome_hitchhiker", "welcome_cone", "welcome_hitchhiker");
		site("welcome_garage", "The Garage", 3, "welcome_cone", "welcome_hitchhiker", "welcome_cone");
		site("welcome_phone_box", "The Telephone Box", 3, "welcome_hitchhiker", "welcome_cone", "welcome_hitchhiker");
		site("welcome_pub", "The Two Miles", 3, "welcome_hitchhiker", "welcome_cone", "welcome_hitchhiker");
		kit.loot("welcome_bus_station", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("station_pasty", 1, 3, 0.6), Loot.rare("bus_pass", 0.02));
		kit.loot("welcome_flat_tyre", Loot.drop("minecraft:leather", 2, 6, 0.6), Loot.drop("station_pasty", 1, 2, 0.6), Loot.drop("lay_by_tea", 1, 2, 0.5), Loot.rare("bus_pass", 0.02));
		kit.loot("welcome_garage", Loot.drop("minecraft:iron_ingot", 2, 7, 0.6), Loot.drop("lay_by_tea", 1, 3, 0.6), Loot.rare("grit_spade", 0.01));
		kit.loot("welcome_phone_box", Loot.drop("minecraft:gold_nugget", 4, 16, 0.7), Loot.drop("minecraft:paper", 2, 6, 0.6), Loot.drop("lay_by_tea", 1, 2, 0.5), Loot.rare("queue_ticket", 0.02));
		kit.loot("welcome_pub", Loot.drop("minecraft:paper", 2, 6, 0.6), Loot.drop("station_pasty", 1, 2, 0.5), Loot.drop("lay_by_tea", 1, 2, 0.5), Loot.rare("queue_ticket", 0.02));
		kit.loot("welcome_roundabout", Loot.drop("minecraft:gold_ingot", 4, 12, 0.6), Loot.drop("lay_by_tea", 2, 4, 0.8));
		// The three places every copy gets. Nothing registers them yet, so they only have their chests.
		kit.loot("welcome_sign_lay_by", Loot.drop("welcome_board", 1, 1, 1.0), Loot.drop("minecraft:paper", 2, 6, 0.7), Loot.drop("lay_by_tea", 1, 2, 0.5));
		kit.loot("welcome_the_gap", Loot.drop("minecraft:paper", 2, 6, 0.7), Loot.drop("station_pasty", 1, 2, 0.5));
		kit.loot("welcome_shelter_post", Loot.drop("minecraft:paper", 3, 8, 0.7), Loot.drop("station_pasty", 2, 4, 0.8), Loot.drop("lay_by_tea", 2, 4, 0.8));
	}

	/** Everything in the list loses its target for a while, and keeps losing it. */
	private static void forget(ServerPlayer player, List<LivingEntity> who, int ticks) {
		Tasks.Handle handle = Tasks.every(5, () -> who.forEach(each -> {
			if (each instanceof Mob mob && mob.isAlive() && mob.getTarget() == player) {
				mob.setTarget(null);
			}
		}));
		Tasks.later(ticks, handle::cancel);
	}

	private void creatures(Kit kit) {
		hitcher = kit.creature(MobType.define("welcome_hitchhiker", EntityTypes.ZOMBIE).name("Hitchhiker").hp(24).speed(0.95).every(60, mob -> {
			// Thumb out. Stop near it and it tells you the way, at length.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 16) {
				Acts.effect(player, MobEffects.SLOWNESS, 2, 1);
				Acts.sound(mob, "entity.villager.trade", 1, 0.7);
				Sfx.burst((ServerLevel) mob.level(), mob.getEyePosition().add(0, 0.6, 0), ParticleTypes.NOTE, 3, 0.2);
			}
		}), Look.suit("welcome_hitchhiker").withHead());
		cone = kit.creature(MobType.define("welcome_cone", EntityTypes.HUSK).name("Cone").hp(30).speed(0.9).every(40, mob -> {
			// It steps into the road ahead of you and stands there, as cones do.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) < 400) {
				Vec3 ahead = player.position().add(com.civilcraft.slayer.Kit.flat(player.getLookAngle()).scale(2.5));
				mob.getNavigation().moveTo(ahead.x, ahead.y, ahead.z, 1.3);
			}
		}), Look.suit("welcome_cone").withHead());
		marshal = kit.creature(MobType.define("welcome_marshal", EntityTypes.VINDICATOR).name("Marshal").hp(44).speed(1.1).scale(1.1).every(50, mob -> {
			// It holds up the sign, and you can see where it will come down.
			if (mob.getTarget() instanceof ServerPlayer player && player.distanceToSqr(mob) > 9 && player.distanceToSqr(mob) < 576) {
				Vec3 at = player.position();
				Telegraph.circle((ServerLevel) mob.level(), at, 3, 30, STOP).onFire(() -> {
					if (player.isAlive() && player.position().distanceTo(at) < 3.2) {
						Damage.deal(player, mob, Hit.mob(Vitals.maxHp(player) * 0.07).knockback(0));
						Acts.effect(player, MobEffects.SLOWNESS, 2, 3);
					}
				});
				Acts.sound(mob, "block.note_block.pling", 1.2, 0.5);
			}
		}), Look.suit("welcome_marshal").withHead());
		local(hitcher, 6);
		local(cone, 4);
		hunter(marshal);
		body = kit.creature(CopyBoss.body("welcome_gantry", "The Gantry", EntityTypes.ZOMBIE, 2.8), null);
	}

	@Override
	public CopyBoss boss(ServerLevel level, Vec3 centre, int participants) {
		return new Gantry(this, level, centre, participants);
	}

	/**
	 * The Gantry: the sign over the road that every other sign was copied from. It sweeps spokes round the roundabout, shuts the road in
	 * a grid with one stop left open, points lanes at people and drops cones where they stand. Late on it closes the road across and
	 * turns everybody round.
	 */
	private static final class Gantry extends CopyBoss {
		Gantry(Copy copy, ServerLevel level, Vec3 centre, int participants) {
			super(copy, body, level, centre, participants, rare("queue_ticket", 0.08), rare("ticket_stub", 0.04));
			basicAttack(pct(9), 1.7);
			move(spokes(), 1.8, 12);
			move(requestStop(), 1.8, 14);
			move(lanes("Fingerposts", SIGN, 2.4, 18, target -> {
				List<Vec3> ends = new java.util.ArrayList<>();
				for (Vec3 each : everyone()) {
					Vec3 way = com.civilcraft.slayer.Kit.flat(each.subtract(boss().position()));
					ends.add(boss().position());
					ends.add(boss().position().add(way.scale(30)));
				}
				return ends;
			}), 1.4, 9);
			move(circles("Roadworks", AMBER, 3, 16, Blk.of("orange_concrete"), target -> round(target.position(), 4, 5, boss().getRandom().nextDouble() * 6)), 1.4, 9);
			move(diversion().fromPhase(2), 2.0, 18);
			move(wrongTurn().fromPhase(2), 1.6, 16);
			phase(0.6, () -> {
				say("&7The sign says it is two miles. It says so again, louder.");
				call(cone, 2, 9);
			});
			phase(0.3, () -> {
				say("&cEvery arm of it swings round to point at you.");
				call(hitcher, 2, 9);
			});
		}

		/** Eight spokes of the roundabout light one after another, turning. Whoever keeps running with them is never in one. */
		private Move spokes() {
			return Move.of("Roundabout", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double turn = boss().getRandom().nextDouble() * Math.PI;
				for (int i = 0; i < 8; i++) {
					double a = turn + i * Math.PI / 4;
					Vec3 end = at.add(Math.cos(a) * 24, 0, Math.sin(a) * 24);
					Telegraph mark = Telegraph.line(level(), at, end, 2.4, windup + i * 7, AMBER);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(17), 0.6, at);
						Acts.sound(boss(), "block.note_block.bass", 1.5, 0.6);
					});
				}
			});
		}

		/** The whole floor is closed in a grid of circles except one cell, which is the stop. */
		private Move requestStop() {
			return Move.of("Request Stop", (fight, target, windup) -> {
				Vec3 mid = centre();
				int stop = boss().getRandom().nextInt(25);
				Vec3 safe = mid.add(((stop / 5) - 2) * 9, 0.3, ((stop % 5) - 2) * 9);
				for (int i = -2; i <= 2; i++) {
					for (int j = -2; j <= 2; j++) {
						if ((i + 2) * 5 + (j + 2) == stop) {
							continue;
						}
						Vec3 at = mid.add(i * 9, 0, j * 9);
						Telegraph mark = Telegraph.circle(level(), at, 5, windup, STOP);
						fight.mark(mark, () -> fight.hit(mark, pct(22), 0.5, at));
					}
				}
				Sfx.circle(level(), safe, 4, ParticleTypes.HAPPY_VILLAGER, 24);
				Acts.sound(boss(), "block.bell.use", 2, 1.4);
			});
		}

		/** Two wide lanes cross the floor, the second a moment after the first and a quarter turn round. */
		private Move diversion() {
			return Move.of("Diversion", (fight, target, windup) -> {
				Vec3 at = boss().position();
				double a = boss().getRandom().nextDouble() * Math.PI * 2;
				for (int k = 0; k < 2; k++) {
					double b = a + k * Math.PI / 2;
					Vec3 way = new Vec3(Math.cos(b), 0, Math.sin(b));
					Telegraph mark = Telegraph.line(level(), at.subtract(way.scale(26)), at.add(way.scale(26)), 9, windup + k * 24, SIGN);
					fight.mark(mark, () -> fight.hit(mark, pct(26), 1.2, at));
				}
			});
		}

		/** A circle at everyone's feet. When it lands they are turned right round, which is the whole point. */
		private Move wrongTurn() {
			return Move.of("Wrong Turn", (fight, target, windup) -> {
				for (ServerPlayer player : fight.present()) {
					Vec3 at = player.position();
					Telegraph mark = Telegraph.circle(level(), at, 2.6, windup, AMBER);
					fight.mark(mark, () -> {
						fight.hit(mark, pct(12), 0.2, at);
						if (player.isAlive()) {
							player.teleportTo(level(), player.getX(), player.getY(), player.getZ(), Set.of(), player.getYRot() + 180, player.getXRot(), true);
						}
					});
				}
			});
		}

		@Override
		protected void dress() {
			hideBody(boss());
			BlockState greyc = Blk.of("gray_concrete"), greenc = Blk.of("green_concrete"), whitec = Blk.of("white_concrete"), redc = Blk.of("red_concrete"), amberc = Blk.of("orange_concrete"),
				limec = Blk.of("lime_concrete"), blackc = Blk.of("black_concrete"), plank = Blk.of("spruce_planks"), lamp = Blk.of("sea_lantern");
			Body sign = Body.on(boss())
				.block(blackc, 0, 0.3, 0, 4.6f, 0.6f, 2.6f).block(greyc, -3.2, 5.0, 0, 0.9f, 10.0f, 0.9f).block(greyc, 3.2, 5.0, 0, 0.9f, 10.0f, 0.9f)
				.block(whitec, 0, 9.6, 0, 8.4f, 4.4f, 0.5f).block(greenc, 0, 9.6, 0.05, 7.8f, 3.8f, 0.55f)
				.block(whitec, -2.4, 9.8, 0.4, 0.8f, 0.5f, 0.2f).block(whitec, -0.8, 9.8, 0.4, 0.8f, 0.5f, 0.2f).block(whitec, 0.8, 9.8, 0.4, 0.8f, 0.5f, 0.2f).block(whitec, 2.4, 9.8, 0.4, 0.8f, 0.5f, 0.2f)
				.block(whitec, 0, 8.8, 0.4, 5.6f, 0.4f, 0.2f)
				.block(blackc, 0, 12.4, 0, 1.4f, 3.4f, 1.0f).block(redc, 0, 13.5, 0.55, 0.8f, 0.8f, 0.2f).block(amberc, 0, 12.4, 0.55, 0.8f, 0.8f, 0.2f).block(limec, 0, 11.3, 0.55, 0.8f, 0.8f, 0.2f)
				.block(lamp, 0, 8.0, 0.4, 0.5f, 0.5f, 0.2f);
			for (int i = 0; i < 3; i++) {
				float len = 4.6f - i * 0.9f;
				float up = 6.4f - i * 1.5f, spin = 14f - i * 12f;
				sign.block(plank, 3.6 + len / 2, up, 0.2, len, 0.9f, 0.3f, spin).block(whitec, 3.6 + len / 2, up, 0.4, len - 0.4f, 0.5f, 0.1f, spin)
					.block(redc, 3.6 + len, up, 0.2, 0.5f, 0.5f, 0.3f, spin);
			}
			sign.start();
			onCleanup(sign::stop);
		}
	}
}
